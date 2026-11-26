"""Setup traps found bringing thirteen wikis up on 2026-11-23, each fixed generically.

Nothing here names a series. Every mechanism is off until an overrides.yaml
declares it, so no existing corpus changes.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import SimpleNamespace

from scriptengine.ingest.crawler import skip_warnings
from scriptengine.ingest.ontology import Ontology, _apply_skip_and_alias_overrides
from scriptengine.retrieve.citations import declared_episode_map

ROOT = Path(__file__).resolve().parents[1]

# {{Chapter|title=..|volume=..}} and nothing else: no words, and no facts at
# crawl time because crawl-time typing only knows templates named "infobox".
INFOBOX_ONLY = "{{Chapter\n|story arc = [[A arc]]\n|vol = 15\n|chapter = 138\n|title = Farewell\n}}\n\n==Summary==\n\n"


def test_infobox_only_page_dropped_by_default_kept_when_declared():
    default = Ontology()
    assert default.drops_as_empty(0, [], INFOBOX_ONLY) is True
    declared = Ontology()
    _apply_skip_and_alias_overrides(declared, {"keep_infobox_only_pages": True})
    assert declared.drops_as_empty(0, [], INFOBOX_ONLY) is False
    # A page with nothing at all is still dropped, declared or not.
    assert declared.drops_as_empty(0, [], "==Summary==\n\n") is True
    # A page with words or facts is never dropped by this rule.
    assert default.drops_as_empty(12, [], "") is False


def test_skip_warning_names_category_and_samples_only_above_five_percent():
    skipped = [{"page": f"P{i}", "reason": "category: Stubs"} for i in range(30)]
    skipped += [{"page": "X", "reason": "category: Disambiguations"}, {"page": "Y", "reason": "no content"}]
    lines = skip_warnings(skipped, 226)
    assert len(lines) == 1 and "30 of 226" in lines[0] and "Stubs" in lines[0] and "P0" in lines[0]
    assert skip_warnings(skipped[:5], 226) == []
    assert skip_warnings(skipped, 0) == []


def _facts(table):
    return lambda name: table.get(name, {})


def test_episode_number_pattern_reads_a_number_inside_words():
    spec = {
        "links": [{"relation": "anime", "from": "chapter"}],
        # Girls' Last Tour: chapter pages are titled by name, the number is
        # inside "Chapter 020"; the plain-key reader needs a leading digit.
        "chapter_number": [{"key": "webmanga", "match": r"Chapter\s+0*(\d+)"}],
        "episode_number": ["title"],
    }
    facts = {"Art": {"webmanga": "Chapter 020"}, "Bath": {"webmanga": "Volume 5 Chapter 40"}}
    mapping = declared_episode_map(spec, [("Art", "anime", "Episode 3"), ("Bath", "anime", "Episode 7")], _facts(facts), lambda n: "")
    assert mapping["20"] == "3" and mapping["40"] == "7"
    # Without the pattern the same wiki maps nothing (the old behaviour).
    plain = dict(spec, chapter_number=["webmanga"])
    assert not declared_episode_map(plain, [("Art", "anime", "Episode 3")], _facts(facts), lambda n: "")


def test_ignored_citation_params_are_not_counted_as_unknown():
    from scriptengine.ingest.audit import _unknown_qualifiers

    cite = SimpleNamespace(params={"text": "a note", "external": "web", "modulo": "y", "_0": "m"})
    page = SimpleNamespace(citations=[cite], sections=[], facts=[])
    ontology = SimpleNamespace(citation_works=None)
    plain = _unknown_qualifiers([page], ontology)
    assert set(plain["params"]) >= {"text", "modulo"}
    declared = _unknown_qualifiers([page], ontology, ["text", "external"])
    assert set(declared["params"]) == {"modulo"}  # an undeclared qualifier is still reported


def _render_diff():
    spec = importlib.util.spec_from_file_location("render_diff_tool", ROOT / "franchise_kit/tools/render_diff.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_navigation_is_recognised_by_shape_and_by_repetition():
    rd = _render_diff()
    assert rd.looks_like_link_list("Alan • Centralian • Cloth • Eyes • Guita")
    assert rd.looks_like_link_list("• Making of the Dead (Live Action ver.)")
    assert not rd.looks_like_link_list("Kafka joins the Defense Force after the attack on Yokohama.")
    pages = [{"chapter navigation row", f"page {i} has its own sentence"} for i in range(40)]
    assert rd.repeated_blocks(pages) == {"chapter navigation row"}
    assert rd.repeated_blocks(pages[:5]) == set()  # too few pages to call anything furniture


def _suggest():
    spec = importlib.util.spec_from_file_location("suggest_tool", ROOT / "franchise_kit/tools/suggest_declarations.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ref_shapes_fold_digits_and_propose_a_chapter_rule():
    sg = _suggest()
    text = "a<ref>''Sakamoto Days'' Manga: Chapter 12 (Page 3)</ref> b<ref>''Sakamoto Days'' Manga: Chapter 140 (Page 9)</ref> c<ref name=x>[https://x.com/a Tweet]</ref>"
    shapes = sg.ref_shapes([text])
    assert shapes["''Sakamoto Days'' Manga: Chapter N (Page N)"] == 2
    rule = sg.propose_ref_rule("''Sakamoto Days'' Manga: Chapter N (Page N)")
    assert rule and "as: chapter" in rule and "Sakamoto" in rule
    assert sg.propose_ref_rule("[https://x.com/a Tweet]") is None


def test_template_is_credited_only_for_a_sentence_its_expansion_contains():
    sg = _suggest()
    missed = [sg.tokens("Okarun formerly possessed the spiritual power of Turbo Granny after the yokai hid inside him.")]
    holds = "<dl>Okarun formerly possessed the spiritual power of [[Turbo Granny]] after the yokai hid inside him.</dl>"
    assert sg.credit_template(holds, missed) == 1
    assert sg.credit_template("Okarun is a character. Turbo Granny is a yokai.", missed) == 0


def test_render_fill_adds_the_templates_own_opening_line_after_the_infobox():
    from scriptengine.ingest.render_fill import insert_after_infobox, lead_paragraphs, missing_from

    html = (
        '<div class="mw-parser-output"><aside class="portable-infobox"><p>skip this box text here now ok</p></aside>'
        "<p>The Real Thing (Shingan) is the 100th chapter of the Vagabond manga series.</p>"
        "<h2>Summary</h2><p>Later paragraph that belongs under a heading and is not read here.</p></div>"
    )
    paragraphs = lead_paragraphs(html)
    assert paragraphs == ["The Real Thing (Shingan) is the 100th chapter of the Vagabond manga series."]
    wikitext = "{{Chapter\n|story arc = [[Kojiro arc]]\n|vol = 15\n|chapter = 100\n|title = The Real Thing\n}}\n\n==Summary==\nText.\n"
    new = missing_from(wikitext, paragraphs)
    assert new == paragraphs
    filled = insert_after_infobox(wikitext, new)
    assert filled.index("}}") < filled.index("The Real Thing (Shingan)") < filled.index("==Summary==")
    assert "{{Chapter" in filled  # the infobox stays, so its facts are kept
    assert missing_from(filled, paragraphs) == []  # idempotent


def test_render_fill_strips_an_unfilled_parameter_so_it_stays_idempotent():
    from scriptengine.ingest.render_fill import insert_after_infobox, lead_paragraphs, missing_from

    html = '<div class="mw-parser-output"><p>Life (Life, {{{rname}}}) is the 232nd chapter of the Vagabond manga series.</p></div>'
    paragraphs = lead_paragraphs(html)
    assert "{{{" not in paragraphs[0]
    filled = insert_after_infobox("{{Chapter\n|a=1\n|b=2\n|c=3\n}}\n", paragraphs)
    assert missing_from(filled, paragraphs) == []


def test_render_fill_does_not_mistake_angle_brackets_in_a_title_for_html():
    from scriptengine.ingest.render_fill import missing_from

    line = "Special (-特別編- 辻風黄平<前編>, Zenpen) is the 126th chapter of the Vagabond manga series."
    assert missing_from("{{Chapter\n|a=1\n}}\n\n" + line + "\n", [line]) == []


# ── What the reading passes need declared, proposed from the store alone ─────

TOOL = _suggest()


def _store(pages):
    """A store with just the tables the proposals read. `pages` is
    [(title, page_type, lead, [(breadcrumb, text)], {fact key: value}, [aliases])]."""
    import sqlite3

    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(
        "CREATE TABLE documents (id INTEGER PRIMARY KEY, title TEXT, page_type TEXT, lead TEXT);"
        "CREATE TABLE sections (id INTEGER PRIMARY KEY, document_id INTEGER, title TEXT, breadcrumb TEXT, ordinal INTEGER, text TEXT);"
        "CREATE TABLE nodes (id INTEGER PRIMARY KEY, name TEXT, document_id INTEGER, is_resolved INTEGER DEFAULT 1);"
        "CREATE TABLE facts (id INTEGER PRIMARY KEY, node_id INTEGER, key TEXT, value TEXT);"
        "CREATE TABLE aliases (alias TEXT, node_id INTEGER);"
        "CREATE TABLE edges (id INTEGER PRIMARY KEY, source_id INTEGER, relation TEXT, target_id INTEGER, section TEXT);"
    )
    for number, (title, page_type, lead, sections, facts, aliases) in enumerate(pages, start=1):
        connection.execute("INSERT INTO documents VALUES (?, ?, ?, ?)", (number, title, page_type, lead))
        connection.execute("INSERT INTO nodes (id, name, document_id) VALUES (?, ?, ?)", (number, title, number))
        for ordinal, (breadcrumb, text) in enumerate(sections):
            connection.execute("INSERT INTO sections (document_id, title, breadcrumb, ordinal, text) VALUES (?, ?, ?, ?, ?)",
                               (number, breadcrumb.split(" / ")[-1], breadcrumb, ordinal, text))
        for key, value in facts.items():
            connection.execute("INSERT INTO facts (node_id, key, value) VALUES (?, ?, ?)", (number, key, value))
        for alias in aliases:
            connection.execute("INSERT INTO aliases VALUES (?, ?)", (alias, number))
    return connection


def test_a_heading_of_quotations_is_proposed_and_a_heading_of_prose_is_not():
    quotes = "\n".join(f'(To Kade) "Line number {n} of what she said."' for n in range(8))
    prose = "\n".join(f"Mira walks to gate {n}." for n in range(8))
    store = _store([("Mira", "character", "", [("Quotes", quotes), ("History", prose)], {}, []),
                    ("Kade", "character", "", [("Quotes", quotes), ("History", prose)], {}, [])])
    found = TOOL.propose_quote_sections(store)
    assert [item["title"] for item in found] == ["Quotes"]
    assert "16 of 16 lines" in found[0]["evidence"] and "2 pages" in found[0]["evidence"]


def test_lyrics_are_a_poem_block_or_verse_in_two_scripts_never_a_list():
    verse = "\n".join(["君の声が聞こえる", "Kimi no koe ga kikoeru", "I can hear your voice"] * 12)
    chapters = "\n".join(f"Chapter {n}: The Gate (門 その{n})" for n in range(40))
    store = _store([("Song A", "music", "", [("Lyrics / Kanji", verse), ("Chapters", chapters)], {}, []),
                    ("Song B", "music", "", [("Lyrics / Kanji", verse), ("Chapters", chapters)], {}, [])])
    # Two scripts on lines of their own: a song. Both scripts on every line: a chapter list.
    assert [item["title"] for item in TOOL.propose_lyric_sections(store, [])] == ["Lyrics"]
    poems = [{"title": f"Hymn {n}", "wikitext": "== Words ==\n<poem>\nla la\n</poem>\n== Notes ==\nSung at dusk."} for n in (1, 2)]
    plain = _store([])
    found = TOOL.propose_lyric_sections(plain, poems)
    assert [item["title"] for item in found] == ["Words"] and "2 of 2 sections" in found[0]["evidence"]


def test_a_page_type_that_is_only_galleries_is_proposed_and_an_article_with_a_gallery_is_not():
    gallery = "<gallery>\nA.png|Mira at the gate of the lower town.\nB.png|Kade asleep by the fire.\n</gallery>"
    article = "Mira is a delver of the lower town who went down the pit alone. " * 20 + "\n== Gallery ==\n" + gallery
    pages = [{"title": "Mira/Gallery", "wikitext": "{{Tabs}}\n" + gallery}, {"title": "Kade/Gallery", "wikitext": gallery},
             {"title": "Mira", "wikitext": article}, {"title": "Kade", "wikitext": article}]
    store = _store([("Mira/Gallery", "character_gallery", "Mira at the gate.\nKade asleep.", [], {}, []),
                    ("Kade/Gallery", "character_gallery", "Kade asleep.", [], {}, []),
                    ("Mira", "character", "", [("Gallery", "Mira at the gate.")], {}, []),
                    ("Kade", "character", "", [("Gallery", "Kade asleep.")], {}, [])])
    assert [item["page_type"] for item in TOOL.propose_gallery_types(store, pages)] == ["character_gallery"]


def test_the_quote_templates_opening_mark_needs_many_pages_and_more_than_a_bare_mark():
    store = _store([(f"Page {n}", "character", "“ | I will not go back. | ” / —Mira", [], {}, []) for n in range(12)]
                   + [(f"Other {n}", "character", '"Reg" is what Riko named him.', [], {}, []) for n in range(12)])
    found = TOOL.propose_openings(store)
    assert [item["opening"] for item in found] == ["“ |"] and "12 pages" in found[0]["evidence"]


def test_a_chronology_rises_from_part_to_part_and_cites_line_after_line():
    def part(chapter, lines):
        return " ".join(f"Mira does thing {n} here.(Chapter {chapter})" for n in range(lines))

    pages = []
    for n in range(6):
        pages.append((f"Delver {n}", "character", "", [
            ("History / First Arc", part(2, 6)), ("History / Second Arc", part(9, 6)), ("History / Third Arc", part(20, 6)),
            # Abilities rise too, as each first appears, but cite once each.
            ("Abilities / Rope", part(3, 1)), ("Abilities / Lamp", part(11, 1)), ("Abilities / Bell", part(22, 1)),
            # A section that jumps about is not told in order.
            ("Battles / A", part(30, 6)), ("Battles / B", part(4, 6)), ("Battles / C", part(18, 6)),
        ], {}, []))
    found = {item["title"]: item["rising"] for item in TOOL.propose_chronologies(_store(pages))}
    assert found == {"History": True, "Abilities": False, "Battles": False}


def test_the_chapter_pages_number_previous_and_title_fields_are_found_and_the_choice_is_left_to_a_person():
    pages = [(f"Series Chapter {n:03d}", "chapter", "", [],
              {"chapter": str(n), "title1": f"Title {n}", "previous_chapter": f"Title {n - 1}", "next_chapter": f"Title {n + 1}"}, [])
             for n in range(1, 21)]
    pages.append(("Series Side Story 2", "chapter", "", [],
                  {"chapter": "Side Story 2", "title1": "The Bell", "previous_chapter": "Title 7"}, []))
    # An episode type with tidy numbers is not what a citation cites.
    pages += [(f"Episode {n}", "episode", "", [], {"episode": str(n), "previous": f"Episode {n - 1}"}, []) for n in range(1, 15)]
    found = TOOL.propose_chapter_axis(_store(pages))
    assert found["page_types"] == ["chapter"] and found["number_key"] == "chapter"
    assert (found["previous_key"], found["title_key"]) == ("previous_chapter", "title1")
    assert found["apart"] == 1 and "no arc pages" in found["choice"]


def test_a_page_whose_alias_names_a_group_after_a_person_is_a_candidate_with_its_words_marked_as_built():
    store = _store([("Hello Abyss", "character", "", [], {}, ["hello abyss", "riko's party", "team riko"]),
                    ("Riko", "character", "", [], {}, ["riko"])])
    found = TOOL.propose_group_pages(store)
    assert [item["page"] for item in found] == ["Hello Abyss"]
    assert "Riko's group" in found[0]["words"] and "riko's party" in found[0]["evidence"]


def test_the_proposals_are_written_under_a_marker_and_the_surveys_lines_above_it_are_kept(tmp_path):
    target = tmp_path / "SURVEY_suggested_overrides.yaml"
    target.write_text("# Suggested by survey_wiki.py\n# events.axis.date_keys: ['airdate']\n", encoding="utf-8")
    TOOL.write_overrides_proposals(tmp_path, [TOOL.MARKER, "line_classes:", "  trivia:", "    - Quotes"])
    TOOL.write_overrides_proposals(tmp_path, [TOOL.MARKER, "line_classes:", "  trivia:", "    - Lyrics"])
    text = target.read_text(encoding="utf-8")
    assert text.startswith("# Suggested by survey_wiki.py") and "date_keys" in text
    assert text.count(TOOL.MARKER) == 1 and "Lyrics" in text and "Quotes" not in text


def test_an_audit_shortfall_is_accepted_only_where_declared_and_only_while_it_is_short():
    from scriptengine.ingest.audit import _run_checks

    report = {"coverage": {"typed": 0.95, "mean_sections": 5.0, "citations": 400},
              "graph": {"resolved": 0.9},
              "sourcing": {"with_chapter": 0.003, "with_episode": 0.0, "refs_with_locator": 12, "unknown_qualifiers": {}}}
    plain = {check["name"]: check for check in _run_checks(report)}
    assert not plain["prose sentences sourced"]["passed"]
    declared = {check["name"]: check for check in _run_checks(
        report, accepted={"prose sentences sourced": "cites one sentence in three hundred", "pages typed": "not needed"})}
    assert declared["prose sentences sourced"]["passed"]
    assert declared["prose sentences sourced"]["accepted"] == "cites one sentence in three hundred"
    # A check that passes on its own is not marked: the declaration is for a shortfall.
    assert declared["pages typed"]["passed"] and "accepted" not in declared["pages typed"]


def test_a_gallery_stored_as_its_captions_is_known_by_the_subpages_name():
    # With `gallery_captions` the stored wikitext holds one bullet a picture and no <gallery> tag.
    captions = "{{Tabs}}\n== Volume 1 ==\n* Mira at the gate of the lower town.\n* Kade asleep by the fire.\n"
    feats = "== Feats ==\n* Mira crosses the pit alone and returns with the bell of the lower town.\n" * 3
    pages = [{"title": "Mira/Gallery", "wikitext": captions}, {"title": "Kade/Gallery", "wikitext": captions},
             {"title": "Mira/Feats", "wikitext": feats}, {"title": "Kade/Feats", "wikitext": feats}]
    store = _store([("Mira/Gallery", "character_gallery", "", [("Volume 1", "Mira at the gate.")], {}, []),
                    ("Kade/Gallery", "character_gallery", "", [("Volume 1", "Kade asleep.")], {}, []),
                    ("Mira/Feats", "character_feats", "", [("Feats", "Mira crosses the pit.")], {}, []),
                    ("Kade/Feats", "character_feats", "", [("Feats", "Mira crosses the pit.")], {}, [])])
    # A bullet list on a subpage that is not called a gallery is not captions.
    assert [item["page_type"] for item in TOOL.propose_gallery_types(store, pages)] == ["character_gallery"]


def test_only_certain_proposals_the_overrides_lack_are_reported_as_undeclared():
    yml = [TOOL.MARKER, "line_classes:", "  trivia:", '    - "Quotes"    # certain. 8 of 13 lines', '    - "Lyrics"    # certain.',
           "chronology_sections:", '  - "Plot"    # certain.', "# needs a person: the axis", "events:", "  axis:", "    chapter_axis:",
           "      page_types: [chapter]"]
    assert TOOL.undeclared(yml, {"line_classes": {"trivia": ["quotes"]}}) == ["line_classes.trivia: Lyrics", "chronology_sections: Plot"]
    assert TOOL.undeclared(yml, {"line_classes": {"trivia": ["Quotes", "Lyrics"]}, "chronology_sections": ["Plot"]}) == []


def test_a_word_one_page_name_holds_and_the_prose_uses_alone_is_proposed():
    """`about` lists lost "Kabura" for Kabura Honda: the store had no alias for the word (final audits, 2026-11-26).
    A word two pages share, a word the prose writes in lower case, and the full name itself are not proposed."""
    story = " ".join([
        "Later Kabura meets Nazuna.", "Then Kabura leaves.", "At night Kabura calls her.",
        "The Funayama Orphanage is old.", "Toru Funayama runs it.", "So Funayama smiles.", "Then Funayama waits.",
        "Then Funayama sleeps.", "It is the Sound of Rain.", "She hears Rain.", "The rain falls.", "The rain stops.",
        "The rain goes.", "The rain ends.", "Kabura Honda is a nurse.",
    ])
    store = _store([("Kabura Honda", "character", "", [("History", story)], {}, ["kabura honda"]),
                    ("Toru Funayama", "character", "", [], {}, []),
                    ("Funayama Orphanage", "location", "", [], {}, []),
                    ("Sound Rain", "song", "", [], {}, []),
                    ("Nazuna", "character", "", [], {}, [])])
    found = TOOL.propose_short_names(store)
    assert [(item["page"], item["word"]) for item in found] == [("Kabura Honda", "Kabura")]
    assert "alone 3 times" in found[0]["evidence"]
