"""What happens in every event line, in the line's own words.

The events pass writes a row when a passage says one of twelve things
happened (met, fought, killed, arrived ...). On Made in Abyss the per-line
pass marks 6,244 lines as events and the events table holds 806 rows, on 581
of those lines: nine in ten of the things the wiki says happened have no verb
to be stored under. Someone turns into a Narehate, loses an arm, is given a
whistle, builds a base, teaches a language. More verbs would not close it. A
keyword count put fewer than half of the uncovered lines in any of eleven
further families.

So this pass does not choose a verb. For each line the per-line pass classed
`event` it stores who did what, as `subject | predicate | object`, where the
predicate is copied from the line. The line is the quote, by construction:
the model never writes one, so there is nothing to check a quote against.

Three rules shape it, each one a failure already paid for elsewhere:

* **The sentence's order is kept.** "Mira was captured by the Order" is
  `Mira | was captured by | the Order`, not turned to the active. Asked to
  turn a statement to one side, the relations pass reversed creator and
  creation on five audited rows of six.
* **The predicate must be in the line.** A predicate the line does not
  contain word for word is dropped, which is the events pass's verbatim-quote
  guard moved to the one field the model writes freely.
* **Every line asked about gets a row.** A line that states nothing storable
  gets one row saying why. "Read" is then a count of lines with a row, and a
  line that was emptied by a guard is told apart from one never asked.

The table is keyed on the page and the sentence's content hash, not on a
section id, so a re-index does not orphan it and nothing has to remap it.
Where a line sits on the time axis is read from its `meaning` row by the same
key; it is not copied here, where a later backfill would miss it.

Canonical verbs are deliberately absent: no gold exists for any verb beyond
the events pass's twelve, and a guessed verb would look like a measured one.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from scriptengine.config import SeriesPaths, Settings, get_settings
from scriptengine.index.chunker import sentence_content_hash
from scriptengine.ingest import line_kinds
from scriptengine.ingest import meaning as meaning_pass
from scriptengine.llm.client import LLMClient, LLMRateLimited, LLMUnavailable
from scriptengine.stores.facts import FactStore

logger = logging.getLogger(__name__)

PROMPT_VERSION = "claims-2026-11-22.4"
# Rows read with the per-kind notes (`extract_series(by_kind=True)`) carry this on their `model`, not their
# prompt_version: read_keys, the second reading and the ledger match the exact prompt_version, so a suffix there
# would hide the rows from all three.
KINDS_SUFFIX = "+kinds-2026-11-25.1"

DDL = (
    "CREATE TABLE IF NOT EXISTS claims ("
    " doc_title TEXT NOT NULL, content_hash TEXT NOT NULL, n INTEGER NOT NULL,"
    " subject_node INTEGER, subject_name TEXT, predicate TEXT,"
    " object_node INTEGER, object_name TEXT,"
    # Set on the single row (n = 0, predicate NULL) of a line that was asked
    # about and holds no claim: the model's own "nothing happens here", or
    # the guard that removed what it gave.
    " none_reason TEXT,"
    " prompt_version TEXT, model TEXT, extracted_at TEXT,"
    " PRIMARY KEY (doc_title, content_hash, n))"
)

SYSTEM = """You say what happens in marked lines of a fiction-wiki passage. Answer with JSON only: no prose, no code fences.

Answer exactly in this shape, one object for each line number you were asked to read, in order:
{"lines": [{"n": 3, "happens": [{"subject": "...", "predicate": "...", "object": "..." or null}]}]}

The passage is given as numbered lines. Read all of it for context, and answer only for the line numbers listed under "Read these lines".

`happens` lists each thing the line says happened: someone did something, something was done to someone, something changed. A line joined with "and" or "then" usually holds more than one. A line that only describes (who someone is, what something looks like, how a thing works) holds none: give "happens": [].

For each thing that happened:
- `subject` is who or what the sentence makes its subject, in the order the sentence has it. Do not turn a passive sentence around: in "Mira was captured by the Order" the subject is Mira.
- `predicate` is copied from the line word for word: the verb and the words that belong to it. "gives", "turns into", "was captured by", "loses", "is taught by". Do not reword it, change its tense or add to it.
- `object` is who or what it is done to, with or by, or null when there is none.
- For `subject` and `object` use a name from the Names list, spelled as listed, whenever the line means that one, including when it says "he", "she", "they" or a description and the passage makes clear who. Otherwise use the line's own words ("the children", "her left arm").
- One name in each of `subject` and `object`. "Mira and Kade leave" is two entries, one for each; "they" meaning Mira and Kade is two entries as well.
- When the thing is done to or with a person, the person is the `object` and the rest stays in the `predicate` or is left out: "orders Sela to leave" is predicate "orders", object "Sela"; "shares a meal with the Order" is predicate "shares a meal with", object "the Order".
- Only what the line itself says, however well you know the series.

Examples (names invented):
- "Mira was captured by the Order and imprisoned." -> {"subject": "Mira", "predicate": "was captured by", "object": "the Order"}, {"subject": "Mira", "predicate": "imprisoned", "object": null}
- "After the fall, he loses his left arm." (the passage is about Kade) -> {"subject": "Kade", "predicate": "loses", "object": "his left arm"}
- "Hoke gives Sela the old compass." -> {"subject": "Hoke", "predicate": "gives", "object": "Sela"}
- "They are suddenly attacked by a Wraith." (they are Mira and Kade) -> {"subject": "Mira", "predicate": "are suddenly attacked by", "object": "a Wraith"}, {"subject": "Kade", "predicate": "are suddenly attacked by", "object": "a Wraith"}
- "Pip is a small machine with one eye." -> "happens": []"""

_TEMPLATE = """Series: {series}
Page: {page} ({page_type})
Section: {section}

Names: {names}

{context}Lines:
{lines}

Read these lines: {wanted}"""

CONTEXT_LINES = 3
WIDE_CONTEXT_LINES = 12
SECOND_READING = "after a second reading with more of the section: "

_SPACE = re.compile(r"\s+")
_AND = re.compile(r"\s*,\s*and\s+|\s+and\s+|\s*,\s*|\s*&\s*")
_WORD = re.compile(r"[\w'’-]+", re.UNICODE)


@dataclass(frozen=True)
class Ask:
    """One request: a meaning unit, and the lines of it that are events."""

    unit: meaning_pass.Unit
    wanted: tuple[int, ...]   # 1-based positions in the unit
    # The sentences of the same section just before the unit. A unit is cut
    # at ten lines, and "They witness the 2nd Layer" at the top of one has
    # its "they" at the bottom of the one before: in the pilot the model
    # named them correctly and the guard dropped the names as not in what it
    # had been shown.
    context: tuple[str, ...] = ()
    # More of the section before the unit, for the second reading of a line
    # the first one left empty.
    wide: tuple[str, ...] = ()


def ensure(store: FactStore) -> None:
    store.connection.execute(DDL)
    store.connection.execute(
        "CREATE INDEX IF NOT EXISTS claims_by_subject ON claims (subject_node)"
    )
    store.connection.execute(
        "CREATE INDEX IF NOT EXISTS claims_by_object ON claims (object_node)"
    )
    store.connection.commit()


def plan(store: FactStore) -> tuple[list[Ask], dict[str, int]]:
    """Every request the pass makes: the per-line pass's own units, kept
    whole for context, each with the lines it classed as events."""
    units, _ = meaning_pass.plan(store)
    event_keys = {
        (int(row["section_id"]), int(row["sentence_ordinal"]), row["content_hash"])
        for row in store.connection.execute(
            "SELECT section_id, sentence_ordinal, content_hash FROM meaning WHERE class = 'event'"
        )
    }
    asks: list[Ask] = []
    lines = 0
    earlier: list[str] = []          # the section's sentences before this unit
    section: int | None = None
    for unit in units:
        if unit.section_id != section:
            earlier, section = [], unit.section_id
        context = tuple(earlier[-CONTEXT_LINES:])
        wide = tuple(earlier[-WIDE_CONTEXT_LINES:])
        earlier.extend(unit.sentences)
        wanted = tuple(
            position
            for position, (ordinal, sentence) in enumerate(zip(unit.ordinals, unit.sentences), start=1)
            if (unit.section_id, ordinal, sentence_content_hash(sentence)) in event_keys
        )
        if wanted:
            asks.append(Ask(unit, wanted, context, wide))
            lines += len(wanted)
    return asks, {"requests": len(asks), "event_lines": lines}


def prompt_for(series: str, ask: Ask, page_type: str, names: list[str]) -> str:
    unit = ask.unit
    lines = "\n".join(
        f"{i}. {meaning_pass.one_line(s)}" for i, s in enumerate(unit.sentences, start=1)
    )
    context = ""
    if ask.context:
        context = (
            "Just before these lines (context only, not to be answered):\n"
            + "\n".join(f"- {meaning_pass.one_line(s)}" for s in ask.context) + "\n\n"
        )
    return _TEMPLATE.format(
        series=series, page=unit.doc_title, page_type=page_type or "page",
        section=unit.breadcrumb or "(lead)", names="; ".join(names) or "(none)",
        context=context, lines=lines, wanted=", ".join(str(n) for n in ask.wanted),
    )


def parse_response(text: str) -> dict[int, list[dict[str, Any]]] | None:
    """`{line number: [claims]}`, or None when the answer is not the JSON
    asked for. An empty list for a line is an answer: nothing happens there."""
    body = (text or "").strip()
    if body.startswith("```"):
        body = re.sub(r"^```[a-z]*\n?|\n?```$", "", body).strip()
    start, end = body.find("{"), body.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        data = json.loads(body[start : end + 1])
    except ValueError:
        return None
    rows = data.get("lines") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return None
    out: dict[int, list[dict[str, Any]]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        try:
            number = int(row.get("n"))
        except (TypeError, ValueError):
            continue
        happens = row.get("happens")
        out[number] = [h for h in happens if isinstance(h, dict)] if isinstance(happens, list) else []
    return out


def _fold(text: str) -> str:
    return _SPACE.sub(" ", (text or "").replace("’", "'")).strip().lower()


def _in_line(phrase: str, line: str) -> bool:
    """Whether `phrase` stands in `line` word for word, on word boundaries."""
    folded = _fold(phrase)
    if not folded:
        return False
    return re.search(r"(?<![\w])" + re.escape(folded) + r"(?![\w])", _fold(line)) is not None


def _stem(word: str) -> str:
    """A word without its ending, for telling "say" and "says" are one verb.

    Crude on purpose: it only has to make the two forms of one word meet,
    and it is applied to both sides. "leaves" and "leave" both give "leav".
    """
    word = word.lower()
    if word.endswith("ies") and len(word) > 4:
        word = word[:-3] + "y"          # "tries" is "try"
    for ending in ("ing", "ed", "es", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 3 and not word.endswith("ss"):
            word = word[: -len(ending)]
            break
    return word[:-1] if word.endswith("e") and len(word) > 3 else word


def _words_in_order(phrase: str, line: str) -> bool:
    """Whether every word of `phrase` is in `line`, in the same order, the
    ending of a word aside.

    The predicate is the line's own words with words left out, not the line's
    words rearranged or replaced. Two looser things are let through, each
    after a pilot in which the stricter rule emptied one event line in
    fourteen:

    * words left out: "is attacked by" for "is suddenly attacked by";
    * the verb's ending: asked for one claim a person, the model writes
      "Riko says goodbye" for "Riko and Reg say goodbye", and "pursues" for
      "with Riko frantically pursuing it".

    A word the line does not have at all is still refused: "died" for "the
    deaths of", "was thrown into" for "throwing Lyza into".
    """
    wanted = [_stem(w) for w in _WORD.findall(_fold(phrase))]
    if not wanted:
        return False
    have = iter(_stem(w) for w in _WORD.findall(_fold(line)))
    return all(any(word == other for other in have) for word in wanted)


def settle(
    ask: Ask, answer: dict[int, list[dict[str, Any]]], offered: list[str], pool: meaning_pass.NamePool
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Rows for every line asked about, after the guards.

    An end that is on the Names list becomes that entity, under the per-line
    pass's rule: the name has to be spelled somewhere in what the model read,
    or be the page's own subject. An end that is not on the list is kept as
    the line's words when the line has them, and dropped with its claim when
    it does not: that is a name supplied from outside the passage.
    """
    unit = ask.unit
    allowed = {name.lower(): name for name in offered}
    spelled_out = set(pool.mentioned(" ".join((*ask.context, *unit.sentences))))
    subject_page = meaning_pass.subject_of(unit.doc_title).lower()
    stats = {
        "lines": 0, "lines_with_claims": 0, "lines_none_said": 0, "lines_emptied": 0,
        "lines_unanswered": 0, "claims": 0, "dropped_predicate_not_in_line": 0,
        "dropped_end_not_in_passage": 0, "ends_resolved": 0, "ends_in_words": 0,
        "ends_linked_in_words": 0, "objects_left_out": 0,
    }

    def named(text: str) -> tuple[int, str] | None:
        """The entity a name stands for, when this request may use it."""
        # The listed spelling, or an alias of a listed name ("Regu" for Reg).
        known = pool.node_of(text)
        canonical = allowed.get(text.lower()) or (
            allowed.get(known[1].lower()) if known is not None else None
        )
        if canonical is not None and (canonical in spelled_out or canonical.lower() == subject_page):
            return pool.node_of(canonical)
        return None

    def ends(name: Any, line: str) -> list[tuple[int | None, str]] | None:
        """What one end of a claim is: one or more entities, or the line's
        own words. None when it is neither, which drops the claim."""
        text = str(name or "").strip()
        if not text:
            return None
        node = named(text)
        if node is not None:
            stats["ends_resolved"] += 1
            return [node]
        # "Nishagora and Tepaste": each is an end of its own.
        parts = [part.strip() for part in _AND.split(text) if part.strip()]
        if len(parts) > 1:
            each = [named(part) for part in parts]
            if all(each):
                stats["ends_resolved"] += len(each)
                return [node for node in each if node]
        if _words_in_order(text, line):
            # The line's words (in order, as for a predicate: "that Reg also
            # possesses this 'light'" differs from the line only in its quote
            # marks). Where they hold exactly one name the request
            # may use, the claim is linked to it and keeps the words: "a
            # meal with Hail Hex" is found under Hail Hex.
            inside = [node for node in map(named, pool.mentioned(text)) if node]
            if len(inside) == 1:
                stats["ends_linked_in_words"] += 1
                return [(inside[0][0], text)]
            stats["ends_in_words"] += 1
            return [(None, text)]
        return None

    rows: list[dict[str, Any]] = []
    for position in ask.wanted:
        sentence = unit.sentences[position - 1]
        key = {"doc_title": unit.doc_title, "content_hash": sentence_content_hash(sentence)}
        stats["lines"] += 1
        if position not in answer:
            stats["lines_unanswered"] += 1
            rows.append({**key, "n": 0, "none_reason": "the model gave no answer for this line"})
            continue
        kept: list[dict[str, Any]] = []
        reasons: list[str] = []
        seen: set[tuple[Any, ...]] = set()
        for entry in answer[position]:
            predicate = _SPACE.sub(" ", str(entry.get("predicate") or "")).strip()
            if not _words_in_order(predicate, sentence):
                stats["dropped_predicate_not_in_line"] += 1
                reasons.append("predicate not in the line")
                continue
            subjects = ends(entry.get("subject"), sentence)
            if subjects is None:
                stats["dropped_end_not_in_passage"] += 1
                reasons.append("subject not in the passage")
                continue
            given_object = entry.get("object")
            targets = ends(given_object, sentence) if str(given_object or "").strip() else [(None, "")]
            if targets is None:
                # An object in words the line does not have ("Reg is not
                # human" for "he is not human") is left out and the claim
                # kept: who did what still stands, and the line is the quote.
                stats["objects_left_out"] += 1
                targets = [(None, "")]
            for subject in subjects:
                for target in targets:
                    identity = (subject[0] or subject[1].lower(), predicate.lower(), target[0] or target[1].lower())
                    if identity in seen:
                        continue
                    seen.add(identity)
                    kept.append({
                        **key, "subject_node": subject[0], "subject_name": subject[1], "predicate": predicate,
                        "object_node": target[0], "object_name": target[1] or None,
                    })
        if kept:
            stats["lines_with_claims"] += 1
            stats["claims"] += len(kept)
            rows.extend({**row, "n": number} for number, row in enumerate(kept, start=1))
        elif reasons:
            stats["lines_emptied"] += 1
            rows.append({**key, "n": 0, "none_reason": "dropped: " + ", ".join(sorted(set(reasons)))})
        else:
            stats["lines_none_said"] += 1
            rows.append({**key, "n": 0, "none_reason": "the model found nothing that happens"})
    return rows, stats


def read_keys(store: FactStore) -> set[tuple[str, str]]:
    """`(page, sentence hash)` of the lines that have a row under this prompt."""
    ensure(store)
    return {
        (row["doc_title"], row["content_hash"])
        for row in store.connection.execute(
            "SELECT DISTINCT doc_title, content_hash FROM claims WHERE prompt_version = ?",
            (PROMPT_VERSION,),
        )
    }


def is_read(ask: Ask, have: set[tuple[str, str]]) -> bool:
    return all(
        (ask.unit.doc_title, sentence_content_hash(ask.unit.sentences[position - 1])) in have
        for position in ask.wanted
    )


def _answer_budget() -> int:
    import os

    return int(os.environ.get("SCRIPTENGINE_CLAIMS_TOKENS", "8192"))


def extract_series(
    paths: SeriesPaths,
    settings: Settings | None = None,
    limit: int | None = None,
    refresh: bool = False,
    workers: int = 8,
    by_kind: bool = False,
) -> dict[str, Any]:
    """Read every event line that has no current row.

    `by_kind`: each request's system prompt also gets the notes of the rule files for the kinds of hard end its
    lines carry (`line_kinds`, franchise_kit/resolve/). On Made in Abyss one prompt for every line left most pointing
    ends in the wrong form; the rows' `model` carries KINDS_SUFFIX so the two readings can be told apart."""
    from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

    from scriptengine.ingest.events import _effort_body

    settings = settings or get_settings()
    if by_kind and not line_kinds.rule_part("group", "When extracting"):
        # a missing folder would otherwise make --by-kind a plain run under another stamp
        raise FileNotFoundError(f"--by-kind: no rule files in {line_kinds.rules_dir()}")
    client = LLMClient(settings)
    if not client.available():
        raise LLMUnavailable(f"No model at {client.settings.llm_base_url}.")
    report: dict[str, Any] = {"requests": 0, "cached_requests": 0, "failed_requests": 0, "rows": 0}
    with FactStore(paths.facts_db) as store:
        ensure(store)
        asks, scope = plan(store)
        report["scope"] = scope
        pool = meaning_pass.NamePool(store)
        page_types = {
            row["title"]: row["page_type"] or ""
            for row in store.connection.execute("SELECT title, page_type FROM documents")
        }
        have = set() if refresh else read_keys(store)
        todo = [ask for ask in asks if not is_read(ask, have)]
        report["cached_requests"] = len(asks) - len(todo)
        if limit:
            todo = todo[:limit]

        def system_for(ask: Ask) -> str:
            if not by_kind:
                return SYSTEM
            kinds: set[str] = set()
            for position in ask.wanted:
                kinds.update(line_kinds.kinds_of(ask.unit.sentences[position - 1]))
            notes = line_kinds.extracting_rules(kinds)
            return SYSTEM + ("\n\nSome of the lines to read need care with their ends:\n" + notes if notes else "")

        def answer_for(ask: Ask, offered: list[str]) -> dict[int, list[dict[str, Any]]]:
            """One request's answer. A request that fails is asked again as
            two, each with half of its lines and the whole unit for context:
            a dense synopsis block of ten event lines runs past the answer
            budget (a dozen requests in the first full run), and the same
            request at temperature 0 fails the same way every time."""
            prompt = prompt_for(paths.name, ask, page_types.get(ask.unit.doc_title, ""), offered)
            last: Exception | None = None
            for _ in range(2):
                try:
                    answer = client.complete(
                        prompt, system=system_for(ask), temperature=0.0,
                        max_tokens=_answer_budget(), extra_body=_effort_body(),
                    )
                except LLMRateLimited:
                    raise
                except LLMUnavailable as error:
                    last = error
                    break   # the same request will not answer differently
                parsed = parse_response(answer)
                if parsed is not None:
                    return parsed
                last = LLMUnavailable("answer was not the requested JSON")
            if len(ask.wanted) > 1:
                half = len(ask.wanted) // 2
                out: dict[int, list[dict[str, Any]]] = {}
                for part in (ask.wanted[:half], ask.wanted[half:]):
                    out.update(answer_for(Ask(ask.unit, part, ask.context), offered))
                return out
            raise last or LLMUnavailable("no answer")

        def ask_model(ask: Ask):
            offered = pool.offered(ask.unit)
            return ask, offered, answer_for(ask, offered)

        def save(ask: Ask, offered: list[str], parsed: dict[int, list[dict[str, Any]]]) -> None:
            rows, stats = settle(ask, parsed, offered, pool)
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            for key in {(row["doc_title"], row["content_hash"]) for row in rows}:
                store.connection.execute(
                    "DELETE FROM claims WHERE doc_title = ? AND content_hash = ?", key
                )
            for row in rows:
                store.connection.execute(
                    "INSERT OR REPLACE INTO claims (doc_title, content_hash, n, subject_node,"
                    " subject_name, predicate, object_node, object_name, none_reason,"
                    " prompt_version, model, extracted_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        row["doc_title"], row["content_hash"], row["n"], row.get("subject_node"),
                        row.get("subject_name"), row.get("predicate"), row.get("object_node"),
                        row.get("object_name"), row.get("none_reason"),
                        PROMPT_VERSION, settings.llm_model + (KINDS_SUFFIX if by_kind else ""), stamp,
                    ),
                )
            store.connection.commit()
            report["requests"] += 1
            report["rows"] += len(rows)
            for name, count in stats.items():
                report[name] = report.get(name, 0) + count

        pending = iter(todo)
        in_flight: dict[Any, Ask] = {}
        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:

            def submit() -> None:
                for ask in pending:
                    in_flight[executor.submit(ask_model, ask)] = ask
                    return

            for _ in range(max(1, workers) * 2):
                submit()
            while in_flight:
                done, _ = wait(in_flight, return_when=FIRST_COMPLETED)
                for future in done:
                    ask = in_flight.pop(future)
                    try:
                        save(*future.result())
                    except LLMRateLimited:
                        for other in in_flight:
                            other.cancel()
                        raise
                    except Exception as error:  # noqa: BLE001 - one request must not stop the run
                        logger.warning("claims for %r / %r failed: %s", ask.unit.doc_title, ask.unit.breadcrumb, error)
                        report["failed_requests"] += 1
                    submit()
        # A second reading for the lines a guard emptied. Most were emptied
        # over a subject: "He orders Reg to accompany her" where "he" was
        # named more than three sentences back, so the model's (right) name
        # was not in what it had been shown. Ten of twelve such lines read in
        # the audit state something that happened. They are asked again with
        # twelve sentences of the section before them; a line still empty
        # after that says so, and is not asked a third time.
        emptied = {
            (row["doc_title"], row["content_hash"])
            for row in store.connection.execute(
                "SELECT doc_title, content_hash FROM claims WHERE none_reason LIKE 'dropped:%'"
                " AND prompt_version = ?", (PROMPT_VERSION,),
            )
        }
        again: list[Ask] = []
        for ask in asks:
            wanted = tuple(
                position for position in ask.wanted
                if (ask.unit.doc_title, sentence_content_hash(ask.unit.sentences[position - 1])) in emptied
            )
            if wanted and len(ask.wide) > len(ask.context):
                again.append(Ask(ask.unit, wanted, ask.wide, ask.wide))
        report["second_reading_requests"] = len(again)
        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
            for future in [executor.submit(ask_model, ask) for ask in again]:
                try:
                    ask, offered, parsed = future.result()
                except Exception as error:  # noqa: BLE001
                    logger.warning("second reading for %r failed: %s", ask.unit.doc_title, error)
                    continue
                rows, stats = settle(ask, parsed, offered, pool)
                stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                for row in rows:
                    if row.get("none_reason"):
                        row["none_reason"] = SECOND_READING + row["none_reason"]
                for key in {(row["doc_title"], row["content_hash"]) for row in rows}:
                    store.connection.execute("DELETE FROM claims WHERE doc_title = ? AND content_hash = ?", key)
                for row in rows:
                    store.connection.execute(
                        "INSERT OR REPLACE INTO claims (doc_title, content_hash, n, subject_node,"
                        " subject_name, predicate, object_node, object_name, none_reason,"
                        " prompt_version, model, extracted_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            row["doc_title"], row["content_hash"], row["n"], row.get("subject_node"),
                            row.get("subject_name"), row.get("predicate"), row.get("object_node"),
                            row.get("object_name"), row.get("none_reason"),
                            PROMPT_VERSION, settings.llm_model + (KINDS_SUFFIX if by_kind else ""), stamp,
                        ),
                    )
                store.connection.commit()
                report["second_reading_recovered"] = report.get("second_reading_recovered", 0) + stats["lines_with_claims"]
    return report


WHOLE_SECTION = "after a reading with the whole section: "


def fill_empty(paths: SeriesPaths, settings: Settings | None = None, workers: int = 8) -> dict[str, Any]:
    """A last reading for the event lines that still carry no claim.

    The blind audit of 2026-11-23 found every stored claim right and a third
    of the empty lines wrong to be empty: "He orders Reg to accompany her",
    "She calls him brother", each with its "he" named further back than the
    twelve sentences the second reading was given. Here the line is read
    with everything the section says before it, and at the server's own
    depth (no effort field). The guards are the pass's own, so a name still
    has to be in what the model was shown. A line still empty says so and is
    not asked again.
    """
    from concurrent.futures import ThreadPoolExecutor

    from scriptengine.index.chunker import split_sentences

    settings = settings or get_settings()
    client = LLMClient(settings)
    if not client.available():
        raise LLMUnavailable(f"No model at {client.settings.llm_base_url}.")
    report: dict[str, Any] = {"lines_asked": 0, "lines_filled": 0, "claims": 0, "failed_requests": 0}
    with FactStore(paths.facts_db) as store:
        ensure(store)
        asks, _ = plan(store)
        pool = meaning_pass.NamePool(store)
        page_types = {
            row["title"]: row["page_type"] or ""
            for row in store.connection.execute("SELECT title, page_type FROM documents")
        }
        empty = {
            (row["doc_title"], row["content_hash"])
            for row in store.connection.execute(
                "SELECT doc_title, content_hash FROM claims WHERE predicate IS NULL"
                " AND none_reason NOT LIKE ?", (WHOLE_SECTION + "%",),
            )
        }
        sections: dict[int, list[str]] = {}
        todo: list[Ask] = []
        for ask in asks:
            unit = ask.unit
            wanted = tuple(
                position for position in ask.wanted
                if (unit.doc_title, sentence_content_hash(unit.sentences[position - 1])) in empty
            )
            if not wanted:
                continue
            if unit.section_id not in sections:
                found = store.connection.execute(
                    "SELECT text FROM sections WHERE id = ?", (unit.section_id,)
                ).fetchone() if unit.section_id > 0 else None
                sections[unit.section_id] = list(split_sentences(found[0] or "")) if found else []
            before = tuple(sections[unit.section_id][: unit.ordinals[0]][-80:]) or ask.wide
            todo.append(Ask(unit, wanted, before, before))
        report["lines_asked"] = sum(len(ask.wanted) for ask in todo)

        def one(ask: Ask):
            offered = list(dict.fromkeys(
                [*pool.offered(ask.unit), *pool.mentioned(" ".join(ask.context))]
            ))[: meaning_pass.MAX_NAMES * 2]
            prompt = prompt_for(paths.name, ask, page_types.get(ask.unit.doc_title, ""), offered)
            try:
                answer = client.complete(prompt, system=SYSTEM, temperature=0.0, max_tokens=12288, extra_body=None)
            except LLMUnavailable:
                return ask, offered, None
            return ask, offered, parse_response(answer)

        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
            for ask, offered, parsed in executor.map(one, todo):
                if parsed is None:
                    report["failed_requests"] += 1
                    continue
                rows, _ = settle(ask, parsed, offered, pool)
                stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                for key in {(row["doc_title"], row["content_hash"]) for row in rows}:
                    store.connection.execute(
                        "DELETE FROM claims WHERE doc_title = ? AND content_hash = ?", key)
                filled = set()
                for row in rows:
                    reason = row.get("none_reason")
                    if reason:
                        reason = WHOLE_SECTION + reason
                    else:
                        filled.add((row["doc_title"], row["content_hash"]))
                        report["claims"] += 1
                    store.connection.execute(
                        "INSERT OR REPLACE INTO claims (doc_title, content_hash, n, subject_node,"
                        " subject_name, predicate, object_node, object_name, none_reason,"
                        " prompt_version, model, extracted_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (row["doc_title"], row["content_hash"], row["n"], row.get("subject_node"),
                         row.get("subject_name"), row.get("predicate"), row.get("object_node"),
                         row.get("object_name"), reason, PROMPT_VERSION, settings.llm_model, stamp),
                    )
                store.connection.commit()
                report["lines_filled"] += len(filled)
    return report


def coverage(store: FactStore) -> dict[str, int]:
    """Event lines, and how many have a row: with claims, or saying why not."""
    ensure(store)
    asks, scope = plan(store)
    wanted = {
        (ask.unit.doc_title, sentence_content_hash(ask.unit.sentences[position - 1]))
        for ask in asks for position in ask.wanted
    }
    with_claims = {
        (row["doc_title"], row["content_hash"])
        for row in store.connection.execute(
            "SELECT DISTINCT doc_title, content_hash FROM claims WHERE predicate IS NOT NULL AND prompt_version = ?",
            (PROMPT_VERSION,),
        )
    }
    have = read_keys(store)
    count = lambda sql: int(store.connection.execute(sql).fetchone()[0] or 0)  # noqa: E731
    return {
        "event_lines": scope["event_lines"], "distinct_lines": len(wanted),
        "read": len(wanted & have), "with_claims": len(wanted & with_claims),
        "claims": count("SELECT COUNT(*) FROM claims WHERE predicate IS NOT NULL"),
        "both_ends_resolved": count(
            "SELECT COUNT(*) FROM claims WHERE subject_node IS NOT NULL AND object_node IS NOT NULL"
        ),
        "one_end_resolved": count(
            "SELECT COUNT(*) FROM claims WHERE predicate IS NOT NULL"
            " AND (subject_node IS NULL) != (object_node IS NULL)"
        ),
        "no_end_resolved": count(
            "SELECT COUNT(*) FROM claims WHERE predicate IS NOT NULL"
            " AND subject_node IS NULL AND object_node IS NULL"
        ),
    }


def of_entity(store: FactStore, name: str, limit: int = 200) -> list[dict[str, Any]]:
    """Everything stored as happening to or by one entity, in story order
    where the line has a place on the time axis."""
    ensure(store)
    node = store.connection.execute(
        # The entity's own name before an alias: a plain UNION gave the
        # lowest id, and where another page lists this name as an alias
        # that page was the one found.
        "SELECT id FROM (SELECT n.id AS id, 0 AS via FROM nodes n WHERE n.name = ? COLLATE NOCASE"
        " UNION ALL SELECT a.node_id, 1 FROM aliases a WHERE a.alias = ? COLLATE NOCASE)"
        " ORDER BY via LIMIT 1",
        (name, name),
    ).fetchone()
    if node is None:
        return []
    rows = store.connection.execute(
        "SELECT c.*, m.arc_index AS arc_index, m.chapter AS chapter, m.section_id AS section_id,"
        " m.sentence_ordinal AS sentence_ordinal"
        " FROM claims c LEFT JOIN meaning m ON m.doc_title = c.doc_title AND m.content_hash = c.content_hash"
        " WHERE c.predicate IS NOT NULL AND (c.subject_node = ? OR c.object_node = ?)"
        " GROUP BY c.doc_title, c.content_hash, c.n"
        " ORDER BY (m.arc_index IS NULL), m.arc_index, c.doc_title, m.section_id, m.sentence_ordinal, c.n"
        " LIMIT ?",
        (node[0], node[0], limit),
    ).fetchall()
    return [dict(row) for row in rows]


# ── What was said ───────────────────────────────────────────────────────────
#
# "Nanachi | points out | (nothing)": the extraction kept who spoke and the
# verb and dropped what was said, because a clause is not a name. Blind
# readers marked such rows faulty more than any other kind once the wrong
# names were fixed (7 of 15 in a sample of 300). What was said is in the
# line, straight after the predicate, so no model is needed to put it back.

_SAYS = frozenset(
    "say state note explain reveal remark ask wonder respond reply argue suggest declare realize realise notice "
    "remember recall think believe assume conclude learn discover know mention add admit confess claim insist "
    "warn promise inform confirm deny agree guess infer deduce theorize speculate suspect fear hope decide "
    "announce comment observe understand emphasize imply hint exclaim shout answer apologize complain report "
    "find tell show see hear question figure point".split()
)
_CLAUSE_THAT = re.compile(r"^that\b", re.IGNORECASE)
_CLAUSE_ASKED = re.compile(r"^(?:if|whether|what|how|why|who)\b", re.IGNORECASE)
_CITED = re.compile(r"\((?:Chapter|Episode|Side Story|Volume|Season|Movie)[^)]*\)")
_PARTICLES = frozenset({"out", "up", "to", "herself", "himself", "themself", "themselves"})
_CARRIES_ON = re.compile(
    r";\s|\s+but\s|,\s+(?:and|to which|which|leaving|as|though|although|while|so|before|after|causing|prompting)\b"
)


def clause_after(predicate: str, line: str) -> str:
    """The clause the line goes on with after `predicate`, when it is what
    was said, thought or found: "that ..." after any predicate, "if",
    "whether", "what", "how", "why" or "who" after a verb of saying or
    knowing. "" when there is none. The line's own words, to the end of the
    sentence."""
    words = _WORD.findall(_fold(predicate))
    if not words:
        return ""
    low = _fold(line)
    at = 0
    for word in words:
        found = re.search(r"\b" + re.escape(_stem(word)), low[at:])
        if found is None:
            return ""
        at += found.end()
    at += re.match(r"[\w'’-]*", low[at:]).end()
    if len(low) != len(line):          # folding changed the length: offsets no longer line up
        return ""
    rest = _CITED.sub("", line[at:]).strip()
    rest = re.split(r"(?<=[.!?])\s", rest)[0]
    # The sentence often carries on with someone else's part ("..., but Lyza
    # tells him", "..., to which Tepaste points out"): the clause ends there.
    rest = _CARRIES_ON.split(rest)[0].strip(" .,;:")
    if not 2 <= len(rest.split()) <= 45:
        return ""
    verbs = [_stem(word) for word in words if word not in _PARTICLES]
    said = bool(verbs) and any(verbs[-1] == _stem(verb) or verbs[-1].startswith(verb) for verb in _SAYS)
    if _CLAUSE_THAT.match(rest) or (said and _CLAUSE_ASKED.match(rest)):
        return rest
    return ""


def fill_clauses(paths: SeriesPaths) -> dict[str, int]:
    """Give every claim with no object the clause its line goes on with.
    No model: the object is the line's own words."""
    from scriptengine.index.chunker import split_sentences

    report = {"claims_without_object": 0, "filled": 0}
    with FactStore(paths.facts_db) as store:
        ensure(store)
        connection = store.connection
        sentences: dict[int, list[str]] = {}
        placed = {
            (row[0], row[1]): (row[2], row[3]) for row in connection.execute(
                "SELECT doc_title, content_hash, section_id, sentence_ordinal FROM meaning WHERE section_id > 0"
            )
        }
        for row in connection.execute(
            "SELECT rowid AS rid, doc_title, content_hash, subject_name, predicate FROM claims"
            " WHERE none_reason IS NULL AND (object_name IS NULL OR object_name = '') AND object_node IS NULL"
        ).fetchall():
            report["claims_without_object"] += 1
            where = placed.get((row["doc_title"], row["content_hash"]))
            if where is None:
                continue
            if where[0] not in sentences:
                text = connection.execute("SELECT text FROM sections WHERE id = ?", (where[0],)).fetchone()
                sentences[where[0]] = list(split_sentences(text[0] if text else ""))
            if where[1] >= len(sentences[where[0]]):
                continue
            clause = clause_after(row["predicate"] or "", sentences[where[0]][where[1]])
            if not clause:
                continue
            if connection.execute(
                "SELECT 1 FROM claims WHERE doc_title = ? AND content_hash = ? AND COALESCE(subject_name, '') = ?"
                " AND COALESCE(predicate, '') = ? AND COALESCE(object_name, '') = ?",
                (row["doc_title"], row["content_hash"], row["subject_name"] or "", row["predicate"] or "", clause),
            ).fetchone():
                continue
            connection.execute("UPDATE claims SET object_name = ?, model = 'rule' WHERE rowid = ?", (clause, row["rid"]))
            report["filled"] += 1
        connection.commit()
    return report
