"""The verdict ledger: a reader's rulings, re-applied by content after any run.

No model. A store is built by hand, rows are put in as an extraction would
put them, and the ledger is applied to them.
"""

from __future__ import annotations

import json

import pytest

from scriptengine import ledger
from scriptengine.config import SeriesPaths
from scriptengine.stores.facts import FactStore

TEXT = ("Belaf passes away after telling Faputa to move forward. Faputa attacks Reg in the village."
        " Later Reg arrives at the village with Faputa.")


@pytest.fixture()
def paths(tmp_path):
    root = tmp_path / "x"
    root.mkdir()
    store = FactStore(root / "facts.db")
    store.initialise()
    page = store.add_document(title="Belaf", url="", page_type="character", infobox_template="Character",
                              lead="", word_count=20, revid=1, fetched_at="")
    store.add_section(document_id=page, title="History", breadcrumb="Belaf/History", level=2, ordinal=0,
                      text=TEXT, word_count=24)
    nodes = {}
    for name in ("Belaf", "Faputa", "Reg"):
        doc = page if name == "Belaf" else store.add_document(
            title=name, url="", page_type="character", infobox_template="Character", lead="", word_count=1,
            revid=1, fetched_at="")
        nodes[name] = store.add_node(name, "character", doc)
    store.ensure_events()
    section_id = store.connection.execute("SELECT id FROM sections").fetchone()[0]
    for subject, verb, target, quote in (
        ("Faputa", "killed", "Belaf", "Belaf passes away"),
        ("Faputa", "fought", "Reg", "Faputa attacks Reg in the village"),
    ):
        store.connection.execute(
            "INSERT INTO events (subject_node, subject_name, object_node, object_name, verb, arc_key,"
            " section_id, quote, temporal, time_rank, doc_title, section_ordinal, passage, prompt_version)"
            " VALUES (?, ?, ?, ?, ?, 'Belaf', ?, ?, 0, 0.0, 'Belaf', 0, '', 'p1')",
            (nodes[subject], subject, nodes[target], target, verb, section_id, quote),
        )
    store.ensure_relations()
    store.connection.execute(
        "INSERT INTO relations (character, other, relation, era, section, quote, prompt_version)"
        " VALUES ('Belaf', 'Faputa', 'creator', '', 'History', 'Belaf passes away after telling Faputa to move forward', 'p1')"
    )
    store.commit()
    store.close()
    return SeriesPaths(name="x", root=root)


def _write(paths, *entries):
    ledger.ledger_path(paths).write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")


def _events(paths):
    with FactStore(paths.facts_db) as store:
        return [(r["subject_name"], r["verb"], r["object_name"], r["reviewed"])
                for r in store.connection.execute("SELECT * FROM events ORDER BY verb, subject_name")]


REMOVE = {"layer": "events", "page": "Belaf", "subject": "Faputa", "verb": "killed", "object": "Belaf",
          "quote": "Belaf passes away", "verdict": "remove", "why": "the quote names no killer"}
KEEP = {"layer": "events", "page": "Belaf", "subject": "Faputa", "verb": "fought", "object": "Reg",
        "quote": "Faputa attacks Reg in the village", "verdict": "keep"}


def test_a_verdict_finds_its_row_by_what_it_says(paths):
    _write(paths, REMOVE, KEEP)
    report = ledger.apply(paths)
    assert (report["removed"], report["kept"]) == (1, 1)
    assert _events(paths) == [("Faputa", "fought", "Reg", "kept")]


def test_applying_twice_changes_nothing_more(paths):
    _write(paths, REMOVE, KEEP)
    ledger.apply(paths)
    again = ledger.apply(paths)
    assert (again["removed"], again["already"], again["kept"]) == (0, 1, 1)
    assert again["missing_rows"] == []


def test_a_removed_row_stays_removed_when_a_run_writes_it_again(paths):
    """The reason the ledger exists: `save_events` rewrites a page's rows."""
    _write(paths, REMOVE)
    ledger.apply(paths)
    with FactStore(paths.facts_db) as store:
        ids = {r["name"]: r["id"] for r in store.connection.execute("SELECT id, name FROM nodes")}
        section_id = store.connection.execute("SELECT id FROM sections").fetchone()[0]
        store.connection.execute(
            "INSERT INTO events (subject_node, subject_name, object_node, object_name, verb, arc_key,"
            " section_id, quote, temporal, time_rank, doc_title, section_ordinal, passage, prompt_version)"
            " VALUES (?, 'Faputa', ?, 'Belaf', 'killed', 'Belaf', ?, 'Belaf passes away', 0, 0.0, 'Belaf', 0, '', 'p2')",
            (ids["Faputa"], ids["Belaf"], section_id),
        )
        store.commit()
    assert ledger.apply(paths)["removed"] == 1
    assert ("Faputa", "killed", "Belaf", None) not in _events(paths)


def test_a_correction_goes_through_the_guards(paths):
    good = {**KEEP, "verdict": "correct", "to": {"verb": "arrived", "subject": "Reg", "object": "Faputa",
                                                 "quote": "Reg arrives at the village with Faputa"}}
    _write(paths, good)
    assert ledger.apply(paths)["corrected"] == 1
    assert ("Reg", "arrived", "Faputa", "corrected") in _events(paths)

    bad_quote = {**REMOVE, "verdict": "correct", "to": {"quote": "Faputa strikes Belaf down"}}
    unknown = {**REMOVE, "verdict": "correct", "to": {"subject": "Somebody Else"}}
    _write(paths, bad_quote, unknown)
    report = ledger.apply(paths)
    assert report["corrected"] == 0
    assert [r["refused"] for r in report["refused"]] == [
        "the quote is not on the page word for word",
        "subject 'Somebody Else' is not an entity of this wiki",
    ]


def test_a_missed_row_is_added_once(paths):
    add = {"layer": "events", "page": "Belaf", "subject": "Reg", "verb": "arrived", "object": "Faputa",
           "quote": "Reg arrives at the village with Faputa", "verdict": "add"}
    _write(paths, add)
    assert ledger.apply(paths)["added"] == 1
    assert ledger.apply(paths)["already"] == 1
    assert _events(paths).count(("Reg", "arrived", "Faputa", "added")) == 1


def test_a_verdict_whose_row_is_gone_is_reported_not_dropped(paths):
    stale = {**KEEP, "quote": "a sentence the pass no longer reads"}
    _write(paths, stale)
    report = ledger.apply(paths)
    assert report["not_found"] == 1 and report["missing_rows"] == [stale]


def test_relations_take_verdicts_too(paths):
    _write(paths, {"layer": "relations", "character": "Belaf", "other": "Faputa", "relation": "creator",
                   "verdict": "remove", "why": "nothing here says Belaf made her"})
    assert ledger.apply(paths)["removed"] == 1
    with FactStore(paths.facts_db) as store:
        assert store.connection.execute("SELECT COUNT(*) FROM relations").fetchone()[0] == 0
        assert ledger.reviewed_counts(store)["events"] == {"unread": 2}


def test_a_ledger_line_must_name_a_known_layer_and_verdict(paths):
    _write(paths, {"layer": "events", "verdict": "delete"})
    with pytest.raises(ValueError):
        ledger.load(paths)


def test_a_verb_with_no_object_is_found_by_its_subject(paths):
    """`awakened` is stored with the subject as its own object; the ledger
    line has no object. All 117 such rows on Made in Abyss went unfound."""
    with FactStore(paths.facts_db) as store:
        reg = store.connection.execute("SELECT id FROM nodes WHERE name = 'Reg'").fetchone()[0]
        section_id = store.connection.execute("SELECT id FROM sections").fetchone()[0]
        store.connection.execute(
            "INSERT INTO events (subject_node, subject_name, object_node, object_name, verb, arc_key,"
            " section_id, quote, temporal, time_rank, doc_title, section_ordinal, passage, prompt_version)"
            " VALUES (?, 'Reg', ?, 'Reg', 'awakened', 'Belaf', ?, 'Reg arrives at the village', 0, 0.0, 'Belaf', 0, '', 'p1')",
            (reg, reg, section_id),
        )
        store.commit()
    _write(paths, {"layer": "events", "page": "Belaf", "subject": "Reg", "verb": "awakened", "object": None,
                   "quote": "Reg arrives at the village", "verdict": "keep"})
    report = ledger.apply(paths)
    assert report["kept"] == 1 and report["missing_rows"] == []


def test_a_correction_onto_a_row_that_already_says_it_merges(paths):
    """Corrected to what a neighbouring row already states, the wrong row
    goes and the right one is not overwritten: on Made in Abyss four `keep`
    verdicts lost their rows to corrections that landed on top of them."""
    wrong = {**REMOVE, "verdict": "correct", "to": {"verb": "fought", "object": "Reg",
                                                    "quote": "Faputa attacks Reg in the village"}}
    _write(paths, wrong, KEEP)
    report = ledger.apply(paths)
    assert (report["merged"], report["kept"], report["missing_rows"]) == (1, 1, [])
    assert _events(paths) == [("Faputa", "fought", "Reg", "kept")]
    again = ledger.apply(paths)
    assert (again["already"], again["kept"], again["missing_rows"]) == (1, 1, [])


def test_a_reader_fills_an_empty_event_line(paths):
    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.ingest import claims

    line = "Faputa attacks Reg in the village."
    with FactStore(paths.facts_db) as store:
        store.ensure_meaning()
        claims.ensure(store)
        section_id = store.connection.execute("SELECT id FROM sections").fetchone()[0]
        store.connection.execute(
            "INSERT INTO meaning (section_id, sentence_ordinal, content_hash, class, doc_title, section_ordinal)"
            " VALUES (?, 1, ?, 'event', 'Belaf', 0)", (section_id, sentence_content_hash(line)))
        store.connection.execute(
            "INSERT INTO claims (doc_title, content_hash, n, none_reason, prompt_version) VALUES ('Belaf', ?, 0, 'dropped: x', ?)",
            (sentence_content_hash(line), claims.PROMPT_VERSION))
        store.commit()
    good = {"layer": "claims", "page": "Belaf", "line": line, "verdict": "add",
            "subject": "Faputa", "predicate": "attacks", "object": "Reg"}
    invented = {**good, "predicate": "defeats"}
    _write(paths, good, invented)
    report = ledger.apply(paths)
    assert report["added"] == 1 and [r["refused"] for r in report["refused"]] == ["the predicate is not the line's words"]
    with FactStore(paths.facts_db) as store:
        rows = [tuple(r) for r in store.connection.execute("SELECT subject_name, predicate, object_name, none_reason FROM claims")]
    assert rows == [("Faputa", "attacks", "Reg", None)]
    assert ledger.apply(paths)["already"] == 1


def _line_store(paths, line, claims_rows, participants="[]", klass="event"):
    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.ingest import claims

    with FactStore(paths.facts_db) as store:
        store.ensure_meaning()
        claims.ensure(store)
        section_id = store.connection.execute("SELECT id FROM sections").fetchone()[0]
        store.connection.execute(
            "INSERT INTO meaning (section_id, sentence_ordinal, content_hash, class, participants, doc_title,"
            " section_ordinal) VALUES (?, 1, ?, ?, ?, 'Belaf', 0)",
            (section_id, sentence_content_hash(line), klass, participants))
        for n, (subject, predicate, target) in enumerate(claims_rows, start=1):
            store.connection.execute(
                "INSERT INTO claims (doc_title, content_hash, n, subject_name, predicate, object_name, prompt_version)"
                " VALUES ('Belaf', ?, ?, ?, ?, ?, ?)",
                (sentence_content_hash(line), n, subject, predicate, target, claims.PROMPT_VERSION))
        store.commit()


def _claims(paths):
    with FactStore(paths.facts_db) as store:
        return [tuple(r) for r in store.connection.execute(
            "SELECT subject_name, predicate, object_name, none_reason FROM claims ORDER BY n")]


def test_a_claim_is_corrected_by_its_line_and_fields(paths):
    line = "Faputa attacks Reg in the village."
    _line_store(paths, line, [("Belaf", "attacks", "Reg")])
    entry = {"layer": "claims", "page": "Belaf", "line": line, "verdict": "correct",
             "subject": "Belaf", "predicate": "attacks", "object": "Reg", "to": {"subject": "Faputa"}}
    _write(paths, entry)
    assert ledger.apply(paths)["corrected"] == 1
    assert _claims(paths) == [("Faputa", "attacks", "Reg", None)]
    # Again: the old row is gone and the corrected one stands.
    again = ledger.apply(paths)
    assert again["already"] == 1 and again["corrected"] == 0


def test_a_claim_correction_is_held_to_the_pass_guards(paths):
    line = "Faputa attacks Reg in the village."
    _line_store(paths, line, [("Belaf", "attacks", "Reg")])
    base = {"layer": "claims", "page": "Belaf", "line": line, "verdict": "correct",
            "subject": "Belaf", "predicate": "attacks", "object": "Reg"}
    _write(paths,
           {**base, "to": {"subject": "they"}},
           {**base, "to": {"subject": "Faputa and Reg"}},
           {**base, "to": {"subject": "the crowd"}},
           {**base, "to": {"predicate": "defeats"}})
    report = ledger.apply(paths)
    assert [r["refused"] for r in report["refused"]] == [
        "a pronoun names no one",
        "several names on one side: the store keeps a row for each",
        "an end is neither an entity nor the line's words",
        "the predicate is not the line's words",
    ]
    assert _claims(paths) == [("Belaf", "attacks", "Reg", None)]


def test_a_removed_claim_leaves_its_line_saying_why(paths):
    line = "Faputa attacks Reg in the village."
    _line_store(paths, line, [("Belaf", "attacks", "Reg"), ("Faputa", "attacks", "Reg")])
    base = {"layer": "claims", "page": "Belaf", "line": line, "verdict": "remove", "predicate": "attacks", "object": "Reg"}
    _write(paths, {**base, "subject": "Belaf"})
    assert ledger.apply(paths)["removed"] == 1
    assert _claims(paths) == [("Faputa", "attacks", "Reg", None)]
    _write(paths, {**base, "subject": "Belaf"}, {**base, "subject": "Faputa"})
    assert ledger.apply(paths)["removed"] == 1
    assert _claims(paths) == [(None, None, None, "removed: readers found the line does not say it")]


def test_a_line_class_and_its_names_are_corrected(paths):
    line = "Faputa attacks Reg in the village."
    with FactStore(paths.facts_db) as store:
        belaf = store.connection.execute("SELECT id FROM nodes WHERE name = 'Belaf'").fetchone()[0]
    _line_store(paths, line, [], participants=json.dumps([{"name": "Belaf", "node": belaf}]), klass="trait")
    _write(paths, {"layer": "meaning", "page": "Belaf", "line": line, "verdict": "correct",
                   "to": {"class": "event", "drop": ["Belaf"], "add": ["Faputa", "Reg", "a passer-by"]}})
    report = ledger.apply(paths)
    assert report["corrected"] == 1 and report["passed_over_names"] == 1
    with FactStore(paths.facts_db) as store:
        row = store.connection.execute("SELECT class, participants FROM meaning").fetchone()
    assert row["class"] == "event"
    assert [item["name"] for item in json.loads(row["participants"])] == ["Faputa", "Reg"]
    assert ledger.apply(paths)["already"] == 1


def test_a_clause_object_is_left_and_a_reflexive_names_the_subject(paths):
    line = "Faputa attacks Reg in the village."
    _line_store(paths, line, [("Faputa", "attacks", "in the village"), ("Reg", "attacks", None)])
    base = {"layer": "claims", "page": "Belaf", "line": line, "verdict": "correct", "predicate": "attacks"}
    _write(paths,
           {**base, "subject": "Faputa", "object": "in the village", "to": {"object": "(nothing)"}},
           {**base, "subject": "Reg", "object": None, "to": {"object": "himself"}})
    report = ledger.apply(paths)
    assert report["kept"] == 1 and report["corrected"] == 1 and not report["refused"]
    assert _claims(paths) == [("Faputa", "attacks", "in the village", None), ("Reg", "attacks", "Reg", None)]


def test_an_entity_does_not_give_way_to_a_phrase(paths):
    line = "Faputa attacks Reg in the village."
    _line_store(paths, line, [("Faputa", "attacks", "Reg")])
    with FactStore(paths.facts_db) as store:
        nodes = {r["name"]: r["id"] for r in store.connection.execute("SELECT id, name FROM nodes")}
        store.connection.execute("UPDATE claims SET subject_node = ?, object_node = ?", (nodes["Faputa"], nodes["Reg"]))
        store.commit()
    base = {"layer": "claims", "page": "Belaf", "line": line, "verdict": "correct",
            "subject": "Faputa", "predicate": "attacks", "object": "Reg"}
    _write(paths, {**base, "to": {"object": "the village"}}, {**base, "to": {"object": "Belaf"}})
    report = ledger.apply(paths)
    assert [r["refused"] for r in report["refused"]] == ["an entity would give way to a phrase"]
    assert _claims(paths) == [("Faputa", "attacks", "Belaf", None)]


def test_a_name_comes_off_a_line_only_when_another_takes_its_place(paths):
    line = "Faputa attacks Reg in the village."
    with FactStore(paths.facts_db) as store:
        belaf = store.connection.execute("SELECT id FROM nodes WHERE name = 'Belaf'").fetchone()[0]
    _line_store(paths, line, [], participants=json.dumps([{"name": "Belaf", "node": belaf}]))
    base = {"layer": "meaning", "page": "Belaf", "line": line, "verdict": "correct"}
    _write(paths, {**base, "to": {"drop": ["Belaf"]}}, {**base, "to": {"drop": ["Belaf"], "add": ["a passer-by"]}})
    report = ledger.apply(paths)
    assert report["drops_left"] == 2 and report["corrected"] == 0
    with FactStore(paths.facts_db) as store:
        names = [i["name"] for i in json.loads(store.connection.execute("SELECT participants FROM meaning").fetchone()[0])]
    assert names == ["Belaf"]
