"""Verdicts of people who read the rows, kept where a re-run cannot erase them.

    python -m scriptengine.cli ledger-apply --series mia

The model passes write rows; a share of them is wrong (on Made in Abyss, by
row audit: one event in nine, one relationship in six). The only thing that
makes a row right is somebody reading it beside the sentence it cites, and
the model that wrote it is a poor judge of it: as a verifier it turned away
13 of 50 right relationship rows and let 2 of 10 wrong ones through.

So the corrections are not another model pass. They are verdicts, one line
each in `series/<name>/ledger.jsonl`, written by readers and committed with
the code:

    {"layer": "events", "page": "Belaf", "subject": "Faputa", "verb": "killed",
     "object": "Belaf", "quote": "Belaf passes away", "verdict": "remove",
     "why": "the quote names no killer", "readers": ["A", "B"]}

`verdict` is one of

    keep      the row is right as stored
    remove    the cited sentence does not state it
    correct   it states something else: `to` holds the fields that change
    add       a row the passes missed, with the sentence that states it

A verdict is keyed by what the row says and where (page, quote, the triple),
never by a row id, because every extraction run deletes and rewrites rows:
`save_events` replaces a page's passages, `save_relations` a character's
rows. This module finds the row again by its content and applies the verdict,
after every run, with no model. A verdict whose row is no longer there is
reported, not dropped: that is the pass having changed its mind, and somebody
should look.

Nothing a reader writes is taken on trust either. A corrected or added row
goes through the guards an extracted one does: the quote must stand in the
page's text word for word, both ends must be entities the wiki has, the verb
must be one the store uses.

"Right" has one meaning here: the cited sentence of the wiki states it.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from scriptengine.config import SeriesPaths
from scriptengine.stores.facts import FactStore

VERDICTS = ("keep", "remove", "correct", "add")
LAYERS = ("events", "relations", "abilities", "claims", "meaning", "flashback", "states")
REVIEWED_TABLES = ("events", "relations", "abilities")
_SPACE = re.compile(r"\s+")


def ledger_path(paths: SeriesPaths) -> Path:
    return paths.root / "ledger.jsonl"


def load(paths: SeriesPaths) -> list[dict[str, Any]]:
    path = ledger_path(paths)
    if not path.exists():
        return []
    entries = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        entry = json.loads(line)
        if entry.get("layer") not in LAYERS or entry.get("verdict") not in VERDICTS:
            raise ValueError(f"{path}:{number}: layer must be one of {LAYERS}, verdict one of {VERDICTS}")
        entries.append(entry)
    return entries


def _fold(text: str) -> str:
    return _SPACE.sub(" ", (text or "").replace("’", "'")).strip().lower()


def _ensure_reviewed(store: FactStore, table: str) -> None:
    columns = {row[1] for row in store.connection.execute(f"PRAGMA table_info({table})")}
    if columns and "reviewed" not in columns:
        store.connection.execute(f"ALTER TABLE {table} ADD COLUMN reviewed TEXT")


def _node(store: FactStore, name: str) -> tuple[int, str] | None:
    """The wiki entity a name stands for: its page title, or an alias."""
    row = store.connection.execute(
        "SELECT id, name FROM nodes WHERE name = ? COLLATE NOCASE AND is_resolved = 1", (name,)
    ).fetchone()
    if row is None:
        row = store.connection.execute(
            "SELECT n.id, n.name FROM aliases a JOIN nodes n ON n.id = a.node_id"
            " WHERE a.alias = ? COLLATE NOCASE AND n.is_resolved = 1", (name,)
        ).fetchone()
    return (int(row[0]), row[1]) if row else None


def _section_holding(store: FactStore, page: str, quote: str) -> Any | None:
    """The section of `page` whose text holds `quote` word for word."""
    wanted = _fold(quote)
    if not wanted:
        return None
    for row in store.connection.execute(
        "SELECT s.id AS id, s.ordinal AS ordinal, s.text AS text FROM sections s"
        " JOIN documents d ON d.id = s.document_id WHERE d.title = ? COLLATE NOCASE ORDER BY s.ordinal",
        (page,),
    ):
        if wanted in _fold(row["text"] or ""):
            return row
    return None


def _quote_on_pages(store: FactStore, character: str, quote: str) -> bool:
    wanted = _fold(quote)
    if not wanted:
        return False
    return any(
        wanted in _fold(row[0] or "")
        for row in store.connection.execute(
            "SELECT s.text FROM sections s JOIN documents d ON d.id = s.document_id"
            " WHERE d.title = ? COLLATE NOCASE OR d.title LIKE ?",
            (character, character + "/%"),
        )
    )


# ── events ────────────────────────────────────────────────────────────────


def _event_rows(store: FactStore, entry: dict[str, Any]) -> list[Any]:
    if entry.get("object"):
        rows = store.connection.execute(
            "SELECT rowid AS rid, * FROM events WHERE doc_title = ? COLLATE NOCASE AND verb = ?"
            " AND subject_name = ? COLLATE NOCASE AND object_name = ? COLLATE NOCASE",
            (entry["page"], entry["verb"], entry["subject"], entry["object"]),
        ).fetchall()
    else:
        # A verb with no object (`awakened`) is stored with the subject as
        # its own object, and a ledger line writes it with none.
        rows = store.connection.execute(
            "SELECT rowid AS rid, * FROM events WHERE doc_title = ? COLLATE NOCASE AND verb = ?"
            " AND subject_name = ? COLLATE NOCASE"
            " AND (object_name IS NULL OR object_name = '' OR object_node = subject_node)",
            (entry["page"], entry["verb"], entry["subject"]),
        ).fetchall()
    wanted = _fold(entry.get("quote") or "")
    return [row for row in rows if not wanted or _fold(row["quote"] or "") == wanted]


def _event_fields(store: FactStore, page: str, fields: dict[str, Any], verbs: set[str]) -> dict[str, Any] | str:
    """A row a reader wrote, through the extraction's guards. A string is the
    reason it is refused."""
    verb = str(fields.get("verb") or "").strip().lower()
    if verb not in verbs:
        return f"verb {verb!r} is not one this store uses"
    subject = _node(store, str(fields.get("subject") or ""))
    if subject is None:
        return f"subject {fields.get('subject')!r} is not an entity of this wiki"
    target = _node(store, str(fields.get("object") or "")) if fields.get("object") else subject
    if target is None:
        return f"object {fields.get('object')!r} is not an entity of this wiki"
    section = _section_holding(store, page, str(fields.get("quote") or ""))
    if section is None:
        return "the quote is not on the page word for word"
    return {
        "subject_node": subject[0], "subject_name": subject[1],
        "object_node": target[0], "object_name": target[1], "verb": verb,
        "quote": str(fields["quote"]).strip(), "section_id": int(section["id"]),
        "section_ordinal": int(section["ordinal"]), "time_rank": float(section["ordinal"]),
    }


def _write_event(store: FactStore, page: str, row: dict[str, Any], mark: str, like: Any | None) -> None:
    store.connection.execute(
        "INSERT OR REPLACE INTO events (subject_node, subject_name, object_node, object_name, verb,"
        " arc_key, section_id, quote, temporal, time_rank, arc_index, doc_title, section_ordinal,"
        " passage, subject_mention, object_mention, verified, revid, prompt_version, model,"
        " extracted_at, reviewed) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, '', ?, ?, NULL, ?, ?, ?, ?, ?)",
        (
            row["subject_node"], row["subject_name"], row["object_node"], row["object_name"], row["verb"],
            page, row["section_id"], row["quote"], like["temporal"] if like is not None else 0,
            row["time_rank"], page, row["section_ordinal"], row["subject_name"], row["object_name"],
            like["revid"] if like is not None else None, "ledger", "reader",
            like["extracted_at"] if like is not None else None, mark,
        ),
    )


def _apply_events(store: FactStore, entries: list[dict[str, Any]], report: dict[str, Any]) -> None:
    from scriptengine.ingest.events import eventive_verbs

    store.ensure_events()
    _ensure_reviewed(store, "events")
    verbs = set(eventive_verbs(store))
    # A row the readers removed is not put back by an `add` that words it
    # the same way: two people ruled on the one, one proposed the other.
    removed = {
        (e["page"].lower(), e["verb"], (e["subject"] or "").lower(), (e.get("object") or "").lower(), _fold(e.get("quote") or ""))
        for e in entries if e["verdict"] == "remove"
    }
    for entry in entries:
        verdict = entry["verdict"]
        if verdict == "add":
            row = _event_fields(store, entry["page"], entry, verbs)
            if isinstance(row, str):
                report["refused"].append({**entry, "refused": row})
                continue
            own = row["object_node"] == row["subject_node"]
            if (entry["page"].lower(), row["verb"], row["subject_name"].lower(),
                    "" if own else row["object_name"].lower(), _fold(row["quote"])) in removed:
                report["refused"].append({**entry, "refused": "the readers removed this row"})
                continue
            if _event_rows(store, {**entry, "subject": row["subject_name"], "object": row["object_name"]}):
                store.connection.execute(
                    "UPDATE events SET reviewed = COALESCE(reviewed, 'kept') WHERE doc_title = ? COLLATE NOCASE"
                    " AND verb = ? AND subject_node = ? AND object_node = ? AND quote = ?",
                    (entry["page"], row["verb"], row["subject_node"], row["object_node"], row["quote"]),
                )
                report["already"] += 1
                continue
            # The store holds one row a triple a section. Where the section
            # already has this one, from another sentence, it is told: an
            # insert would replace that row and the verdict on it (49 kept
            # rows went that way on the first try).
            if store.connection.execute(
                "SELECT 1 FROM events WHERE doc_title = ? COLLATE NOCASE AND verb = ? AND subject_node = ?"
                " AND object_node = ? AND section_id = ?",
                (entry["page"], row["verb"], row["subject_node"], row["object_node"], row["section_id"]),
            ).fetchone():
                report["already"] += 1
                continue
            _write_event(store, entry["page"], row, "added", None)
            report["added"] += 1
            continue
        found = _event_rows(store, entry)
        if not found:
            # Gone because it was applied on an earlier run, or because the
            # pass no longer writes this row. A removal that finds nothing is
            # done; anything else needs a look.
            target = "already" if verdict == "remove" else "not_found"
            if target == "not_found" and verdict == "correct":
                done = _event_fields(store, entry["page"], {**entry, **(entry.get("to") or {})}, verbs)
                if not isinstance(done, str) and store.connection.execute(
                    "SELECT 1 FROM events WHERE doc_title = ? COLLATE NOCASE AND verb = ? AND subject_node = ?"
                    " AND object_node = ? AND quote = ?",
                    (entry["page"], done["verb"], done["subject_node"], done["object_node"], done["quote"]),
                ).fetchone():
                    target = "already"
                elif not isinstance(done, str) and store.connection.execute(
                    "SELECT 1 FROM events WHERE doc_title = ? COLLATE NOCASE AND verb = ? AND subject_node = ?"
                    " AND object_node = ? AND section_id = ?",
                    (entry["page"], done["verb"], done["subject_node"], done["object_node"], done["section_id"]),
                ).fetchone():
                    target = "already"      # merged into the row that already said it
            if target == "not_found":
                report["missing_rows"].append(entry)
            report[target] += 1
            continue
        for old in found:
            if verdict == "keep":
                store.connection.execute("UPDATE events SET reviewed = 'kept' WHERE rowid = ?", (old["rid"],))
                report["kept"] += 1
            elif verdict == "remove":
                store.connection.execute("DELETE FROM events WHERE rowid = ?", (old["rid"],))
                report["removed"] += 1
            else:
                # A no-object row is stored with the subject as its own
                # object; carried over as a name it would stay the OLD
                # subject after the subject is corrected.
                own = old["object_node"] == old["subject_node"]
                merged = {"subject": old["subject_name"], "verb": old["verb"],
                          "object": None if own else old["object_name"],
                          "quote": old["quote"], **(entry.get("to") or {})}
                row = _event_fields(store, entry["page"], merged, verbs)
                if isinstance(row, str):
                    report["refused"].append({**entry, "refused": row})
                    continue
                same = (
                    row["subject_node"] == old["subject_node"] and row["object_node"] == old["object_node"]
                    and row["verb"] == old["verb"] and _fold(row["quote"]) == _fold(old["quote"] or "")
                )
                if same:
                    # A correction that changes nothing the store holds: the
                    # reader wrote the sentence's name for an end the wiki
                    # files under another title ("Riko's party").
                    store.connection.execute("UPDATE events SET reviewed = 'kept' WHERE rowid = ?", (old["rid"],))
                    report["kept"] += 1
                    continue
                other = store.connection.execute(
                    "SELECT rowid AS rid FROM events WHERE doc_title = ? COLLATE NOCASE AND verb = ?"
                    " AND subject_node = ? AND object_node = ? AND section_id = ? AND rowid != ?",
                    (entry["page"], row["verb"], row["subject_node"], row["object_node"], row["section_id"], old["rid"]),
                ).fetchone()
                store.connection.execute("DELETE FROM events WHERE rowid = ?", (old["rid"],))
                if other is not None:
                    # What the row should have said is already a row of its
                    # own, from the same section. Written again it would
                    # replace that row and the verdict on it would find
                    # nothing: the wrong row goes, the right one stays.
                    report["merged"] += 1
                    continue
                _write_event(store, entry["page"], row, "corrected", old)
                report["corrected"] += 1


# ── relations and abilities ───────────────────────────────────────────────


def _apply_relations(store: FactStore, entries: list[dict[str, Any]], report: dict[str, Any]) -> None:
    from scriptengine.ingest.relations import RELATIONS

    store.ensure_relations()
    _ensure_reviewed(store, "relations")

    def guard(character: str, fields: dict[str, Any]) -> dict[str, Any] | str:
        relation = str(fields.get("relation") or "").strip().lower()
        if relation not in RELATIONS:
            return f"relation {relation!r} is not in the closed list"
        other = _node(store, str(fields.get("other") or ""))
        if other is None:
            return f"{fields.get('other')!r} is not an entity of this wiki"
        if not _quote_on_pages(store, character, str(fields.get("quote") or "")):
            return "the quote is not on the character's pages word for word"
        return {"other": other[1], "relation": relation, "quote": str(fields["quote"]).strip()}

    def insert(character: str, row: dict[str, Any], mark: str, like: Any | None, era: str = "", section: str = "") -> None:
        store.connection.execute(
            "INSERT INTO relations (character, other, relation, era, section, quote, revid,"
            " prompt_version, model, extracted_at, reviewed) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                character, row["other"], row["relation"], like["era"] if like is not None else era,
                like["section"] if like is not None else section, row["quote"][:400],
                like["revid"] if like is not None else None, "ledger", "reader",
                like["extracted_at"] if like is not None else None, mark,
            ),
        )

    for entry in entries:
        verdict, character = entry["verdict"], entry["character"]
        if verdict == "add":
            row = guard(character, entry)
            if isinstance(row, str):
                report["refused"].append({**entry, "refused": row})
            elif store.connection.execute(
                "SELECT 1 FROM relations WHERE character = ? COLLATE NOCASE AND other = ? COLLATE NOCASE AND relation = ?",
                (character, row["other"], row["relation"]),
            ).fetchone():
                report["already"] += 1
            else:
                insert(character, row, "added", None, entry.get("era") or "", entry.get("section") or "")
                report["added"] += 1
            continue
        found = store.connection.execute(
            "SELECT rowid AS rid, * FROM relations WHERE character = ? COLLATE NOCASE"
            " AND other = ? COLLATE NOCASE AND relation = ?",
            (character, entry["other"], entry["relation"]),
        ).fetchall()
        if not found:
            done = verdict == "remove"
            if verdict == "correct":
                to = entry.get("to") or {}
                done = store.connection.execute(
                    "SELECT 1 FROM relations WHERE character = ? COLLATE NOCASE AND other = ? COLLATE NOCASE AND relation = ?",
                    (character, to.get("other") or entry["other"], to.get("relation") or entry["relation"]),
                ).fetchone() is not None
            if not done:
                report["missing_rows"].append(entry)
            report["already" if done else "not_found"] += 1
            continue
        for old in found:
            if verdict == "keep":
                store.connection.execute("UPDATE relations SET reviewed = 'kept' WHERE rowid = ?", (old["rid"],))
                report["kept"] += 1
            elif verdict == "remove":
                store.connection.execute("DELETE FROM relations WHERE rowid = ?", (old["rid"],))
                report["removed"] += 1
            else:
                merged = {"other": old["other"], "relation": old["relation"], "quote": old["quote"], **(entry.get("to") or {})}
                row = guard(character, merged)
                if isinstance(row, str):
                    report["refused"].append({**entry, "refused": row})
                    continue
                if (row["other"].lower(), row["relation"], _fold(row["quote"][:400])) == (
                    (old["other"] or "").lower(), old["relation"], _fold(old["quote"] or "")
                ):
                    report["already"] += 1     # applied on an earlier run
                    continue
                other = store.connection.execute(
                    "SELECT rowid AS rid FROM relations WHERE character = ? COLLATE NOCASE AND other = ? COLLATE NOCASE"
                    " AND relation = ? AND rowid != ?",
                    (character, row["other"], row["relation"], old["rid"]),
                ).fetchone()
                store.connection.execute("DELETE FROM relations WHERE rowid = ?", (old["rid"],))
                if other is not None:
                    report["merged"] += 1     # the right relation is already a row
                    continue
                insert(character, row, "corrected", old)
                report["corrected"] += 1


def _apply_abilities(store: FactStore, entries: list[dict[str, Any]], report: dict[str, Any]) -> None:
    store.ensure_abilities()
    _ensure_reviewed(store, "abilities")
    for entry in entries:
        verdict = entry["verdict"]
        found = store.connection.execute(
            "SELECT rowid AS rid FROM abilities WHERE character = ? COLLATE NOCASE AND name = ? COLLATE NOCASE",
            (entry["character"], entry["name"]),
        ).fetchall()
        if verdict == "add" or not found:
            # Abilities are read from headings; a missing one is fixed in the
            # declaration, not by hand.
            report["already" if verdict == "remove" else "not_found"] += 1
            if verdict != "remove":
                report["missing_rows"].append(entry)
            continue
        for old in found:
            if verdict == "remove":
                store.connection.execute("DELETE FROM abilities WHERE rowid = ?", (old["rid"],))
                report["removed"] += 1
            elif verdict == "keep":
                store.connection.execute("UPDATE abilities SET reviewed = 'kept' WHERE rowid = ?", (old["rid"],))
                report["kept"] += 1
            else:
                to = entry.get("to") or {}
                store.connection.execute(
                    "UPDATE abilities SET name = COALESCE(?, name), kind = COALESCE(?, kind),"
                    " acquired = COALESCE(?, acquired), reviewed = 'corrected' WHERE rowid = ?",
                    (to.get("name"), to.get("kind"), to.get("acquired"), old["rid"]),
                )
                report["corrected"] += 1


def _apply_claims(store: FactStore, entries: list[dict[str, Any]], report: dict[str, Any]) -> None:
    """What a reader says happens in an event line the pass left empty.

    Only `add`: `{"layer": "claims", "page", "line", "subject", "predicate",
    "object"}`, where `line` is the sentence itself. The guards are the
    pass's own: the line must be one the store holds, the predicate's words
    must be the line's in order, and an end is a wiki entity or the line's
    own words.
    """
    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.ingest import claims as claims_pass

    claims_pass.ensure(store)
    for entry in entries:
        if entry["verdict"] in ("correct", "remove"):
            _change_claim(store, entry, report)
            continue
        if entry["verdict"] != "add":
            continue
        line = str(entry.get("line") or "")
        key = (entry["page"], sentence_content_hash(line))
        if store.connection.execute(
            "SELECT 1 FROM meaning WHERE doc_title = ? AND content_hash = ?", key
        ).fetchone() is None:
            report["refused"].append({**entry, "refused": "the line is not one the store holds"})
            continue
        predicate = _SPACE.sub(" ", str(entry.get("predicate") or "")).strip()
        if not claims_pass._words_in_order(predicate, line):
            report["refused"].append({**entry, "refused": "the predicate is not the line's words"})
            continue
        ends = []
        passage = _passage_of(store, *key)
        for name in (entry.get("subject"), entry.get("object")):
            text = str(name or "").strip()
            end = _claim_end(store, text, line, passage) if text else (None, None)
            if isinstance(end, str):
                ends = None
                break
            ends.append(end)
        if ends is None or not ends[0][1]:
            report["refused"].append({**entry, "refused": "an end is neither an entity nor the line's words"})
            continue
        (subject_node, subject_name), (object_node, object_name) = ends
        if store.connection.execute(
            "SELECT 1 FROM claims WHERE doc_title = ? AND content_hash = ? AND predicate = ?"
            " AND COALESCE(subject_name, '') = ? AND COALESCE(object_name, '') = ?",
            (*key, predicate, subject_name or "", object_name or ""),
        ).fetchone():
            report["already"] += 1
            continue
        store.connection.execute(
            "DELETE FROM claims WHERE doc_title = ? AND content_hash = ? AND predicate IS NULL", key
        )
        number = store.connection.execute(
            "SELECT COALESCE(MAX(n), 0) + 1 FROM claims WHERE doc_title = ? AND content_hash = ?", key
        ).fetchone()[0]
        store.connection.execute(
            "INSERT INTO claims (doc_title, content_hash, n, subject_node, subject_name, predicate,"
            " object_node, object_name, none_reason, prompt_version, model, extracted_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, 'reader', NULL)",
            (*key, number, subject_node, subject_name, predicate, object_node, object_name,
             claims_pass.PROMPT_VERSION),
        )
        report["added"] += 1


# A correction that puts a pronoun where a name was has named no one.
_PRONOUNS = frozenset(
    "he she they him her them it his their its himself herself themself themselves itself".split()
)


_REFLEXIVE = frozenset("himself herself themself themselves itself".split())


def _passage_of(store: FactStore, page: str, content_hash: str) -> str:
    """The text of the section a line sits in."""
    from scriptengine.ingest import reader

    row = store.connection.execute(
        "SELECT section_id FROM meaning WHERE doc_title = ? AND content_hash = ?", (page, content_hash)
    ).fetchone()
    found = reader.section_text(store, row[0]) if row else None
    return found[2] if found else ""


def _claim_end(store: FactStore, value: Any, line: str, passage: str = "") -> tuple[int | None, str | None] | str:
    """One end of a claim as a reader gave it: a wiki entity, or the line's
    own words. A string back is the reason it is refused.

    With `passage`, the line's words may have a pointing word worked out
    from the section: "her injuries" given as "Faputa's injuries", "them" as
    "the children". Every word of the end must still be the section's own,
    which is what keeps out a name brought from outside the page.
    """
    from scriptengine.ingest import claims as claims_pass

    text = _SPACE.sub(" ", str(value or "")).strip()
    if not text or text.lower() in ("(nothing)", "none", "null"):
        return (None, None)
    if text.lower() in _PRONOUNS:
        return "a pronoun names no one"
    node = _node(store, text)
    if node:
        return node
    parts = [part for part in claims_pass._AND.split(text) if part.strip()]
    if len(parts) > 1 and any(_node(store, part.strip()) for part in parts):
        return "several names on one side: the store keeps a row for each"
    if not claims_pass._words_in_order(text, line):
        # A possessive of a name the section has ("Faputa's") counts as the name.
        def words(of: str) -> list[str]:
            return [
                claims_pass._stem(re.sub(r"'s$|s'$|'$", "", word) or word)
                for word in claims_pass._WORD.findall(_fold(of))
            ]

        have = set(words(line + " " + passage))
        if not passage or not all(word in have for word in words(text)):
            return "an end is neither an entity nor the line's words"
    return (None, text)


def _change_claim(store: FactStore, entry: dict[str, Any], report: dict[str, Any]) -> None:
    """`correct` or `remove` for one stored claim, named by its line and its
    three fields. A corrected row that would repeat a row the line already
    has is merged into it. A line left with no claim says why."""
    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.ingest import claims as claims_pass

    line = str(entry.get("line") or "")
    key = (entry["page"], sentence_content_hash(line))
    old = (str(entry.get("subject") or ""), str(entry.get("predicate") or ""), str(entry.get("object") or ""))
    where = (" doc_title = ? AND content_hash = ? AND COALESCE(subject_name, '') = ?"
             " AND COALESCE(predicate, '') = ? AND COALESCE(object_name, '') = ?")
    found = store.connection.execute(f"SELECT rowid FROM claims WHERE{where}", (*key, *old)).fetchone()
    if entry["verdict"] == "remove":
        if found is None:
            report["already"] += 1
            return
        store.connection.execute("DELETE FROM claims WHERE rowid = ?", (found[0],))
        if store.connection.execute(
            "SELECT 1 FROM claims WHERE doc_title = ? AND content_hash = ?", key
        ).fetchone() is None:
            store.connection.execute(
                "INSERT INTO claims (doc_title, content_hash, n, none_reason, prompt_version, model)"
                " VALUES (?, ?, 0, 'removed: readers found the line does not say it', ?, 'reader')",
                (*key, claims_pass.PROMPT_VERSION),
            )
        report["removed"] += 1
        return
    to = dict(entry.get("to") or {})
    # "tried to kill herself": the reader's object is the subject, by name.
    for field in ("subject", "object"):
        if str(to.get(field) or "").strip().lower() in _REFLEXIVE:
            to[field] = to.get("subject") or old[0] if field == "object" else old[0]
    # A clause kept as the object ("notes | that Vueko is nowhere in sight")
    # is the line's own words and not wrong; emptying it only loses them. An
    # entity wrongly made the object ("requests | Menae") is emptied.
    if "object" in to and str(to["object"] or "").strip().lower() in ("", "(nothing)", "none", "null"):
        if found is not None and store.connection.execute(
            "SELECT object_node FROM claims WHERE rowid = ?", (found[0],)
        ).fetchone()[0] is None:
            del to["object"]
    predicate = _SPACE.sub(" ", str(to.get("predicate") or old[1])).strip()
    if not claims_pass._words_in_order(predicate, line):
        report["refused"].append({**entry, "refused": "the predicate is not the line's words"})
        return
    ends: list[tuple[int | None, str | None]] = []
    passage = _passage_of(store, *key)
    stored = store.connection.execute(
        "SELECT subject_node, subject_name, object_node, object_name FROM claims WHERE rowid = ?", (found[0],)
    ).fetchone() if found is not None else None
    for field, index in (("subject", 0), ("object", 2)):
        if field not in to and stored is not None:
            # The side the reader left alone stays as the store has it: read
            # again by name, "The Umbra Hand" lost its entity and "them" was
            # refused as a pronoun, and the fix to the OTHER side was thrown
            # away with it (87 of 127 refusals on the readers' pass).
            ends.append((stored[0 if field == "subject" else 2], stored[1 if field == "subject" else 3]))
            continue
        end = _claim_end(store, to[field] if field in to else old[index], line, passage if field in to else "")
        if isinstance(end, str):
            report["refused"].append({**entry, "refused": end})
            return
        ends.append(end)
    (subject_node, subject_name), (object_node, object_name) = ends
    if not subject_name:
        report["refused"].append({**entry, "refused": "a claim needs a subject"})
        return
    # A wiki entity gives way to another entity, or to nothing, never to a
    # phrase: "Umbra Hands" for "the Umbra Hand" and "Shiggy" for "his
    # strategical skills" are the same one, and the phrase would cut the row
    # off from everything else stored about them.
    # A reader who is not the extraction model's own second reading may say
    # the entity is the wrong one and give the line's words instead
    # ("was cast out of her village", stored as The Village of Iruburu).
    reviewer = any(not str(name).startswith("qwen") for name in entry.get("readers") or [])
    if found is not None and not reviewer:
        had = store.connection.execute(
            "SELECT subject_node, object_node FROM claims WHERE rowid = ?", (found[0],)
        ).fetchone()
        for was, now_node, now_name in ((had[0], subject_node, subject_name), (had[1], object_node, object_name)):
            if was is not None and now_node is None and now_name:
                report["refused"].append({**entry, "refused": "an entity would give way to a phrase"})
                return
    new = (subject_name, predicate, object_name or "")
    there = store.connection.execute(f"SELECT rowid FROM claims WHERE{where}", (*key, *new)).fetchone()
    if found is None:
        # Applied on an earlier run when the corrected row is there.
        report["already" if there else "not_found"] += 1
        return
    if new == old:
        report["kept"] += 1
        return
    if there is not None:
        store.connection.execute("DELETE FROM claims WHERE rowid = ?", (found[0],))
        report["merged"] += 1
        return
    store.connection.execute(
        "UPDATE claims SET subject_node = ?, subject_name = ?, predicate = ?, object_node = ?,"
        " object_name = ?, model = 'reader' WHERE rowid = ?",
        (subject_node, subject_name, predicate, object_node, object_name, found[0]),
    )
    report["corrected"] += 1


def _apply_meaning(store: FactStore, entries: list[dict[str, Any]], report: dict[str, Any]) -> None:
    """A line's class, and the names it is about.

    Only `correct`: `{"layer": "meaning", "page", "line", "to": {...}}` with
    `class` (one of the four), `drop` (names to take off) and `add` (names to
    put on: wiki entities only, anything else is passed over and counted).
    """
    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.stores.facts import MEANING_CLASSES

    for entry in entries:
        if entry["verdict"] != "correct":
            continue
        to = entry.get("to") or {}
        key = (entry["page"], sentence_content_hash(str(entry.get("line") or "")))
        rows = store.connection.execute(
            "SELECT rowid, class, participants FROM meaning WHERE doc_title = ? AND content_hash = ?", key
        ).fetchall()
        if not rows:
            report["not_found"] += 1
            continue
        wanted = to.get("class")
        if wanted is not None and wanted not in MEANING_CLASSES:
            report["refused"].append({**entry, "refused": "not one of the classes"})
            continue
        changed = False
        for row in rows:
            try:
                names = [item for item in json.loads(row["participants"] or "[]") if isinstance(item, dict)]
            except ValueError:
                names = []
            before = json.dumps(names, ensure_ascii=False, sort_keys=True)
            added = []
            for name in to.get("add") or []:
                node = _node(store, str(name).strip())
                if node is None:
                    report["passed_over_names"] = report.get("passed_over_names", 0) + 1
                    continue
                added.append(node)
            # A name is taken off only when a wiki entity takes its place.
            # A reading drops "Delvers" because the line says "the Delver",
            # and "Sherumi and Menae" because it names Menae: read against
            # the lines, a drop with nothing put in was wrong more often
            # than right, and cut the line off from its entity.
            dropped = {str(name).strip().lower() for name in (to.get("drop") or [])} if added else set()
            if to.get("drop") and not added:
                report["drops_left"] = report.get("drops_left", 0) + len(to["drop"])
            names = [item for item in names if str(item.get("name") or "").lower() not in dropped]
            for node in added:
                if all(item.get("node") != node[0] for item in names):
                    names.append({"name": node[1], "node": node[0]})
            after = json.dumps(names, ensure_ascii=False, sort_keys=True)
            new_class = wanted or row["class"]
            if after == before and new_class == row["class"]:
                continue
            store.connection.execute(
                "UPDATE meaning SET class = ?, participants = ?,"
                " is_event = CASE WHEN ? = 'event' AND arc_index IS NOT NULL THEN 1 ELSE 0 END"
                " WHERE rowid = ?",
                (new_class, json.dumps(names, ensure_ascii=False), new_class, row["rowid"]),
            )
            changed = True
        report["corrected" if changed else "already"] += 1


def _apply_states(store: FactStore, entries: list[dict[str, Any]], report: dict[str, Any]) -> None:
    """A reader's ruling on one row of the state timeline.

    `{"layer": "states", "page", "line", "who", "dimension", "change",
    "value", "verdict": "keep" | "remove"}`. The timeline is rebuilt from
    claims, so the ruling is not written to the row: it is stored as the
    reviewer's reading of it, and `states --settle` (run after this) lets it
    stand over the model's own readings.
    """
    from datetime import datetime, timezone

    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.ingest import reader, states

    states.ensure(store)
    reader.ensure(store)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for entry in entries:
        if entry["verdict"] not in ("keep", "remove"):
            continue
        content_hash = sentence_content_hash(str(entry.get("line") or ""))
        rows = store.connection.execute(
            "SELECT entity_node, value FROM states WHERE source = 'claims' AND doc_title = ? AND content_hash = ?"
            " AND entity_name = ? COLLATE NOCASE AND dimension = ? AND change = ? AND COALESCE(value, '') = ?",
            (entry["page"], content_hash, entry.get("who") or "", entry.get("dimension") or "",
             entry.get("change") or "", entry.get("value") or ""),
        ).fetchall()
        if not rows:
            report["not_found"] += 1
            continue
        for row in rows:
            key = json.dumps(
                [entry["page"], content_hash, row[0], entry["dimension"], entry["change"], row[1]], ensure_ascii=False,
            )
            before = store.connection.execute(
                "SELECT verdict FROM readings WHERE layer = 'states' AND row_key = ? AND stance = ?",
                (key, reader.REVIEWER),
            ).fetchone()
            if before is not None and before[0] == entry["verdict"]:
                report["already"] += 1
                continue
            store.connection.execute(
                "INSERT OR REPLACE INTO readings (layer, row_key, stance, verdict, to_json, says, why,"
                " prompt_version, model, read_at) VALUES ('states', ?, ?, ?, '{}', '', ?, ?, 'reader', ?)",
                (key, reader.REVIEWER, entry["verdict"], str(entry.get("why") or "")[:300],
                 reader.version_for("states"), stamp),
            )
            report["kept" if entry["verdict"] == "keep" else "removed"] += 1


def _apply_flashback(store: FactStore, entries: list[dict[str, Any]], report: dict[str, Any]) -> None:
    """Whether a line found by a word ("flashback", "ten years ago") tells of
    something earlier than where it is told: `keep` counts it, `remove` does
    not. `{"layer": "flashback", "page", "line", "verdict"}`."""
    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.ingest import flashback

    flashback.ensure(store)
    for entry in entries:
        if entry["verdict"] not in ("keep", "remove"):
            continue
        wanted = 1 if entry["verdict"] == "keep" else 0
        key = (entry["page"], sentence_content_hash(str(entry.get("line") or "")))
        row = store.connection.execute(
            "SELECT checked FROM flashbacks WHERE doc_title = ? AND content_hash = ?", key
        ).fetchone()
        if row is None:
            report["not_found"] += 1
        elif row[0] == wanted:
            report["already"] += 1
        else:
            store.connection.execute(
                "UPDATE flashbacks SET checked = ? WHERE doc_title = ? AND content_hash = ?", (wanted, *key)
            )
            report["kept" if wanted else "removed"] += 1


def apply(paths: SeriesPaths) -> dict[str, Any]:
    """Apply every verdict in the series' ledger to its store. Safe to run
    again: a verdict already in effect is counted as such and changes nothing."""
    entries = load(paths)
    report: dict[str, Any] = {
        "entries": len(entries), "kept": 0, "removed": 0, "corrected": 0, "merged": 0, "added": 0,
        "already": 0, "not_found": 0, "refused": [], "missing_rows": [],
    }
    if not entries:
        return report
    with FactStore(paths.facts_db) as store:
        by_layer = {layer: [e for e in entries if e["layer"] == layer] for layer in LAYERS}
        if by_layer["events"]:
            _apply_events(store, by_layer["events"], report)
            store.connection.commit()
            # A corrected or added row has no place on the time axis yet.
            from scriptengine.ingest import timeaxis

            timeaxis.backfill_event_arc_index(store)
        if by_layer["relations"]:
            _apply_relations(store, by_layer["relations"], report)
        if by_layer["abilities"]:
            _apply_abilities(store, by_layer["abilities"], report)
        if by_layer["claims"]:
            _apply_claims(store, by_layer["claims"], report)
        if by_layer["meaning"]:
            _apply_meaning(store, by_layer["meaning"], report)
        if by_layer["flashback"]:
            _apply_flashback(store, by_layer["flashback"], report)
        if by_layer["states"]:
            _apply_states(store, by_layer["states"], report)
        store.connection.commit()
    return report


def apply_declared_classes(paths: SeriesPaths) -> int:
    """Sections the wiki's overrides declare to hold one class of line.

    `line_classes: {trivia: [Quotes, Lyrics]}`: every line under a heading
    of that title is that class. A quoted line of dialogue was classed four
    ways by the model on Made in Abyss (event 66, standing state 42, trait
    26, trivia 28 in the Quotes sections), and the readers who audited the
    classes and the ones who read the empty event lines both ruled such
    lines are about the work: one rule, declared once, instead of 160
    separate verdicts. Returns the lines changed.
    """
    from scriptengine.config import load_overrides
    from scriptengine.stores.facts import MEANING_CLASSES

    overrides = load_overrides(paths)
    declared = overrides.get("line_classes") or {}
    # Two more ways a wiki marks a line as about the work, found when readers
    # were given the lines whose class was in doubt: 23 of the 25 they changed
    # were a gallery page's captions and a page's opening quote, stored as
    # events. `line_classes_by_page_type: {trivia: [character_image_gallery]}`
    # and `line_classes_by_opening: {trivia: ["“ |"]}` (the words a quote
    # template's line starts with).
    by_type = overrides.get("line_classes_by_page_type") or {}
    by_opening = overrides.get("line_classes_by_opening") or {}
    changed = 0
    set_class = ("UPDATE meaning SET class = ?, is_event = CASE WHEN ? = 'event' AND arc_index IS NOT NULL"
                 " THEN 1 ELSE 0 END WHERE class != ? AND ")
    with FactStore(paths.facts_db) as store:
        tables = {row[0] for row in store.connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if "meaning" not in tables:
            return 0
        for wanted in {*declared, *by_type, *by_opening}:
            if wanted not in MEANING_CLASSES:
                raise ValueError(f"line_classes: {wanted!r} is not one of {MEANING_CLASSES}")
        for wanted, titles in declared.items():
            for title in titles or []:
                # The heading itself, and what sits under it ("Lyrics / English").
                changed += store.connection.execute(
                    set_class + "section_id IN (SELECT id FROM sections WHERE title = ? COLLATE NOCASE"
                    " OR breadcrumb LIKE ? OR breadcrumb LIKE ?)",
                    (wanted, wanted, wanted, str(title), f"{title} / %", f"% / {title} / %"),
                ).rowcount
        for wanted, page_types in by_type.items():
            for page_type in page_types or []:
                changed += store.connection.execute(
                    set_class + "doc_title IN (SELECT title FROM documents WHERE page_type = ?)",
                    (wanted, wanted, wanted, str(page_type)),
                ).rowcount
        if by_opening:
            from scriptengine.ingest import reader

            sentences: dict[int, list[str]] = {}
            for row in store.connection.execute(
                "SELECT rowid AS rid, section_id, sentence_ordinal, class FROM meaning"
            ).fetchall():
                if row["section_id"] not in sentences:
                    found = reader.section_text(store, row["section_id"])
                    sentences[row["section_id"]] = reader._sentences(found[2]) if found else []
                held = sentences[row["section_id"]]
                if row["sentence_ordinal"] >= len(held):
                    continue
                line = held[row["sentence_ordinal"]].lstrip()
                # A page's lead often runs the opening quote and the first
                # sentence of the article into one line ("“ | ... | ” / —Reg
                # / Nishagora is a member of..."): that line is the article's,
                # and only a line that is the quote alone takes the class.
                parts = [part.strip() for part in line.split(" / ")]
                credit = next((at for at, part in enumerate(parts) if part.startswith("—")), None)
                if credit is not None and any(len(part.split()) >= 4 for part in parts[credit + 1:]):
                    continue
                for wanted, openings in by_opening.items():
                    if row["class"] != wanted and any(line.startswith(str(opening)) for opening in openings or []):
                        store.connection.execute(
                            "UPDATE meaning SET class = ?, is_event = CASE WHEN ? = 'event' AND arc_index IS NOT NULL"
                            " THEN 1 ELSE 0 END WHERE rowid = ?", (wanted, wanted, row["rid"]),
                        )
                        changed += 1
        store.connection.commit()
    return changed


def reviewed_counts(store: FactStore) -> dict[str, dict[str, int]]:
    """Per table: rows a reader has ruled on, by ruling, and rows nobody has."""
    out: dict[str, dict[str, int]] = {}
    for table in REVIEWED_TABLES:
        columns = {row[1] for row in store.connection.execute(f"PRAGMA table_info({table})")}
        if not columns:
            continue
        if "reviewed" not in columns:
            total = store.connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            out[table] = {"unread": int(total)}
            continue
        out[table] = {
            (row[0] or "unread"): int(row[1])
            for row in store.connection.execute(f"SELECT reviewed, COUNT(*) FROM {table} GROUP BY reviewed")
        }
    return out
