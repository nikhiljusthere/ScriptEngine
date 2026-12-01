# Structure survey: `berserk2`

Store `series/berserk2/facts.db`: 796 documents, 4,045 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| episode_manga | 402 | 199,856 | infobox/episode/manga |
| character | 138 | 151,906 | infobox/character/updated |
| unknown | 107 | 134,207 |  |
| episode_anime | 52 | 40,092 | infobox/episode/anime |
| simple_box | 33 | 15,194 | simple box |
| group | 14 | 15,098 | infobox/group |
| item | 12 | 4,251 | infobox item |
| object | 9 | 5,271 | infobox/object |
| album | 6 | 2,937 | infobox/album |
| arc | 5 | 20,167 | infobox/arc |
| soundtrack_box | 4 | 791 | soundtrack box |
| album_box | 3 | 641 | album box |
| book | 3 | 3,666 | infobox/book |
| game | 3 | 3,476 | infobox/game |
| anime | 2 | 7,994 | anime infobox |
| event | 1 | 383 | infobox/event |
| location | 1 | 817 | infobox/location |
| subpage | 1 | 527 | subpage of Blu-Ray |

- `unknown` share: 13.44% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **583,951** (about 3,503,706 chars).
- Page leads over 200 chars: 203 pages, 119,626 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 313,420 (55.5%); under other, non-furniture headings: **251,015 (44.5%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters` 402, `Notes` 234, `Appendices` 141, `Personality` 130, `Abilities` 93, `Appearance` 51, `Portrayal` 41, `Short Summary` 39, `Long Summary` 39, `Next Episode Preview` 36, `Japanese Voice Actor(s)` 35, `English Voice Actor(s)` 30, `Manga` 30, `Other Media` 29, `Animated Media` 28, `Manga/Anime Differences` 24, `External Links` 17, `Explanations` 14, `Members` 13, `Track list` 12, `Geography` 12, `Equipment` 8, `Fall of Elfhelm` 8, `Eclipse` 7, `[Begin]` 7, `Music` 6, `Lyrics` 6, `Description` 4, `Release Date` 4, `Abilities and Skills` 4

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| episode_manga | 402 | episode,arc,prev,next,chapter | no |
| episode_anime | 52 | arc,prev,airdate,next,episode | no |
| character | 36 | first,last | no |
| item | 12 | first | no |
| group | 9 | first,last | no |
| object | 5 | first | no |
| arc | 5 | episodes,prev,next | yes |
| soundtrack_box | 4 | date,previous,next | no |
| location | 1 | first | no |
| event | 1 | first | yes |
| anime | 1 | first,episodes | no |

## S5: time-axis signals

- Date-like keys: `airdate` 51, `date` 4
- Chain keys: `next` 60, `prev` 55, `previous` 4
- `date` value shapes (sample of 4): {'Month D, YYYY': 4}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Manga)` 404, `(# Anime)` 51, `(Reborn)` 1, `(Anime)` 1, `(Franchise)` 1, `(Memorial Edition)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `ability_sections`, `audit_accept`, `citation_ref_tags`, `content_sections`, `events`, `gallery_captions`, `poem_text`, `relation_sections`, `resolve`, `skip_patterns`, `template_inline`, `type_aliases`

Survey time: 0.0s.
