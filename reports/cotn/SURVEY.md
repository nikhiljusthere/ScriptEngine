# Structure survey: `cotn`

Store `series/cotn/facts.db`: 284 documents, 1,514 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 203 | 9,118 | chapter |
| character | 30 | 30,466 | character |
| volume | 20 | 2,400 | volume |
| episode | 13 | 15,703 | episode |
| unknown | 8 | 5,237 |  |
| location | 3 | 679 | location |
| music | 3 | 3,716 | music |
| anime | 2 | 1,026 | anime |
| manga | 2 | 2,701 | manga |

- `unknown` share: 2.82% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **62,656** (about 375,936 chars).
- Page leads over 200 chars: 38 pages, 21,184 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 19,188 (32.8%); under other, non-furniture headings: **39,244 (67.2%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters` 218, `Appearance` 31, `Personality` 30, `Quotes` 29, `Abilities` 28, `Relationships` 27, `Allies` 25, `Notable Relationships` 17, `Synopsis (Viz Media)` 14, `Enemies` 13, `Episode Previews` 13, `Kou Yamori` 8, `Family` 8, `Miscellaneous` 6, `Color Pages` 5, `Mahiru Seki` 4, `Nazuna Nanakusa` 4, `Sakura Asakura` 3, `Description` 3, `Staff` 2, `Cast` 2, `Music` 2, `Key Visuals` 2, `Trailers` 2, `Appearances` 2, `Tracklist` 2, `Lyrics` 2, `TV Version` 2, `Full Version` 2, `Videos` 2

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 203 | next,previous | no |
| volume | 20 | chapters,next,previous | no |
| episode | 13 | chapters,next,previous | no |
| music | 3 | releasedate,episodes,airdate | no |
| anime | 2 | episodes | no |

## S5: time-axis signals

- Date-like keys: `releasedate` 3, `airdate` 2
- Chain keys: `next` 234, `previous` 233
- `date` value shapes (sample of 0): {}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Anime)` 2, `(Manga)` 1, `(Disambiguation)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `citation_ref_tags`, `content_sections`, `episode_map`, `events`, `gallery_captions`, `line_classes`, `poem_text`, `skip_patterns`, `template_inline`

Survey time: 0.0s.
