"""The open "what happened" pass: guards and bookkeeping, no network.

`claims.py` stores, for every event line, who did what in the line's own
words. These pin the three rules it is built on: the sentence's order is
kept, the predicate has to be in the line, and every line asked about gets a
row.
"""

from __future__ import annotations

from scriptengine.index.chunker import sentence_content_hash
from scriptengine.ingest import claims as c
from scriptengine.ingest import meaning as m


class Pool:
    """`NamePool`'s surface over a fixed set of names."""

    def __init__(self, names: dict[str, int], aliases: dict[str, str] | None = None) -> None:
        self.names = names
        self.aliases = {k.lower(): v for k, v in (aliases or {}).items()}

    def mentioned(self, text: str) -> list[str]:
        return [name for name in self.names if name.lower() in text.lower()]

    def node_of(self, name: str):
        canonical = self.aliases.get((name or "").strip().lower(), (name or "").strip())
        for known, node in self.names.items():
            if known.lower() == canonical.lower():
                return node, known
        return None


LINES = (
    "Mira was captured by the Order and imprisoned.",
    "Pip is a small machine with one eye.",
    "After the fall, he loses his left arm.",
)
UNIT = m.Unit(7, "Kade", "History", (0, 1, 2), LINES)
POOL = Pool({"Mira": 1, "Kade": 2, "the Order": 3, "Pip": 4}, aliases={"Kay": "Kade"})
OFFERED = ["Kade", "Mira", "the Order", "Pip"]


def _rows(answer, wanted=(1, 3)):
    return c.settle(c.Ask(UNIT, wanted), answer, OFFERED, POOL)


def test_the_sentences_order_is_kept_and_both_ends_resolve():
    rows, stats = _rows({1: [{"subject": "Mira", "predicate": "was captured by", "object": "the Order"}], 3: []})
    first = rows[0]
    assert (first["subject_name"], first["predicate"], first["object_name"]) == ("Mira", "was captured by", "the Order")
    assert (first["subject_node"], first["object_node"], first["n"]) == (1, 3, 1)
    assert first["content_hash"] == sentence_content_hash(LINES[0])
    assert stats["lines_with_claims"] == 1


def test_a_predicate_the_line_does_not_contain_is_dropped_and_said_so():
    rows, stats = _rows({1: [{"subject": "Mira", "predicate": "got arrested by", "object": "the Order"}], 3: []})
    assert rows[0]["n"] == 0 and rows[0].get("predicate") is None
    assert "predicate not in the line" in rows[0]["none_reason"]
    assert stats["lines_emptied"] == 1 and stats["dropped_predicate_not_in_line"] == 1


def test_the_pages_subject_stands_for_a_pronoun_and_a_thing_is_kept_in_words():
    rows, _ = _rows({1: [], 3: [{"subject": "Kade", "predicate": "loses", "object": "his left arm"}]})
    claim = rows[1]
    assert (claim["subject_node"], claim["subject_name"]) == (2, "Kade")
    assert (claim["object_node"], claim["object_name"]) == (None, "his left arm")


def test_a_name_from_outside_the_passage_takes_its_claim_with_it():
    rows, stats = _rows({1: [{"subject": "Vos", "predicate": "was captured by", "object": "the Order"}], 3: []})
    assert rows[0]["n"] == 0 and "subject not in the passage" in rows[0]["none_reason"]
    assert stats["dropped_end_not_in_passage"] == 1


def test_every_line_asked_about_gets_a_row_and_no_other():
    rows, stats = _rows({1: []})          # line 3 never answered; line 2 never asked
    assert [row["n"] for row in rows] == [0, 0]
    assert rows[0]["none_reason"] == "the model found nothing that happens"
    assert rows[1]["none_reason"] == "the model gave no answer for this line"
    assert {row["content_hash"] for row in rows} == {sentence_content_hash(LINES[0]), sentence_content_hash(LINES[2])}
    assert (stats["lines_none_said"], stats["lines_unanswered"]) == (1, 1)


def test_the_prompt_marks_the_lines_and_shows_the_rest_for_context():
    prompt = c.prompt_for("x", c.Ask(UNIT, (1, 3)), "character", OFFERED)
    assert "2. Pip is a small machine with one eye." in prompt
    assert prompt.rstrip().endswith("Read these lines: 1, 3")


def test_an_answer_is_read_line_by_line():
    parsed = c.parse_response('{"lines": [{"n": 1, "happens": [{"subject": "a", "predicate": "b", "object": null}]}, {"n": 3, "happens": []}]}')
    assert set(parsed) == {1, 3} and parsed[3] == []
    assert c.parse_response("no json here") is None
