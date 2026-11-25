"""The resolve pass's scene card helpers (scriptengine/ingest/scene.py, resolve v3, 2026-11-25). No model, no store."""

import re

from scriptengine.ingest import scene


def _scenes(chapter_pages=()):
    s = object.__new__(scene.Scenes)
    absent = "|".join(map(re.escape, scene.ABSENT_TAGS))
    s._absent = re.compile(r"\((?:[^)]*\b(?:%s)\b[^)]*)\)" % absent, re.I)
    s.chapter_pages = list(chapter_pages)
    return s


def test_absence_tags_are_read_per_name():
    # the first matcher ate the names before "(Mentioned)" and tagged them all absent
    listed = "Kade Sela Hoke (Mentioned) Mira (Flashback) Tova (Captain)"
    s = _scenes()
    assert not s._tagged_absent("Kade", listed)
    assert not s._tagged_absent("Sela", listed)
    assert s._tagged_absent("Hoke", listed)
    assert s._tagged_absent("Mira", listed)
    assert not s._tagged_absent("Tova", listed)       # a role, not an absence


def test_a_bare_number_is_the_main_chapter_not_the_side_story():
    s = _scenes(["Saga Chapter 004", "Saga Side Story 4", "Saga Chapter 040"])
    assert s._numbered("4") == ["Saga Chapter 004"]
    assert s._numbered("Side Story 4") == ["Saga Side Story 4"]
    assert s._numbered("no number") == []


def test_card_text_keeps_memories_apart():
    card = scene.Card(chapters=["Ch 1"], present=["Kade"], passing=["Hoke"], groups={"The Wardens": ["Kade", "Sela"]})
    text = card.text()
    assert "Who appears in it, per the wiki: Kade" in text
    assert scene.PASSING_LINE + "Hoke" in text
    assert scene.Card().text() == ""


def test_scene_key_merges_one_moment_only():
    strong = scene.Card(chapters=["Ch 1"], moment=("Ch 1", 7))
    weak = scene.Card(chapters=["Ch 1"])
    assert scene.scene_key(strong, "Kade", "h1", "Both groups") == scene.scene_key(strong, "Sela", "h2", "both groups")
    assert scene.scene_key(weak, "Kade", "h1", "both groups") != scene.scene_key(weak, "Sela", "h2", "both groups")
