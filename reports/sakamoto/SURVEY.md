# Structure survey: `sakamoto`

Store `series/sakamoto/facts.db`: 602 documents, 3,004 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 290 | 62,860 | chapter infobox |
| character | 115 | 99,728 | character |
| character_gallery | 37 | 2,887 | subpage of Yoichi Nagumo |
| volume | 31 | 6,394 | volume |
| battle | 28 | 12,639 | battle infobox |
| unknown | 28 | 13,362 |  |
| character_synopsis | 27 | 56,843 | subpage of Yoichi Nagumo |
| episode | 22 | 25,177 | episode |
| story_arc | 10 | 11,900 | story arc |
| music | 6 | 3,781 | music |
| anime | 3 | 2,862 | anime |
| manga | 2 | 1,026 | manga |
| organisation | 2 | 2,320 | organisation |
| one_shot | 1 | 1,066 | one-shot infobox |

- `unknown` share: 4.65% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **288,144** (about 1,728,864 chars).
- Page leads over 200 chars: 92 pages, 39,154 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 158,761 (56.9%); under other, non-furniture headings: **120,394 (43.1%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters` 314, `Appearance` 104, `Personality` 98, `Manga Appearances` 67, `Skills & Abilities` 59, `Equipment` 42, `Etymology` 41, `Extra Pages` 31, `Reception` 31, `Battle` 29, `Aftermath` 29, `Prologue` 28, `Relationships` 25, `Differences between Anime & Manga` 22, `Episode Previews` 22, `Trailer` 22, `Taro Sakamoto` 15, `Abilities` 13, `Profile` 11, `Story Impact` 10, `Videos` 9, `Site Navigation` 8, `Shin Asakura` 7, `External Links` 7, `Lyrics` 6, `Staff` 5, `Comment` 5, `Allies` 5, `Heisuke Mashimo` 5, `Trailers` 5

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 290 | date,next,arc,previous | no |
| volume | 31 | previous,next | no |
| battle | 28 | arc,previous,next,chapters | yes |
| episode | 22 | episode,airdate,next,previous | no |
| story_arc | 10 | next,previous | no |
| music | 6 | next,previous | no |
| anime | 3 | episodes,chapters,next,previous | no |

## S5: time-axis signals

- Date-like keys: `date` 290, `airdate` 22
- Chain keys: `next` 382, `previous` 378
- `date` value shapes (sample of 290): {'Month D, YYYY': 290}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Holidays)` 7, `(one-shot)` 1, `(Anime)` 1, `(Manga)` 1, `(manga)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `citation_ref_tags`, `content_sections`, `episode_map`, `events`, `gallery_captions`, `line_classes`, `line_classes_by_page_type`, `poem_text`, `skip_patterns`, `template_inline`

Survey time: 0.0s.
