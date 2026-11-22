"""The manga pass's parts that need no model."""

from __future__ import annotations

import re

import pytest

from scriptengine import manga
from scriptengine.stores.facts import FactStore


def test_a_file_name_gives_volume_chapter_page_and_tags():
    found = re.search(manga.FILE_PATTERN, "Series - c042x1 (v06) - p004-005 [Cover] [dig] [Side Story #2 - Mio] [X].jpg", re.I)
    assert (found["chapter"], found["extra"], found["volume"], found["first"], found["last"]) == ("042", "1", "v06", "004", "005")
    assert manga._tags(found["rest"]) == ["Cover", "dig", "Side Story #2 - Mio", "X"]


@pytest.fixture()
def store(tmp_path):
    held = FactStore(tmp_path / "facts.db")
    held.initialise()
    for title in ("Series Chapter 004", "Series Chapter 040", "Series Chapter 041", "Series Side Story Chapter 004"):
        held.add_document(title=title, url="", page_type="chapter", infobox_template="X", lead="",
                          word_count=1, revid=1, fetched_at="")
    held.commit()
    yield held
    held.close()


def test_a_chapter_finds_its_wiki_page_and_an_extra_its_own(store):
    assert manga.chapter_page(store, 4, None, "Some Title") == "Series Chapter 004"
    assert manga.chapter_page(store, 40, None, "") == "Series Chapter 040"
    # "c040x1 [Side Story #4 - ...]" is the fourth side story, not chapter 40 or 4.
    assert manga.chapter_page(store, 40, 1, "Side Story #4 - Someone") == "Series Side Story Chapter 004"
    assert manga.chapter_page(store, 40, 1, "A Prologue") is None
    assert manga.chapter_page(store, 99, None, "") is None


def _panel(who, text, contact="NONE"):
    return {"n": 1, "box": [0, 0, 1, 1], "place": "a cave", "who": who, "action": "x", "contact": contact,
            "text": text, "open": ""}


def test_two_reads_that_name_different_speakers_leave_the_speaker_open():
    first = _panel(["Riko", "Reg"], [{"who": "Riko", "says": "We have to go down, now!"}])
    close = _panel(["Riko", "Nat"], [{"who": "Reg", "says": "We have to go down now!"},
                                     {"who": "Riko", "says": "Wait."}])
    merged = manga.merge(first, close)
    assert [line["who"] for line in merged["text"]] == ["?", "Riko"]
    # Only the people both reads name are kept as present.
    assert merged["who"] == ["Riko"] and merged["reads"] == 2


def test_a_contact_the_reads_do_not_share_is_unclear():
    assert manga.merge(_panel([], [], "HITS"), _panel([], [], "DODGED"))["contact"] == "UNCLEAR"
    assert manga.merge(_panel([], [], "HITS"), _panel([], [], "HITS"))["contact"] == "HITS"
    assert manga.merge(_panel([], [], "HITS"), None)["reads"] == 1


def test_the_owners_marks_are_the_panels_of_a_page(tmp_path):
    import json

    from scriptengine.config import SeriesPaths

    paths = SeriesPaths(name="x", root=tmp_path)
    page = {"id": "v01p047", "volume": "v01", "page": 47}
    assert manga.owner_panels(paths, page) is None
    folder = tmp_path / "manga" / "owner_pages" / "v01"
    folder.mkdir(parents=True)
    (folder / "p047.json").write_text(json.dumps({"page": "p047", "panels": [
        {"n": 1, "box": [0.45, 0, 0.92, 0.58], "poly": [[0.45, 0], [0.49, 0.58], [0.92, 0.58], [0.92, 0]], "shows": ""},
        {"n": 2, "box": [0, 0, 0.47, 0.58], "shows": "Nanachi catches the twins."},
        {"n": 3, "box": "bad"},
    ]}))
    marks = manga.owner_panels(paths, page)
    assert [(m["n"], m["box"][0], bool(m["poly"]), m["shows"]) for m in marks] == [
        (1, 0.45, True, ""), (2, 0.0, False, "Nanachi catches the twins.")]


def test_what_the_owner_wrote_a_panel_shows_is_what_it_shows():
    first = {**_panel(["Nanachi"], []), "action": "Someone falls.", "shows": "Nanachi catches the twins."}
    close = {**_panel(["Nanachi"], []), "action": "A figure reaches out."}
    assert manga.merge(first, close)["action"] == "Nanachi catches the twins."
    assert manga.merge(first, None)["action"] == "Nanachi catches the twins."
