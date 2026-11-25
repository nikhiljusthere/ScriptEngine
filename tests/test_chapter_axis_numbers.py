"""Chapter numbers the infobox does not hold as a bare number (2026-11-25, the thirteen wikis): inside a field's
value, in the page title, or in another page's contents list; and a chain that names pages by their title."""

from __future__ import annotations

from scriptengine.ingest.timeaxis import chapter_axis_pages
from scriptengine.stores.facts import FactStore


def _store(tmp_path, pages, facts=(), sections=()):
    store = FactStore(tmp_path / "facts.db")
    store.initialise()
    c = store.connection
    for i, (title, ptype) in enumerate(pages, 1):
        c.execute("INSERT INTO documents (id, title, page_type) VALUES (?, ?, ?)", (i, title, ptype))
        c.execute("INSERT INTO nodes (id, name, label, document_id, is_resolved) VALUES (?, ?, ?, ?, 1)", (i, title, ptype, i))
    ids = {title: i for i, (title, _) in enumerate(pages, 1)}
    for title, key, value in facts:
        c.execute("INSERT INTO facts (node_id, key, value) VALUES (?, ?, ?)", (ids[title], key, value))
    for title, crumb, text in sections:
        c.execute("INSERT INTO sections (document_id, title, breadcrumb, level, ordinal, text) VALUES (?, ?, ?, 2, 0, ?)",
                  (ids[title], crumb, crumb, text))
    c.commit()
    return store


def test_a_number_inside_the_value(tmp_path):
    with _store(tmp_path, [("Bath", "chapter"), ("Art", "chapter")],
                facts=[("Bath", "webmanga", "Chapter 3"), ("Art", "webmanga", "N/A")]) as store:
        ranks = chapter_axis_pages(store, {"page_types": ["chapter"], "number_key": "webmanga",
                                           "number_pattern": r"^Chapter (\d+)$"})
    assert ranks == {"bath": 3}


def test_a_number_in_the_title_and_a_chain_by_title(tmp_path):
    with _store(tmp_path, [("Chapter 1", "chapter"), ("Chapter 2", "chapter"), ("Bonus 1", "chapter")],
                facts=[("Bonus 1", "previous", "Chapter 2")]) as store:
        ranks = chapter_axis_pages(store, {"page_types": ["chapter"], "title_pattern": r"^Chapter (\d+)$",
                                           "previous_key": "previous"})
    # the bonus chapter sits with the chapter the wiki says came before it
    assert ranks == {"chapter 1": 1, "chapter 2": 2, "bonus 1": 2}


def test_a_contents_list_numbers_pages_named_twice_in_order(tmp_path):
    pages = [("Volume 1", "book"), ("Bath", "chapter"), ("Technology (I)", "chapter"), ("Technology (II)", "chapter")]
    contents = "Chapter 1: Bath\nChapter 2: Technology\nChapter 5: Technology"
    with _store(tmp_path, pages, sections=[("Volume 1", "Chapters", contents)]) as store:
        ranks = chapter_axis_pages(store, {"page_types": ["chapter"], "number_lists": [
            {"section": "Chapters", "pattern": r"^Chapter (?P<n>\d+): (?P<title>.+)$"}]})
    assert ranks == {"bath": 1, "technology (i)": 2, "technology (ii)": 5}


def test_no_declaration_places_nothing_new(tmp_path):
    with _store(tmp_path, [("Chapter 1", "chapter")]) as store:
        assert chapter_axis_pages(store, {"page_types": ["chapter"]}) == {}
