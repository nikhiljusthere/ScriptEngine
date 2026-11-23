"""Two times for a line told in a flashback: when it is told, when it happened.

The time axis places a line by the chapter it cites, which is where the story
TELLS it. Nanachi becoming a Narehate cites Chapter 23 and sat on the axis
after Nanachi meets Riko in Chapter 20: the state timeline had them meet
first and be transformed afterwards.

The wiki already says which is which, without a model:

- order. A character's History is written in the order things happened, and
  every line cites the chapter that tells it. A subsection whose citations
  run later than those of the subsections after it is told out of order:
  "Dreadful Experimentation Flashback Arc" cites 23, "Poison and Soul
  Liberation Arc" after it cites 20 and 24. Its lines happened before the
  earliest arc the later subsections reach.
- heading. The subsection is named as backstory ("Flashback", "Early Life",
  and whatever `flashback_headings` adds for the wiki).
- words. The line says so itself ("In a flashback", "ten years ago"). These
  are candidates only: the word is also used of things that are not the
  line's own event, so they are kept apart and unchecked until read.

Which top-level sections are chronologies is the wiki's vocabulary:
`chronology_sections` in overrides.yaml. Without it nothing is derived from
order, and the layer is empty.

`happened before arc N` is a bound, not a date: the wiki's order says the
line comes before what follows it, never how long before.
"""

from __future__ import annotations

import re
from statistics import median
from typing import Any

from scriptengine.stores.facts import FactStore

VERSION = "flashback-2026-11-23.1"
# Chapters a subsection must run ahead of a later one before it counts as
# told out of order. Neighbouring arcs overlap by a chapter or two in what
# they cite; three clears that on every History read.
GAP = 3

DDL = (
    "CREATE TABLE IF NOT EXISTS flashbacks ("
    " doc_title TEXT NOT NULL, content_hash TEXT NOT NULL, section_id INTEGER,"
    " told_arc INTEGER, before_arc INTEGER, basis TEXT NOT NULL, checked INTEGER,"
    " version TEXT, PRIMARY KEY (doc_title, content_hash))"
)

_HEADING = re.compile(r"\bflash-?back|\bearly life\b|\bbackstory\b|\bchildhood\b", re.IGNORECASE)
# A heading that says outright the whole subsection is told out of order.
_SAYS_FLASHBACK = re.compile(r"\bflash-?back", re.IGNORECASE)
_WORDS = re.compile(
    r"\bflash-?backs?\b|\b(?:\d[\d,]*|a few|several|many|some|two|three|four|five|six|seven|eight|nine|ten|"
    r"hundreds? of|thousands? of|a hundred|a thousand) (?:years|months|days|decades|centuries) "
    r"(?:ago|earlier|prior|before)\b|\bin the (?:distant )?past\b",
    re.IGNORECASE,
)


def ensure(store: FactStore) -> None:
    store.connection.execute(DDL)
    store.connection.commit()


def _parts(breadcrumb: str) -> list[str]:
    return [part.strip() for part in (breadcrumb or "").split(" / ") if part.strip()]


def build(store: FactStore, overrides: dict[str, Any] | None = None) -> dict[str, int]:
    """Rebuild the table from the sections, the lines and their citations."""
    ensure(store)
    overrides = overrides or {}
    chronologies = {str(name).lower() for name in overrides.get("chronology_sections") or []}
    extra = [re.compile(str(pattern), re.IGNORECASE) for pattern in overrides.get("flashback_headings") or []]
    connection = store.connection
    # What a reader ruled on stays ruled: a line found by a word that was
    # counted or not, and a line the layout dated that a reader took off.
    kept = {
        (row[0], row[1]): row[2] for row in connection.execute(
            "SELECT doc_title, content_hash, checked FROM flashbacks"
            " WHERE (basis = 'words' AND checked IS NOT NULL) OR (basis != 'words' AND checked = 0)"
        )
    }
    connection.execute("DELETE FROM flashbacks")
    report = {"order": 0, "heading": 0, "words": 0, "sections_out_of_order": 0}

    def add(doc_title: str, content_hash: str, section_id: int, told: int | None,
            before: int | None, basis: str) -> None:
        # A line told out of order by the wiki's own layout needs no reading;
        # one found by a word does, and keeps whatever a reading said of it.
        checked = kept.get((doc_title, content_hash), 1 if basis in ("order", "heading") else None)
        cursor = connection.execute(
            "INSERT OR IGNORE INTO flashbacks (doc_title, content_hash, section_id, told_arc, before_arc,"
            " basis, checked, version) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (doc_title, content_hash, section_id, told, before, basis, checked, VERSION),
        )
        report[basis] += cursor.rowcount

    pages: dict[str, list[dict[str, Any]]] = {}
    for row in connection.execute(
        "SELECT m.doc_title, m.content_hash, m.section_id, m.sentence_ordinal, m.arc_index, m.class,"
        " s.breadcrumb, s.ordinal AS section_ordinal, s.text AS text"
        " FROM meaning m JOIN sections s ON s.id = m.section_id"
        " ORDER BY m.doc_title, s.ordinal, m.sentence_ordinal"
    ):
        pages.setdefault(row["doc_title"], []).append(dict(row))

    for doc_title, lines in pages.items():
        # Subsections of a chronology, in the page's order.
        subsections: list[tuple[int, str, list[dict[str, Any]]]] = []
        for line in lines:
            parts = _parts(line["breadcrumb"])
            if len(parts) < 2 or parts[0].lower() not in chronologies:
                continue
            if not subsections or subsections[-1][0] != line["section_id"]:
                subsections.append((line["section_id"], parts[-1], []))
            subsections[-1][2].append(line)
        middles = [
            median(line["arc_index"] for line in held if line["arc_index"] is not None)
            if any(line["arc_index"] is not None for line in held) else None
            for _, _, held in subsections
        ]
        flagged: list[bool] = []
        for at, (section_id, title, held) in enumerate(subsections):
            later = [value for value in middles[at + 1:] if value is not None]
            named = bool(_HEADING.search(title) or any(pattern.search(title) for pattern in extra))
            # Out of order is judged on the middle of each subsection, so one
            # stray citation does not make or unmake it.
            out_of_order = middles[at] is not None and bool(later) and middles[at] - min(later) >= GAP
            flagged.append(out_of_order or named)
        for at, (section_id, title, held) in enumerate(subsections):
            if not flagged[at]:
                continue
            named = bool(_HEADING.search(title) or any(pattern.search(title) for pattern in extra))
            later = [value for value in middles[at + 1:] if value is not None]
            out_of_order = middles[at] is not None and bool(later) and middles[at] - min(later) >= GAP
            # The bound is the earliest arc the story reaches in what follows:
            # the first line of the subsections after it that are told in
            # order. (The middle of the next subsection put Nanachi's
            # transformation "before arc 24" when they meet Riko in 20.)
            reached = [
                line["arc_index"]
                for index in range(at + 1, len(subsections)) if not flagged[index]
                for line in subsections[index][2] if line["arc_index"] is not None
            ]
            bound = min(reached) if reached else (int(min(later)) if later else None)
            if out_of_order:
                report["sections_out_of_order"] += 1
            for line in held:
                told = line["arc_index"]
                # A line of the subsection that cites a chapter at or before
                # the bound is not itself told late.
                # "Early Life" often runs on into the present: Reg's ends
                # with Riko finding him (Chapter 2), and a blind audit marked
                # those lines wrong. A line that cites a chapter at or near
                # the bound is told in order; only a heading that says
                # "flashback" speaks for every line under it.
                if not _SAYS_FLASHBACK.search(title) and told is not None and bound is not None and told - bound < GAP:
                    continue
                add(doc_title, line["content_hash"], section_id, told, bound,
                    "order" if out_of_order else "heading")

    for doc_title, lines in pages.items():
        for line in lines:
            if line["class"] != "event":
                continue
            sentence = _sentence(line)
            if sentence and _WORDS.search(sentence):
                add(doc_title, line["content_hash"], line["section_id"], line["arc_index"], None, "words")
    connection.commit()
    return report


_SPLIT: dict[int, list[str]] = {}


def _sentence(line: dict[str, Any]) -> str:
    from scriptengine.index.chunker import split_sentences

    if line["section_id"] not in _SPLIT:
        if len(_SPLIT) > 64:
            _SPLIT.clear()
        _SPLIT[line["section_id"]] = list(split_sentences(line.get("text") or ""))
    sentences = _SPLIT[line["section_id"]]
    at = line["sentence_ordinal"]
    return sentences[at] if at is not None and at < len(sentences) else ""


def of_line(store: FactStore, doc_title: str, content_hash: str) -> dict[str, Any] | None:
    """The flashback row of a line, when it is one that counts: found by the
    wiki's layout, or by a word and confirmed by a reading."""
    tables = {row[0] for row in store.connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if "flashbacks" not in tables:
        return None
    row = store.connection.execute(
        "SELECT told_arc, before_arc, basis FROM flashbacks WHERE doc_title = ? AND content_hash = ? AND checked = 1",
        (doc_title, content_hash),
    ).fetchone()
    return dict(row) if row else None


def coverage(store: FactStore) -> dict[str, Any]:
    ensure(store)
    out: dict[str, Any] = {}
    for row in store.connection.execute(
        "SELECT basis, COUNT(*), SUM(checked = 1), SUM(before_arc IS NOT NULL) FROM flashbacks GROUP BY basis"
    ):
        out[row[0]] = {"lines": row[1], "counted": row[2] or 0, "with_a_bound": row[3] or 0}
    return out
