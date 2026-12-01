# Structure survey: `dorohedoro`

Store `series/dorohedoro/facts.db`: 402 documents, 1,322 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 191 | 81,246 | chapter infobox |
| unknown | 88 | 31,605 |  |
| character | 71 | 62,027 | character infobox |
| volume | 23 | 2,829 | volume infobox |
| episode_box | 13 | 1,869 | episode box |
| location | 8 | 934 | location infobox |
| character_image_gallery | 4 | 30 | subpage of Shin |
| ed | 2 | 859 | ed infobox |
| anime | 1 | 846 | anime infobox |
| op | 1 | 340 | op infobox |

- `unknown` share: 21.89% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **171,484** (about 1,028,904 chars).
- Page leads over 200 chars: 77 pages, 34,165 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 79,448 (48.7%); under other, non-furniture headings: **83,703 (51.3%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters` 160, `Appearance` 86, `Personality` 59, `Present` 49, `Past` 46, `Chapter Cover` 40, `Summary:` 40, `Minor Characters` 37, `Main Characters` 34, `Characters:` 28, `Cover Characters` 23, `Powers & Abilities` 19, `Trivia:` 9, `Main Characters:` 8, `Minor Characters:` 8, `Major Characters` 5, `Cover Page` 4, `Videos` 4, `Magic` 3, `Description` 3, `Non-Speaking Characters` 3, `Character` 3, `Volume 1` 3, `Volume 2` 3, `Lyrics` 3, `Cover` 2, `Main characters` 2, `Main Character(s)` 2, `Season 1` 2, `Patrolling Hole` 2

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| character | 66 | chapter,episode | no |
| volume | 23 | date,previous,next | no |
| episode_box | 13 | chapters,previous,next | no |
| location | 8 | chapter | no |
| ed | 2 | date,prev,next | no |
| op | 1 | date,prev,next | no |
| anime | 1 | episodes | no |

## S5: time-axis signals

- Date-like keys: `date` 26
- Chain keys: `next` 39, `previous` 36, `prev` 3
- `date` value shapes (sample of 26): {'Month D, YYYY': 26}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(anime)` 1, `(Roast Duck)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `content_sections`, `episode_map`, `events`, `gallery_captions`, `line_classes`, `line_classes_by_page_type`, `poem_text`, `skip_patterns`, `template_inline`

Survey time: 0.0s.
