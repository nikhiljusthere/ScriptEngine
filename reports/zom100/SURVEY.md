# Structure survey: `zom100`

Store `series/zom100/facts.db`: 215 documents, 1,311 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 100 | 9,324 | infobox chapter |
| character | 52 | 41,227 | character |
| volume | 23 | 3,906 | infobox volume |
| unknown | 14 | 8,090 |  |
| episode | 12 | 9,342 | infobox episode |
| character_gallery | 10 | 938 | subpage of Zombie |
| album | 2 | 1,177 | album |
| creator | 2 | 165 | creator |

- `unknown` share: 6.51% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **60,853** (about 365,118 chars).
- Page leads over 200 chars: 114 pages, 59,126 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 29,552 (52.7%); under other, non-furniture headings: **26,526 (47.3%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters by Appearance` 100, `Appearance` 48, `Personality` 48, `Relationships` 31, `Footnotes` 28, `Reference` 25, `Extra Pages` 23, `Etymology` 21, `Akira Tendou` 19, `Abilities` 19, `Shizuka Mikazuki` 12, `Episode Previews` 12, `Characters` 11, `Illustrations` 10, `Kenichirou Ryuuzaki` 9, `Storyboard` 9, `Beatrix Amerhauser` 8, `Izuna Tokage` 8, `Manga` 8, `Anime` 6, `Teruo Tendou` 4, `Akiko Tendou` 3, `Yuudai Tsurumi` 3, `Bucket List` 3, `Sakura` 3, `External Links` 3, `Erika` 2, `Nagisa Kaneshiro` 2, `Equipment` 2, `Tsuru` 2

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 100 | chapter,release date,previous,next | no |
| volume | 23 | date,chapters,next,previous | no |
| episode | 12 | episode,airdate,next,previous | no |
| album | 2 | previous,next | no |

## S5: time-axis signals

- Date-like keys: `release date` 94, `date` 23, `airdate` 12
- Chain keys: `next` 134, `previous` 132
- `date` value shapes (sample of 23): {'has-year': 22, 'Month D, YYYY': 1}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(anime)` 1, `(film)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `citation_ignored_params`, `citation_params`, `content_sections`, `episode_map`, `events`, `gallery_captions`, `line_classes`, `line_classes_by_page_type`, `poem_text`, `skip_patterns`, `template_inline`

Survey time: 0.0s.
