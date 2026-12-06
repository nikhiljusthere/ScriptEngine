"""Which characters an episode page lists: the appearances list first, a plain "Characters" list when a wiki
heads it that way (Parasyte's episodes had an empty cast under the first rule alone, 2026-12-06)."""
import sqlite3
from types import SimpleNamespace

from scriptengine import anime_scenes


def _store(sections: dict[str, list[str]]):
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.executescript(
        "CREATE TABLE documents(id INTEGER PRIMARY KEY, title TEXT, page_type TEXT);"
        "CREATE TABLE nodes(id INTEGER PRIMARY KEY, name TEXT, document_id INTEGER);"
        "CREATE TABLE edges(id INTEGER PRIMARY KEY, source_id INTEGER, target_id INTEGER, section TEXT);"
        "CREATE TABLE sections(document_id INTEGER, title TEXT, breadcrumb TEXT, text TEXT, ordinal INTEGER);"
        "INSERT INTO documents VALUES (1, 'Episode 1', 'episode');"
        "INSERT INTO nodes VALUES (1, 'Episode 1', 1);")
    next_id = 2
    for section, names in sections.items():
        for name in names:
            row = con.execute("SELECT id FROM nodes WHERE name = ?", (name,)).fetchone()
            if row is None:
                con.execute("INSERT INTO documents VALUES (?, ?, 'character')", (next_id, name))
                con.execute("INSERT INTO nodes VALUES (?, ?, ?)", (next_id, name, next_id))
                node, next_id = next_id, next_id + 1
            else:
                node = row[0]
            con.execute("INSERT INTO edges(source_id, target_id, section) VALUES (1, ?, ?)", (node, section))
    return SimpleNamespace(connection=con)


def test_appearances_list_wins_over_other_links():
    store = _store({"Summary": ["Riko", "Reg"], "Character Appearances": ["Reg"]})
    assert [name for name, _ in anime_scenes.cast_for(store, "Episode 1")] == ["Reg"]


def test_characters_heading_when_there_is_no_appearances_list():
    store = _store({"Summary": ["Gotou"], "Characters": ["Shinichi Izumi", "Migi"]})
    assert [name for name, _ in anime_scenes.cast_for(store, "Episode 1")] == ["Shinichi Izumi", "Migi"]


def test_summary_links_alone_give_no_cast():
    assert anime_scenes.cast_for(_store({"Summary": ["Gotou"]}), "Episode 1") == []
