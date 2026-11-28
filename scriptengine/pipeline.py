"""One command from a wiki's address to a finished series, in the right order.

    python -m scriptengine.cli pipeline --series mia --start-url <any page>
    python -m scriptengine.cli pipeline --series mia --from read
    python -m scriptengine.cli pipeline --series mia --only fidelity

The steps were learned in this order by getting them wrong in every other
order. A crawl restores raw wikitext, so the inline templates have to be
spliced again after every one, or the corpus goes back to "Reg is the
deuteragonist of ." without a word of warning. Extraction before the text is
final stores quotes that no longer match their passage. A recall sweep before
the last re-index measures a build that no longer exists. The Made in Abyss
campaign ran these as a shell script written at six in the morning; this is
that script, written down once.

The order is section 1 of `franchise_kit/PLAYBOOK_V2.md`, and each step
carries the row of that table it belongs to (`pipeline --plan` prints it).
Four steps hand work to stronger readers, who cannot be run from here, and
one to a person (`survey`): each builds what is needed, prints what to start
and what it will cost, and the run stops there. The next `pipeline` run carries on from the step after.

Each step is one or more ordinary `cli` commands, run as their own processes,
so everything a step does can also be done by hand and a step that dies takes
nothing else with it. The state is `series/<name>/pipeline.json`: what ran,
when, for how long, how it ended, and the last lines it printed. A finished
step is skipped on the next run unless it, or a step before it, is asked for
again; every command underneath is idempotent or cached, so re-running one is
safe, only slower.

Steps that call the model are marked. They need the extraction server (see
`franchise_kit/tools/serve_extract_27b.sh`) and they need it to themselves: the
embedding step is after them because the card holds one or the other. Every
request names its own effort, so the model URL must be the server itself: a
proxy that rewrites the effort (the old `reasoning_low_proxy.py`) turns the
careful reading of events back into the screen without an error anywhere.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from scriptengine.config import SeriesPaths, load_overrides


@dataclass
class Step:
    name: str
    what: str
    commands: Callable[["Run"], list[list[str]]]
    needs_model: bool = False
    # A command that must be repeated until its output says there is nothing
    # left to do: (text that means "done", most repeats).
    until: tuple[str, int] | None = None
    # Not part of a default run; asked for by name or by a flag.
    optional: bool = False
    # Asks the retrieval API on :8000, which needs the card the extraction
    # server holds: the two are never up together.
    needs_api: bool = False
    env: dict[str, str] = field(default_factory=dict)
    # The row of franchise_kit/PLAYBOOK_V2.md section 1 this step belongs to.
    playbook: int = 0
    # What it took on Made in Abyss, run as it should be (the same table).
    cost: str = ""
    # Stronger readers do this work outside the pipeline. The step builds
    # their packets and prints what to start; the run stops after it, so the
    # audit is read before the long check and the fixes before the final
    # audit. On Made in Abyss the audit came last and found in two minutes
    # three causes a day of checking had not.
    hands_over: bool = False
    # What on disk shows the step was done outside `pipeline`. All thirteen
    # wikis set up on 2026-11-23 were crawled by hand, so their state file
    # has no `crawl` entry: a bare `pipeline --series <id>` took the crawl as
    # owed and would have fetched the whole wiki again (`--refresh`),
    # restoring raw wikitext and making every later step stale. Asked only
    # while the step has no entry at all; `--from`, `--only` and `--redo`
    # still run it.
    on_disk: Callable[["Run"], bool] | None = None


@dataclass
class Run:
    paths: SeriesPaths
    series: str
    start_url: str = ""
    anime_root: str = ""
    workers: int = 8
    in_flight: int = 24
    read_effort: str = "low"
    screen_effort: str = "off"
    overrides: dict[str, Any] = field(default_factory=dict)


def _cli(*arguments: str) -> list[str]:
    return [sys.executable, "-m", "scriptengine.cli", *arguments]


def _tool(name: str, *arguments: str) -> list[str]:
    return [sys.executable, f"franchise_kit/tools/{name}", *arguments]


# A command whose exit code 2 is a report and not a failure. `ledger-apply`
# exits 2 when a guard refused a line or a row is gone; on Made in Abyss 128
# lines are refused for good (they are listed in the residue), and a step
# that stopped the run on them would never pass.
REPORTS_WITH_CODE_2 = frozenset({"ledger-apply"})


def steps_for(run: Run) -> list[Step]:
    """The whole pipeline for one series, in order."""
    s = run.series
    overrides = run.overrides
    heading_abilities = str(overrides.get("ability_named_by") or "").lower() == "headings"
    has_abilities = bool(overrides.get("ability_sections"))
    has_anime = bool((overrides.get("anime") or {}).get("works"))
    window_env = {
        "SCRIPTENGINE_EVENTS_WINDOW_WORKERS": str(max(1, run.in_flight // max(1, run.workers))),
        # The verifier answers in one word; see events._verify_body.
        "SCRIPTENGINE_EVENTS_VERIFY_EFFORT": "none",
    }

    def structure(_: Run) -> list[list[str]]:
        commands = [_cli("category-relations", "--series", s), _cli("alias-align", "--series", s), _cli("link", "--series", s)]
        if heading_abilities:
            commands.append(_cli("abilities", "--series", s))
        return commands

    def read(_: Run) -> list[list[str]]:
        # Events are read with the annotation guideline as the system
        # prompt, at low effort, every window: recall .83, precision .87 on
        # the blind gold, against .69 / .73 for the pass's short prompt. A
        # thinking-off screen in front of it is cheaper and lost seven points
        # of recall there, so it is off unless asked for (events.py has the
        # table).
        #
        # Line classes stay a separate request at low effort. Asked for in
        # the same answer as the events they cost twice the tokens and the
        # events lost six points of precision; with thinking off, a fifth of
        # the lines changed class (tools/gold_bench.py, 2026-11-22).
        commands = [
            _cli("events-extract", "--series", s, "--scope", "all", "--workers", str(run.workers),
                 "--read-effort", run.read_effort, "--screen-effort", run.screen_effort),
            # A second yes/no read of every stored event: a confidence
            # tier in `verified`, never a filter.
            _cli("events-verify", "--series", s, "--workers", str(run.in_flight)),
            # Ends by giving every line of a declared section or page type
            # its declared class (`line_classes`, `line_classes_by_page_type`),
            # so the claims pass below never reads a quotes section, a lyric
            # or a gallery page as events (playbook 4A).
            _cli("meaning-extract", "--series", s, "--workers", str(run.in_flight)),
            # After the classes: it reads the lines they marked as events.
            _cli("claims-extract", "--series", s, "--workers", str(run.in_flight)),
            _cli("relations", "--series", s, "--workers", str(run.workers), "--verify"),
        ]
        if has_abilities and not heading_abilities:
            commands.append(_cli("abilities", "--series", s, "--workers", str(run.workers)))
        return commands

    packets = run.paths.root / "packets"
    story = [str(title) for title in overrides.get("story_sections") or []]
    story_flag = ["--sections", ",".join(story)] if story else []

    def packet(mode: str, folder: str, *more: str) -> list[str]:
        return _tool("closing_packets.py", mode, "--series", s, "--out", str(packets / folder), *more)

    def brief(kind: str, *folders: str) -> list[str]:
        return _tool("closing_packets.py", "brief", "--series", s, "--kind", kind,
                     "--dir", ",".join(str(packets / folder) for folder in folders))

    steps = [
        Step("crawl", "fetch every page (restores raw wikitext)",
             lambda r: [_cli("crawl", "--series", s, "--start-url", r.start_url, "--refresh")],
             playbook=1, cost="most of an hour",
             on_disk=lambda r: r.paths.manifest.exists() and any(r.paths.wikitext.glob("*.json"))),
        Step("templates", "splice the wiki's rendering of inline templates, until none is left",
             lambda r: [_cli("resolve-templates", "--series", s)]
             + ([_cli("render-fill", "--series", s)] if r.overrides.get("render_fill") else []),
             until=(" 0 calls", 6), playbook=1),
        Step("index", "facts, graph, sections, chunks (no vectors); extraction rows are remapped, not wiped",
             lambda r: [_cli("index", "--series", s, "--no-embed", "--force")], playbook=1, cost="seconds"),
        Step("audit", "what the extractor understood; citation coverage",
             lambda r: [_cli("audit", "--series", s)], playbook=1),
        Step("containment", "tier 0: every sentence sits inside a chunk",
             lambda r: [_cli("chunk-containment", "--series", s)], playbook=1),
        Step("fidelity", "rendered page against parsed text, page by page",
             lambda r: [_tool("render_diff.py", "--series", s, "--fetch")], playbook=1),
        Step("structure", "what the wiki states by filing: category relations, aliases, heading-named abilities",
             structure, playbook=1),
        # The declarations are written BEFORE any model reads a line. Marvel
        # extracted first and re-resolved 48% of its rows; Made in Abyss
        # declared its quote, lyric and gallery lines last and paid for every
        # reading of them in between. The step writes what the store itself
        # shows and stops: a person reads the two reports and edits
        # overrides.yaml. `--no-network` here; the template search that asks
        # the wiki is run by hand (`suggest_declarations.py --series <id>`).
        Step("survey", "what this wiki needs declared, proposed from its own store; the run stops for a person to read it",
             lambda r: [_tool("survey_wiki.py", "--series", s),
                        _tool("suggest_declarations.py", "--series", s, "--no-network")],
             playbook=2, cost="seconds, then your reading", hands_over=True),
        Step("images", "the wiki's pictures with the labels it gives them (the cast portraits an anime pass needs)",
             lambda r: [_tool("fetch_images.py", "--series", s, "--download")],
             playbook=3, cost="under an hour for 3,321 files"),
        Step("read", "the model reads every line: events, line classes and participants, what happens in each event line, relationships",
             read, needs_model=True, env=window_env, playbook=4, cost="about 1 h"),
        Step("axis", "place rows on the time axis; the comprehension gate; which lines are told later than they happened",
             lambda r: [_cli("comprehension-gate", "--series", s, "--limit", "5"),
                        _cli("flashback", "--series", s, "--build")], playbook=5, cost="seconds"),
        Step("ledger", "the readers' verdicts, applied again by content (a no-op without a ledger)",
             lambda r: [_cli("ledger-apply", "--series", s)], playbook=5),
        # The two small layers are ruled on in full, each row by two readers
        # who do not see each other, under the series' RUBRIC.md; what they
        # split on a third person settles, and every kind of split becomes a
        # numbered ruling there. The events pass reaches .83 recall and .87
        # precision on the Jujutsu Kaisen gold and there is no gold for
        # another wiki. On Made in Abyss two readers ruled on its 1,174 event
        # rows: 979 kept, 21 corrected, 174 removed, 335 added that the
        # model had missed; the blind audit then found 297 of 299 right. It
        # comes before the check, which builds the state timeline from the
        # events a reader has ruled on.
        Step("review", "every event and relationship row as packets for two readers each; the run stops for their rulings",
             lambda r: [_tool("review_packets.py", "make", "--series", s, "--layer", "events"),
                        _tool("review_packets.py", "make", "--series", s, "--layer", "relations"),
                        _tool("review_packets.py", "brief", "--series", s)],
             playbook=6, cost="not metered; about 2 to 3M reader tokens for 1,404 rows read twice", hands_over=True),
        # A blind sample of every layer, 300 rows each, BEFORE the long
        # check: what it finds wrong is first looked at for a cause a rule
        # removes (on Made in Abyss: "finds" stored as gaining, "Early Life"
        # running on into the present, quotes classed as events). The
        # review's rulings are applied first, so the sample is of the rows
        # as they now stand.
        Step("first-audit", "apply the review's rulings; then a blind sample of every layer for stronger readers; the run stops for the audit and the rules it shows",
             lambda r: [_cli("ledger-apply", "--series", s), packet("audit", "first-audit"), brief("audit", "first-audit")],
             playbook=7, cost="2 min, 1 to 2M reader tokens", hands_over=True),
        # Every stored claim, line class and state change read again against
        # its whole section. The settings are the measured ones
        # (docs/PIPELINE.md, "Checking what was read"): the first reading is
        # the cheap screen, the second sees only what the first would change,
        # and a third only the rows those two split on. On 300 claims with
        # known answers thinking off caught 119 of 120 planted faults in 42
        # seconds; default depth caught 113 of 119 in seven and a half
        # minutes. Line classes keep low effort for the screen. Measured on
        # 2026-11-28 (600 stable Made in Abyss lines, 150 given a wrong class,
        # 100 a dropped main name): thinking off caught 137 of 150 classes but
        # 53 of 100 names and changed 35 of 349 right lines; low caught 141,
        # 83 and changed 18, for about five times the tokens. Not worth it.
        #
        # The second reading stays for every kind of row (playbook 4C): of
        # the 357 claim corrections Made in Abyss applied on two readings'
        # word, 242 were on rows that copy both ends from the line, 195 of
        # those were never covered by a reader pass, and one of the 357 was
        # later changed by a reader.
        #
        # Nothing is applied here. The step leaves what both readings agree
        # on in `proposed/<layer>.jsonl`; someone reads a sample of it, and
        # what stands is appended to ledger.jsonl for the `ledger` step.
        Step("check", "stored rows read again, cheaply: a screen of every row, a second reading of what it would change; proposals written, nothing applied",
             lambda r: [
                 _cli("read-check", "--series", s, "--layer", "claims", "--stance", "K", "--effort", "none"),
                 _cli("read-check", "--series", s, "--layer", "claims", "--stance", "R", "--effort", "low", "--needs", "K!=keep"),
                 _cli("read-check", "--series", s, "--layer", "meaning", "--stance", "K", "--effort", "low", "--batch", "10"),
                 _cli("read-check", "--series", s, "--layer", "meaning", "--stance", "R", "--effort", "low", "--needs", "K!=keep", "--batch", "10"),
                 # A third reading only for rows the two split on, at low
                 # effort (1,400 lines in eleven minutes), and it counts only
                 # where it sides with one of them. It is not idle: 93 of the
                 # 357 claim corrections and 1,151 of 2,254 class corrections
                 # applied on Made in Abyss needed it.
                 _cli("read-check", "--series", s, "--layer", "claims", "--stance", "J", "--effort", "low"),
                 _cli("read-check", "--series", s, "--layer", "meaning", "--stance", "J", "--effort", "low", "--batch", "10"),
                 _cli("claims-extract", "--series", s, "--fill-empty"),
                 # What was said, put back from the line (no model). After
                 # the readings, not at write time (playbook 4E): where a
                 # reading or a reader filled the object of such a row, the
                 # rule would have written other words in 10 cases of 52.
                 _cli("claims-extract", "--series", s, "--fill-clauses"),
                 # Who "they" and "it" are, asked at two depths. Six minutes
                 # of the card; what it leaves goes to the readers (4D).
                 _cli("pronouns", "--series", s, "--reading", "A", "--effort", "none"),
                 _cli("pronouns", "--series", s, "--reading", "B", "--effort", "low"),
                 # What the ends pronouns leave stand for ("the team", "her arm", "the creature"), one end at a time
                 # with a scene card from the wiki and a quoted answer code checks (resolve v3, 2026-11-25).
                 _cli("resolve", "--series", s, "--effort", "low"),
                 _cli("states", "--series", s, "--build"),
                 _cli("read-check", "--series", s, "--layer", "states", "--stance", "K", "--effort", "low"),
                 _cli("read-check", "--series", s, "--layer", "states", "--stance", "R", "--effort", "low", "--needs", "K!=remove"),
                 _cli("read-check", "--series", s, "--layer", "states", "--stance", "J", "--effort", "low"),
                 _cli("states", "--series", s, "--settle"),
                 _cli("read-check", "--series", s, "--layer", "claims", "--report", "--to-ledger", str(run.paths.root / "proposed" / "claims.jsonl")),
                 _cli("read-check", "--series", s, "--layer", "meaning", "--report", "--to-ledger", str(run.paths.root / "proposed" / "meaning.jsonl")),
                 _cli("pronouns", "--series", s, "--to-ledger", str(run.paths.root / "proposed" / "pronouns.jsonl")),
                 _cli("resolve", "--series", s, "--to-ledger", str(run.paths.root / "proposed" / "resolve.jsonl")),
             ], needs_model=True, playbook=9, cost="under 1 h from scratch"),
        # What the cheap model cannot settle, as packets: one reader a
        # packet. `screen` leaves out the rows the three folders before it
        # already hold, and is piloted on two packets before the rest go.
        Step("readers", "packets for stronger readers: what the model could not settle, worked-out names, story lines not classed as events, likely faults; the run stops for them",
             lambda r: [packet("fix", "fix"), packet("worked-out", "worked-out"),
                        packet("narrative", "narrative", *story_flag),
                        packet("screen", "screen", *story_flag, "--read",
                               ",".join(str(packets / folder) for folder in ("fix", "worked-out", "narrative"))),
                        brief("fixes", "fix", "worked-out", "narrative", "screen")],
             playbook=10, cost="1 to 2 min a run; 0.7 to 1.2 thousand reader tokens a row", hands_over=True),
        # The readers' lines are in ledger.jsonl by now. The state timeline
        # and the flashbacks are rebuilt from the corrected claims, and the
        # rulings on them replayed (a ruling on a state row is stored as a
        # reading, which `--settle` lets stand over the model's).
        Step("final-audit", "apply the readers' verdicts, rebuild states and flashbacks, then the final blind sample; the run stops for it",
             lambda r: [_cli("ledger-apply", "--series", s),
                        _cli("claims-extract", "--series", s, "--fill-clauses"),
                        _cli("flashback", "--series", s, "--build"),
                        _cli("states", "--series", s, "--build"),
                        _cli("ledger-apply", "--series", s),
                        _cli("states", "--series", s, "--settle"),
                        packet("audit", "final-audit", "--seed", "2412"),
                        brief("audit", "final-audit")],
             playbook=11, cost="2 min, about 0.9M reader tokens for two layers", hands_over=True),
        # The rebuild wipes what `structure` added (category edges, aliases,
        # heading abilities are re-derived, not remapped), so those commands
        # run again straight after it. Without them Made in Abyss came out of
        # the embedding step 43 edges and 127 facts short, with no error.
        Step("embed", "the full index with vectors (needs the card: stop the extraction server first)",
             lambda r: [_cli("index", "--series", s, "--force"), *structure(r),
                        _cli("comprehension-gate", "--series", s, "--limit", "5"),
                        _cli("ledger-apply", "--series", s)], optional=True, playbook=12, cost="minutes"),
    ]
    panel = str(run.paths.root / "tier1_panel.json")
    steps.append(Step(
        "recall", "tier 1: every panel sentence asked of the qa door with its page named; rosters whole, chapters in order, stored rows served (one API worker)",
        lambda r: (
            ([] if Path(panel).exists() else [_cli("chunk-containment", "--series", s, "--make-panel", panel)])
            # The qa door is the one built to return any sentence, so it gets
            # the whole panel, with the page named in each probe: a wiki tells
            # one event on its chapter page, its episode page and three
            # character pages, and a bare sentence cannot say which telling
            # it wants (459 of Made in Abyss's 734 word-for-word misses were
            # a sibling page answering).
            + [_cli("chunk-containment", "--series", s, "--panel", panel, "--door", "qa", "--mode", "scoped")]
            # The other two doors order a story and answer list questions,
            # and a sentence sweep is the wrong test for that: the full panel
            # on them took 35 minutes to report 13% and 1%. They get their
            # own: every declared roster back whole, every chapter's beats in
            # the page's order. And the rows the reading passes stored are
            # asked for the way the sweep asks for sentences.
            + [_tool("door_check.py", "--series", s), _tool("understood_check.py", "--series", s)]
        ),
        optional=True, needs_api=True, playbook=12, cost="42 min once; 2 to 5 min after a later change",
    ))
    if has_anime:
        steps += [
            Step("anime-import", "subtitles and chapter marks out of the video files",
                 lambda r: [_cli("anime-import", "--series", s, "--root", r.anime_root)], optional=not run.anime_root,
                 playbook=13),
            Step("anime-shots", "every cut, frame-accurate", lambda r: [_cli("anime-shots", "--series", s)], playbook=13),
            Step("anime-sheets", "shots laid out on stamped sheets and panels",
                 lambda r: [_cli("anime-sheets", "--series", s)], playbook=13),
            Step("anime-scenes", "the vision model describes every shot and names who speaks",
                 lambda r: [_cli("anime-scenes", "--series", s, "--workers", str(run.workers))], needs_model=True,
                 playbook=13, cost="about 2.5 h for 13,497 shots"),
            Step("anime-group", "shots grouped into scenes on cut boundaries",
                 # `--empty` after it: a window the model did not answer is asked
                 # again in halves; six such windows stood as empty scenes on
                 # Made in Abyss until someone searched for what was in them.
                 lambda r: [_cli("anime-group", "--series", s), _cli("anime-group", "--series", s, "--empty")],
                 needs_model=True, playbook=13),
            Step("anime-build", "the store an edit reads: shots, scenes, lines with exact times",
                 lambda r: [_cli("anime-build", "--series", s)], playbook=13),
            # What the store shows wrong without a frame, then a second look
            # at those shots only (3.7% on Made in Abyss): low effort first,
            # the server's own depth for the third look where the two differ.
            # Who speaks: the words alone are read first (no picture, ten
            # minutes for 13,000 lines), and a shot is looked at again only
            # while one of its lines has no two witnesses agreeing. On Made
            # in Abyss two looks at the same frames gave another speaker for
            # one line in five; the words and a look agreeing is what
            # settles a line.
            #
            # Both later looks stay (playbook 4F): replayed from the stored
            # looks, leaving out the third loses 122 of 1,264 speaker
            # corrections and all 237 names added to shots, and the narrow
            # set of shots first proposed holds 656 of the 1,231 lines the
            # looks settled.
            Step("anime-check", "who speaks, by two witnesses; flagged and unsettled shots looked at again at full frame size; corrections laid over the store",
                 lambda r: [_cli("anime-check", "--series", s, "--speakers", "--effort", "low", "--workers", str(run.workers)),
                            _cli("anime-check", "--series", s, "--look", "2", "--unsettled", "--effort", "low", "--workers", str(run.workers)),
                            _cli("anime-check", "--series", s, "--look", "3", "--unsettled", "--effort", "low", "--workers", str(run.workers)),
                            _cli("anime-check", "--series", s, "--reconcile"),
                            _cli("anime-build", "--series", s)], needs_model=True,
                 playbook=14, cost="about 20 min for the words, up to 2 h 47 min for the looks"),
        ]
    # Last, whatever ran: every layer as have / of. The four standing gates
    # are not run from here (they need the card to themselves and the API
    # up); the step's log says so.
    steps.append(Step("status", "every layer as have / of, written to reports/<series>/STATUS.md; then run the four standing gates by hand",
                      lambda r: [_cli("status", "--series", s, "--write")], playbook=15,
                      cost="seconds; the gates 35 min in the background"))
    return steps


def state_path(paths: SeriesPaths) -> Path:
    return paths.root / "pipeline.json"


def load_state(paths: SeriesPaths) -> dict[str, Any]:
    path = state_path(paths)
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}


def model_reachable(base_url: str) -> bool:
    import httpx

    try:
        return httpx.get(base_url.rstrip("/") + "/models", timeout=5).status_code == 200
    except Exception:  # noqa: BLE001 - any failure is "not reachable"
        return False


def api_url() -> str:
    return os.environ.get("SCRIPTENGINE_API_BASE", "http://127.0.0.1:8000").rstrip("/")


def api_reachable() -> bool:
    import httpx

    try:
        return httpx.get(api_url() + "/health", timeout=5).status_code == 200
    except Exception:  # noqa: BLE001 - any failure is "not reachable"
        return False


def run_pipeline(
    run: Run,
    start_from: str = "",
    until: str = "",
    only: list[str] | None = None,
    skip: list[str] | None = None,
    redo: bool = False,
    include_optional: bool = False,
    say: Callable[[str], None] = print,
) -> dict[str, Any]:
    """Run the steps that are owed. Stops at the first step that fails."""
    run.overrides = load_overrides(run.paths)
    steps = steps_for(run)
    names = [step.name for step in steps]
    for asked in [start_from, until, *(only or []), *(skip or [])]:
        if asked and asked not in names:
            raise ValueError(f"no step named {asked!r}; steps are: {', '.join(names)}")
    state = load_state(run.paths)
    first = names.index(start_from) if start_from else 0
    last = names.index(until) if until else len(names) - 1
    log_dir = run.paths.root / "pipeline"
    log_dir.mkdir(parents=True, exist_ok=True)
    llm_url = os.environ.get("SCRIPTENGINE_LLM_BASE_URL", "")

    for position, step in enumerate(steps):
        if only:
            if step.name not in only:
                continue
        else:
            if position < first or position > last or step.name in (skip or []):
                continue
            if step.optional and not include_optional and step.name != start_from:
                say(f"  skip  {step.name}: optional (ask for it by name)")
                continue
            # A step asked for with --from runs again, and so does everything
            # after it: its output is their input.
            done = (state.get(step.name) or {}).get("status") == "ok"
            if done and not redo and not start_from:
                say(f"  done  {step.name}")
                continue
            if step.name not in state and step.on_disk is not None and not redo and not start_from and step.on_disk(run):
                say(f"  done  {step.name} (on disk, not run from here; `--only {step.name}` runs it again)")
                continue
        if step.name == "crawl" and not run.start_url:
            raise ValueError("the crawl needs --start-url (any page of the wiki)")
        if step.name == "crawl" and not run.paths.overrides.exists() and not os.environ.get("SCRIPTENGINE_ALLOW_NO_OVERRIDES"):
            # Without overrides the MediaWiki-wide skip defaults apply, which
            # treat "Stubs" categories as empty pages (Heavenly Delusion lost
            # 142 of 226). Start from franchise_kit/overrides.template.yaml.
            raise ValueError(
                f"no {run.paths.overrides}: copy franchise_kit/overrides.template.yaml there first "
                "(its skip_patterns: [] keeps stub pages), or set SCRIPTENGINE_ALLOW_NO_OVERRIDES=1 "
                "to crawl with the engine defaults."
            )
        if step.needs_model and not model_reachable(llm_url):
            raise RuntimeError(
                f"step {step.name!r} calls the model and nothing answers at {llm_url or '(SCRIPTENGINE_LLM_BASE_URL unset)'}."
                " Start the extraction server, or run up to the step before with --until."
            )
        if step.needs_api and not api_reachable():
            raise RuntimeError(
                f"step {step.name!r} asks the retrieval API and nothing answers on {api_url()}."
                " Stop the extraction server, start the API (`python -m scriptengine.api.main`) and run this step again."
            )
        say(f"  run   {step.name}: {step.what}")
        started = time.time()
        tail = ""
        code = 0
        log = (log_dir / f"{step.name}.log").open("w", encoding="utf-8")
        environment = dict(os.environ, **step.env)
        for command in step.commands(run):
            repeats = step.until[1] if step.until else 1
            for _ in range(repeats):
                log.write(f"$ {' '.join(command[1:])}\n")
                done_process = subprocess.run(command, capture_output=True, text=True, env=environment, check=False)
                output = (done_process.stdout or "") + (done_process.stderr or "")
                log.write(output + "\n")
                log.flush()
                # A hand-over's last command prints what to start: kept whole.
                tail = output if step.hands_over else output[-1800:]
                code = done_process.returncode
                if code == 2 and len(command) > 3 and command[3] in REPORTS_WITH_CODE_2:
                    code = 0
                if code != 0 or not step.until or step.until[0] in output or "nothing to resolve" in output:
                    break
            if code != 0:
                break
        log.close()
        state[step.name] = {
            "status": "ok" if code == 0 else "failed", "code": code, "handed_over": bool(step.hands_over and code == 0),
            "seconds": round(time.time() - started, 1),
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "tail": tail,
        }
        # Anything after a step that ran again is stale by definition.
        for later in names[position + 1 :]:
            if later in state and not only:
                state[later]["status"] = "stale"
        state_path(run.paths).write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        say(f"        {state[step.name]['status']} in {state[step.name]['seconds']} s  (log: {log_dir / (step.name + '.log')})")
        if code != 0:
            say(tail[-600:])
            break
        if step.hands_over:
            # The last command printed what to start; it is the whole point
            # of the step, so it is shown in full.
            say(tail)
            if not only:
                say(f"  stop  {step.name} hands over to a person. When that is done: pipeline --series {run.series}"
                    " (it carries on from the next step).")
                break
    return state
