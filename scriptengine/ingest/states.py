"""A state timeline: what changed for whom, and when.

`claims` holds what each line says happened, in the line's own words. A
script, and any question of the kind "is she alive at that point", "where
are they during this arc", "who holds it then", needs the changes that last:
someone dies, turns into something, comes to hold a thing, joins or leaves a
group, enters or leaves a place. This table is those, one row a change, each
tied to the line that states it and to that line's place on the time axis.

Rows come from two sources:

- **events** a reader has ruled on (`reviewed`): `killed` is the object's
  death, `arrived` and `departed` are the subject's place, `sealed` the
  object's confinement. These are checked rows already and enter as such.
- **claims** whose predicate uses one of a short list of change verbs. The
  list is a net, not a judge: "become friends" and "decides to join" are
  caught by it too. So these rows enter unchecked, and `read-check --layer
  states` reads each against its section twice, with opposed tasks, like any
  other layer; `settle` then keeps the confirmed, applies the corrected and
  drops the rest. Only checked rows are served.

The verbs are English and name no series. The five dimensions:

    life     dead | alive
    form     what the entity became
    holds    a thing gained or lost
    belongs  a group or a person joined or left
    place    a place entered or left
"""

from __future__ import annotations

import re
from typing import Any

from scriptengine.stores.facts import FactStore

VERSION = "states-2026-11-22.1"
DIMENSIONS = ("life", "form", "holds", "belongs", "place")

DDL = (
    "CREATE TABLE IF NOT EXISTS states ("
    " entity_node INTEGER NOT NULL, entity_name TEXT NOT NULL, dimension TEXT NOT NULL,"
    " change TEXT NOT NULL, value TEXT, value_node INTEGER, source TEXT NOT NULL,"
    " doc_title TEXT NOT NULL, content_hash TEXT, quote TEXT, predicate TEXT,"
    " chapter TEXT, arc_index INTEGER, time_rank REAL, checked INTEGER, version TEXT,"
    " PRIMARY KEY (entity_node, dimension, change, value, doc_title, content_hash, quote))"
)

# predicate pattern -> (dimension, change, who changes: the subject or the object)
_NET: tuple[tuple[re.Pattern[str], str, str, str], ...] = tuple(
    (re.compile(rf"\b(?:{pattern})\b", re.IGNORECASE), dimension, change, who)
    for pattern, dimension, change, who in (
        (r"dies|died|passes away|passed away|perish(?:es|ed)?|is killed|was killed|are killed|were killed|"
         r"gets killed|got killed", "life", "dies", "subject"),
        (r"kills|killed|slays|slew|murders|murdered", "life", "dies", "object"),
        (r"is revived|was revived|revives|comes back to life|came back to life|is resurrected|was resurrected",
         "life", "lives again", "subject"),
        (r"turns? into|turned into|is turned into|was turned into|transforms? into|transformed into|"
         r"is transformed into|was transformed into|becomes?|became", "form", "becomes", "subject"),
        (r"receives?|received|is given|was given|are given|were given|obtains?|obtained|acquires?|acquired|"
         r"inherits?|inherited|picks up|picked up", "holds", "gains", "subject"),
        (r"loses|lost", "holds", "loses", "subject"),
        (r"joins?|joined|is recruited|was recruited", "belongs", "joins", "subject"),
        # "departs for", "leaves for", "escapes into" name where someone is
        # going, not what they leave: netted as leaving, 30 of 44 corrected
        # rows on Made in Abyss were this one turn of phrase put right.
        (r"arrives? (?:at|in)|arrived (?:at|in)|enters?|entered|reach(?:es|ed)?|descends? (?:to|into)|"
         r"descended (?:to|into)|returns? to|returned to|"
         r"(?:departs?|departed|departing|leaves?|left|leaving|escapes?|escaped) (?:for|to|into)\b",
         "place", "enters", "subject"),
        (r"leaves|left|departs?(?: from)?|departed(?: from)?|escapes?(?: from)?|escaped(?: from)?",
         "place", "leaves", "subject"),
    )
)
_CHANGES = {
    "form": ("becomes",), "holds": ("gains", "loses"),
    "belongs": ("joins", "leaves"), "place": ("enters", "leaves"),
}
# What an entered or left thing must be for the row to be about a place.
_PLACE_TYPES = frozenset({"location", "layer", "place"})

# event verb -> (dimension, change, who changes, value)
_FROM_EVENTS = {
    "killed": ("life", "dies", "object", "dead"),
    "arrived": ("place", "enters", "subject", None),
    "departed": ("place", "leaves", "subject", None),
    "sealed": ("form", "is sealed", "object", "sealed"),
}


def ensure(store: FactStore) -> None:
    store.connection.execute(DDL)
    store.connection.commit()


# Turns of phrase that use a change verb and change nothing lasting. "finds"
# was netted as gaining at first: of 183 rows a reading threw out, most were
# "finds Nanachi", "finds herself in", and a blind audit of the rows that
# stayed still found "found safety inside a cave" stored as a thing gained.
_NOT_A_CHANGE = re.compile(
    r"\b(?:finds? out|found out|los(?:es?|t|ing) (?:(?:their|his|her|its|our|my) )?(?:way|consciousness|sight|"
    r"balance|temper|patience|track|interest|focus|control|hope)|"
    r"joins? (?:in|the (?:fight|battle|fray|conversation|search|chase|hunt|attack))|joined (?:in|the (?:fight|battle|"
    r"fray|conversation|search|chase|hunt|attack))|becomes? (?:very |quite |more |so |too )?(?:angry|sad|happy|"
    r"worried|afraid|upset|excited|confused|curious|interested|aware|friends|close|clear|apparent|obvious))\b",
    re.IGNORECASE,
)


def net(predicate: str) -> tuple[str, str, str] | None:
    """(dimension, change, who) for a predicate the net catches."""
    if _NOT_A_CHANGE.search(predicate or ""):
        return None
    for pattern, dimension, change, who in _NET:
        if pattern.search(predicate or ""):
            return dimension, change, who
    return None


def _page_types(store: FactStore) -> dict[int, str]:
    return {
        row[0]: (row[1] or "")
        for row in store.connection.execute(
            "SELECT n.id, d.page_type FROM nodes n JOIN documents d ON d.id = n.document_id"
        )
    }


def build(store: FactStore) -> dict[str, int]:
    """Rebuild the table from events and claims. Checked marks on claim rows
    that are derived again unchanged are kept; everything else is replaced."""
    ensure(store)
    connection = store.connection
    kept = {
        tuple(row) for row in connection.execute(
            "SELECT entity_node, dimension, change, value, doc_title, content_hash FROM states"
            " WHERE source = 'claims' AND checked = 1"
        )
    }
    connection.execute("DELETE FROM states")
    report = {"from_events": 0, "from_claims": 0, "claims_already_checked": 0}
    tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    types = _page_types(store)

    def add(*values: Any) -> bool:
        before = connection.total_changes
        connection.execute(
            "INSERT OR IGNORE INTO states (entity_node, entity_name, dimension, change, value, value_node,"
            " source, doc_title, content_hash, quote, predicate, chapter, arc_index, time_rank, checked, version)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (*values, VERSION),
        )
        return connection.total_changes > before

    if "events" in tables and "reviewed" in {row[1] for row in connection.execute("PRAGMA table_info(events)")}:
        for row in connection.execute(
            "SELECT subject_node, subject_name, object_node, object_name, verb, quote, doc_title,"
            " arc_index, time_rank FROM events WHERE reviewed IS NOT NULL"
        ).fetchall():
            rule = _FROM_EVENTS.get(row["verb"])
            if rule is None:
                continue
            dimension, change, who, value = rule
            node, name = (
                (row["subject_node"], row["subject_name"]) if who == "subject"
                else (row["object_node"], row["object_name"])
            )
            if node is None or not name:
                continue
            value_node = None
            if value is None:   # a place: the event's object
                if row["object_node"] is None or row["object_node"] == row["subject_node"]:
                    continue
                value, value_node = row["object_name"], row["object_node"]
            report["from_events"] += add(
                node, name, dimension, change, value, value_node, "events", row["doc_title"], "",
                row["quote"], row["verb"], None, row["arc_index"], row["time_rank"], 1,
            )
    if "claims" in tables and "meaning" in tables:
        for row in connection.execute(
            "SELECT c.doc_title, c.content_hash, c.subject_node, c.subject_name, c.predicate, c.object_node,"
            " c.object_name, m.chapter AS chapter, m.arc_index AS arc_index FROM claims c"
            " LEFT JOIN meaning m ON m.doc_title = c.doc_title AND m.content_hash = c.content_hash"
            " WHERE c.predicate IS NOT NULL GROUP BY c.doc_title, c.content_hash, c.n"
        ).fetchall():
            caught = net(row["predicate"])
            if caught is None:
                continue
            dimension, change, who = caught
            if who == "subject":
                node, name = row["subject_node"], row["subject_name"]
                value, value_node = row["object_name"], row["object_node"]
            else:
                node, name = row["object_node"], row["object_name"]
                value, value_node = "dead", None
            if node is None or not name:
                continue
            if dimension == "life":
                value, value_node = ("alive" if change == "lives again" else "dead"), None
            elif not value:
                continue   # a change with nothing it changes to
            if dimension == "place" and types.get(value_node, "") not in _PLACE_TYPES:
                # "Leaves" with a person after it is not kept as leaving their
                # company: 22 such rows passed both readings and most said
                # only that someone walked off ("he leaves them and invites
                # them back", "leaving the doll Riko made").
                continue
            if dimension == "belongs" and value_node is None:
                continue
            mark = 1 if (node, dimension, change, value, row["doc_title"], row["content_hash"]) in kept else None
            if add(node, name, dimension, change, value, value_node, "claims", row["doc_title"],
                   row["content_hash"], "", row["predicate"], row["chapter"], row["arc_index"], None, mark):
                report["from_claims"] += 1
                report["claims_already_checked"] += mark == 1
    connection.commit()
    return report


def settle(store: FactStore) -> dict[str, int]:
    """Bring the two readings to the claim rows: confirmed rows are marked
    checked, corrected rows take the reader's value, removed rows go. A row
    still split or unread stays unchecked and is not served."""
    import json

    from scriptengine.ingest import reader

    ensure(store)
    report = {"confirmed": 0, "corrected": 0, "removed": 0, "open": 0}
    have = reader.stored(store, "states")
    for row in reader.load_rows(store, "states"):
        readings = have.get(row.key, {})
        result = reader.outcome(readings)
        doc_title, content_hash, node, dimension, change, value = json.loads(row.key)
        where = (" entity_node = ? AND dimension = ? AND change = ? AND COALESCE(value, '') = ?"
                 " AND doc_title = ? AND content_hash = ? AND source = 'claims'")
        key = (node, dimension, change, value or "", doc_title, content_hash)
        if result == "confirmed":
            store.connection.execute(f"UPDATE states SET checked = 1 WHERE{where}", key)
            report["confirmed"] += 1
        elif result == "removed":
            store.connection.execute(f"DELETE FROM states WHERE{where}", key)
            report["removed"] += 1
        elif result == "corrected":
            final = readings.get(reader.REVIEWER) or readings.get("J") or (
                readings["K"] if readings["K"]["verdict"] != "keep" else readings["R"]
            )
            new_value = str(final["to"].get("value") or "").strip()
            # A reading that names someone else as the one who changed is
            # saying the row is not this entity's: "Bondrewd had turned
            # Prushka into a Cartridge" came back as who: Prushka, value:
            # Cartridge, and taking the value alone would have made a
            # Cartridge of Bondrewd. The row goes; the right one is the
            # other entity's own row, if the net caught it.
            if any(name in final["to"] for name in ("who", "subject", "entity")):
                store.connection.execute(f"DELETE FROM states WHERE{where}", key)
                report["removed"] += 1
                continue
            # "departed into The Abyss" was netted as leaving it, and the
            # reader's fix arrives as the value "enters The Abyss": the
            # change word is taken out of the value and into the change.
            new_change = change
            for word in _CHANGES.get(dimension, ()):
                if new_value.lower().startswith(word + " "):
                    new_change, new_value = word, new_value[len(word) + 1:].strip()
                    break
            # A value that opens with another kind of change's word ("becomes
            # gains the ability to...", "becomes joins Belaf") is a reading
            # saying the row is the wrong kind of change. It cannot be
            # re-filed under this key, so it goes.
            if any(
                new_value.lower().startswith(word + " ")
                for other, words in _CHANGES.items() if other != dimension for word in words
            ):
                new_value = ""
            if not new_value or dimension == "life":
                store.connection.execute(f"DELETE FROM states WHERE{where}", key)
                report["removed"] += 1
                continue
            found = store.connection.execute(
                "SELECT id FROM nodes WHERE name = ? COLLATE NOCASE AND is_resolved = 1", (new_value,)
            ).fetchone()
            store.connection.execute(
                f"UPDATE OR REPLACE states SET change = ?, value = ?, value_node = ?, checked = 1 WHERE{where}",
                (new_change, new_value, found[0] if found else None, *key),
            )
            report["corrected"] += 1
        else:
            report["open"] += 1
    store.connection.commit()
    return report


def timeline(store: FactStore, name: str, checked_only: bool = True) -> list[dict[str, Any]]:
    """An entity's changes in story order; rows with no place on the axis last."""
    ensure(store)
    node = store.connection.execute(
        "SELECT id FROM (SELECT n.id AS id, 0 AS via FROM nodes n WHERE n.name = ? COLLATE NOCASE"
        " UNION ALL SELECT a.node_id, 1 FROM aliases a WHERE a.alias = ? COLLATE NOCASE)"
        " ORDER BY via LIMIT 1", (name, name),
    ).fetchone()
    if node is None:
        return []
    rows = store.connection.execute(
        "SELECT * FROM states WHERE entity_node = ?" + (" AND checked = 1" if checked_only else "")
        + " ORDER BY (arc_index IS NULL), arc_index, COALESCE(time_rank, 0), dimension", (node[0],),
    ).fetchall()
    # A change told in a flashback is placed where it happened, not where the
    # story tells it: Nanachi's transformation cites Chapter 23 and stood
    # after the meeting with Riko in Chapter 20.
    from scriptengine.ingest import flashback

    placed: list[dict[str, Any]] = []
    for row in rows:
        row = dict(row)
        earlier = flashback.of_line(store, row["doc_title"], row["content_hash"])
        if earlier is not None:
            row["told_arc"] = row["arc_index"]
            row["happened_before"] = earlier["before_arc"]
            if earlier["before_arc"] is not None:
                row["arc_index"] = earlier["before_arc"]
                row["time_rank"] = -1
        placed.append(row)
    # The same change told on a page with no chronology of its own (an
    # episode's synopsis, a place's page) is the same event: it goes where
    # the telling that the wiki's layout dates has put it.
    dated = {}
    for row in placed:
        if row.get("happened_before") is not None:
            key = (row["dimension"], row["change"], (row["value"] or "").lower())
            dated[key] = min(dated.get(key, row["happened_before"]), row["happened_before"])
    for row in placed:
        bound = dated.get((row["dimension"], row["change"], (row["value"] or "").lower()))
        if bound is not None and "told_arc" not in row and (row["arc_index"] is None or row["arc_index"] >= bound):
            row["told_arc"], row["happened_before"] = row["arc_index"], bound
            row["arc_index"], row["time_rank"] = bound, -1
    placed.sort(key=lambda row: (
        row["arc_index"] is None, row["arc_index"] or 0, row.get("time_rank") or 0, row["dimension"],
    ))
    rows = placed
    # One entry a change at a point in the story, however many pages tell it.
    merged: dict[tuple[Any, ...], dict[str, Any]] = {}
    for row in rows:
        key = (row["arc_index"], "told_arc" in row, row["dimension"], row["change"], (row["value"] or "").lower())
        held = merged.get(key)
        if held is None:
            held = merged[key] = {**dict(row), "told_on": []}
        if row["doc_title"] not in held["told_on"]:
            held["told_on"].append(row["doc_title"])
        held["chapter"] = held["chapter"] or row["chapter"]
        held["checked"] = held["checked"] or row["checked"]
    return list(merged.values())


def coverage(store: FactStore) -> dict[str, Any]:
    ensure(store)
    out: dict[str, Any] = {"rows": 0, "checked": 0, "placed": 0, "by_dimension": {}}
    for row in store.connection.execute(
        "SELECT dimension, COUNT(*) AS rows, SUM(checked = 1) AS checked, SUM(arc_index IS NOT NULL) AS placed"
        " FROM states GROUP BY dimension"
    ):
        out["by_dimension"][row["dimension"]] = {"rows": row["rows"], "checked": row["checked"] or 0}
        out["rows"] += row["rows"]
        out["checked"] += row["checked"] or 0
        out["placed"] += row["placed"] or 0
    return out
