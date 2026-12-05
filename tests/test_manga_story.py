"""The manga story stages' code-only parts: who is unsure, a speaker two witnesses agree on, subtitle matching,
portrait fields, and the store tables."""
import json
import sqlite3
from pathlib import Path
from types import SimpleNamespace

from scriptengine import manga_story as ms


def test_unsure_people_split_reads_and_descriptions():
    known = {"Shinichi Izumi", "Migi"}
    panel = {"who": ["Shinichi Izumi", "bald man"], "who_first": ["Shinichi Izumi", "Satomi Murano"],
             "who_close": ["Shinichi Izumi", "bald man"]}
    unsure = ms.unsure_people(panel, known)
    assert "Satomi Murano" in unsure          # one read only
    assert "bald man" in unsure               # a description, not a wiki name
    assert "Shinichi Izumi" not in unsure     # both reads, a wiki name


def test_settle_needs_two_unlike_witnesses():
    panel = {"who_first": ["Migi"], "who_close": ["Shinichi Izumi"]}
    assert ms.settle("?", panel, 0, "Migi") == "Migi"                 # split reads, one agrees with the anime
    assert ms.settle("?", panel, 0, "Satomi Murano") is None          # nobody on the page agrees
    assert ms.settle("Migi", panel, 0, "Shinichi Izumi") is None      # the page and the anime disagree
    assert ms.settle("Migi", panel, 0, "Migi") == "Migi"
    assert ms.settle("?", panel, 0, None) is None                     # an unlabelled subtitle settles nothing


def _transcripts(tmp_path: Path) -> Path:
    db = tmp_path / "transcripts.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE lines(id INTEGER PRIMARY KEY, episode TEXT, season TEXT, ts TEXT, speaker TEXT,"
                " text TEXT, kind TEXT)")
    con.executemany("INSERT INTO lines(episode, season, ts, speaker, text, kind) VALUES (?,?,?,?,?,?)", [
        ("S1E01", "S1", "04:10", "Migi", "I failed to take over your brain.", "line"),
        ("S1E01", "S1", "04:12", "Shinichi Izumi", "What are you talking about?", "line"),
        ("S1E09", "S1", "02:00", "Gotou", "I failed to take over your brain.", "line"),
    ])
    con.commit()
    con.close()
    return db


def test_subtitle_matches_keeps_to_the_chapters_episodes(tmp_path):
    db = _transcripts(tmp_path)
    assert ms.episode_keys(db, "Episode 1") == ["S1E01"]
    found = ms.subtitle_matches(db, [(2, 0, "I failed to take over your brain!"), (3, 0, "Huh?")], ["S1E01"])
    assert found[(2, 0)]["speaker"] == "Migi" and found[(2, 0)]["episode"] == "S1E01"
    assert (3, 0) not in found   # too short to match anything honestly


def test_portrait_files_manga_fields_first_and_no_live_action(tmp_path):
    wikitext = tmp_path / "wikitext"
    wikitext.mkdir()
    (wikitext / "Migi.json").write_text(json.dumps({"wikitext": (
        "{{Character\n|name = Migi\n|animeImage = Migi.png\n|mangaImage = <gallery>\nMigi_Manga.jpeg|Age 16\n"
        "</gallery>\n|liveActionImage = Migi_Live.jpeg\n}}\n== History ==\n[[File:Other.png]]")}))
    paths = SimpleNamespace(wikitext=wikitext, root=tmp_path)
    assert ms.portrait_files(paths, "Migi") == ["Migi Manga.jpeg", "Migi.png"]


def test_store_story_tables(tmp_path):
    paths = SimpleNamespace(root=tmp_path)
    folder = tmp_path / "manga"
    for stage, record in {
        "identify": {"id": "01p001", "panels": [{"n": 1, "who": ["Migi"], "named": [
            {"was": "the hand", "is": "Migi", "by": "face sheet", "sure": True}]}]},
        "digest": {"id": "ch0001x0", "chapter": 1, "extra": None, "wiki_page": "Chapter 1", "pages": ["01p001"],
                   "digest": "A parasite enters Shinichi's hand.", "threads": []},
        "flow": {"id": "01p001", "panels": [{"n": 1, "continues": "", "adds": "Migi wakes.", "result": "",
                                             "why": "", "refers_to": []}], "story": "Migi wakes.", "open": "",
                 "fixes": []},
        "ground": {"id": "01p001", "page": "agrees", "panels": [{"n": 1, "wiki": "agrees", "note": ""}],
                   "speakers": [{"n": 1, "idx": 0, "says": "x", "page_speaker": "?", "settled": "Migi",
                                 "anime": {"episode": "S1E01", "ts": "04:10", "speaker": "Migi", "text": "x",
                                           "score": 0.9}}]},
    }.items():
        (folder / stage).mkdir(parents=True)
        (folder / stage / "01.jsonl").write_text(json.dumps({**record, "prompt_version": ms.STORY_VERSION}) + "\n")
    db = sqlite3.connect(":memory:")
    db.executescript("CREATE TABLE panels(page_id TEXT, n INTEGER, who TEXT);"
                     "CREATE TABLE lines(page_id TEXT, panel INTEGER, idx INTEGER, speaker TEXT, text TEXT);"
                     "CREATE VIRTUAL TABLE search USING fts5(kind, page_id, ref, text);"
                     "INSERT INTO panels VALUES ('01p001', 1, '[\"Shinichi Izumi\"]');"
                     "INSERT INTO lines VALUES ('01p001', 1, 0, '?', 'x');")
    counts = ms.store_story(paths, db)
    assert counts["people_named"] == 1 and counts["speakers_settled"] == 1 and counts["chapters"] == 1
    assert json.loads(db.execute("SELECT who FROM panels").fetchone()[0]) == ["Migi"]
    assert db.execute("SELECT speaker FROM lines").fetchone()[0] == "Migi"
