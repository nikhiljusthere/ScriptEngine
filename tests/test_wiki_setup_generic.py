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
