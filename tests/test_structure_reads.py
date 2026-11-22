"""What a page already says without a model: abilities named in headings, and
meaning rows on a lead that have to outlive a rebuild."""

from __future__ import annotations

import pytest

from scriptengine.index.chunker import sentence_content_hash, split_sentences
from scriptengine.ingest import abilities
from scriptengine.stores.facts import LEAD_ORDINAL, FactStore

OVERRIDES = {"ability_sections": {"technique": ["Abilities"]}, "ability_named_by": "headings"}


@pytest.fixture()
def store(tmp_path):
    store = FactStore(tmp_path / "facts.db")
    store.initialise()
    yield store
    store.close()


def page(store: FactStore, lead: str = "Reg is a robot. He travels with Riko.") -> int:
    doc = store.add_document(
        title="Reg", url="", page_type="character", infobox_template="Character",
        lead=lead, word_count=8, revid=7, fetched_at="",
    )
    store.add_node("Reg", "character", doc)
    rows = [
        ("Appearance", "Appearance", 2, "Reg looks like a boy."),
        ("Abilities", "Abilities", 2, ""),
        ("Incinerator", "Abilities / Incinerator", 3, "The Incinerator is a powerful cannon.(Chapter 5) It drains him."),
        ("Combat Abilities", "Abilities / Combat Abilities", 3, ""),
        ("Extendable Arms", "Abilities / Combat Abilities / Extendable Arms", 4, "His arms extend forty metres."),
        ("Trivia", "Trivia", 2, "His name was a dog's."),
    ]
    for ordinal, (title, crumb, level, text) in enumerate(rows):
        store.add_section(document_id=doc, title=title, breadcrumb=crumb, level=level,
                          ordinal=ordinal, text=text, word_count=len(text.split()))
    return doc


class TestHeadingAbilities:
    def test_each_heading_under_the_declared_section_is_an_ability(self, store):
        page(store)
        found = abilities.heading_abilities(store, "Reg", OVERRIDES)
        assert [row["name"] for row in found] == ["Incinerator", "Extendable Arms"]
        assert found[0]["kind"] == "technique"
        # What the page says of it, without its citation marker.
        assert found[0]["reason"] == "The Incinerator is a powerful cannon."

    def test_a_heading_that_only_holds_other_headings_is_not_one(self, store):
        page(store)
        names = [row["name"] for row in abilities.heading_abilities(store, "Reg", OVERRIDES)]
        assert "Combat Abilities" not in names and "Abilities" not in names

    def test_nothing_outside_the_declared_section(self, store):
        page(store)
        names = [row["name"] for row in abilities.heading_abilities(store, "Reg", OVERRIDES)]
        assert "Appearance" not in names and "Trivia" not in names

    def test_off_unless_declared(self):
        assert not abilities.named_by_headings({"ability_sections": {"technique": ["Abilities"]}})
        assert abilities.named_by_headings(OVERRIDES)


class TestLeadRows:
    def insert(self, store: FactStore, doc: int, sentence: str, ordinal: int) -> None:
        store.connection.execute(
            "INSERT INTO meaning (section_id, sentence_ordinal, content_hash, class, is_event,"
            " participants, arc_index, chapter, doc_title, section_ordinal, revid, prompt_version, model, extracted_at)"
            " VALUES (?, ?, ?, 'standing state', 0, NULL, NULL, NULL, 'Reg', ?, 7, 'p', 'm', '')",
            (-doc, ordinal, sentence_content_hash(sentence), LEAD_ORDINAL),
        )
        store.connection.commit()

    def test_a_lead_row_is_stored_under_its_page(self, store):
        """No section row exists for a lead; the table must take it anyway."""
        doc = page(store)
        store.ensure_meaning()
        self.insert(store, doc, "Reg is a robot.", 0)
        assert store.connection.execute("SELECT COUNT(*) FROM meaning").fetchone()[0] == 1

    def test_lead_rows_survive_a_rebuild_and_follow_the_page(self, store):
        doc = page(store)
        store.ensure_meaning()
        for ordinal, sentence in enumerate(split_sentences("Reg is a robot. He travels with Riko.")):
            self.insert(store, doc, sentence, ordinal)
        snapshot = store.reset()
        store.add_document(title="Filler", url="", page_type="item", infobox_template="",
                           lead="", word_count=0, revid=1, fetched_at="")
        new_doc = page(store)
        assert new_doc != doc
        report = store.remap_derived(snapshot)
        assert report["meaning"]["remapped"] == 2
        rows = store.connection.execute("SELECT section_id, section_ordinal FROM meaning").fetchall()
        assert {tuple(r) for r in rows} == {(-new_doc, LEAD_ORDINAL)}

    def test_a_lead_that_changed_drops_its_rows(self, store):
        doc = page(store)
        store.ensure_meaning()
        self.insert(store, doc, "Reg is a robot.", 0)
        snapshot = store.reset()
        page(store, lead="Reg is a boy-shaped relic.")
        report = store.remap_derived(snapshot)
        assert report["meaning"]["remapped"] == 0 and report["meaning"]["unverified"] == 1
