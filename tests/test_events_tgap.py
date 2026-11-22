"""T-GAP: the extraction path is tested end to end without a network.

The council's gap: no test ever drove `extract_events_series` with a model, so
the read path (scope plan, passages, gates, store) and the write path were only
exercised in pieces. Two tests close it:

* a stub-LLM integration test drives the whole driver -- `scope_plan` to
  `save_events` -- with a canned answer, and checks the row that lands in the
  store and the accounting around it (one event kept, the unquoted lead
  candidate counted, a re-run cached);
* a CLI dry-run smoke proves `events-extract --dry-run` lists what it would
  read and constructs no model at all.
"""

from __future__ import annotations

import json

import pytest

from scriptengine.cli import app as cli_app
from scriptengine.config import SeriesPaths, Settings, get_settings
from scriptengine.ingest import events
from scriptengine.stores.facts import FactStore

# The one answer the model ever gives. `fought` is in the closed eventive set;
# the quote is verbatim in the Plot section and in no other passage, so the
# section row is kept and the lead candidate is the counted `unquoted` class.
ANSWER = {
    "events": [
        {
            "subject": "Steve",
            "verb": "fought",
            "object": "Peggy",
            "quote": "Steve fights Peggy at the laboratory",
        }
    ]
}


class StubLLMClient:
    """`LLMClient`'s surface, canned: `available` + `complete`, no network."""

    instances: list[StubLLMClient] = []

    def __init__(self, settings: Settings | None = None, workdir: str = "") -> None:
        self.settings = settings
        self.calls: list[str] = []
        type(self).instances.append(self)

    def available(self) -> bool:
        return True

    def complete(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.2,
        max_tokens: int = 1024,
        extra_body: dict | None = None,
    ) -> str:
        self.calls.append(prompt)
        return json.dumps(ANSWER)


class NoModelAllowed:
    """A model constructor that fails loudly if a dry run ever reaches it."""

    attempts = 0

    def __new__(cls, *args: object, **kwargs: object) -> "NoModelAllowed":
        cls.attempts += 1
        raise AssertionError("the dry run must not construct a model")


@pytest.fixture()
def series(tmp_path, monkeypatch):
    """One indexed series: an event page, two resolved characters, no axis."""
    root = tmp_path / "tgap"
    root.mkdir()
    store = FactStore(root / "facts.db")
    store.initialise()
    doc = store.add_document(
        title="Test Arc", url="", page_type="event",
        infobox_template="Event Infobox",
        lead="The arc opens with Steve fighting Peggy.",
        word_count=8, revid=1, fetched_at="",
    )
    # 21 words: above the 20-word prose floor `placement_pages` applies, so the
    # event page weighs into the placement queue (a shorter section would leave
    # it out and the driver would read nothing).
    section = store.add_section(
        document_id=doc, title="Plot", breadcrumb="Test Arc/Plot", level=2,
        ordinal=0,
        text=("The laboratory explodes as Steve fights Peggy at the laboratory"
              " and the fight continues for several minutes before Steve"
              " finally wins."),
        word_count=21,
    )
    # The character nodes must be backed by their own character pages: a node
    # backed by a placement-type (container) page is excluded from the
    # participant pool, so events cannot point at it.
    steve_doc = store.add_document(
        title="Steve", url="", page_type="character",
        infobox_template="Character Infobox",
        lead="Steve is a character in the series.",
        word_count=7, revid=1, fetched_at="",
    )
    peggy_doc = store.add_document(
        title="Peggy", url="", page_type="character",
        infobox_template="Character Infobox",
        lead="Peggy is a character in the series.",
        word_count=7, revid=1, fetched_at="",
    )
    steve = store.add_node("Steve", "character", steve_doc)
    peggy = store.add_node("Peggy", "character", peggy_doc)
    store.commit()
    store.close()

    StubLLMClient.instances = []
    settings = Settings(series_root=tmp_path, llm_model="stub")
    monkeypatch.setattr(events, "LLMClient", StubLLMClient)
    yield SeriesPaths(name="tgap", root=root), settings, section, steve, peggy


def test_driver_stores_the_stubbed_event(series):
    paths, settings, section, steve, peggy = series
    report = events.extract_events_series(paths, settings=settings)

    # One page considered and extracted; the section row stored, nothing failed.
    assert report["considered"] == 1
    assert report["extracted"] == 1
    assert report["failed"] == 0
    assert report["events"] == 1
    assert report["proposed"] == 1
    assert report["kept"] == 1
    assert StubLLMClient.instances and len(StubLLMClient.instances[0].calls) == 1

    with FactStore(paths.facts_db) as store:
        store.ensure_events()
        row = store.connection.execute(
            "SELECT subject_node, verb, object_node, section_id, quote"
            " FROM events WHERE arc_key = 'Test Arc'"
        ).fetchone()
    assert row is not None
    assert row["subject_node"] == steve
    assert row["verb"] == "fought"
    assert row["object_node"] == peggy
    assert row["section_id"] == section
    assert row["quote"] == "Steve fights Peggy at the laboratory"


def test_driver_caches_the_rerun(series):
    paths, settings = series[0], series[1]
    events.extract_events_series(paths, settings=settings)
    calls_after_first = len(StubLLMClient.instances[0].calls)

    report = events.extract_events_series(paths, settings=settings)
    assert report["cached"] == 1
    assert report["extracted"] == 0
    assert len(StubLLMClient.instances[0].calls) == calls_after_first


def test_all_scope_reads_the_lead_and_counts_the_unquoted(series):
    paths, settings, _, _, _ = series
    report = events.extract_events_series(
        paths, settings=settings, scope="all"
    )

    # The all scope adds the lead passage: two model calls, and the lead's
    # candidate -- whose quote is verbatim in no lead sentence -- is the
    # counted `unquoted` class, not a silence.
    assert len(StubLLMClient.instances[0].calls) == 2
    assert report["events"] == 1
    assert report["dropped"]["unquoted"] == 1


def test_cli_dry_run_lists_pages_and_calls_no_model(series, tmp_path, monkeypatch):
    paths, settings = series[0], series[1]
    NoModelAllowed.attempts = 0
    monkeypatch.setattr(events, "LLMClient", NoModelAllowed)
    monkeypatch.setenv("SCRIPTENGINE_SERIES_ROOT", str(tmp_path))
    get_settings.cache_clear()
    try:
        from typer.testing import CliRunner

        result = CliRunner().invoke(
            cli_app, ["events-extract", "--series", "tgap", "--dry-run"]
        )
        assert result.exit_code == 0, result.output
        assert "would be read" in result.output
        assert "Test Arc" in result.output
        assert "Plot" in result.output
        assert NoModelAllowed.attempts == 0
    finally:
        get_settings.cache_clear()

def test_a_small_page_is_read_per_passage_as_grid_windows(series, monkeypatch):
    """The 2026-09-29 packed read is retired (windowing-100 council
    2026-09-30: a joined read is a sub-topic boundary violation by
    construction). A small page is read per passage as whole-sentence
    grid windows -- the Plot section and the lead, one window each here --
    and the row is still anchored to the passage that holds its quote
    (the section)."""
    from scriptengine.ingest.windows import build_windows

    paths, settings, section, steve, peggy = series
    report = events.extract_events_series(
        paths, settings=settings, scope="all"
    )

    with FactStore(paths.facts_db) as store:
        plot_text = store.connection.execute(
            "SELECT text FROM sections WHERE id = ?", (section,)
        ).fetchone()[0]
        lead_text = store.connection.execute(
            "SELECT lead FROM documents WHERE title = 'Test Arc' COLLATE NOCASE"
        ).fetchone()[0]
    expected = (
        len(build_windows("Test Arc", "Plot", plot_text.strip(), gen=events.CURRENT_GEN))
        + len(build_windows("Test Arc", "lead", lead_text.strip(), gen=events.CURRENT_GEN))
    )
    assert len(StubLLMClient.instances[0].calls) == expected == 2
    assert report["events"] == 1
    # The lead's window does not carry the answer's quote ("Steve fights
    # Peggy at the laboratory" is in the Plot section, not the lead), so
    # the row proposed for that read is dropped as unquoted -- the
    # window-level G1 at the extractor, working as designed.
    assert report["dropped"]["unquoted"] == 1
    with FactStore(paths.facts_db) as store:
        store.ensure_events()
        row = store.connection.execute(
            "SELECT section_id, passage, subject_node, object_node FROM events"
        ).fetchone()
    assert row["section_id"] == section and row["passage"] == ""
    assert (row["subject_node"], row["object_node"]) == (steve, peggy)


def test_the_pack_env_is_retired(series, monkeypatch):
    """`SCRIPTENGINE_EVENTS_PACK_CHARS` died with the packed read
    (windowing-100 council 2026-09-30): setting it changes nothing -- the
    page is read per passage either way."""
    paths, settings, _, _, _ = series
    monkeypatch.setenv("SCRIPTENGINE_EVENTS_PACK_CHARS", "50")
    events.extract_events_series(paths, settings=settings, scope="all")
    assert len(StubLLMClient.instances[0].calls) == 2


def test_the_model_mention_is_stored_beside_the_resolved_name(series):
    """R12: the raw mention survives, so a resolver fix can re-resolve stored
    rows instead of re-reading the corpus."""
    paths, settings, _, _, _ = series
    events.extract_events_series(paths, settings=settings)
    with FactStore(paths.facts_db) as store:
        store.ensure_events()
        row = store.connection.execute(
            "SELECT subject_mention, object_mention FROM events").fetchone()
    assert (row["subject_mention"], row["object_mention"]) == ("Steve", "Peggy")


def test_a_reread_that_finds_nothing_clears_the_old_rows(series, monkeypatch):
    """A passage re-read under a new model or prompt that yields no rows must
    not keep the previous run's rows (2026-09-29 model trials: 23 stale rows
    survived on re-read pages)."""
    paths, settings, _, _, _ = series
    events.extract_events_series(paths, settings=settings)

    class EmptyStub(StubLLMClient):
        def complete(self, prompt, system="", temperature=0.2,
                     max_tokens=1024, extra_body=None):
            self.calls.append(prompt)
            return json.dumps({"events": []})

    monkeypatch.setattr(events, "LLMClient", EmptyStub)
    report = events.extract_events_series(paths, settings=settings, refresh=True)
    assert report["extracted"] == 1 and report["events"] == 0
    with FactStore(paths.facts_db) as store:
        store.ensure_events()
        left = store.connection.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    assert left == 0


def test_a_wiki_declares_its_extra_verbs(tmp_path):
    """events: extra_verbs extends the closed set for that wiki only; a wiki
    that declares nothing keeps the shared set (JJK/CSM byte-identical)."""
    store = FactStore(tmp_path / "facts.db")
    store.initialise()
    assert events.eventive_verbs(store) == events.EVENTIVE_VERBS
    (tmp_path / "overrides.yaml").write_text(
        "events:\n  extra_verbs: [defeated, Escaped]\n", encoding="utf-8")
    assert events.eventive_verbs(store) == events.EVENTIVE_VERBS | {"defeated", "escaped"}
    store.close()


def test_null_object_is_self_only_for_awakened_and_incomplete_otherwise(series, monkeypatch):
    paths, settings, _, steve, _ = series

    class NullObjectStub(StubLLMClient):
        def complete(self, prompt, system="", temperature=0.2,
                     max_tokens=1024, extra_body=None):
            self.calls.append(prompt)
            return json.dumps({"events": [
                {"subject": "Steve", "verb": "awakened", "object": None,
                 "quote": "Steve fights Peggy at the laboratory"},
                {"subject": "Steve", "verb": "fought", "object": None,
                 "quote": "Steve fights Peggy at the laboratory"},
            ]})

    monkeypatch.setattr(events, "LLMClient", NullObjectStub)
    report = events.extract_events_series(paths, settings=settings)
    assert report["dropped"]["incomplete"] == 1
    with FactStore(paths.facts_db) as store:
        store.ensure_events()
        rows = store.connection.execute(
            "SELECT verb, subject_node, object_node FROM events").fetchall()
    assert [(r["verb"], r["subject_node"], r["object_node"]) for r in rows] == [
        ("awakened", steve, steve)]


def test_the_system_prompt_describes_only_the_wikis_verbs():
    shared = events.system_prompt(events.EVENTIVE_VERBS)
    extended = events.system_prompt(events.EVENTIVE_VERBS | {"defeated"})
    assert "- defeated:" not in shared and "- defeated:" in extended
    # The page never enters the shared prefix (the prefix cache's premise).
    assert "{page}" not in shared and "Page:" not in shared


def test_verify_sets_the_confidence_flag_and_skips_checked_rows(series, monkeypatch):
    paths, settings, _, _, _ = series
    events.extract_events_series(paths, settings=settings)

    class YesStub(StubLLMClient):
        def complete(self, prompt, system="", temperature=0.2,
                     max_tokens=1024, extra_body=None):
            self.calls.append(prompt)
            assert "Steve fights Peggy at the laboratory" in prompt
            assert "- fought:" in system
            return "Yes"

    monkeypatch.setattr(events, "LLMClient", YesStub)
    tally = events.verify_events(paths, settings=settings, workers=2)
    assert tally["checked"] == 1 and tally["yes"] == 1
    with FactStore(paths.facts_db) as store:
        store.ensure_events()
        assert store.connection.execute(
            "SELECT verified FROM events").fetchone()[0] == 1
    assert events.verify_events(paths, settings=settings)["checked"] == 0


def test_an_empty_reply_is_retried_before_the_page_fails(series, monkeypatch):
    paths, settings, _, _, _ = series
    from scriptengine.llm.client import LLMUnavailable

    class FlakyStub(StubLLMClient):
        empties = 2

        def complete(self, prompt, system="", temperature=0.2,
                     max_tokens=1024, extra_body=None):
            self.calls.append(prompt)
            if type(self).empties:
                type(self).empties -= 1
                raise LLMUnavailable("stub returned no content.")
            return json.dumps(ANSWER)

    monkeypatch.setattr(events, "LLMClient", FlakyStub)
    report = events.extract_events_series(paths, settings=settings)
    assert report["failed"] == 0 and report["events"] == 1


def _answer_stub(entries):
    class Stub(StubLLMClient):
        def complete(self, prompt, system="", temperature=0.2,
                     max_tokens=1024, extra_body=None):
            self.calls.append(prompt)
            return json.dumps({"events": entries})
    return Stub


QUOTE = "Steve fights Peggy at the laboratory"


def test_a_self_object_on_a_non_self_verb_is_a_counted_drop(series, monkeypatch):
    # G3 (2026-09-29 JJK verification): "Mei Mei captured Mei Mei".
    paths, settings, *_ = series
    monkeypatch.setattr(events, "LLMClient", _answer_stub([
        {"subject": "Steve", "verb": "fought", "object": "Steve", "quote": QUOTE},
    ]))
    report = events.extract_events_series(paths, settings=settings)
    assert report["dropped"]["self_object"] == 1
    assert report["events"] == 0


def test_a_movement_to_a_person_is_dropped_only_where_places_are_declared(series, monkeypatch):
    # G4: arrived/departed takes a place. Inert on a wiki that declares no
    # `events: place_types:` -- the row is kept exactly as before.
    paths, settings, *_ = series
    monkeypatch.setattr(events, "LLMClient", _answer_stub([
        {"subject": "Steve", "verb": "arrived", "object": "Peggy", "quote": QUOTE},
    ]))
    report = events.extract_events_series(paths, settings=settings)
    assert report["events"] == 1 and report["dropped"]["shape"] == 0
    (paths.root / "overrides.yaml").write_text(
        "events:\n  place_types: [location]\n", encoding="utf-8")
    report = events.extract_events_series(paths, settings=settings, refresh=True)
    assert report["events"] == 0 and report["dropped"]["shape"] == 1


def test_the_trace_records_the_window_and_the_raw_answer(series, monkeypatch, tmp_path):
    paths, settings, *_ = series
    trace = tmp_path / "trace.jsonl"
    monkeypatch.setenv("SCRIPTENGINE_EVENTS_TRACE", str(trace))
    events.extract_events_series(paths, settings=settings)
    lines = [json.loads(line) for line in trace.read_text().splitlines()]
    assert lines, "every model call is traced"
    assert all(line["page"] == "Test Arc" for line in lines)
    assert any("Steve fights Peggy" in line["window"] for line in lines)
    assert all(json.loads(line["answer"]) == ANSWER for line in lines)
    assert all(line["prompt_version"] == events.PROMPT_VERSION for line in lines)


def test_no_trace_is_written_when_unset(series, monkeypatch, tmp_path):
    paths, settings, *_ = series
    monkeypatch.delenv("SCRIPTENGINE_EVENTS_TRACE", raising=False)
    events.extract_events_series(paths, settings=settings)
    assert not list(tmp_path.glob("*.jsonl"))


def test_a_clause_fanned_out_over_a_crowd_is_a_counted_drop():
    # 2026-09-29 JJK pilot: one "enter the room" clause became 42 `met` rows.
    quote = "Steve and Peggy enter the room"
    crowd = [
        {"subject_name": "Steve", "subject_mention": "Steve", "verb": "met",
         "object_name": f"Bystander {i}", "object_mention": f"Bystander {i}",
         "quote": quote}
        for i in range(8)
    ]
    named = {"subject_name": "Steve", "subject_mention": "Steve", "verb": "met",
             "object_name": "Peggy", "object_mention": "Peggy", "quote": quote}
    dropped = events._fanout(crowd + [named])
    assert len(dropped) == 8 and id(named) not in dropped
    # A group reference of a few people ("greets them") stands.
    assert events._fanout(crowd[:4]) == set()


def test_a_page_that_yields_nothing_is_not_read_again(series, monkeypatch):
    """The read is recorded apart from the rows. A page the pass read and
    found no event on had no row to say so, so every run read it again: 443
    of Made in Abyss's 650 pages on the second run (2026-11-22)."""
    paths, settings = series[0], series[1]
    monkeypatch.setattr(StubLLMClient, "complete", lambda self, *a, **k: '{"events": []}')
    first = events.extract_events_series(paths, settings=settings)
    assert (first["extracted"], first["events"]) == (1, 0)

    def not_again(self, *a, **k):
        raise AssertionError("the page was read a second time")

    monkeypatch.setattr(StubLLMClient, "complete", not_again)
    second = events.extract_events_series(paths, settings=settings)
    assert (second["cached"], second["extracted"]) == (1, 0)
    # A new prompt version is still a reason to read it.
    monkeypatch.setattr(events, "PROMPT_VERSION", "events-test-next")
    monkeypatch.setattr(StubLLMClient, "complete", lambda self, *a, **k: '{"events": []}')
    assert events.extract_events_series(paths, settings=settings)["extracted"] == 1


def test_two_readings_keep_the_careful_answer_and_trust_an_empty_screen(series, monkeypatch):
    """The screen decides whether a window is worth a careful read; the rows
    come from the careful read. The screen thinks as little as the server
    allows (`none`): on the JJK gold that screen followed by the careful read
    scored recall .74 / precision .90, against .62 / .66 for low effort alone."""
    paths, settings = series[0], series[1]
    efforts = []
    screen = '{"events": [{"quote": "Steve fights Peggy at the laboratory", "subject": "Steve", "verb": "met", "object": "Peggy"}]}'
    careful = '{"events": [{"quote": "Steve fights Peggy at the laboratory", "subject": "Steve", "verb": "fought", "object": "Peggy"}]}'

    systems = []

    def complete(self, prompt, system="", temperature=0.2, max_tokens=1024, extra_body=None):
        efforts.append((extra_body or {}).get("reasoning_effort", "default"))
        systems.append(system)
        return screen if (extra_body or {}).get("reasoning_effort") == "none" else careful

    monkeypatch.setenv("SCRIPTENGINE_EVENTS_READ_EFFORT", "default")
    monkeypatch.setenv("SCRIPTENGINE_EVENTS_SCREEN_EFFORT", "none")
    monkeypatch.setattr(StubLLMClient, "complete", complete)
    report = events.extract_events_series(paths, settings=settings)
    assert efforts == ["none", "default"]
    # The careful reading is the annotation guideline, not the screen's
    # prompt read again: effort alone left precision at .70.
    assert "GUIDELINE" in systems[1] and "GUIDELINE" not in systems[0]
    assert (report["reread"], report["screened_out"]) == (1, 0)
    with FactStore(paths.facts_db) as store:
        row = store.connection.execute("SELECT verb, prompt_version FROM events").fetchone()
    assert row["verb"] == "fought"
    assert row["prompt_version"].endswith("+screen:none+read:guide@default")

    # An empty screen is the answer: no second request.
    efforts.clear()
    monkeypatch.setattr(StubLLMClient, "complete", lambda self, *a, **k: efforts.append("asked") or '{"events": []}')
    report = events.extract_events_series(paths, settings=settings, refresh=True)
    assert efforts == ["asked"] and report["screened_out"] == 1 and report["events"] == 0


def test_an_earlier_trace_can_flag_a_window_but_never_excuse_one(series, monkeypatch, tmp_path):
    """A paid-for run's answers are a second screen. Where it found an event
    the window goes straight to the careful read; where it found none the
    screen is still asked, because the low-effort trace let go of 8 of the 116
    windows the careful read finds events in."""
    paths, settings = series[0], series[1]
    found = '{"events": [{"quote": "Steve fights Peggy at the laboratory", "subject": "Steve", "verb": "fought", "object": "Peggy"}]}'
    trace = tmp_path / "trace.jsonl"
    monkeypatch.setenv("SCRIPTENGINE_EVENTS_TRACE", str(trace))
    monkeypatch.setattr(StubLLMClient, "complete", lambda self, *a, **k: found)
    events.extract_events_series(paths, settings=settings)
    monkeypatch.delenv("SCRIPTENGINE_EVENTS_TRACE")
    assert trace.read_text(encoding="utf-8").strip()

    efforts = []

    def complete(self, prompt, system="", temperature=0.2, max_tokens=1024, extra_body=None):
        efforts.append((extra_body or {}).get("reasoning_effort", "default"))
        return found

    monkeypatch.setenv("SCRIPTENGINE_EVENTS_READ_EFFORT", "default")
    monkeypatch.setenv("SCRIPTENGINE_EVENTS_SCREEN_EFFORT", "none")
    monkeypatch.setenv("SCRIPTENGINE_EVENTS_SCREEN_TRACE", str(trace))
    monkeypatch.setattr(StubLLMClient, "complete", complete)
    monkeypatch.setattr(events, "_SCREEN_CACHE", {})
    report = events.extract_events_series(paths, settings=settings)
    assert efforts == ["default"] and report["screen_from_trace"] == 1 and report["reread"] == 1

    # The same trace, saying "no event": the screen is asked all the same.
    trace.write_text(trace.read_text(encoding="utf-8").replace("Steve fights Peggy at the laboratory", "x"), encoding="utf-8")
    lines = [__import__("json").loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
    for line in lines:
        line["answer"] = '{"events": []}'
    trace.write_text("".join(__import__("json").dumps(line) + "\n" for line in lines), encoding="utf-8")
    monkeypatch.setattr(events, "_SCREEN_CACHE", {})
    efforts.clear()
    report = events.extract_events_series(paths, settings=settings, refresh=True)
    assert efforts == ["none", "default"] and report["screen_from_trace"] == 0


def test_a_single_reading_store_is_not_current_for_a_two_reading_run(series, monkeypatch):
    paths, settings = series[0], series[1]
    events.extract_events_series(paths, settings=settings)
    monkeypatch.setenv("SCRIPTENGINE_EVENTS_READ_EFFORT", "medium")
    assert events.extract_events_series(paths, settings=settings)["extracted"] == 1


def test_with_no_screen_every_window_gets_the_careful_reading(series, monkeypatch):
    """The default: on the blind gold a thinking-off screen let go of 5 of the
    32 windows the careful reading finds events in."""
    paths, settings = series[0], series[1]
    seen = []

    def complete(self, prompt, system="", temperature=0.2, max_tokens=1024, extra_body=None):
        seen.append(((extra_body or {}).get("reasoning_effort", "default"), "GUIDELINE" in system))
        return '{"events": []}'

    monkeypatch.setenv("SCRIPTENGINE_EVENTS_READ_EFFORT", "low")
    monkeypatch.setattr(StubLLMClient, "complete", complete)
    report = events.extract_events_series(paths, settings=settings)
    assert seen and all(call == ("low", True) for call in seen)
    assert report["screened_out"] == 0 and report["reread"] == len(seen)
