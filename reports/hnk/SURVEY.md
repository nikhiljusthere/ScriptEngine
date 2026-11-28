# Structure survey: `hnk`

Store `series/hnk/facts.db`: 273 documents, 1,633 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 108 | 37,576 | chapter |
| character | 66 | 82,399 | test |
| unknown | 23 | 14,258 |  |
| battle | 21 | 2,852 | battle |
| volumepage | 20 | 27,169 | volumepage |
| episode_box | 12 | 1,794 | episode box |
| story_arcs | 12 | 893 | story arcs infobox |
| hnk | 7 | 10,844 | hnk - infobox |
| faction | 2 | 117 | faction |
| song | 2 | 922 | infobox song |

- `unknown` share: 8.42% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **170,362** (about 1,022,172 chars).
- Page leads over 200 chars: 73 pages, 29,652 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 69,834 (43.6%); under other, non-furniture headings: **90,480 (56.4%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters in Chapter` 98, `Personality` 66, `Appearance` 64, `Relationships` 57, `Gem Info` 42, `Character Profiles` 30, `Phosphophyllite` 20, `Chapter List` 15, `Characters Involved` 13, `Characters on volume art` 13, `Language editions` 13, `Artwork` 13, `Characters In Chapter` 9, `Characters involved` 8, `Extended Art` 8, `Manga` 7, `Other` 7, `Bort` 6, `Kongō` 6, `Quotes` 6, `Gem info` 6, `Cinnabar` 6, `Anime` 6, `Benitoite` 5, `Diamond` 5, `Padparadscha` 5, `Abilities` 4, `Quote` 4, `Amethyst 84` 4, `ONA` 4

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 108 | release date,story arc,next,previous | no |
| battle | 21 | previous,next | yes |
| volumepage | 13 | next,previous | no |
| story_arcs | 12 | chapters,previous,next,episodes | yes |
| episode_box | 12 | next,previous | no |
| song | 2 | release date | no |
| hnk | 1 | episodes | no |

## S5: time-axis signals

- Date-like keys: `release date` 110
- Chain keys: `next` 163, `previous` 162
- `date` value shapes (sample of 0): {}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(disambiguation)` 3, `(New)` 2, `(Anime)` 1, `(Manga)` 1, `(ONA)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `citation_positional`, `content_sections`, `episode_map`, `events`, `gallery_captions`, `line_classes`, `poem_text`, `skip_patterns`, `template_inline`, `type_aliases`

Survey time: 0.0s.
