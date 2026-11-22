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
LAYERS = ("events", "relations", "abilities")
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
    for entry in entries:
        verdict = entry["verdict"]
        if verdict == "add":
            row = _event_fields(store, entry["page"], entry, verbs)
            if isinstance(row, str):
                report["refused"].append({**entry, "refused": row})
                continue
            if _event_rows(store, {**entry, "subject": row["subject_name"], "object": row["object_name"]}):
                store.connection.execute(
                    "UPDATE events SET reviewed = COALESCE(reviewed, 'kept') WHERE doc_title = ? COLLATE NOCASE"
                    " AND verb = ? AND subject_node = ? AND object_node = ? AND quote = ?",
                    (entry["page"], row["verb"], row["subject_node"], row["object_node"], row["quote"]),
                )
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
        store.connection.commit()
    return report


def reviewed_counts(store: FactStore) -> dict[str, dict[str, int]]:
    """Per table: rows a reader has ruled on, by ruling, and rows nobody has."""
    out: dict[str, dict[str, int]] = {}
    for table in LAYERS:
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
