# `series/<name>/overrides.yaml`: key reference

The declarative profile of one wiki: the only place wiki-specific rules may live (see `DECISION_one_engine.md`). The key → reader mapping is inventoried from the code (2026-09-28; engine files under `scriptengine/`, `.venv` excluded). **Re-inventory before relying on it:** run `franchise_kit/tools/survey_wiki.py` (the "Declared today" section) and grep the key in `scriptengine/`. A key that no code reads is dead, so retire it.

Status: **live** = read by the engine today · **tool** = read only by `tools/` · **dead** = read by nothing · **C4-T2** = mechanism landing in the Marvel C4 T2 work (`55c2cb9e` + follow-ups); confirm in code before relying on it.

## Crawl / typing / ontology

| key | reader | purpose | declared by (example) |
|---|---|---|---|
| `type_aliases` | ingest/ontology.py | map an infobox template name to the page type (Marvel `Marvel Database:Character Template` → `character`; fix MCU `infobox list` main articles) | marvel, mcu |
| `semantic_types` | retrieve/semantics.py | per-wiki fold of a `page_type` to a semantic type (`combat: technique`) | csm, opm |
| `skip_categories` | ingest/ontology.py | categories whose pages are skipped at crawl/index | marvel, mcu |
| `skip_patterns` | ingest/ontology.py | title patterns skipped (disambiguation handling hook) | marvel |
| `alias_fact_keys` | ingest/ontology.py | infobox keys harvested as aliases (`currentalias`) | marvel |
| `transcluded_pages` | ingest/transclusion.py, ingest/crawler.py | an article whose infobox lives on a page of its own: the bare call it writes (`template: Infobox`) and the page that call stands for (`page: "Infobox:{title}"`). The crawl fetches that page and inlines it before parsing, so facts, typing and named refs all read one text. Off unless declared | naruto |
| `redirect_aliases` | ingest/crawler.py | `true` records every main-namespace title that redirects to an article as one of its names (`page.redirects` → aliases, audit link resolution). For a wiki that links through its redirects (`[[Sasuke]]`). One extra request per batch. Off unless declared | naruto |
| `disambig_list_keys` | ingest/alias_align.py | disambiguation-page list fields → alias alignment (C3) | marvel |
| `identity_fields` | config.py | infobox keys used for identity questions (C1 page-gen) | csm, marvel, mcu |
| `prune_types` | cli.py | page types removed from the index | bleach, db, onepiece |
| `subject_aliases` | config.py | explicit subject alias table | csm |
| `subject_type_priority` | config.py | which types win subject resolution | opm |
| `subject_demote_types` | config.py | types a script is never "about" (series/volume/issue); **has an engine default, no series declares it** | — |

## Crawl / setup traps (2026-11-23, thirteen wikis)

| key | reader | purpose | declared by |
|---|---|---|---|
| `skip_patterns: []` | ingest/ontology.py | start every new wiki EMPTY: the default skips "stubs", "gallery", "browse", "wiki" categories and threw away 142 of 226 pages on one wiki. The crawl now prints a `SKIP WARNING` when a category rule removes more than 5% | tengoku … vagabond |
| `keep_infobox_only_pages` | ingest/ontology.py, ingest/crawler.py | keep a page with an infobox in its lead but no words or facts at crawl time (crawl-time typing knows only templates named "infobox"; 200 of Vagabond's 396 pages were dropped as "no content") | vagabond; in the template |
| `citation_ignored_params` | ingest/audit.py | parameters read in the wiki's own citation template and found to locate nothing (`text`, `external`, `post`): not counted by "citation parameters understood". Skipped only; never mapped | zom100 |
| `episode_map.chapter_number` / `episode_number` entries `{key: webmanga, match: 'Chapter[ ]+0*([0-9]+)'}` | retrieve/citations.py | read the number out of an infobox value that holds it inside words ("Chapter 020"); plain key names still need a leading digit | glt |
| `render_fill: {types: [chapter], blocks: 1}` | ingest/render_fill.py, `cli render-fill` | an infobox that writes the page's own opening line ("X is the 100th chapter of …"): the rendered paragraph(s) before the first heading are added after the infobox, which stays. Runs in the `templates` step | vagabond |

`franchise_kit/tools/suggest_declarations.py --series <id>` proposes `citation_ref_tags` / template grammar and the `template_inline` list from the store and the wiki's own API (suggestions only).

## Chunking / citations (traceability)

| key | reader | purpose | declared by |
|---|---|---|---|
| `content_sections` | index/chunker.py | promote sections the default chunker skips (Notes/References/Gallery prose) so chunk-containment reaches them | csm, jjk, marvel, mcu |
| `citation_params` | ingest/wikitext.py | `{{r|…}}`-style param → source kind (Marvel `r → comic`) | db, opm |
| `citation_positional` | ingest/wikitext.py | positional citation grammar | csm |
| `citation_ref_tags` | ingest/wikitext.py | ref tag shapes | berserk, bleach, db, hxh, onepiece |
| `citation_instalments` | ingest/wikitext.py | instalment naming | jjk |
| `citation_works` | ingest/wikitext.py, ingest/audit.py | the works a citation can name | jjk |
| `non_canon_works` | ingest/canon.py, retrieve/roster.py | works excluded from canon | db |
| `canon_media` | retrieve/roster.py | which media count as canon | hxh |

Rule: **never guess what a citation parameter means**. An unmapped parameter stays unmapped (OPM `cep`).

## Structure / relations (C2, C5)

| key | reader | purpose | declared by |
|---|---|---|---|
| `category_relations` | ingest/category_relations.py | category-name patterns → typed edges (`*/Members` → `member_of`) | marvel, mcu |
| `relation_sections` | ingest/relations.py | section names the relations pass reads (`Biography`, `Background`) | berserk, csm, db, hxh |
| `ability_sections`, `ability_headings`, `ability_kinds`, `ability_class`, `ability_owner_sections`, `ability_row_sections`, `ability_sections_umbrella`, `ability_stopwords` | ingest/abilities.py, retrieve/roster.py, ingest/ontology.py | the abilities pass + roster ability sets | many |
| `battle_relations`, `battle_aliases` | retrieve/roster.py, eval/page_gen.py | battle-page semantics | jjk |
| `template_lists` | ingest/templates.py | templates that expand to lists | jjk |
| `extra_facts` | index/build.py | interval facts re-landed on every index | jjk |

## Retrieval / roster

| key | reader | purpose | declared by |
|---|---|---|---|
| `rosters` | retrieve/roster.py, cli.py, eval/* | the roster registry: viewer words → the wiki's set | many |
| `roster_route_words` | eval/page_gen.py | words that route to the roster door (`[]` disables the JJK arc/saga guard) | marvel, mcu |
| `series_titles` | retrieve/roster.py | series title strings | opm |
| `floor_section_cap` | api/context.py | the per-subject floor's section cap | csm |
| `near_duplicates_keep_asked_page` | retrieve/hybrid.py | of two near-identical passages, the copy on the page the question names survives (a wiki that retells an arc on every page it touches) | mia |
| `asked_page_lexical_leg` | retrieve/hybrid.py | a second BM25 search kept to the page the question names, fused with the rest (short lines on long pages) | mia |
| `serve_understood` | api/context.py | the qa bundle carries the subject's reader-checked events and its claims (`understood`), with their own token allowance | mia |

## Events / time axis / understanding (C4): `events:` block

| sub-key | status | purpose | example |
|---|---|---|---|
| `events.placement_types` | **live** (`27265f1c`) | the wiki's own names for event-container pages, added to the defaults `arc, saga, event, battle, story_arcs` | marvel `[story_arc]`, mcu `[conflict]` (+ `war` per survey) |
| `events.narrative_fact_keys` | C4-T2 | infobox fact values that carry prose (fnmatch globs); **every long prose key** under 100% | marvel `[history, "synopsis*", solicit, powers, abilities, overview, personality, professionalhistory, properties, plot]` |
| `events.furniture` | C4-T2 | extra section headings to exclude (every exclusion is counted per heading) | e.g. `[Interior Art, Cover Art]` |
| `events.axis.date_keys` | C4-T2 | fact keys holding an absolute date; parsed, no-year = counted residue | mcu `[date]` |
| `events.axis.chain_keys` | C4-T2 | previous/next linked-list keys, walked per partition | mcu `[previous, next]` |
| `events.axis.order_keys` | C4-T2 | keys citing a page whose rank is inherited (first/last issue, `part*`) | marvel `[first, last, "part*"]` |
| `events.axis.partition_key` | C4-T2 | one axis per value (multiverse) | marvel `reality` |
| `events.reality` (title pattern / fact key) | C4-T2, **review R8** | the partition naming convention for participant resolution; must live here, not in `events.py` | marvel `(Earth-616)` suffix |

## Coverage tooling only

| key | reader | purpose |
|---|---|---|
| `page_scope`, `remainder_note`, `unknown_pages` | tools/coverage_report.py | page-campaign coverage report |
| `archetypes` | **dead**: nothing reads it (declared by csm, jjk) | retire or wire up |

## Added on the Made in Abyss closing passes (2026-11-23)

| key | read by | what it does | used by |
|---|---|---|---|
| `chronology_sections` | ingest/flashback.py | top-level sections written in the order things happened (a character's `History`). A subsection that cites later chapters than the ones after it is told out of order, and its lines get the arc they come before. Empty: nothing is derived | mia |
| `flashback_headings` | ingest/flashback.py | extra heading patterns that name backstory, beside "Flashback", "Early Life", "Childhood", "Backstory" | |
| `axis.chapter_axis.previous_key`, `title_key` | ingest/timeaxis.py | a chapter page numbered apart from the main run ("Side Story 4") sits after the chapter its infobox names as the previous one, and citations to it with it. Without both, such chapters take no place | mia |
| `line_classes` | ingest/declared.py (`meaning-extract` ends with it, before the claims pass; `ledger-apply` again) | `{trivia: [Quotes, Lyrics]}`: every line under a heading of that title is that class | mia and eleven of the thirteen |
| `line_classes_by_page_type` | ingest/declared.py | `{trivia: [character_image_gallery]}`: every line of a page of that type (a gallery's captions, a quotes page) | mia and nine of the thirteen |
| `line_classes_by_opening` | ingest/declared.py (`ledger-apply` only: such a line sits inside a lead, and its request is not changed before the claims pass) | `{trivia: ["“ \|"]}`: a line that opens with the quote template's mark and is the quote alone | mia, jigoku |
| `story_sections` | scriptengine/pipeline.py (`readers` step) | top-level section titles that tell the story, for the `narrative` and `screen` packets; without it Synopsis, History, Plot | |
| `audit_accept` | ingest/audit.py | `{<check name>: <why>}`: a shortfall below an audit threshold that a person has read and found to be the wiki's own. The check prints KNOWN with the reason and no longer fails the run; a check that passes ignores it | |
| `reader_aliases` | franchise_kit/tools/closing_packets.py | `{Page: [words the passages use for it]}`: a reader's answer in those words is stored under the page | mia |
| `name_aliases` | index/build.py | `{Page: [names]}`: names the prose uses for a page that no link, redirect or infobox records ("Robot-kun" for Reg); added to the store's aliases on every `index`, so the name pool and the resolve pass can tie "the boy" to the page | mia |
