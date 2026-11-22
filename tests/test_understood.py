"""What the reading passes stored, as the qa bundle carries it. No model."""

from __future__ import annotations

import json

import pytest

from scriptengine.api import context
from scriptengine.index.chunker import sentence_content_hash, split_sentences
from scriptengine.ingest import claims
from scriptengine.stores.facts import FactStore

TEXT = ("Faputa attacks Reg in the village. Later Reg loses his arm to the beast."
        " Reg gives Faputa the old compass.")


@pytest.fixture()
def store(tmp_path):
    held = FactStore(tmp_path / "facts.db")
    held.initialise()
    page = held.add_document(title="Reg", url="", page_type="character", infobox_template="Character",
                             lead="", word_count=20, revid=1, fetched_at="")
    held.add_section(document_id=page, title="History", breadcrumb="History", level=2, ordinal=0,
                     text=TEXT, word_count=20)
    section_id = held.connection.execute("SELECT id FROM sections").fetchone()[0]
    nodes = {"Reg": held.add_node("Reg", "character", page)}
    other = held.add_document(title="Faputa", url="", page_type="character", infobox_template="Character",
                              lead="", word_count=1, revid=1, fetched_at="")
    nodes["Faputa"] = held.add_node("Faputa", "character", other)
    # Another page that lists "Reg" as an alias, with a lower claim on the
    # name than Reg's own node: the lookup must still land on Reg.
    held.connection.execute("INSERT INTO aliases (node_id, alias) VALUES (?, 'reg')", (nodes["Faputa"],))
    held.ensure_events()
    held.connection.execute("ALTER TABLE events ADD COLUMN reviewed TEXT") if "reviewed" not in {
        row[1] for row in held.connection.execute("PRAGMA table_info(events)")} else None
    for subject, verb, target, quote, mark, order in (
        ("Faputa", "fought", "Reg", "Faputa attacks Reg in the village", "kept", 2),
        ("Reg", "met", "Faputa", "Reg gives Faputa the old compass", None, 3),
    ):
        held.connection.execute(
            "INSERT INTO events (subject_node, subject_name, object_node, object_name, verb, arc_key,"
            " section_id, quote, temporal, time_rank, arc_index, doc_title, section_ordinal, passage,"
            " prompt_version, reviewed) VALUES (?, ?, ?, ?, ?, 'Reg', ?, ?, 0, 0.0, ?, 'Reg', 0, '', 'p1', ?)",
            (nodes[subject], subject, nodes[target], target, verb, section_id, quote, order, mark),
        )
    held.ensure_meaning()
    claims.ensure(held)
    for ordinal, sentence in enumerate(split_sentences(TEXT)):
        held.connection.execute(
            "INSERT INTO meaning (section_id, sentence_ordinal, content_hash, class, doc_title, section_ordinal)"
            " VALUES (?, ?, ?, 'event', 'Reg', 0)", (section_id, ordinal, sentence_content_hash(sentence)))
    rows = (
        (0, "Faputa", "attacks", "Reg", nodes["Faputa"], nodes["Reg"]),
        (1, "Reg", "loses", "his arm", nodes["Reg"], None),
        (2, "Reg", "gives", "Faputa", nodes["Reg"], nodes["Faputa"]),
    )
    sentences = list(split_sentences(TEXT))
    for ordinal, subject, predicate, target, subject_node, object_node in rows:
        held.connection.execute(
            "INSERT INTO claims (doc_title, content_hash, n, subject_node, subject_name, predicate, object_node,"
            " object_name, prompt_version) VALUES ('Reg', ?, 1, ?, ?, ?, ?, ?, ?)",
            (sentence_content_hash(sentences[ordinal]), subject_node, subject, predicate, object_node, target,
             claims.PROMPT_VERSION))
    held.commit()
    yield held
    held.close()


def test_only_events_a_reader_ruled_on_are_served(store):
    served = context.understood_for(store, "Reg", "What did Faputa do to Reg?")
    assert [(e["subject"], e["verb"], e["object"]) for e in served["events"]] == [("Faputa", "fought", "Reg")]


def test_claims_come_with_their_sentence_in_story_order(store):
    served = context.understood_for(store, "Reg", "How did Reg lose his arm to the beast?")
    assert [line["line"] for line in served["claims"]] == list(split_sentences(TEXT))
    assert served["claims"][1]["happens"] == [{"subject": "Reg", "predicate": "loses", "object": "his arm"}]


def test_the_row_asked_about_survives_a_small_allowance(store):
    # Cut by allowance after sorting into story order, the first lines of the
    # story stayed and the one the question was about went.
    served = context.understood_for(store, "Reg", "Reg gives Faputa the old compass.", token_budget=30)
    assert [line["happens"][0]["predicate"] for line in served["claims"]] == ["gives"]


def test_an_unknown_name_serves_nothing(store):
    assert context.understood_for(store, "No One", "anything") == {}


def test_the_prompt_carries_the_rows(store):
    bundle = {"subject": "q", "mode": "qa",
              "understood": context.understood_for(store, "Reg", "What did Faputa do to Reg?")}
    text = context.render_prompt(bundle, rules=False)
    assert '- Faputa fought Reg: "Faputa attacks Reg in the village" (Reg)' in text
    assert "Reg | loses | his arm" in text
    json.dumps(bundle)   # the bundle stays plain data
