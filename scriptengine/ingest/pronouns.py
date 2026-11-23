"""Who a claim's "they" is.

The claims pass keeps the line's own words where it cannot name an end, so a
row can read `they | find | the ship` or `Riko | follows | it`. Such a row is
true and useless: nothing asked about the people in it finds it. On Made in
Abyss 638 of 13,802 claims had a pronoun or "the group" on one side.

Resolving a pronoun is the thing the checking readers were worst at (they read
the singular "they" of one character as the group, on every pass), so nothing
here is applied on one reading's word:

- the row is asked twice, at two depths, and both answers must name the same
  wiki entities;
- every name must be written in the passage at or before the row's line: a
  name the model brings from what it knows of the story is not an answer;
- an answer that is not a wiki entity is passed over.

What passes is written as ledger lines: `correct` puts the first name where
the pronoun was, `add` gives every further name its own row, which is how the
store keeps a line about several people. The ledger's own guards still apply.
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

from scriptengine.config import SeriesPaths, Settings, get_settings
from scriptengine.ingest import reader
from scriptengine.llm.client import LLMClient, LLMRateLimited, LLMUnavailable
from scriptengine.stores.facts import FactStore

logger = logging.getLogger(__name__)

PROMPT_VERSION = "pronouns-2026-11-23.1"
LAYER = "pronouns"
ROWS_PER_REQUEST = 8
ANSWER_BUDGET = 8192
MAX_NAMES = 6

# Words that point back at someone named earlier. Indefinites ("someone",
# "everyone", "some") point at no one in particular and are left alone.
ANAPHORA = frozenset(
    "he she they them it him her his their its this that these those we us i you me both "
    "himself herself themself themselves itself".split()
) | {
    "the group", "the two", "the trio", "the duo", "the pair", "the three", "the four",
    "the others", "the other", "the rest", "the latter", "the former",
}

REFLEXIVE = frozenset("himself herself themself themselves itself".split())

SYSTEM = """You are given a passage from a fiction wiki as numbered lines, and rows an earlier reader took from it: `subject | predicate | object`. In each row one side is a word that names no one by itself ("they", "it", "him", "the group", "this"). Say who or what that word stands for in that line.

Answer with JSON only, no prose, no code fences, one object for every row, in order:
{"rows": [{"r": 1, "says": "...", "is": ["..."]}]}

- `says`: copy from the passage the words that tell you: the earlier line that names them.
- `is`: the name, written exactly as the passage writes it. One name for one person, creature, place or thing. When the word stands for several the passage names, every one of them by name. When the passage gives the group a name of its own, that name alone.
- `is` is [] when the passage does not let you tell, and when the word stands for no person, creature, place or thing (a whole situation: "this angers her"; an empty "it": "it is revealed that").

A fiction wiki often writes "they" for ONE character. Before you answer with several names, check the verb and the lines before: if one character has been "they" in this passage, "they" is most likely that one again.
Use only the passage: not what you know of the story."""


def _is_anaphor(name: str | None) -> bool:
    return (name or "").strip().lower() in ANAPHORA


def candidates(store: FactStore) -> list[reader.Row]:
    """Every claim with a pointing word on a side that names no entity, one
    row a side, with the section and line it is read against."""
    by_key: dict[str, reader.Row] = {}
    for row in reader.load_rows(store, "claims"):
        page, content_hash, subject, predicate, obj = json.loads(row.key)
        nodes = store.connection.execute(
            "SELECT subject_node, object_node FROM claims WHERE doc_title = ? AND content_hash = ?"
            " AND COALESCE(subject_name, '') = ? AND COALESCE(predicate, '') = ? AND COALESCE(object_name, '') = ?",
            (page, content_hash, subject or "", predicate or "", obj or ""),
        ).fetchone()
        if nodes is None:
            continue
        for side, name, node in (("subject", subject, nodes[0]), ("object", obj, nodes[1])):
            if node is None and _is_anaphor(name):
                key = json.dumps([page, content_hash, subject, predicate, obj, side], ensure_ascii=False)
                by_key[key] = reader.Row(
                    LAYER, key, row.section_id, row.line,
                    f"{subject} | {predicate} | {obj or '(nothing)'}   -- who or what is \"{name}\" (the {side})?",
                )
    return list(by_key.values())


def parse(text: str, count: int) -> dict[int, dict[str, Any]]:
    """Row number -> {"is": [...], "says": ...}. A row the answer skips is absent."""
    found: list[Any] = []
    text = text or ""
    try:
        found = json.loads(text[text.index("{"): text.rindex("}") + 1]).get("rows") or []
    except (ValueError, AttributeError):
        for match in reader._OBJECT.finditer(text):
            try:
                found.append(json.loads(match.group(0)))
            except ValueError:
                continue
    out: dict[int, dict[str, Any]] = {}
    for item in found:
        if not isinstance(item, dict):
            continue
        try:
            number = int(str(item.get("r", "")).lstrip("Rr"))
        except ValueError:
            continue
        names = item.get("is")
        if isinstance(names, str):
            names = [names]
        if not 1 <= number <= count or not isinstance(names, list):
            continue
        out[number] = {
            "is": [str(name).strip() for name in names if str(name).strip()][:MAX_NAMES + 1],
            "says": str(item.get("says") or "")[:400],
        }
    return out


def ask(
    paths: SeriesPaths,
    reading: str,
    rows: list[reader.Row] | None = None,
    settings: Settings | None = None,
    effort: str = "",
    workers: int = 8,
    limit: int = 0,
    layer: str = LAYER,
) -> dict[str, Any]:
    """Give every candidate without a `reading` answer one. `rows` asks these
    instead (how the pass is measured on rows whose answer is known), and
    `layer` keeps such a measurement apart from the real answers."""
    from concurrent.futures import ThreadPoolExecutor

    settings = settings or get_settings()
    client = LLMClient(settings)
    if not client.available():
        raise LLMUnavailable(f"No model at {client.settings.llm_base_url}.")
    report: dict[str, Any] = {"requests": 0, "failed_requests": 0, "rows": 0, "named": 0, "left": 0}
    with FactStore(paths.facts_db) as store:
        reader.ensure(store)
        have = {
            row[0] for row in store.connection.execute(
                "SELECT row_key FROM readings WHERE layer = ? AND stance = ? AND prompt_version = ?",
                (layer, reading, PROMPT_VERSION),
            )
        }
        todo = [row for row in (rows if rows is not None else candidates(store)) if row.key not in have]
        report["candidates"] = len(todo) + len(have)
        units = reader.build_units(store, todo, "claims", ROWS_PER_REQUEST)
        if limit:
            units = units[:limit]
        report["planned_requests"] = len(units)
        page_types = {
            row["title"]: row["page_type"] or ""
            for row in store.connection.execute("SELECT title, page_type FROM documents")
        }

        def one(unit: reader.Unit) -> tuple[reader.Unit, dict[int, dict[str, Any]] | None]:
            prompt = reader.prompt_for(paths.name, unit, page_types.get(unit.doc_title, ""), "")
            try:
                answer = client.complete(
                    prompt, system=SYSTEM, temperature=0.0, max_tokens=ANSWER_BUDGET,
                    extra_body={"reasoning_effort": effort} if effort else None,
                )
            except LLMRateLimited:
                raise
            except LLMUnavailable:
                return unit, None
            return unit, parse(answer, len(unit.rows))

        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            for unit, parsed in pool.map(one, units):
                report["requests"] += 1
                if parsed is None:
                    report["failed_requests"] += 1
                    continue
                for number, row in enumerate(unit.rows, start=1):
                    said = parsed.get(number)
                    if said is None:
                        continue
                    store.connection.execute(
                        "INSERT OR REPLACE INTO readings (layer, row_key, stance, verdict, to_json, says, why,"
                        " prompt_version, model, read_at) VALUES (?, ?, ?, ?, ?, ?, '', ?, ?, ?)",
                        (layer, row.key, reading, "correct" if said["is"] else "keep",
                         json.dumps({"is": said["is"]}, ensure_ascii=False), said["says"],
                         PROMPT_VERSION, settings.llm_model, stamp),
                    )
                    report["rows"] += 1
                    report["named" if said["is"] else "left"] += 1
                store.connection.commit()
    return report


def answers(store: FactStore, layer: str = LAYER) -> dict[str, dict[str, list[str]]]:
    """Row key -> reading -> names."""
    out: dict[str, dict[str, list[str]]] = {}
    for row in store.connection.execute(
        "SELECT row_key, stance, to_json FROM readings WHERE layer = ? AND prompt_version = ?",
        (layer, PROMPT_VERSION),
    ):
        out.setdefault(row[0], {})[row[1]] = list(json.loads(row[2] or "{}").get("is") or [])
    return out


_WORDS = re.compile(r"[\w'’-]+", re.UNICODE)


def _written(store: FactStore, node: int, name: str, passage: str) -> bool:
    """Whether the passage writes this entity: its name, or one of its
    aliases, as whole words."""
    spellings = {name} | {
        row[0] for row in store.connection.execute("SELECT alias FROM aliases WHERE node_id = ?", (node,))
    }
    folded = " " + " ".join(_WORDS.findall(reader._fold(passage))) + " "
    return any(
        " " + " ".join(_WORDS.findall(reader._fold(spelling))) + " " in folded
        for spelling in spellings if spelling and len(spelling) > 1
    )


def agreed(store: FactStore, row: reader.Row, said: dict[str, list[str]]) -> list[tuple[int, str]] | str:
    """The entities both readings name, or the reason there are none.

    One name: both readings give exactly it, and the passage writes it at or
    before the line. Several: the names BOTH give (a reading that adds one
    more member does not undo the ones they share), each written in the line
    or the one before it. That leaves "the group" and "the trio" as they
    are when the members are named further up: letting those through was
    tried, and of 40 read by eye about one in six listed the wrong members
    (a party whose make-up changes scene by scene, "the three" spared by Reg
    answered with Reg among them).
    """
    from scriptengine import ledger

    if len(said) < 2:
        return "read once"
    resolved: list[dict[int, str]] = []
    for names in said.values():
        if not names:
            return "a reading could not tell"
        if len(names) > MAX_NAMES:
            return "too many names"
        nodes: dict[int, str] = {}
        for name in names:
            node = ledger._node(store, name)
            if node is not None:
                nodes[node[0]] = node[1]
        if not nodes:
            return "an answer is not a wiki entity"
        resolved.append(nodes)
    shared = {node: name for node, name in resolved[0].items() if all(node in other for other in resolved[1:])}
    several = any(len(names) > 1 for names in said.values())
    if not shared:
        return "the readings name different ones"
    if not several and any(len(nodes) != 1 for nodes in resolved):
        return "an answer is not a wiki entity"
    if several and len(shared) < 2:
        return "the readings share one name of several"
    page, content_hash, subject, predicate, obj, side = json.loads(row.key)
    word = str(subject if side == "subject" else obj or "").strip().lower()
    if several and word.startswith("the "):
        return "member lists for a group word are not taken"
    if word not in REFLEXIVE:
        # "he tries to use it" came back as the Incinerator, a redirect to
        # Reg's own page: `Reg | tries to use | Reg`. An answer that is the
        # row's other end is a name the wiki files under that page, not a
        # second party.
        other = store.connection.execute(
            "SELECT subject_node, object_node FROM claims WHERE doc_title = ? AND content_hash = ?"
            " AND COALESCE(subject_name, '') = ? AND COALESCE(predicate, '') = ? AND COALESCE(object_name, '') = ?",
            (page, content_hash, subject or "", predicate or "", obj or ""),
        ).fetchone()
        if other is not None and other[1 if side == "subject" else 0] in shared:
            return "the answer is the row's other end"
    section = reader.section_text(store, row.section_id)
    sentences = reader._sentences(section[2]) if section else []
    upto = sentences[: (row.line + 1) if row.line is not None else len(sentences)]
    if several:
        # On 27 known rows answered with several names, the three with a
        # wrong extra member ("They ask Belaf" given to Nanachi and Mitty)
        # all took the extra from further back.
        upto = upto[-2:]
    passage = " ".join(upto)
    for node, name in shared.items():
        if not _written(store, node, name, passage):
            return ("one of several names is not in the line or the one before" if several
                    else "a name is not written at or before the line")
    return sorted(shared.items(), key=lambda item: item[1])


def ledger_entries(store: FactStore, date: str = "") -> tuple[list[dict[str, Any]], dict[str, int]]:
    """The agreed answers as ledger lines, and why the others were left."""
    from scriptengine.index.chunker import split_sentences

    said = answers(store)
    entries: list[dict[str, Any]] = []
    left: dict[str, int] = {}
    raw: dict[int, list[str]] = {}
    for row in candidates(store):
        result = agreed(store, row, said.get(row.key, {}))
        if isinstance(result, str):
            left[result] = left.get(result, 0) + 1
            continue
        page, _hash, subject, predicate, obj, side = json.loads(row.key)
        if row.section_id not in raw:
            found = reader.section_text(store, row.section_id)
            raw[row.section_id] = list(split_sentences(found[2] if found else ""))
        held = raw[row.section_id]
        line = held[row.line] if row.line is not None and row.line < len(held) else ""
        base = {"layer": "claims", "page": page, "line": line, "readers": ["qwen-pronoun-A", "qwen-pronoun-B"]}
        if date:
            base["date"] = date
        first, rest = result[0], result[1:]
        entries.append({
            **base, "subject": subject, "predicate": predicate, "object": obj, "verdict": "correct",
            "to": {side: first[1]}, "why": f"\"{subject if side == 'subject' else obj}\" is {first[1]}",
        })
        for _node, name in rest:
            entries.append({
                **base, "verdict": "add", "predicate": predicate,
                "subject": name if side == "subject" else subject,
                "object": name if side == "object" else obj,
                "why": f"\"{subject if side == 'subject' else obj}\" is also {name}",
            })
    return entries, left
