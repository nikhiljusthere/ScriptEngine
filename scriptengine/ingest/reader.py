"""A second reading of stored rows, section by section, at the model's full depth.

Every extraction pass here reads a small window at low effort: that is what
makes a whole wiki affordable, and it is also where its mistakes come from (a
"he" named six sentences back, a purpose read as a deed). This pass goes back
over what was stored. It is given much more than the extraction saw: how the
page opens, the whole section, every row stored on it. It sends no effort
field, so the server thinks as long as it wants. And it rules on each row:
keep, remove or correct.

One reading is one opinion, and the measured failure of a model judge is that
it removes right rows (`relations --verify` rejected a quarter of them). So a
row is read twice with opposed tasks that cannot share a mistake:

- `K` must find the words that state the row;
- `R` must find the strongest reason it is wrong.

Where they agree the row is settled. Where they split, `J` is shown both
arguments and rules. Readings are stored in `readings`, one per row and
stance, so a run resumes and nothing is applied by reading alone: `settle`
reports what the readings add up to, and what is done with a removal is the
caller's decision (`ledger.py`), taken after the rule has been measured on
rows whose answer is known.

Nothing here names a series. The rules for a layer are the pass's own prompt
definitions plus `series/<name>/RUBRIC.md` when the series has one.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable

from scriptengine.config import SeriesPaths, Settings, get_settings
from scriptengine.index.chunker import split_sentences
from scriptengine.ingest import meaning as meaning_pass
from scriptengine.llm.client import LLMClient, LLMRateLimited, LLMUnavailable
from scriptengine.stores.facts import FactStore

logger = logging.getLogger(__name__)

PROMPT_VERSION = "reader-2026-11-22.1"
# A layer whose rules changed since: its older readings are not read back.
# claims .2: on rows known to be right the first rules "corrected" one in
# nine, half of them a member of "them" changed to the group.
_LAYER_VERSION = {"claims": "reader-2026-11-23.3"}
# claims .3: the .2 rules were read on all 13,605 rows and a sample of what
# they would change was read: as many rows damaged as fixed. They sent a
# clause-object to (nothing) and with it the person asked ("asks Vueko
# whether..."), put "This" and "Eating it" where a name was, and dropped a
# member of "they" for doubt. .3 names the four faults that make a row false
# and keeps everything else. Rows both .2 readings kept were carried over
# (kept under the stricter-to-change rules is kept under these); the rest
# were read again.


def version_for(layer: str) -> str:
    return _LAYER_VERSION.get(layer, PROMPT_VERSION)
LAYERS = ("claims", "meaning", "events", "relations", "states")
# K, R, J are the model's own readings. H is a reader who outranks them (a
# verdict from the series' ledger): where there is one, it stands.
STANCES = ("K", "R", "J")
REVIEWER = "H"

DDL = (
    "CREATE TABLE IF NOT EXISTS readings ("
    " layer TEXT NOT NULL, row_key TEXT NOT NULL, stance TEXT NOT NULL,"
    " verdict TEXT NOT NULL, to_json TEXT, says TEXT, why TEXT,"
    " prompt_version TEXT, model TEXT, read_at TEXT,"
    " PRIMARY KEY (layer, row_key, stance))"
)

# Rows put to the model in one request, and how much of a long section goes
# with them. A section under the cap goes whole; a longer one is cut to the
# rows' own lines with this many sentences before (who "he" is) and after.
MAX_ROWS = {"claims": 12, "meaning": 14, "events": 8, "relations": 8, "states": 10}
WHOLE_SECTION_WORDS = 1400
LINES_BEFORE = 18
LINES_AFTER = 4
LEAD_WORDS = 110
# What one request may spend on thinking and answer. The server admits a
# request only when its whole budget fits the shared cache: at 20,480 five of
# eight lanes ran; a reading here averages about 2,100 tokens.
ANSWER_BUDGET = 12288

_SHAPE = """You check rows that an earlier reader took from a fiction wiki, against the passage they came from. Answer with JSON only: no prose, no code fences.

Answer exactly in this shape, one object for every row you were given, in order:
{"rows": [{"r": 1, "says": "...", "verdict": "keep" or "remove" or "correct", "to": {}, "why": "..."}]}

- `says`: copy from the passage the words that decide the row. Write it first.
- `keep`: the passage states the row.
- `correct`: the row is wrong and the passage states what it should be. `to` holds only the fields that change.
- `remove`: the passage does not state the row, and states nothing that fixes it.
- `why`: a few words.

The passage is numbered lines. Each row names the line it came from. Read that line, and the lines before it to tell who "he", "she", "they" or a description is. Use only the passage: not what you know of the story."""

_STANCE = {
    "K": """YOUR TASK: for each row, find the words that state it. If you can point to them, the row is `keep`, even when the row leaves out detail the line has. If the words state it of someone or something else, `correct`. If you cannot find them, `remove`.""",
    "R": """YOUR TASK: for each row, try to show it is wrong. Look for the strongest reason: the doer or the receiver is someone else (check every pronoun against the lines before it); the two ends are turned around; the row says more than the line does. If, after looking, no reason holds, the row is `keep`. Do not remove a row for a doubt you cannot point to in the passage, and do not remove a row because it leaves out detail.""",
    "J": """YOUR TASK: two readers disagreed about each of these rows. Under each row is what each of them said. One was asked to find the words that state the row, the other to find a reason it is wrong, so neither is right by default. Decide by the passage which of them is right, and rule.""",
}

_RULES = {
    "claims": """WHAT A ROW IS: `subject | predicate | object`, one thing the numbered line says happened. The store keeps one row for each person when the line is about several ("Mira and Kade leave", or "they" meaning the two, is two rows).

A row is `keep` unless it has one of these four faults:
1. WRONG ONE. The subject or the object names someone or something that is not who the line means there: a "he" or "she" given to the wrong person, someone who is plainly not one of "they". `correct` with the right name; if no right one can be named, `remove`.
2. TURNED AROUND. The two sides are swapped against what the sentence says: who did it is stored as who it was done to. `correct` both sides. A passive kept passive is not turned around: "Mira was captured by the Order" is rightly `Mira | was captured by | the Order`.
3. NOT SAID. The line says it did not happen, or the predicate was cut so that it says something the line does not ("can make sense of" taken from "neither can make sense of", "kills" from "fails to kill"). `remove`.
4. MISSING OBJECT. The row has (nothing) though the line plainly names who or what it is done to. `correct`, with the object in the line's own words (for "herself", "himself", the person's name).

Everything else is `keep`. In particular these are all right as they stand:
- a row naming one member of a group. If the passage does not let you tell whether that person is among "they" or "the group", `keep`: do not remove a member for doubt.
- a name standing for one of its kind, or for its part, possession or doing: "an Umbra Hand" stored under the name Umbra Hands, "his body is taken over" stored as the person, "his skills have saved them" stored as him.
- the person who acts named as the subject where the sentence starts with "this", "that", "it" or a clause: "This prompts her to tell Kade" stored as `Mira | tells | Kade`.
- a person as the object of asks, tells, orders, informs, assures, begs or requests when that person is the one spoken to, also when a clause follows ("asks Sela whether she knows the way" has the object Sela); and a clause kept as the object ("notes | that the door is open").
- a predicate in another tense, or with a word left out, when it means the same.
- the wiki's name for someone or something the line calls by another name (a group's name for "Mira's party").
- a row that leaves out detail.

In `to` give only what the fault changes: `subject` and/or `object`, each one name or the line's own words, never a list and never a pronoun.""",
    "meaning": """WHAT A ROW IS: the class given to one numbered line, and the names it is about.

`class` is exactly one of:
- event: the line says something happened in the story at some point: someone did something, went somewhere, met, fought, died, changed, found out. A line that recounts what took place is an event even when it also describes.
- standing state: the line says how things are over a stretch of the story: who or what someone is, a role, rank, relationship, ownership, where a place or creature is found, how a thing works, a rule of the world.
- trait: the line describes a quality of its subject: appearance, personality, habit, skill, strength, behaviour.
- trivia: the line is about the work rather than the story: names and translations, production, release, adaptation differences, popularity, references, where something appears in a chapter or episode, a list of headings or links.
Choose by what the line mainly does. A plain list of names or a caption is trivia unless it says something happened.

Rule on the class. `keep` when the class is the one the line mainly is; where two classes are both fair readings, `keep`. `correct` with `to: {"class": "..."}` only when another class is clearly the right one. Never `remove`.

`about` lists the names the line is about. If a name listed is plainly not in or meant by the line, or the line is plainly about someone the passage names who is missing, say so in `to` as {"drop": ["..."]} or {"add": ["..."]}, copying the name as the row or the passage writes it.""",
    "events": """WHAT A ROW IS: `subject | verb | object`, an event of a fixed verb list, with the quote it was taken from.""",
    "states": """WHAT A ROW IS: a lasting change the numbered line is said to state: WHO, then what changed.
- `life: dies` / `life: lives again`: that person or creature dies, or comes back to life.
- `form: becomes X`: they turn into X or come to be X for good (a creature, a rank, a kind of being).
- `holds: gains X` / `holds: loses X`: they come to have X, or no longer have it (a thing, a body part, an ability).
- `belongs: joins X` / `belongs: leaves X`: they join or part from a group or a person's company.
- `place: enters X` / `place: leaves X`: they come to be at that place, or no longer are.

A row is right when the line states that this change happened, to that one, in the story. It is `remove` when the line only plans, wishes, fears, tries, asks for or imagines it, when it is a figure of speech or a passing feeling ("becomes angry", "finds it strange", "lost in thought", "become friends" is not a form), when it happened to someone else, or when the row's WHO is not who the line means.

`correct` only to fix what it changed to: `to` is {"value": "..."}, a name the passage uses.""",
    "relations": """WHAT A ROW IS: "`character` is the `relation` of `other`", with the quote it was taken from.

In `to` you may change `relation`, or swap the two ends with {"swap": true}.""",
}

_TEMPLATE = """Series: {series}
Page: {page} ({page_type})
Section: {section}
{lead}
Passage ({span}):
{lines}

Rows:
{rows}"""

_SPACE = re.compile(r"\s+")


def _fold(text: str) -> str:
    return _SPACE.sub(" ", (text or "").replace("’", "'")).strip().lower()


@dataclass(frozen=True)
class Row:
    """One stored row, as the reader meets it."""

    layer: str
    key: str               # JSON of the fields that name the row
    section_id: int
    line: int | None       # 0-based sentence of the section, None when unplaced
    shown: str


@dataclass(frozen=True)
class Unit:
    """One request: some rows of one section, with the text they are read in."""

    section_id: int
    doc_title: str
    breadcrumb: str
    first: int             # first sentence shown (0-based)
    sentences: tuple[str, ...]
    total: int             # sentences in the whole section
    rows: tuple[Row, ...]


def ensure(store: FactStore) -> None:
    store.connection.execute(DDL)
    store.connection.commit()


def system_for(layer: str, stance: str, rubric: str, guideline: str = "") -> str:
    parts = [_SHAPE, _STANCE[stance], _RULES[layer]]
    if rubric:
        parts.append("RULES FOR THIS WIKI\n" + rubric)
    if guideline:
        parts.append("GENERAL GUIDELINE\n" + guideline)
    return "\n\n".join(parts)


def rubric_for(paths: SeriesPaths, layer: str) -> str:
    """The part of the series' rubric that rules this layer, if it has one.

    The rubric is cut at its `## ` headings: "The one test" goes to every
    quoted layer, and a layer gets the heading that names it.
    """
    path = paths.root / "RUBRIC.md"
    if not path.exists():
        return ""
    wanted = {
        "events": ("the one test", "events"),
        "relations": ("the one test", "relationships"),
    }.get(layer, ())
    kept: list[str] = []
    for block in re.split(r"(?m)^## ", path.read_text(encoding="utf-8"))[1:]:
        heading = block.split("\n", 1)[0].strip().lower()
        if heading in wanted:
            kept.append("## " + block.strip())
    return "\n\n".join(kept)


def _sentences(text: str) -> list[str]:
    return [meaning_pass.one_line(sentence) for sentence in split_sentences(text or "")]


def section_text(store: FactStore, section_id: int) -> tuple[str, str, str] | None:
    """(page, breadcrumb, text) of a section. A negative id is a page's lead,
    which `meaning-extract` reads as a unit of its own (`-document id`)."""
    if section_id < 0:
        from scriptengine.ingest.wikitext import strip_markup

        found = store.connection.execute(
            "SELECT title, lead FROM documents WHERE id = ?", (-section_id,)
        ).fetchone()
        return (found["title"], "", strip_markup(found["lead"] or "").strip()) if found else None
    found = store.connection.execute(
        "SELECT s.text AS text, s.breadcrumb AS breadcrumb, d.title AS title FROM sections s"
        " JOIN documents d ON d.id = s.document_id WHERE s.id = ?", (section_id,),
    ).fetchone()
    return (found["title"], found["breadcrumb"] or "", found["text"] or "") if found else None


def _line_of(quote: str, sentences: list[str]) -> int | None:
    """The sentence a quote sits in; a quote across two sentences takes the first."""
    wanted = _fold(quote)
    if not wanted:
        return None
    folded = [_fold(sentence) for sentence in sentences]
    for index, sentence in enumerate(folded):
        if wanted in sentence:
            return index
    for index in range(len(folded) - 1):
        if wanted in folded[index] + " " + folded[index + 1]:
            return index
    return None


def load_rows(store: FactStore, layer: str) -> list[Row]:
    """Every row of a layer with the section and line it is read against."""
    connection = store.connection
    rows: list[Row] = []
    seen: set[str] = set()

    def add(key: list[Any], section_id: int, line: int | None, shown: str) -> None:
        text = json.dumps(key, ensure_ascii=False)
        if text not in seen:
            seen.add(text)
            rows.append(Row(layer, text, section_id, line, shown))

    if layer in ("claims", "meaning"):
        placed: dict[tuple[str, str], tuple[int, int]] = {}
        lines = connection.execute(
            "SELECT doc_title, content_hash, section_id, sentence_ordinal, class, participants"
            " FROM meaning WHERE class IS NOT NULL ORDER BY section_id, sentence_ordinal"
        ).fetchall()
        for row in lines:
            placed.setdefault((row["doc_title"], row["content_hash"]), (row["section_id"], row["sentence_ordinal"]))
            if layer == "meaning":
                try:
                    about = ", ".join(
                        str(item.get("name") or "") if isinstance(item, dict) else str(item)
                        for item in json.loads(row["participants"] or "[]")
                    )
                except ValueError:
                    about = ""
                add(
                    [row["doc_title"], row["content_hash"], row["section_id"], row["sentence_ordinal"]],
                    row["section_id"], row["sentence_ordinal"],
                    f"class: {row['class']}; about: {about or '(no one)'}",
                )
        if layer == "claims":
            for row in connection.execute(
                "SELECT doc_title, content_hash, n, subject_name, predicate, object_name FROM claims"
                " WHERE none_reason IS NULL ORDER BY doc_title, content_hash, n"
            ):
                where = placed.get((row["doc_title"], row["content_hash"]))
                if where is None:
                    continue
                add(
                    [row["doc_title"], row["content_hash"], row["subject_name"], row["predicate"], row["object_name"]],
                    where[0], where[1],
                    f"{row['subject_name']} | {row['predicate']} | {row['object_name'] or '(nothing)'}",
                )
        return rows

    if layer == "states":
        placed = {}
        for row in connection.execute(
            "SELECT doc_title, content_hash, section_id, sentence_ordinal FROM meaning"
            " ORDER BY section_id, sentence_ordinal"
        ):
            placed.setdefault((row["doc_title"], row["content_hash"]), (row["section_id"], row["sentence_ordinal"]))
        for row in connection.execute(
            "SELECT * FROM states WHERE source = 'claims' ORDER BY doc_title, content_hash"
        ):
            where = placed.get((row["doc_title"], row["content_hash"]))
            if where is None:
                continue
            add(
                [row["doc_title"], row["content_hash"], row["entity_node"], row["dimension"], row["change"], row["value"]],
                where[0], where[1],
                f"{row['entity_name']} -- {row['dimension']}: {row['change']}"
                + ("" if row["dimension"] == "life" else f" {row['value']}")
                + f"   (taken from the words \"{row['predicate']}\")",
            )
        return rows

    texts: dict[int, list[str]] = {}

    def section_lines(section_id: int) -> list[str]:
        if section_id not in texts:
            found = section_text(store, section_id)
            texts[section_id] = _sentences(found[2] if found else "")
        return texts[section_id]

    if layer == "events":
        for row in connection.execute(
            "SELECT doc_title, section_id, subject_name, verb, object_name, quote FROM events"
            " WHERE section_id IS NOT NULL ORDER BY section_id"
        ):
            same = row["object_name"] in (None, "", row["subject_name"])
            add(
                [row["doc_title"], row["subject_name"], row["verb"], row["object_name"], row["quote"]],
                row["section_id"], _line_of(row["quote"], section_lines(row["section_id"])),
                f"{row['subject_name']} | {row['verb']} | {'(none: this verb takes no object)' if same else row['object_name']}"
                f" -- quote: \"{row['quote']}\"",
            )
        return rows

    # relations: the quote is found on the character's own pages.
    for row in connection.execute("SELECT character, relation, other, quote FROM relations ORDER BY character"):
        wanted = _fold(row["quote"])
        home = None
        for section in connection.execute(
            "SELECT s.id AS id, s.text AS text FROM sections s JOIN documents d ON d.id = s.document_id"
            " WHERE d.title = ? COLLATE NOCASE OR d.title LIKE ? ORDER BY d.title, s.ordinal",
            (row["character"], row["character"] + "/%"),
        ):
            if wanted and wanted in _fold(section["text"] or ""):
                home = section["id"]
                break
        if home is None:
            continue
        add(
            [row["character"], row["relation"], row["other"], row["quote"]],
            home, _line_of(row["quote"], section_lines(home)),
            f"{row['character']} is the {row['relation']} of {row['other']} -- quote: \"{row['quote']}\"",
        )
    return rows


def build_units(store: FactStore, rows: Iterable[Row], layer: str, per_request: int = 0) -> list[Unit]:
    """Rows grouped by section, in line order, each batch with its text."""
    by_section: dict[int, list[Row]] = {}
    for row in rows:
        by_section.setdefault(row.section_id, []).append(row)
    units: list[Unit] = []
    for section_id, held in by_section.items():
        section = section_text(store, section_id)
        if section is None:
            continue
        sentences = _sentences(section[2])
        whole = sum(len(sentence.split()) for sentence in sentences) <= WHOLE_SECTION_WORDS
        held.sort(key=lambda row: (row.line if row.line is not None else -1, row.key))
        size = per_request or MAX_ROWS[layer]
        for start in range(0, len(held), size):
            batch = held[start:start + size]
            lines = [row.line for row in batch if row.line is not None]
            if whole or not lines:
                first, last = 0, len(sentences)
                if not whole:
                    last = min(len(sentences), 60)
            else:
                first = max(0, min(lines) - LINES_BEFORE)
                last = min(len(sentences), max(lines) + 1 + LINES_AFTER)
            units.append(Unit(
                section_id, section[0], section[1], first,
                tuple(sentences[first:last]), len(sentences), tuple(batch),
            ))
    return units


def prompt_for(series: str, unit: Unit, page_type: str, lead: str,
               earlier: dict[str, dict[str, dict[str, Any]]] | None = None) -> str:
    """The request for one unit. `earlier` (row key -> stance -> reading) is
    given to the third reading only."""
    numbered = "\n".join(
        f"{unit.first + offset + 1}. {sentence}" for offset, sentence in enumerate(unit.sentences)
    )
    shown: list[str] = []
    for index, row in enumerate(unit.rows, start=1):
        where = f"line {row.line + 1}" if row.line is not None else "line not found: look for the quote"
        shown.append(f"R{index} ({where}): {row.shown}")
        for stance, label in (("K", "reader asked to find the words"), ("R", "reader asked to find a fault")):
            said = (earlier or {}).get(row.key, {}).get(stance)
            if said:
                extra = f" to {said['to']}" if said.get("to") else ""
                shown.append(f"    {label}: {said['verdict']}{extra} -- {said.get('why') or ''} [\"{said.get('says') or ''}\"]")
    whole = unit.first == 0 and len(unit.sentences) == unit.total
    span = "the whole section" if whole else (
        f"lines {unit.first + 1} to {unit.first + len(unit.sentences)} of the section's {unit.total}"
    )
    return _TEMPLATE.format(
        series=series, page=unit.doc_title, page_type=page_type or "page",
        section=unit.breadcrumb or "(lead)",
        lead=f"\nThe page opens: {lead}\n" if lead else "",
        span=span, lines=numbered, rows="\n".join(shown),
    )


_OBJECT = re.compile(r"\{(?:[^{}]|\{[^{}]*\})*\}")


def parse_response(text: str, count: int) -> dict[int, dict[str, Any]]:
    """Row number -> reading. A row the answer skips is simply absent."""
    text = text or ""
    found: list[Any] = []
    try:
        loaded = json.loads(text[text.index("{"): text.rindex("}") + 1])
        found = loaded.get("rows") or []
    except (ValueError, AttributeError):
        # A long answer cut off mid-array still holds whole objects.
        for match in _OBJECT.finditer(text):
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
        verdict = str(item.get("verdict") or "").strip().lower()
        if not 1 <= number <= count or verdict not in ("keep", "remove", "correct"):
            continue
        to = item.get("to") if isinstance(item.get("to"), dict) else {}
        if verdict == "correct" and not to:
            verdict = "remove"   # a correction that names no change corrects nothing
        out[number] = {
            "verdict": verdict, "to": to if verdict == "correct" else {},
            "says": str(item.get("says") or "")[:400], "why": str(item.get("why") or "")[:300],
        }
    return out


def stored(store: FactStore, layer: str) -> dict[str, dict[str, dict[str, Any]]]:
    """Row key -> stance -> reading, for this prompt version."""
    out: dict[str, dict[str, dict[str, Any]]] = {}
    for row in store.connection.execute(
        "SELECT row_key, stance, verdict, to_json, says, why FROM readings"
        " WHERE layer = ? AND prompt_version = ?", (layer, version_for(layer)),
    ):
        out.setdefault(row["row_key"], {})[row["stance"]] = {
            "verdict": row["verdict"], "to": json.loads(row["to_json"] or "{}"),
            "says": row["says"] or "", "why": row["why"] or "",
        }
    return out


def outcome(readings: dict[str, dict[str, Any]]) -> str:
    """What a row's readings add up to.

    `confirmed`: both kept it, or the third reading did. `removed` and
    `corrected` the same way. `split`: the two disagree and no third reading
    is stored yet. `screened`: the first reading kept it and the second was
    not asked, which is how the cheap recipe leaves most rows (the second
    reading goes only to rows the first would change). `unread`: no reading,
    or a first reading that wants a change and no second yet.
    """
    if REVIEWER in readings:
        return {"keep": "confirmed", "remove": "removed", "correct": "corrected"}[readings[REVIEWER]["verdict"]]
    keep_side, fault_side, judge = readings.get("K"), readings.get("R"), readings.get("J")
    if keep_side is not None and fault_side is None and keep_side["verdict"] == "keep":
        return "screened"
    if keep_side is None or fault_side is None:
        return "unread"
    pair = (keep_side["verdict"], fault_side["verdict"])
    if pair == ("keep", "keep"):
        return "confirmed"
    if pair == ("correct", "correct") and keep_side["to"] == fault_side["to"]:
        return "corrected"
    if "keep" not in pair and pair != ("correct", "correct"):
        return "removed"
    if judge is None:
        return "split"
    return {"keep": "confirmed", "remove": "removed", "correct": "corrected"}[judge["verdict"]]


def settle(store: FactStore, layer: str) -> dict[str, Any]:
    """Counts by outcome, and every row that is not confirmed."""
    ensure(store)
    have = stored(store, layer)
    counts: dict[str, int] = {}
    open_rows: list[dict[str, Any]] = []
    for row in load_rows(store, layer):
        readings = have.get(row.key, {})
        result = outcome(readings)
        counts[result] = counts.get(result, 0) + 1
        if result not in ("confirmed", "screened", "unread"):
            final = readings.get(REVIEWER) or readings.get("J") or (
                readings["K"] if readings["K"]["verdict"] != "keep" else readings["R"]
            )
            open_rows.append({
                "layer": layer, "key": json.loads(row.key), "shown": row.shown,
                "section_id": row.section_id, "line": row.line, "outcome": result,
                "to": final.get("to") or {}, "readings": readings,
            })
    return {"counts": counts, "rows": open_rows}


def _two_of_three(layer: str, readings: dict[str, dict[str, Any]], line: str) -> dict[str, Any]:
    """What of a third reading's change one of the first two also asked for.

    Line classes: the class when one of the two proposed it; a name to add
    when one of the two proposed it or the line itself has it; never a name
    to take off. Claims: the change when it is exactly what one of the two
    proposed.
    """
    ruled = readings["J"].get("to") or {}
    sides = [readings[stance].get("to") or {} for stance in ("K", "R") if readings[stance]["verdict"] == "correct"]
    if layer != "meaning":
        return ruled if any(ruled == side for side in sides) else {}
    out: dict[str, Any] = {}
    if ruled.get("class") and any(side.get("class") == ruled["class"] for side in sides):
        out["class"] = ruled["class"]
    proposed = {str(name).lower() for side in sides for name in side.get("add") or []}
    folded = _fold(line)
    adds = [
        name for name in ruled.get("add") or []
        if str(name).lower() in proposed or _fold(str(name)) in folded
    ]
    if adds:
        out["add"] = adds
    return out


def ledger_entries(store: FactStore, layer: str, date: str = "",
                   removals: bool = False) -> list[dict[str, Any]]:
    """The settled changes of a layer as ledger lines (`ledger.py` applies
    them, under its own guards). Confirmed rows write no line: the readings
    table is their record. Claims and line classes only; events and
    relations already carry verdicts from readers who outrank this one, and
    a row this pass disputes there is listed by `settle` for a person to read.
    """
    if layer not in ("claims", "meaning"):
        raise ValueError("ledger lines are written for claims and meaning")
    # `removals`: of the 24 claims the first full run would have removed, ten
    # were right rows (a real member of "they", a group under its wiki name).
    # A removal is a row for a person to read, so it is written only on request.
    raw: dict[int, list[str]] = {}

    def line_text(section_id: int, line: int | None) -> str:
        if section_id not in raw:
            found = section_text(store, section_id)
            raw[section_id] = list(split_sentences(found[2] if found else ""))
        held = raw[section_id]
        return held[line] if line is not None and line < len(held) else ""

    entries: list[dict[str, Any]] = []
    for row in settle(store, layer)["rows"]:
        if row["outcome"] not in ("corrected", "removed"):
            continue
        if row["outcome"] == "removed" and not removals:
            continue
        key = row["key"]
        final = row["readings"].get("J") or (
            row["readings"]["K"] if row["readings"]["K"]["verdict"] != "keep" else row["readings"]["R"]
        )
        entry: dict[str, Any] = {
            "layer": layer, "page": key[0], "line": line_text(row["section_id"], row["line"]),
            "verdict": "correct" if row["outcome"] == "corrected" else "remove",
            "why": final.get("why") or "",
            "readers": ["qwen-" + stance for stance in ("K", "R", "J") if stance in row["readings"]],
        }
        if layer == "claims":
            entry.update(subject=key[2], predicate=key[3], object=key[4])
        elif row["outcome"] == "removed":
            continue   # a line always has a class
        if row["outcome"] == "corrected":
            entry["to"] = row["to"]
            if "J" in row["readings"]:
                # The first two readings split and a third ruled. A third
                # reading is the same model again, so its ruling counts only
                # where it sides with one of them: read against the lines,
                # it also proposed classes neither had (a quote made an
                # event), and took names off a line for a group's name
                # ("Riko" for "Team Riko").
                agreed = _two_of_three(layer, row["readings"], entry["line"])
                if not agreed:
                    continue
                entry["to"] = agreed
        if date:
            entry["date"] = date
        entries.append(entry)
    return entries


def read_series(
    paths: SeriesPaths,
    layer: str,
    stance: str,
    settings: Settings | None = None,
    limit: int | None = None,
    workers: int = 8,
    facts_db: Any | None = None,
    only: set[str] | None = None,
    batch: int = 0,
    effort: str = "",
    needs: str = "",
) -> dict[str, Any]:
    """Give every row of `layer` without a `stance` reading one.

    `batch` is the rows a request carries, when the layer's own number is
    too many: at default depth a dense section of twelve claims spent the
    whole answer budget on thinking (one request in nine on the first full
    run), and the same request fails the same way again. The rows left
    unread are asked again four at a time.

    `J` reads only rows whose two readings split. `facts_db` reads (and
    stores readings in) another copy of the store, which is how the rule is
    measured on rows whose answer is known. `only` keeps the run to the given
    row keys.
    """
    from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

    if layer not in LAYERS or stance not in STANCES:
        raise ValueError(f"layer is one of {LAYERS}, stance one of {STANCES}")
    settings = settings or get_settings()
    client = LLMClient(settings)
    if not client.available():
        raise LLMUnavailable(f"No model at {client.settings.llm_base_url}.")
    guideline = ""
    if layer == "events":
        from scriptengine.ingest.events import _read_body

        guideline = _read_body()
    system = system_for(layer, stance, rubric_for(paths, layer), guideline)
    report: dict[str, Any] = {"requests": 0, "failed_requests": 0, "rows": 0, "unanswered_rows": 0}
    with FactStore(facts_db or paths.facts_db) as store:
        ensure(store)
        have = stored(store, layer)
        rows = load_rows(store, layer)
        if only is not None:
            rows = [row for row in rows if row.key in only]
        report["rows_in_layer"] = len(rows)
        if stance == "J":
            todo = [row for row in rows if "J" not in have.get(row.key, {}) and outcome(have.get(row.key, {})) == "split"]
        else:
            todo = [row for row in rows if stance not in have.get(row.key, {})]
        if needs:
            # "K!=keep": read only the rows the other reading wants changed.
            # "K=keep": only the rows it kept. A second reading of every row
            # agreed with the first on 95.5% of 13,605 claims, and a change
            # is applied only where both agree, so the second reading is
            # needed exactly where the first one's verdict has to be earned.
            other, differs, verdict = re.match(r"([KRJ])(!?)=(\w+)$", needs).groups()
            todo = [
                row for row in todo
                if other in have.get(row.key, {})
                and (have[row.key][other]["verdict"] == verdict) != bool(differs)
            ]
        report["already_read"] = len(rows) - len(todo) if stance != "J" else None
        units = build_units(store, todo, layer, batch)
        if limit:
            units = units[:limit]
        report["planned_requests"] = len(units)
        page_types = {
            row["title"]: row["page_type"] or ""
            for row in store.connection.execute("SELECT title, page_type FROM documents")
        }
        leads: dict[str, str] = {}

        def lead_of(title: str, section_id: int) -> str:
            if title not in leads:
                found = store.connection.execute(
                    "SELECT s.id AS id, s.text AS text FROM sections s JOIN documents d ON d.id = s.document_id"
                    " WHERE d.title = ? ORDER BY s.ordinal LIMIT 1", (title,),
                ).fetchone()
                words = (found["text"] or "").split() if found else []
                leads[title] = (found["id"] if found else -1, " ".join(words[:LEAD_WORDS]))  # type: ignore[assignment]
            lead_id, text = leads[title]  # type: ignore[misc]
            return "" if lead_id == section_id else text

        prompts = {
            id(unit): prompt_for(
                paths.name, unit, page_types.get(unit.doc_title, ""),
                lead_of(unit.doc_title, unit.section_id), have if stance == "J" else None,
            )
            for unit in units
        }

        def ask_model(unit: Unit, prompt: str | None = None) -> tuple[Unit, dict[int, dict[str, Any]]]:
            answer = client.complete(
                prompt or prompts[id(unit)], system=system, temperature=0.0,
                max_tokens=ANSWER_BUDGET,
                extra_body={"reasoning_effort": effort} if effort else None,
            )
            return unit, parse_response(answer, len(unit.rows))

        def ask_split(unit: Unit) -> tuple[Unit, dict[int, dict[str, Any]]]:
            """A request that answers for no row is asked again as two: the
            same request at temperature 0 fails the same way every time."""
            try:
                unit, parsed = ask_model(unit)
            except LLMRateLimited:
                raise
            except LLMUnavailable:
                # Most often the whole budget went on thinking about a dense
                # batch. Half the rows is half the thinking.
                if len(unit.rows) < 2:
                    raise
                parsed = {}
            if parsed or len(unit.rows) < 2:
                return unit, parsed
            merged: dict[int, dict[str, Any]] = {}
            half = len(unit.rows) // 2
            for offset, part in ((0, unit.rows[:half]), (half, unit.rows[half:])):
                smaller = Unit(unit.section_id, unit.doc_title, unit.breadcrumb, unit.first,
                               unit.sentences, unit.total, part)
                text = prompt_for(
                    paths.name, smaller, page_types.get(unit.doc_title, ""),
                    lead_of(unit.doc_title, unit.section_id), have if stance == "J" else None,
                )
                for number, reading in ask_model(smaller, text)[1].items():
                    merged[number + offset] = reading
            return unit, merged

        def save(unit: Unit, parsed: dict[int, dict[str, Any]]) -> None:
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            for number, row in enumerate(unit.rows, start=1):
                reading = parsed.get(number)
                if reading is None:
                    report["unanswered_rows"] += 1
                    continue
                store.connection.execute(
                    "INSERT OR REPLACE INTO readings (layer, row_key, stance, verdict, to_json, says, why,"
                    " prompt_version, model, read_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (layer, row.key, stance, reading["verdict"],
                     json.dumps(reading["to"], ensure_ascii=False), reading["says"], reading["why"],
                     version_for(layer), settings.llm_model, stamp),
                )
                report["rows"] += 1
                report[reading["verdict"]] = report.get(reading["verdict"], 0) + 1
            store.connection.commit()
            report["requests"] += 1

        pending = iter(units)
        in_flight: dict[Any, Unit] = {}
        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:

            def submit() -> None:
                for unit in pending:
                    in_flight[executor.submit(ask_split, unit)] = unit
                    return

            for _ in range(max(1, workers) * 2):
                submit()
            while in_flight:
                done, _ = wait(in_flight, return_when=FIRST_COMPLETED)
                for future in done:
                    unit = in_flight.pop(future)
                    try:
                        save(*future.result())
                    except LLMRateLimited:
                        for other in in_flight:
                            other.cancel()
                        raise
                    except Exception as error:  # noqa: BLE001 - one request must not stop the run
                        logger.warning("reading %r / %r failed: %s", unit.doc_title, unit.breadcrumb, error)
                        report["failed_requests"] += 1
                    submit()
                    if report["requests"] and report["requests"] % 25 == 0:
                        logger.info("read-check %s %s: %d of %d requests", layer, stance,
                                    report["requests"], len(units))
    return report
