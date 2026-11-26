"""The per-line meaning pass: what it asks, and what it will not store.

Everything here runs without a model. What the model answers is its business;
that every sentence gets a row, that a class outside the four is not coerced
into one, and that a participant is never a name the page does not have, are
this module's.
"""

from __future__ import annotations

import json

from scriptengine.index.chunker import sentence_content_hash, split_sentences
from scriptengine.ingest import meaning as m


class Pool:
    """A `NamePool` with a fixed vocabulary, built without a store."""

    def __init__(self, names: dict[str, int]) -> None:
        self.pool = m.NamePool.__new__(m.NamePool)
        self.pool.canonical = {}
        self.pool._by_words = {}
        self.pool._by_first = {}
        self.pool._linked = {}
        for name, node in names.items():
            self.pool._add(name, node, name)


POOL = Pool({"Reg": 1, "Riko": 2, "Ozen": 3, "Seeker Camp": 4, "Blaze Reap": 5}).pool
POOL._add("the Immovable Lord", 3, "Ozen")

TEXT = (
    "Reg and Riko reach the Seeker Camp. Ozen greets them coldly. "
    "She is known as the Immovable Lord. He is voiced by Mariya Ise."
)


def unit() -> m.Unit:
    (built,) = m.build_units(7, "Reg", "History / Seeker Camp Arc", TEXT)
    return built


class TestUnits:
    def test_every_sentence_is_in_exactly_one_request(self):
        text = " ".join(f"Sentence number {i} says a thing." for i in range(1, 26))
        units = m.build_units(1, "Page", "Section", text)
        assert len(units) == 3
        ordinals = [o for u in units for o in u.ordinals]
        assert ordinals == list(range(25))
        assert [s for u in units for s in u.sentences] == split_sentences(text)

    def test_a_long_sentence_does_not_drag_others_into_an_oversized_request(self):
        long_list = "Name " * 400
        units = m.build_units(1, "Page", "Appearances", f"Short one here. {long_list}. Another short one.")
        assert all(len(u.sentences) <= m.MAX_LINES for u in units)
        assert sum(len(u.sentences) for u in units) == 3

    def test_a_subpage_is_about_its_root(self):
        assert m.subject_of("Reg/Relationships") == "Reg"
        assert m.subject_of("Reg") == "Reg"


class TestNames:
    def test_the_subject_and_the_names_the_window_spells_are_offered(self):
        offered = POOL.offered(unit())
        assert offered[0] == "Reg"
        assert set(offered) == {"Reg", "Riko", "Seeker Camp", "Ozen"}

    def test_an_alias_is_offered_as_its_page(self):
        assert "Ozen" in POOL.mentioned("She is known as the Immovable Lord.")

    def test_a_name_is_matched_on_whole_words(self):
        assert POOL.mentioned("The regiment arrived.") == []

    def test_a_name_written_with_macrons_is_its_page(self):
        # Vagabond writes "Tōji" for the page Toji Gion (final audit 2026-11-26).
        pool = Pool({"Toji Gion": 1}).pool
        pool._add("Toji", 1, "Toji Gion")
        assert pool.mentioned("Tōji attacks Musashi.") == ["Toji Gion"]


class TestSettle:
    def answer(self, *lines):
        return m.parse_response(json.dumps({"lines": list(lines)}))

    def test_every_line_gets_a_row_keyed_by_its_hash(self):
        rows, stats = m.settle(unit(), self.answer(
            {"n": 1, "class": "event", "participants": ["Reg", "Riko", "Seeker Camp"]},
            {"n": 2, "class": "event", "participants": ["Ozen"]},
        ), POOL.offered(unit()), POOL)
        assert len(rows) == 4 and stats["lines"] == 4
        assert rows[0]["content_hash"] == sentence_content_hash(unit().sentences[0])
        assert [r["class"] for r in rows] == ["event", "event", None, None]
        assert stats["unclassified"] == 2

    def test_a_class_outside_the_four_is_stored_unclassified(self):
        rows, _ = m.settle(unit(), self.answer({"n": 1, "class": "action", "participants": []}), [], POOL)
        assert rows[0]["class"] is None

    def test_a_name_off_the_list_is_dropped_from_an_event(self):
        rows, stats = m.settle(unit(), self.answer(
            {"n": 1, "class": "event", "participants": ["Reg", "Bondrewd"]},
        ), POOL.offered(unit()), POOL)
        assert json.loads(rows[0]["participants"]) == [{"name": "Reg", "node": 1}]
        assert stats["dropped_off_list"] == 1

    def test_a_listed_name_the_window_never_spells_is_dropped(self):
        """On the list because the page links to it elsewhere, not because
        this passage is about it."""
        offered = POOL.offered(unit()) + ["Blaze Reap"]
        rows, stats = m.settle(unit(), self.answer(
            {"n": 2, "class": "event", "participants": ["Ozen", "Blaze Reap"]},
        ), offered, POOL)
        assert json.loads(rows[1]["participants"]) == [{"name": "Ozen", "node": 3}]
        assert stats["dropped_not_in_window"] == 1

    def test_the_subject_may_be_named_for_a_pronoun(self):
        rows, _ = m.settle(unit(), self.answer(
            {"n": 4, "class": "trivia", "participants": ["Reg"]},
        ), POOL.offered(unit()), POOL)
        assert json.loads(rows[3]["participants"]) == [{"name": "Reg", "node": 1}]

    def test_a_real_world_name_is_kept_marked_on_a_trivia_line(self):
        rows, stats = m.settle(unit(), self.answer(
            {"n": 4, "class": "trivia", "participants": ["Mariya Ise"]},
        ), POOL.offered(unit()), POOL)
        assert json.loads(rows[3]["participants"]) == [
            {"name": "Mariya Ise", "node": None, "unresolved": True}
        ]
        assert stats["unresolved_kept"] == 1

    def test_an_invented_name_is_not_kept_anywhere(self):
        rows, _ = m.settle(unit(), self.answer(
            {"n": 4, "class": "trivia", "participants": ["Lyza"]},
        ), POOL.offered(unit()), POOL)
        assert rows[3]["participants"] is None


class TestParsing:
    def test_an_answer_that_is_not_json_is_no_answer(self):
        assert m.parse_response("I think line 1 is an event.") == {}

    def test_a_fenced_answer_is_still_read(self):
        text = '```json\n{"lines": [{"n": 1, "class": "Trait", "participants": ["Reg"]}]}\n```'
        assert m.parse_response(text) == {1: {"class": "trait", "participants": ["Reg"], "events": []}}


class TestChapters:
    def test_a_sentence_takes_the_citation_that_covers_it(self):
        text = "He fell. He woke up.(Chapter 13) She left.(Side Story Chapter 4) Nothing follows."
        chapters = m.sentence_chapters(text)
        assert chapters[0] == "13" and chapters[1] == "13"
        assert chapters[2] == "Side Story 4"

    def test_a_wrapper_closed_wrong_does_not_cost_the_lines(self):
        """`...}]` and `...},]}`: what the model actually sent, 4 times in 40."""
        missing_brace = '{"lines":[{"n":1,"class":"event","participants":["Reg"]},{"n":2,"class":"trait","participants":[]}]'
        extra_comma = '{"lines": [{"n": 1, "class": "event", "participants": ["Reg"]},]}'
        assert set(m.parse_response(missing_brace)) == {1, 2}
        assert m.parse_response(extra_comma) == {1: {"class": "event", "participants": ["Reg"], "events": []}}

    def test_events_ride_on_their_line(self):
        text = '{"lines": [{"n": 1, "class": "event", "participants": ["Reg"], "events": [{"subject": "Reg", "verb": "fought", "object": "Ozen"}]}, {"n": 2, "class": "trait", "participants": [], "events": []}]}'
        parsed = m.parse_response(text)
        assert parsed[1]["events"] == [{"subject": "Reg", "verb": "fought", "object": "Ozen"}]
        assert parsed[2]["events"] == []


class TestOneLinePerNumber:
    """A sentence with a line break in it was two lines under one number, and
    every answer after it in the request was for the line before."""

    def test_a_line_break_inside_a_sentence_is_written_out_flat(self):
        unit = m.Unit(7, "Awakening Mystery", "Promotional Art", (0, 1), ("Character visuals\n\nRiko.", "Reg."))
        prompt = m.prompt_for("mia", unit, "anime", ["Riko", "Reg"])
        assert "1. Character visuals / Riko.\n2. Reg." in prompt
        assert m.is_multiline(unit)

    def test_only_the_units_a_fix_changed_are_owed(self):
        plain = m.Unit(1, "P", "S", (0,), ("Reg wakes up.",))
        broken = m.Unit(2, "P", "S", (0,), ("Character visuals\n\nRiko.",))
        first = "meaning-2026-11-22.1"
        stored = {
            (1, 0, sentence_content_hash("Reg wakes up.")): first,
            (2, 0, sentence_content_hash("Character visuals\n\nRiko.")): first,
        }
        # Rows of the first version: the plain unit's request is unchanged.
        assert m.unit_is_read(plain, stored)
        assert not m.unit_is_read(broken, stored)
        assert m.unit_is_read(broken, {key: m.PROMPT_VERSION for key in stored})
        # A sentence with no row at all is owed whatever the version.
        assert not m.unit_is_read(plain, {})


class TestPossessives:
    """ "Lyza's whistle" names Lyza. Compared as written it did not, and the
    name was dropped from the line's participants."""

    def _pool(self):
        pool = m.NamePool.__new__(m.NamePool)
        pool.canonical, pool._by_words, pool._by_first, pool._linked = {}, {}, {}, {}
        pool._add("Lyza", 1, "Lyza")
        pool._add("Lyza's Notes", 2, "Lyza's Notes")
        return pool

    def test_a_possessive_is_the_name(self):
        pool = self._pool()
        assert pool.mentioned("Replica of Lyza's white whistle.") == ["Lyza"]
        assert pool.mentioned("Replica of Lyza's white whistle.", possessives=False) == []
        assert "Lyza's Notes" in pool.mentioned("It is stated in Lyza's Notes.")

    def test_only_units_with_a_possessive_name_are_asked_again(self):
        pool = self._pool()
        second = "meaning-2026-11-22.2"
        owned = m.Unit(1, "P", "S", (0,), ("Replica of Lyza's white whistle.",))
        bare = m.Unit(2, "P", "S", (0,), ("Lyza descends.",))
        stored = {
            (1, 0, sentence_content_hash(owned.sentences[0])): second,
            (2, 0, sentence_content_hash(bare.sentences[0])): second,
        }
        assert not m.unit_is_read(owned, stored, pool)
        assert m.unit_is_read(bare, stored, pool)


def test_an_alias_shared_with_a_bracketed_title_goes_to_the_other_page():
    """"Kaiju No. 8" is Kafka's alias and the bare title of "Kaiju No. 8 (anime)": the anime was taken for Kafka
    (Kaiju No. 8 final audit, 2026-11-26). Whichever row the store returns first, the person keeps the name."""
    import sqlite3

    class _Store:
        connection = sqlite3.connect(":memory:")

    c = _Store.connection
    c.row_factory = sqlite3.Row
    c.executescript(
        "CREATE TABLE documents (id INTEGER PRIMARY KEY, page_type TEXT);"
        "CREATE TABLE nodes (id INTEGER PRIMARY KEY, name TEXT, document_id INTEGER, is_resolved INTEGER);"
        "CREATE TABLE aliases (alias TEXT, node_id INTEGER);"
        "CREATE TABLE chunks (id INTEGER PRIMARY KEY, doc_title TEXT);"
        "CREATE TABLE chunk_nodes (chunk_id INTEGER, node_id INTEGER);"
        "INSERT INTO nodes VALUES (1, 'Kaiju No. 8 (anime)', NULL, 1), (2, 'Kafka Hibino', NULL, 1);"
        "INSERT INTO aliases VALUES ('kaiju no. 8', 1), ('kaiju no. 8', 2);"
    )
    pool = m.NamePool(_Store())
    assert pool.mentioned("Kafka becomes Kaiju No. 8.") == ["Kafka Hibino"]
