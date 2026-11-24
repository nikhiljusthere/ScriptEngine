"""The passes that close a series' text layers: a third reading that only
counts with one of the first two, who a claim's "they" is, lines told later
than they happened, and a subtitle line's speaker by two witnesses."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from scriptengine import anime_check
from scriptengine.index.chunker import sentence_content_hash, split_sentences
from scriptengine.ingest import flashback, pronouns, reader
from scriptengine.stores.facts import FactStore


def _reading(verdict: str, **to):
    return {"verdict": verdict, "to": to, "says": "", "why": ""}


def test_third_reading_counts_only_with_one_of_the_first_two():
    line = "Mira and the Star Compass fall into the pit."
    readings = {
        "K": _reading("correct", **{"class": "event"}),
        "R": _reading("keep"),
        "J": _reading("correct", **{"class": "event", "add": ["Star Compass", "Kade"], "drop": ["Mira"]}),
    }
    agreed = reader._two_of_three("meaning", readings, line)
    # The class one of the two asked for; the name the line itself has; not
    # the name neither proposed and the line does not write; never a drop.
    assert agreed == {"class": "event", "add": ["Star Compass"]}
    readings["J"] = _reading("correct", **{"class": "trait"})
    assert reader._two_of_three("meaning", readings, line) == {}


def test_third_reading_on_a_claim_must_repeat_a_first_reading():
    readings = {
        "K": _reading("correct", object="the ship"),
        "R": _reading("keep"),
        "J": _reading("correct", object="the ship"),
    }
    assert reader._two_of_three("claims", readings, "") == {"object": "the ship"}
    readings["J"] = _reading("correct", subject="Kade")
    assert reader._two_of_three("claims", readings, "") == {}


def test_a_row_the_screen_kept_is_screened_not_unread():
    assert reader.outcome({"K": _reading("keep")}) == "screened"
    assert reader.outcome({"K": _reading("remove")}) == "unread"
    assert reader.outcome({}) == "unread"


def test_two_witnesses_settle_a_speaker():
    assert anime_check.settled_speaker({"first": "Mira", "words": "Mira"}) == "Mira"
    assert anime_check.settled_speaker({"first": "Mira"}) == ""
    assert anime_check.settled_speaker({"first": "Mira", "words": "Kade"}) == ""
    assert anime_check.settled_speaker({"first": "Mira", "words": "Kade", "look2": "Kade"}) == "Kade"
    # Two names with two votes each settle nothing.
    assert anime_check.settled_speaker({"first": "Mira", "words": "Kade", "look2": "Kade", "look3": "Mira"}) == ""


@pytest.fixture()
def store(tmp_path):
    from scriptengine.ingest import claims as claims_pass

    held = FactStore(tmp_path / "facts.db")
    held.initialise()
    for name in ("Mira", "Kade", "Sela"):
        page = held.add_document(title=name, url="", page_type="character", infobox_template="X", lead="",
                                 word_count=1, revid=1, fetched_at="")
        held.add_node(name, "character", page)
    held.ensure_meaning()
    claims_pass.ensure(held)
    sections = [
        ("History / Early Life", "Mira is born in the hills. She loses her brother to the pit.", [9, 9]),
        ("History / The Descent", "Mira meets Kade at the gate. They enter the pit. Sela follows them down.", [2, 2, 3]),
        ("History / The Depths", "Mira finds the bell.", [5]),
    ]
    for ordinal, (breadcrumb, text, arcs) in enumerate(sections):
        held.add_section(document_id=1, title=breadcrumb.split(" / ")[-1], breadcrumb=breadcrumb, level=3,
                         ordinal=ordinal, text=text, word_count=len(text.split()))
        section_id = held.connection.execute("SELECT MAX(id) FROM sections").fetchone()[0]
        for at, sentence in enumerate(split_sentences(text)):
            held.connection.execute(
                "INSERT INTO meaning (section_id, sentence_ordinal, content_hash, class, is_event, participants,"
                " arc_index, chapter, doc_title, section_ordinal) VALUES (?, ?, ?, 'event', 1, '[]', ?, ?, 'Mira', ?)",
                (section_id, at, sentence_content_hash(sentence), arcs[at], str(arcs[at]), ordinal),
            )
    held.connection.commit()
    yield held
    held.close()


def test_a_subsection_told_later_than_what_follows_is_a_flashback(store):
    assert flashback.build(store)["order"] == 0          # nothing declared, nothing derived
    report = flashback.build(store, {"chronology_sections": ["History"]})
    rows = store.connection.execute(
        "SELECT section_id, told_arc, before_arc, basis, checked FROM flashbacks ORDER BY section_id"
    ).fetchall()
    # Early Life cites arc 9 and is named as backstory; what follows reaches arc 2.
    assert [tuple(row)[1:] for row in rows] == [(9, 2, "order", 1), (9, 2, "order", 1)]
    assert report["sections_out_of_order"] == 1
    line = next(iter(split_sentences("Mira is born in the hills.")))
    assert flashback.of_line(store, "Mira", sentence_content_hash(line))["before_arc"] == 2


def test_a_pronoun_is_taken_only_when_both_readings_name_it_and_the_passage_writes_it(store):
    line = "They enter the pit."
    store.connection.execute(
        "INSERT INTO claims (doc_title, content_hash, n, subject_node, subject_name, predicate, object_node,"
        " object_name, prompt_version) VALUES ('Mira', ?, 1, NULL, 'They', 'enter', NULL, 'the pit', 'x')",
        (sentence_content_hash(line),),
    )
    store.connection.commit()
    rows = pronouns.candidates(store)
    assert [json.loads(row.key)[5] for row in rows] == ["subject"]
    row = rows[0]
    assert pronouns.agreed(store, row, {"A": ["Mira", "Kade"]}) == "read once"
    assert pronouns.agreed(store, row, {"A": ["Mira", "Kade"], "B": []}) == "a reading could not tell"
    # Both name Mira and Kade, and the line before writes both.
    assert pronouns.agreed(store, row, {"A": ["Mira", "Kade"], "B": ["Kade", "Mira", "Sela"]}) == [(2, "Kade"), (1, "Mira")]
    # Sela is first written after the line.
    assert pronouns.agreed(store, row, {"A": ["Sela"], "B": ["Sela"]}) == "a name is not written at or before the line"
    assert pronouns.agreed(store, row, {"A": ["Mira"], "B": ["Kade"]}) == "the readings name different ones"


def test_what_was_said_is_put_back_from_the_line():
    from scriptengine.ingest import claims

    line = "Kade points out that the gate has been open since dawn.(Chapter 4) Mira nods."
    assert claims.clause_after("points out", line) == "that the gate has been open since dawn"
    assert claims.clause_after("asks", "Mira asks whether he knows the way down.") == "whether he knows the way down"
    # Not a verb of saying: "if" opens a condition, not what was said.
    assert claims.clause_after("leaves", "Mira leaves if the bell rings twice.") == ""
    # Nothing follows, or the predicate is not the line's.
    assert claims.clause_after("arrives", "Mira arrives.") == ""
    assert claims.clause_after("shouts", "Mira arrives.") == ""


def test_looks_are_one_kind_of_witness():
    standing = anime_check.speaker_standing
    assert standing({"first": "Mira", "words": "Mira"}) == ("words and a look", "Mira")
    assert standing({"first": "Kade", "words": "Mira", "look2": "Mira"}) == ("words and a look", "Mira")
    assert standing({"first": "Mira", "look2": "Mira"}) == ("looks, words silent", "Mira")
    # Two later looks without the first pass or the words set nothing.
    assert standing({"look2": "Mira", "look3": "Mira"}) == ("later looks only", "Mira")
    # Two looks agreeing against the words settle nothing.
    assert standing({"words": "Mira", "look2": "Kade", "look3": "Kade"}) == ("looks against the words", "Kade")
    assert standing({"first": "Mira"})[0] == "one witness"
    assert standing({})[0] == "no witness"



# ── Lines whose class the wiki's declarations give (ingest/declared.py) ──────


def _class_store(tmp_path):
    (tmp_path / "series" / "x").mkdir(parents=True)
    held = FactStore(tmp_path / "series" / "x" / "facts.db")
    held.initialise()
    held.ensure_meaning()
    pages = [("Mira", "character", [("Quotes", '"I will not go back."'), ("History", "Mira leaves the hills.")]),
             ("Mira/Gallery", "character_image_gallery", [("Anime", "Mira falls into the pit.")]),
             ("Kade", "character", [("History", "“ | Run, all of you! | ” / —Kade"),
                                    ("Notes", "“ | Run! | ” / —Kade / Kade is the gatekeeper of the lower town.")])]
    for title, page_type, sections in pages:
        page = held.add_document(title=title, url="", page_type=page_type, infobox_template="X", lead="",
                                 word_count=1, revid=1, fetched_at="")
        for ordinal, (heading, text) in enumerate(sections):
            held.add_section(document_id=page, title=heading, breadcrumb=heading, level=2, ordinal=ordinal,
                             text=text, word_count=len(text.split()))
            section_id = held.connection.execute("SELECT MAX(id) FROM sections").fetchone()[0]
            held.connection.execute(
                "INSERT INTO meaning (section_id, sentence_ordinal, content_hash, class, is_event, participants,"
                " arc_index, chapter, doc_title, section_ordinal) VALUES (?, 0, ?, 'event', 1, '[]', 3, '3', ?, ?)",
                (section_id, sentence_content_hash(text), title, ordinal),
            )
    held.connection.commit()
    return held


def test_nothing_declared_selects_no_line(tmp_path):
    from scriptengine.ingest.declared import DeclaredClasses

    held = _class_store(tmp_path)
    declared = DeclaredClasses(held, {})
    assert not declared and declared.of_line(1, "Mira", '"I will not go back."') is None
    held.close()


def test_a_declared_heading_page_type_or_opening_gives_the_class(tmp_path, monkeypatch):
    from scriptengine import ledger
    from scriptengine.config import SeriesPaths

    held = _class_store(tmp_path)
    held.close()
    paths = SeriesPaths(name="x", root=tmp_path / "series" / "x")
    paths.overrides.write_text(
        "line_classes: {trivia: [Quotes]}\n"
        "line_classes_by_page_type: {trivia: [character_image_gallery]}\n"
        'line_classes_by_opening: {trivia: ["“ |"]}\n', encoding="utf-8")
    # Before the claims pass only whole sections and pages take their class: each is a
    # request of its own, and an opening quote sits inside a lead among other lines.
    assert ledger.apply_declared_classes(paths, openings=False) == 2
    with FactStore(paths.facts_db) as store:
        early = {(row[0], row[1]): row[2] for row in store.connection.execute(
            "SELECT m.doc_title, s.title, m.class FROM meaning m JOIN sections s ON s.id = m.section_id")}
    assert early[("Mira", "Quotes")] == early[("Mira/Gallery", "Anime")] == "trivia" and early[("Kade", "History")] == "event"
    assert ledger.apply_declared_classes(paths) == 1
    with FactStore(paths.facts_db) as store:
        classes = {(row[0], row[1]): (row[2], row[3]) for row in store.connection.execute(
            "SELECT m.doc_title, s.title, m.class, m.is_event FROM meaning m JOIN sections s ON s.id = m.section_id")}
    assert classes[("Mira", "Quotes")] == ("trivia", 0)                 # a declared heading
    assert classes[("Mira/Gallery", "Anime")] == ("trivia", 0)          # a declared page type
    assert classes[("Kade", "History")] == ("trivia", 0)                # the quote template's opening mark
    assert classes[("Mira", "History")] == ("event", 1)                 # nothing declares it
    # A lead that runs the opening quote and the article's first sentence together is the article's.
    assert classes[("Kade", "Notes")] == ("event", 1)
    assert ledger.apply_declared_classes(paths) == 0                    # applied twice, nothing moves


# ── Packets are never rebuilt over readers' answers ─────────────────────────


def _kit(name):
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "franchise_kit" / "tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"kit_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_packet_folder_with_answers_in_it_is_set_aside_not_written_over(tmp_path, capsys):
    packets = _kit("closing_packets")
    out = tmp_path / "fix"
    assert packets.fresh(out) == out and out.is_dir()             # an empty folder is used as it is
    (out / "index.json").write_text('{"D1": {"key": "old row"}}', encoding="utf-8")
    assert packets.fresh(out) == out and (out / "index.json").exists()   # packets no reader answered are simply rebuilt
    (out / "disp_1.out.json").write_text('{"rows": [{"id": "D1", "verdict": "remove"}]}', encoding="utf-8")
    packets.fresh(out)
    # The answered folder keeps its own index, so its verdicts can only ever be joined to the rows they were given for.
    aside = [path for path in tmp_path.iterdir() if path.name.startswith("fix.answered-")]
    assert len(aside) == 1 and (aside[0] / "disp_1.out.json").exists() and (aside[0] / "index.json").exists()
    assert out.is_dir() and not any(out.iterdir())
    assert "set aside" in capsys.readouterr().out


def test_the_brief_for_packets_gives_rows_cost_and_the_command_that_brings_verdicts_back(tmp_path, capsys):
    packets = _kit("closing_packets")
    folder = tmp_path / "first-audit"
    folder.mkdir()
    (folder / "manifest.json").write_text(json.dumps({"claims": ["claims_1", "claims_2"], "meaning": ["meaning_1"]}), encoding="utf-8")
    (folder / "index.json").write_text(json.dumps({f"CL{n}": {"key": n} for n in range(300)}), encoding="utf-8")
    for name in ("claims_1", "claims_2", "meaning_1"):
        (folder / f"{name}.md").write_text("### a packet", encoding="utf-8")
    packets.brief("x", [folder, tmp_path / "missing"], "audit")
    said = capsys.readouterr().out
    assert "300 rows in 3 packets" in said and "0.2 to 0.4M reader tokens" in said
    assert "blind_audit.js" in said and '"layer": "claims", "name": "claims_1"' in said
    assert f"closing_packets.py score --dir {folder}" in said and "no packets here" in said


def test_review_packets_are_not_renumbered_once_a_reader_has_answered(tmp_path, capsys, monkeypatch):
    review = _kit("review_packets")
    monkeypatch.setattr(review, "ROOT", tmp_path)
    out = tmp_path / "reports" / "x" / "review"
    out.mkdir(parents=True)
    (out / "events_001.jsonl").write_text('{"id": 1, "page": "Mira"}\n{"id": 2, "page": "Kade"}\n', encoding="utf-8")
    (out / "events_002.jsonl").write_text('{"id": 3, "page": "Sela"}\n', encoding="utf-8")
    (out / "events_A_001.verdicts.jsonl").write_text('{"id": 1, "verdict": "keep"}\n', encoding="utf-8")
    (out / "events_B_001.verdicts.jsonl").write_text('{"id": 1, "verdict": "keep"}\n', encoding="utf-8")
    before = (out / "events_001.jsonl").read_text(encoding="utf-8")
    # No store is opened: with verdicts on disk the packets are left exactly as the readers saw them.
    review.make(SimpleNamespace(series="x", layer="events", batch=60))
    assert (out / "events_001.jsonl").read_text(encoding="utf-8") == before
    assert "left as they are" in capsys.readouterr().out
    review.brief(SimpleNamespace(series="x"))
    said = capsys.readouterr().out
    # Only the packet two readers have not both answered is offered, read twice, and the rubric is asked for.
    assert "1 packets already have two readers' verdicts" in said and "1 rows in 1 packets" in said and "2 readers" in said
    assert '"name": "events_002"' in said and "events_001" not in said.split("args:")[1].split("then:")[0]
    assert "RUBRIC.template.md" in said and "row_review.js" in said


# ── The anime store: a failed scene window, and how a speaker stands ─────────


def test_a_scene_window_the_model_does_not_answer_is_asked_again_in_halves():
    from scriptengine import anime_scenes

    asked = []

    class Client:
        def post(self, url, json):
            first, last = (int(n) for n in json["messages"][1]["content"].split("Shots ")[1].split(":")[0].split(" to "))
            asked.append((first, last))

            class Response:
                def raise_for_status(self):
                    pass

                def json(self):
                    # A window of more than 24 shots runs past the answer budget: nothing usable comes back.
                    body = "" if last - first + 1 > 24 else f'{{"scenes": [{{"shots": "{first}-{last}", "title": "t", "location": "l", "summary": "s"}}]}}'
                    return {"choices": [{"message": {"content": body}}]}

            return Response()

    shots = {n: {"shot": n, "t0": float(n), "t1": float(n + 1), "framing": "", "location": "", "characters": [], "action": "x"} for n in range(1, 49)}
    found = anime_scenes._ask_scenes({"episode": "E1"}, list(range(1, 49)), shots, {}, Client(), "http://x", "m")
    assert [(scene["s0"], scene["s1"]) for scene in found] == [(1, 24), (25, 48)]
    assert all(scene["summary"] for scene in found)
    assert asked[:2] == [(1, 48), (1, 48)] and (1, 24) in asked and (25, 48) in asked


def test_a_full_card_is_said_in_words_and_other_errors_are_left_alone():
    from scriptengine.index.embedder import CardFull, _on_the_card

    def no_room():
        raise RuntimeError("CUDA out of memory. Tried to allocate 1.2 GiB")

    with pytest.raises(CardFull) as raised:
        _on_the_card(no_room, "the embedder")
    assert "extraction server" in str(raised.value) and "timeline" in str(raised.value)

    def broken():
        raise ValueError("no such model")

    with pytest.raises(ValueError):
        _on_the_card(broken, "the embedder")
    assert _on_the_card(lambda: 7, "the embedder") == 7
