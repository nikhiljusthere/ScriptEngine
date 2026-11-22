"""Reading the per-line meaning index: what a line is, who it is about, where
it is cited.

The door for `ingest/meaning.py`'s table. A pure read of stored rows: no model
is called here, at a query or ever (`relations.py`'s rule, kept by the R1
council for this table too).

A line is found the way a writer has it: as text. The wiki's own sentence is
matched whole first, and a typed line that is not word for word the wiki's is
matched through the lexical index over the same sentences, so a paraphrase
finds the sentences it was written from rather than nothing.
"""

from __future__ import annotations

import json
import re
from typing import Any

from scriptengine.index.chunker import split_sentences
from scriptengine.stores.facts import FactStore

_WORD = re.compile(r"[\w'’-]+", re.UNICODE)


def _row(store: FactStore, row: Any, sentence: str) -> dict[str, Any]:
    section = store.connection.execute(
        "SELECT title, breadcrumb FROM sections WHERE id = ?", (row["section_id"],)
    ).fetchone()
    return {
        "line": sentence,
        "page": row["doc_title"],
        # A negative id is a page's lead, which has no heading.
        "section": (section["breadcrumb"] or section["title"]) if section else "(lead)",
        "class": row["class"],
        "is_event": bool(row["is_event"]),
        "participants": json.loads(row["participants"]) if row["participants"] else [],
        "chapter": row["chapter"],
        "arc_index": row["arc_index"],
    }


def lines_of_section(store: FactStore, section_id: int) -> list[dict[str, Any]]:
    """Every stored line of one section, in order, with its text."""
    section = store.connection.execute(
        "SELECT text FROM sections WHERE id = ?", (section_id,)
    ).fetchone()
    sentences = split_sentences((section["text"] if section else "") or "")
    out = []
    for row in store.connection.execute(
        "SELECT * FROM meaning WHERE section_id = ? ORDER BY sentence_ordinal",
        (section_id,),
    ):
        ordinal = int(row["sentence_ordinal"])
        if ordinal < len(sentences):
            out.append(_row(store, row, sentences[ordinal]))
    return out


def lookup(store: FactStore, line: str, page: str | None = None, limit: int = 5) -> list[dict[str, Any]]:
    """The stored meaning of a line, best match first.

    An exact sentence wins and is returned alone. Otherwise the sections whose
    text shares the line's rarer words are read, and their sentences ranked by
    how many of the line's words they hold; a sentence sharing fewer than half
    is not a match and nothing is returned for it.
    """
    wanted = [w.lower() for w in _WORD.findall(line or "")]
    if not wanted:
        return []
    clause = " AND d.title = ? COLLATE NOCASE" if page else ""
    arguments: list[Any] = [page] if page else []
    longest = sorted({w for w in wanted if len(w) > 3}, key=len, reverse=True)[:4] or wanted[:2]
    likes = " OR ".join(["s.text LIKE ?"] * len(longest))
    rows = store.connection.execute(
        "SELECT s.id, s.text FROM sections s JOIN documents d ON d.id = s.document_id"
        f" WHERE ({likes}){clause}",
        [f"%{w}%" for w in longest] + arguments,
    ).fetchall()
    # Leads are searched as the pass read them: stripped of markup.
    from scriptengine.ingest.wikitext import strip_markup

    lead_likes = likes.replace("s.text", "d.lead")
    rows = list(rows) + [
        {"id": -int(r["id"]), "text": strip_markup(r["lead"] or "").strip()}
        for r in store.connection.execute(
            f"SELECT d.id, d.lead FROM documents d WHERE ({lead_likes}){clause}",
            [f"%{w}%" for w in longest] + arguments,
        )
    ]
    target = " ".join(wanted)
    scored: list[tuple[float, int, int, str]] = []
    for section in rows:
        for ordinal, sentence in enumerate(split_sentences(section["text"] or "")):
            words = [w.lower() for w in _WORD.findall(sentence)]
            if not words:
                continue
            if " ".join(words) == target:
                score = 2.0
            else:
                shared = len(set(wanted) & set(words))
                score = shared / max(len(set(wanted)), 1)
            if score >= 0.5:
                scored.append((score, int(section["id"]), ordinal, sentence))
    scored.sort(key=lambda item: -item[0])
    if scored and scored[0][0] == 2.0:
        scored = [item for item in scored if item[0] == 2.0]
    out: list[dict[str, Any]] = []
    for score, section_id, ordinal, sentence in scored[: limit * 4]:
        row = store.connection.execute(
            "SELECT * FROM meaning WHERE section_id = ? AND sentence_ordinal = ?",
            (section_id, ordinal),
        ).fetchone()
        if row is None:
            continue
        found = _row(store, row, sentence)
        found["match"] = "exact" if score == 2.0 else round(score, 2)
        out.append(found)
        if len(out) >= limit:
            break
    return out


def coverage(store: FactStore) -> dict[str, Any]:
    """How much of the store's prose carries a row, by class. For reports."""
    from scriptengine.ingest.wikitext import strip_markup

    total = 0
    for section in store.connection.execute("SELECT text FROM sections"):
        total += len(split_sentences(section["text"] or ""))
    for document in store.connection.execute("SELECT lead FROM documents"):
        total += len(split_sentences(strip_markup(document["lead"] or "").strip()))
    by_class = {
        (row["class"] or "unclassified"): row["n"]
        for row in store.connection.execute(
            "SELECT class, COUNT(*) AS n FROM meaning GROUP BY class"
        )
    }
    stored = sum(by_class.values())
    return {
        "sentences": total,
        "rows": stored,
        "share": round(stored / total, 4) if total else 0.0,
        "by_class": by_class,
        "with_participants": store.connection.execute(
            "SELECT COUNT(*) FROM meaning WHERE participants IS NOT NULL"
        ).fetchone()[0],
        "with_chapter": store.connection.execute(
            "SELECT COUNT(*) FROM meaning WHERE chapter IS NOT NULL"
        ).fetchone()[0],
    }
