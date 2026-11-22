"""Text a reader sees and the parser used to drop.

Each case here is a sentence the wiki shows that never reached the index, found
by rendering Made in Abyss page by page and looking for every rendered sentence
in the engine's text (`franchise_kit/tools/render_diff.py`). The audit could not
have found them: dropped text is in neither side of its ratios.

The mechanisms are generic and off unless a wiki declares them, so the other
half of each case is that an undeclared wiki reads exactly what it read before.
"""

from __future__ import annotations

from scriptengine.ingest.templates import (
    clean_expansion,
    declared_inline,
    find_inline_calls,
    protect_citations,
    restore_citations,
    splice_inline,
)
from scriptengine.ingest.wikitext import (
    CitationGrammar,
    _citation_marker,
    gallery_captions_to_prose,
    parse_template,
    poems_to_prose,
    strip_markup,
)
from scriptengine.retrieve import citations as cite

MIA = {
    "citation_positional": {
        "select": 0,
        "number": 1,
        "leading_zeros": "strip",
        "mediums": {
            "m": {"as": "chapter"},
            "s": {"as": "chapter", "work": "Side Story"},
            "v": {"as": "volume"},
            "a": {
                "as": "episode",
                "qualifier": {"position": 2, "label": "Season {value}", "default": "1"},
            },
        },
    }
}


def marker(call: str, overrides: dict = MIA) -> str:
    _, named, positional = parse_template(call.strip("{}"))
    named = dict(named)
    named.update({f"_{i}": value for i, value in enumerate(positional)})
    return _citation_marker(named, CitationGrammar.from_overrides(overrides))


class TestPositionalCitations:
    def test_padded_numbers_are_read_as_numbers(self):
        """`017` is how the wiki builds a page title, not how a chapter is named."""
        assert marker("{{Ref|m|017|3-5}}") == "(Chapter 17)"

    def test_padding_is_kept_where_it_is_not_declared(self):
        """The marker is stored prose; a wiki that never asked keeps its text."""
        plain = {"citation_positional": {"select": 0, "number": 1, "mediums": {"m": {"as": "chapter"}}}}
        assert marker("{{Ref|m|017|3-5}}", plain) == "(Chapter 017)"

    def test_a_side_story_chapter_is_not_the_main_chapter(self):
        assert marker("{{Ref|s|004|11}}") == "(Side Story Chapter 4)"

    def test_the_season_is_read_from_the_third_argument(self):
        """Season 2 restarts at episode 1, so the number alone names two episodes."""
        assert marker("{{Ref|a|02|2}}") == "(Season 2 Episode 2)"

    def test_the_first_season_is_unlabelled_as_the_wiki_writes_it(self):
        assert marker("{{Ref|a|02}}") == "(Episode 2)"
        assert marker("{{Ref|a|02|1}}") == "(Episode 2)"
        assert marker("{{Ref|a|02|01}}") == "(Episode 2)"

    def test_the_title_card_flag_is_not_a_season(self):
        assert marker("{{Ref|a|05||t}}") == "(Episode 5)"
        assert marker("{{Ref|a|05|2|t}}") == "(Season 2 Episode 5)"


class TestMarkersWithTwoWordWorks:
    def test_both_forms_parse(self):
        (_, _, side), = cite.parse_markers("He fell.(Side Story Chapter 4)")
        assert (side.chapter, side.work) == ("4", "Side Story")
        (_, _, season), = cite.parse_markers("She left.(Season 2 Episode 2)")
        assert (season.episode, season.work) == ("2", "Season 2")

    def test_one_word_works_read_as_before(self):
        (_, _, modulo), = cite.parse_markers("(Modulo Chapter 16)")
        assert (modulo.chapter, modulo.work) == ("16", "Modulo")
        (_, _, z), = cite.parse_markers("(Z Episode 130, Chapter 44)")
        assert (z.chapter, z.episode, z.work, z.episode_work) == ("44", "130", "Z", "")

    def test_a_kind_is_never_a_work(self):
        """`(Volume 2 Chapter 16)` in prose is not a chapter of "Volume 2"."""
        assert cite.parse_markers("(Volume 2 Chapter 16)") == []
        assert cite.parse_markers("(the Chapter 5 fight)") == []

    def test_an_episode_keeps_its_own_season_beside_a_chapter(self):
        (_, _, both), = cite.parse_markers("(Chapter 43, Season 2 Episode 4)")
        assert (both.chapter, both.episode, both.work, both.episode_work) == ("43", "4", "", "Season 2")
        assert both.render() == "(Chapter 43, Season 2 Episode 4)"


class TestInstalmentTitles:
    TITLES = ("Made in Abyss",)

    def test_the_series_name_is_not_the_work(self):
        chapter = cite.locator_from_title("Made in Abyss Chapter 017", self.TITLES)
        assert (chapter.chapter, chapter.work) == ("17", "")
        episode = cite.locator_from_title("Made in Abyss Season 2 Episode 03", self.TITLES)
        assert (episode.episode, episode.work) == ("3", "Season 2")
        side = cite.locator_from_title("Made in Abyss Side Story Chapter 004", self.TITLES)
        assert (side.chapter, side.work) == ("4", "Side Story")

    def test_a_film_is_not_an_episode(self):
        assert not cite.locator_from_title("Made in Abyss Movie 1: Journey's Dawn", self.TITLES)

    def test_undeclared_titles_read_as_before(self):
        assert cite.locator_from_title("Chapter 1015").chapter == "1015"
        assert not cite.locator_from_title("Made in Abyss Chapter 017")


class TestEpisodeMapWithSeasons:
    SPEC = {
        "links": [{"relation": "mentions", "from": "chapter"}],
        "chapter_number": ["chapter"],
        "episode_number": ["episodenumber"],
        "episode_work": {"key": "partofseason", "label": "Season {value}", "default": "1"},
    }
    FACTS = {
        "Ch 10": {"chapter": "10"},
        "Ch 43": {"chapter": "43"},
        "Side 4": {"chapter": "Side Story 4"},
        "S1E4": {"episodenumber": "4", "partofseason": "1"},
        "S1E5": {"episodenumber": "5", "partofseason": "1"},
        "S2E4": {"episodenumber": "4", "partofseason": "2"},
        "Film": {},
    }

    def build(self, edges):
        mapping = cite.declared_episode_map(
            self.SPEC, edges, lambda name: self.FACTS.get(name, {}), lambda name: ""
        )
        return cite.EpisodeIndex(mapping)

    def test_a_second_season_episode_says_so(self):
        index = self.build([("Ch 43", "mentions", "S2E4"), ("Ch 10", "mentions", "S1E4")])
        assert index.complete(cite.Locator(chapter="43")).render() == "(Chapter 43, Season 2 Episode 4)"
        assert index.complete(cite.Locator(chapter="10")).render() == "(Chapter 10, Episode 4)"

    def test_a_chapter_across_two_episodes_takes_the_earlier(self):
        index = self.build([("Ch 10", "mentions", "S1E5"), ("Ch 10", "mentions", "S1E4")])
        assert index.episode_for("10") == "4"

    def test_what_has_no_number_maps_to_nothing(self):
        """A side-story chapter and a compilation film: read, never inferred."""
        index = self.build([("Side 4", "mentions", "S2E4"), ("Ch 43", "mentions", "Film")])
        assert len(index) == 0


class TestCaptionsLyricsAndTables:
    def test_a_gallery_is_dropped_unless_asked_for(self):
        text = "Seen here.\n<gallery>\nA.png|Reg hallucinating the Flower Field\n</gallery>"
        assert strip_markup(text) == "Seen here."
        assert strip_markup(gallery_captions_to_prose(text)) == (
            "Seen here.\n\nReg hallucinating the Flower Field."
        )

    def test_a_tabbed_gallery_is_read_and_an_infobox_switcher_is_not(self):
        """Made in Abyss writes every gallery page inside `{{Tabber}}`; skipping
        templates read all 199 of them as empty."""
        tabbed = "{{Tabber\n|Anime\n|<gallery>\nA.png|A Neritantan nest.\nB.png\n</gallery>\n}}"
        assert strip_markup(gallery_captions_to_prose(tabbed)) == "A Neritantan nest."
        switcher = "{{Character|image=<gallery>\nX.png|Anime\nY.png|Manga\n</gallery>|name=Reg}}"
        assert strip_markup(gallery_captions_to_prose(switcher)) == ""

    def test_a_picture_caption_is_a_line_of_the_page(self):
        text = "Para.\n[[File:A.png|thumb|250px|[[Riko]] wearing a helmet bought from [[Gaume]]]]\n[[File:B.png|left|100px]]"
        assert strip_markup(gallery_captions_to_prose(text)) == (
            "Para.\n\nRiko wearing a helmet bought from Gaume."
        )

    def test_lyrics_are_kept_when_declared(self):
        text = "<poem>\nNo one can resist the urge\nto delve deeper\n</poem>"
        assert strip_markup(text) == ""
        assert strip_markup(poems_to_prose(text)) == "No one can resist the urge\nto delve deeper"

    def test_an_ordinal_is_one_word(self):
        assert strip_markup("the 6<sup>th</sup> Layer") == "the 6th Layer"
        assert strip_markup("the [[2nd Layer|2<sup>nd </sup>Layer]]") == "the 2nd Layer"
        # Any other superscript is still set apart.
        assert strip_markup("x<sup>2</sup>") == "x 2"

    def test_a_cell_that_starts_on_the_next_line_is_not_dropped(self):
        table = '{| width="100%"\n|\nThe level was created as a joke by Delvers.\n|}'
        assert strip_markup(table) == "The level was created as a joke by Delvers."

    def test_a_tab_label_is_not_the_cell(self):
        """`Anime=` opens a tabber; it is a control, and was read as the text
        of three Jujutsu Kaisen location sections."""
        table = '{|\n|colspan="2"|\n<div><tabber>\nAnime=\n|-|Manga=\n</tabber></div>\n|}'
        assert "Anime" not in strip_markup(table) and "Manga" not in strip_markup(table)

    def test_ordinary_tables_flatten_as_before(self):
        table = '{| class="wikitable"\n! Name !! Rank\n|-\n| Reg || Red\n|-\n| style="x" | Riko\n|}'
        assert strip_markup(table) == "Name | Rank\nReg | Red\nRiko"


class TestInlineTemplates:
    DECLARED = ("VC", "MiA", "Layer link", "Quote")

    def test_declared_names(self):
        assert declared_inline({"template_inline": ["VC", " MiA "]}) == ("VC", "MiA")
        assert declared_inline({}) == ()

    def test_calls_are_found_inside_an_infobox(self):
        """A top-level scan never sees `| manga_debut = {{VC|c=2}}`."""
        text = "{{Character\n| manga_debut = {{VC|c=2}}\n}}\nDeuteragonist of {{MiA|franchise=}}."
        calls = [text[s:e] for s, e in find_inline_calls(text, self.DECLARED)]
        assert calls == ["{{VC|c=2}}", "{{MiA|franchise=}}"]

    def test_a_declared_call_is_taken_whole(self):
        text = "{{Layer link|6|{{MiA}}}}"
        assert [text[s:e] for s, e in find_inline_calls(text, self.DECLARED)] == [text]

    def test_a_page_transclusion_is_not_a_template_call(self):
        assert find_inline_calls("{{:VC}} {{vc|c=1}}", self.DECLARED) == [(8, 18)]

    def test_splicing_fills_the_hole_and_is_idempotent(self):
        text = "Reg is the deuteragonist of {{MiA|franchise=}}."
        expansions = {"{{MiA|franchise=}}": "[[Made in Abyss (Franchise)|Made in Abyss]]"}
        once = splice_inline(text, self.DECLARED, expansions)
        assert strip_markup(once) == "Reg is the deuteragonist of Made in Abyss."
        assert splice_inline(once, self.DECLARED, expansions) == once

    def test_a_call_with_no_expansion_stays(self):
        text = "First seen in {{VC|c=2}}."
        assert splice_inline(text, self.DECLARED, {}) == text

    def test_a_citation_goes_round_the_expansion(self):
        call = "{{Quote|Reg|to Riko|I'm going with you.{{Ref|m|010|2}}}}"
        protected, held = protect_citations(call)
        assert "{{Ref" not in protected and held == ["{{Ref|m|010|2}}"]
        assert restore_citations(protected, held) == call

    def test_styling_is_removed_without_leaving_a_space(self):
        raw = "[[Chapters|<span style=\"color:inherit;\">''Made in Abyss</span>]]"
        assert strip_markup(clean_expansion(raw) + ".") == "Made in Abyss."
        assert clean_expansion("6<sup>th</sup>&#32;Layer") == "6th Layer"

    def test_an_entity_for_wikitext_syntax_stays_an_entity(self):
        assert clean_expansion("a&#124;b &amp; c&nbsp;d") == "a&#124;b & c d"


class TestInteractiveMaps:
    SOURCE = (
        '{"description": "Places of the Abyss.", "categories": [{"id": "1", "name": "Places"}],'
        ' "markers": ['
        '{"categoryId": "1", "popup": {"title": "Orth", "description": "Orth is a large town.\\n* [[The Wharf]]",'
        ' "link": {"url": "Orth", "label": "read more"}}},'
        '{"categoryId": "1", "popup": {"title": "Wuthering Windmills", "description": "", "link": {"url": ""}}}]}'
    )

    def test_a_map_call_names_its_page(self):
        from scriptengine.ingest.transclusion import map_calls

        assert map_calls("x {{Map:Map of the Abyss}} y {{ Map : Map of the Abyss }}") == [
            "Map:Map of the Abyss"
        ]
        assert map_calls("{{MiA}} {{Mapping|x}}") == []

    def test_markers_become_terms_under_their_category(self):
        from scriptengine.ingest.transclusion import inline_maps

        text = inline_maps("Intro.\n{{Map:Abyss}}", {"Map:Abyss": self.SOURCE})
        assert "=== Places ===" in text
        assert "; [[Orth|Orth]]" in text and "Orth is a large town." in text
        # A marker with only a name is still a place the wiki names.
        assert "; Wuthering Windmills" in text

    def test_a_map_that_was_not_fetched_or_is_not_json_changes_nothing(self):
        from scriptengine.ingest.transclusion import inline_maps

        assert inline_maps("{{Map:Abyss}}", {}) == "{{Map:Abyss}}"
        assert inline_maps("{{Map:Abyss}}", {"Map:Abyss": "<not json>"}) == "{{Map:Abyss}}"
