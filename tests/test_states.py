"""The state timeline's net and its build. No model."""

from __future__ import annotations

import pytest

from scriptengine.index.chunker import sentence_content_hash
from scriptengine.ingest import claims, states
from scriptengine.stores.facts import FactStore


def test_the_net_names_the_dimension_and_who_changes():
    assert states.net("was turned into") == ("form", "becomes", "subject")
    assert states.net("is killed by") == ("life", "dies", "subject")
    assert states.net("kills") == ("life", "dies", "object")
    assert states.net("loses") == ("holds", "loses", "subject")
    assert states.net("arrives at") == ("place", "enters", "subject")
    assert states.net("looks at") is None


@pytest.fixture()
def store(tmp_path):
    held = FactStore(tmp_path / "facts.db")
    held.initialise()
    nodes = {}
    for name, kind in (("Reg", "character"), ("Mitty", "character"), ("Ido Front", "location")):
        page = held.add_document(title=name, url="", page_type=kind, infobox_template="X", lead="",
                                 word_count=1, revid=1, fetched_at="")
        nodes[name] = held.add_node(name, kind, page)
    held.add_section(document_id=1, title="History", breadcrumb="History", level=2, ordinal=0, text="x", word_count=1)
    section_id = held.connection.execute("SELECT id FROM sections").fetchone()[0]
    held.ensure_events()
    if "reviewed" not in {row[1] for row in held.connection.execute("PRAGMA table_info(events)")}:
        held.connection.execute("ALTER TABLE events ADD COLUMN reviewed TEXT")
    for subject, verb, target, quote, mark in (
        ("Reg", "killed", "Mitty", "Mitty is destroyed", "kept"),
        ("Reg", "arrived", "Ido Front", "Reg reaches Ido Front", "kept"),
        ("Reg", "killed", "Reg", "an unreviewed row", None),
    ):
        held.connection.execute(
            "INSERT INTO events (subject_node, subject_name, object_node, object_name, verb, arc_key, section_id,"
            " quote, temporal, time_rank, arc_index, doc_title, section_ordinal, passage, prompt_version, reviewed)"
            " VALUES (?, ?, ?, ?, ?, 'Reg', ?, ?, 0, 0.0, 24, 'Reg', 0, '', 'p1', ?)",
            (nodes[subject], subject, nodes[target], target, verb, section_id, quote, mark))
    held.ensure_meaning()
    claims.ensure(held)
    for n, (line, subject, predicate, target, target_node) in enumerate((
        ("Mitty was turned into a Narehate.", "Mitty", "was turned into", "a Narehate", None),
        ("Reg enters Ido Front.", "Reg", "enters", "Ido Front", nodes["Ido Front"]),
        ("Reg enters the fray.", "Reg", "enters", "the fray", None),
        ("Reg looks at Mitty.", "Reg", "looks at", "Mitty", nodes["Mitty"]),
    )):
        digest = sentence_content_hash(line)
        held.connection.execute(
            "INSERT INTO meaning (section_id, sentence_ordinal, content_hash, class, doc_title, section_ordinal,"
            " chapter, arc_index, is_event) VALUES (?, ?, ?, 'event', 'Reg', 0, '23', 23, 1)", (section_id, n, digest))
        held.connection.execute(
            "INSERT INTO claims (doc_title, content_hash, n, subject_node, subject_name, predicate, object_node,"
            " object_name, prompt_version) VALUES ('Reg', ?, 1, ?, ?, ?, ?, ?, 'p')",
            (digest, nodes[subject], subject, predicate, target_node, target))
    held.commit()
    yield held
    held.close()


def test_reviewed_events_enter_checked_and_claims_unchecked(store):
    report = states.build(store)
    assert report == {"from_events": 2, "from_claims": 2, "claims_already_checked": 0}
    rows = {(r["entity_name"], r["dimension"], r["change"], r["value"], r["source"], r["checked"])
            for r in store.connection.execute("SELECT * FROM states")}
    assert rows == {
        ("Mitty", "life", "dies", "dead", "events", 1),
        ("Reg", "place", "enters", "Ido Front", "events", 1),
        ("Mitty", "form", "becomes", "a Narehate", "claims", None),
        # "enters the fray" is no place and is not kept; "looks at" is not in the net.
        ("Reg", "place", "enters", "Ido Front", "claims", None),
    }


def test_the_timeline_is_in_story_order_and_shows_checked_rows(store):
    states.build(store)
    assert [(r["dimension"], r["change"]) for r in states.timeline(store, "Mitty")] == [("life", "dies")]
    both = states.timeline(store, "Mitty", checked_only=False)
    assert [(r["arc_index"], r["dimension"]) for r in both] == [(23, "form"), (24, "life")]


def test_a_checked_claim_row_keeps_its_mark_across_a_rebuild(store):
    states.build(store)
    store.connection.execute("UPDATE states SET checked = 1 WHERE source = 'claims' AND dimension = 'form'")
    store.connection.commit()
    assert states.build(store)["claims_already_checked"] == 1


def test_a_smaller_batch_holds_for_every_section(store):
    # The rows-per-request override was lost after the first section: the
    # loop reused its name for the rows of a batch.
    from scriptengine.ingest import reader

    states.build(store)
    rows = reader.load_rows(store, "states")
    assert rows
    units = reader.build_units(store, rows + rows, "states", 1)
    assert all(len(unit.rows) == 1 for unit in units)
