"""The pipeline's order, which is the method. No model, no store."""

from __future__ import annotations

from scriptengine import pipeline
from scriptengine.config import SeriesPaths


def _steps(tmp_path, overrides):
    run = pipeline.Run.__new__(pipeline.Run)
    run.series, run.paths, run.overrides = "x", SeriesPaths(name="x", root=tmp_path), overrides
    run.workers, run.in_flight, run.read_effort, run.screen_effort = 8, 8, "low", "off"
    run.start_url, run.anime_root = "", ""
    return pipeline.steps_for(run)


def test_rows_are_checked_after_they_are_read_and_before_the_index_is_final(tmp_path):
    names = [step.name for step in _steps(tmp_path, {})]
    assert names.index("read") < names.index("ledger") < names.index("check") < names.index("embed") < names.index("recall")


def test_the_check_screens_cheaply_and_reads_again_only_what_it_would_change(tmp_path):
    check = next(step for step in _steps(tmp_path, {}) if step.name == "check")
    commands = [" ".join(command[3:]) for command in check.commands(None)]
    first = next(c for c in commands if "--layer claims --stance K" in c)
    second = next(c for c in commands if "--layer claims --stance R" in c)
    assert "--effort none" in first
    assert "--effort low" in second and "--needs K!=keep" in second
    # Proposals are written; applying them is the ledger's step, after a person has read a sample.
    assert not any(c.startswith("ledger-apply") for c in commands)
    # A third reading is asked only at low effort (it reads just the rows the two split on).
    assert all("--effort low" in c for c in commands if "--stance J" in c)
    # Who a pointing word is: asked at two depths, written as a proposal.
    assert any(c.startswith("pronouns") and "--reading A --effort none" in c for c in commands)
    assert any(c.startswith("pronouns") and "--reading B --effort low" in c for c in commands)


def test_an_anime_gets_its_flagged_shots_looked_at_again(tmp_path):
    names = [step.name for step in _steps(tmp_path, {"anime": {"works": [{"title": "t"}]}})]
    assert names.index("anime-build") < names.index("anime-check")


def test_a_speaker_is_read_from_the_words_before_any_shot_is_looked_at_again(tmp_path):
    step = next(s for s in _steps(tmp_path, {"anime": {"works": [{"title": "t"}]}}) if s.name == "anime-check")
    commands = [" ".join(command[3:]) for command in step.commands(None)]
    assert "--speakers" in commands[0]
    assert all("--unsettled" in c for c in commands if "--look" in c)
