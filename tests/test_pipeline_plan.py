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


# ── The order is the playbook's (franchise_kit/PLAYBOOK_V2.md, section 1) ────


def test_the_order_is_the_playbooks(tmp_path):
    steps = _steps(tmp_path, {"anime": {"works": [{"title": "t"}]}})
    names = [step.name for step in steps]
    assert names == [
        "crawl", "templates", "index", "audit", "containment", "fidelity", "structure",
        "survey", "images", "read", "axis", "ledger", "review", "first-audit", "check", "readers", "final-audit",
        "embed", "recall",
        "anime-import", "anime-shots", "anime-sheets", "anime-scenes", "anime-group", "anime-build", "anime-check",
        "status",
    ]
    # Every step says which row of the playbook's table it is, and the rows only go up.
    rows = [step.playbook for step in steps]
    assert all(rows) and rows == sorted(rows)


def test_a_wiki_is_declared_before_any_model_reads_it(tmp_path):
    steps = {step.name: step for step in _steps(tmp_path, {})}
    names = list(steps)
    assert names.index("structure") < names.index("survey") < names.index("read")
    assert steps["survey"].hands_over and not steps["survey"].needs_model
    commands = [" ".join(command[1:]) for command in steps["survey"].commands(None)]
    assert any("survey_wiki.py" in c for c in commands)
    # The proposals come from the store alone: the step asks the wiki nothing.
    assert any("suggest_declarations.py" in c and "--no-network" in c for c in commands)


def test_the_blind_audit_comes_before_the_long_check_and_readers_before_the_final_one(tmp_path):
    steps = {step.name: step for step in _steps(tmp_path, {})}
    names = list(steps)
    assert names.index("ledger") < names.index("review") < names.index("first-audit") < names.index("check") \
        < names.index("readers") < names.index("final-audit") < names.index("embed")
    for name in ("review", "first-audit", "readers", "final-audit"):
        step = steps[name]
        assert step.hands_over and not step.needs_model and not step.optional
        commands = [" ".join(command[1:]) for command in step.commands(None)]
        # Packets are built, and the last command says what to start and what it costs.
        assert "_packets.py brief" in commands[-1]
    # Every event and relationship row goes to two readers before the check builds states from them,
    # and their rulings are applied before the blind sample is drawn.
    review = [" ".join(command[2:]) for command in steps["review"].commands(None)]
    assert review[:2] == ["make --series x --layer events", "make --series x --layer relations"]
    assert " ".join(steps["first-audit"].commands(None)[0][3:]).startswith("ledger-apply")
    readers = [" ".join(command[2:]) for command in steps["readers"].commands(None)]
    assert [c.split()[0] for c in readers] == ["fix", "worked-out", "narrative", "screen", "brief"]
    # The screen leaves out what the three folders before it already hold.
    assert "--read" in readers[3] and all(f"packets/{f}" in readers[3] for f in ("fix", "worked-out", "narrative"))
    final = [" ".join(command[3:]) for command in steps["final-audit"].commands(None)]
    assert final[0].startswith("ledger-apply") and any(c.startswith("states --series x --settle") for c in final)


def test_the_check_and_the_looks_are_part_of_a_default_run(tmp_path):
    steps = {step.name: step for step in _steps(tmp_path, {"anime": {"works": [{"title": "t"}]}})}
    assert not steps["check"].optional and not steps["anime-check"].optional
    # The card holds the extraction server or the API, never both: these two wait to be asked for.
    assert steps["embed"].optional and steps["recall"].optional


def test_story_sections_are_the_wikis_to_declare(tmp_path):
    plain = next(s for s in _steps(tmp_path, {}) if s.name == "readers")
    assert not any("--sections" in command for command in plain.commands(None))
    declared = next(s for s in _steps(tmp_path, {"story_sections": ["Plot", "Biography"]}) if s.name == "readers")
    narrative = next(c for c in declared.commands(None) if "narrative" in c)
    assert narrative[narrative.index("--sections") + 1] == "Plot,Biography"


def _fake_run(tmp_path, monkeypatch, steps, codes):
    """Run `steps` with every command replaced by a recorded exit code."""
    import subprocess

    run = pipeline.Run(paths=SeriesPaths(name="x", root=tmp_path), series="x")
    monkeypatch.setattr(pipeline, "load_overrides", lambda paths: {})
    monkeypatch.setattr(pipeline, "steps_for", lambda r: steps)
    ran = []

    def fake(command, **_):
        ran.append(command)
        return subprocess.CompletedProcess(command, codes.get(command[-1], 0), stdout=f"did {command[-1]}", stderr="")

    monkeypatch.setattr(pipeline.subprocess, "run", fake)
    return run, ran


def test_a_step_for_readers_stops_the_run_and_the_next_run_carries_on(tmp_path, monkeypatch):
    steps = [
        pipeline.Step("a", "", lambda r: [["py", "-m", "x", "a"]]),
        pipeline.Step("hand", "", lambda r: [["py", "-m", "x", "hand"]], hands_over=True),
        pipeline.Step("b", "", lambda r: [["py", "-m", "x", "b"]]),
    ]
    run, ran = _fake_run(tmp_path, monkeypatch, steps, {})
    said = []
    state = pipeline.run_pipeline(run, say=said.append)
    assert [c[-1] for c in ran] == ["a", "hand"] and "b" not in state
    assert state["hand"]["status"] == "ok" and state["hand"]["handed_over"]
    assert any("did hand" in line for line in said)          # what to start is shown, not only logged
    ran.clear()
    state = pipeline.run_pipeline(run, say=said.append)
    assert [c[-1] for c in ran] == ["b"] and state["b"]["status"] == "ok"


def test_a_ledger_with_refused_lines_does_not_stop_the_run(tmp_path, monkeypatch):
    steps = [
        pipeline.Step("ledger", "", lambda r: [["py", "-m", "scriptengine.cli", "ledger-apply"]]),
        pipeline.Step("after", "", lambda r: [["py", "-m", "scriptengine.cli", "containment"]]),
    ]
    run, ran = _fake_run(tmp_path, monkeypatch, steps, {"ledger-apply": 2, "containment": 2})
    state = pipeline.run_pipeline(run, say=lambda line: None)
    # Exit 2 from `ledger-apply` is its report of refused lines; from anything else it is a failure.
    assert state["ledger"]["status"] == "ok" and state["after"]["status"] == "failed"


def test_a_wiki_crawled_by_hand_is_not_crawled_again_by_a_bare_run(tmp_path, monkeypatch):
    steps = [
        pipeline.Step("crawl", "", lambda r: [["py", "-m", "x", "crawl"]], on_disk=lambda r: (tmp_path / "manifest.json").exists()),
        pipeline.Step("index", "", lambda r: [["py", "-m", "x", "index"]]),
    ]
    run, ran = _fake_run(tmp_path, monkeypatch, steps, {})
    run.start_url = "https://example.test/wiki/Page"
    (tmp_path / "manifest.json").write_text("{}", encoding="utf-8")
    said = []
    state = pipeline.run_pipeline(run, say=said.append)
    # The crawl has no entry in the state file, and the manifest is on disk: it is not owed.
    assert [c[-1] for c in ran] == ["index"] and "crawl" not in state
    assert any("on disk" in line for line in said)
    ran.clear()
    run.paths.overrides.write_text("skip_patterns: []\n", encoding="utf-8")   # a crawl refuses to run without one
    pipeline.run_pipeline(run, only=["crawl"], say=said.append)      # asked for by name, it runs
    assert [c[-1] for c in ran] == ["crawl"]


def test_the_real_crawl_step_reads_the_manifest_and_the_stored_pages(tmp_path):
    crawl = next(step for step in _steps(tmp_path, {}) if step.name == "crawl")
    run = pipeline.Run(paths=SeriesPaths(name="x", root=tmp_path), series="x")
    assert not crawl.on_disk(run)
    run.paths.manifest.write_text("{}", encoding="utf-8")
    assert not crawl.on_disk(run)                                    # a manifest with no page is not a crawl
    run.paths.wikitext.mkdir(parents=True)
    (run.paths.wikitext / "Page.json").write_text("{}", encoding="utf-8")
    assert crawl.on_disk(run)


def test_the_check_resolves_unnamed_ends_after_pronouns_as_proposals(tmp_path):
    check = next(step for step in _steps(tmp_path, {}) if step.name == "check")
    commands = [" ".join(command[3:]) for command in check.commands(None)]
    asks = [i for i, c in enumerate(commands) if c.startswith("resolve") and "--effort low" in c]
    pronouns_b = next(i for i, c in enumerate(commands) if "--reading B" in c)
    assert asks and asks[0] > pronouns_b
    assert any(c.startswith("resolve") and "--to-ledger" in c and c.endswith("resolve.jsonl") for c in commands)
