# Structure survey: `tengoku`

Store `series/tengoku/facts.db`: 202 documents, 1,865 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| character | 121 | 32,720 | character |
| chapter | 16 | 504 | chapter |
| unknown | 15 | 4,193 |  |
| episode | 13 | 2,959 | episode |
| organisation | 11 | 1,220 | organisation |
| character_history | 10 | 5,396 | subpage of Taka |
| location | 5 | 1,402 | Location |
| volume | 5 | 808 | volume |
| item | 4 | 1,562 | item |
| manga | 2 | 618 | manga |

- `unknown` share: 7.43% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **48,104** (about 288,624 chars).
- Page leads over 200 chars: 11 pages, 3,937 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 4,508 (10.0%); under other, non-furniture headings: **40,554 (90.0%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Appearances` 134, `Character Profile` 121, `Appearance` 121, `Relationships` 121, `Personality` 120, `Etymology` 108, `Skills and Abilities` 65, `Hiruko Child` 26, `Takahara Academy` 26, `Information` 23, `Origin` 14, `Characters` 13, `Characters (In Order of Appearance)` 12, `Members` 11, `Quotes` 10, `Equipment` 8, `Izukunoe Island Facility` 7, `Attack of Takahara Academy` 7, `Chapter Notes` 7, `New Heaven` 6, `Nara - November 2039` 6, `Extradition` 6, `External links` 6, `Walled Town - October to November 2038` 6, `Invasion of Takahara Academy` 5, `Inori Village - October to November 2039` 5, `Maru and Kiruko - October 2039` 5, `See also` 5, `Reunion with Juichi - October 2039` 5, `Arrival of Maru and Kiruko - November 2039` 4

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 16 | date,next,arc,previous | no |
| episode | 13 | episode,chapter,airdate | no |
| volume | 5 | next | no |

## S5: time-axis signals

- Date-like keys: `airdate` 13, `date` 7
- Chain keys: `next` 21, `previous` 6
- `date` value shapes (sample of 7): {'Month D, YYYY': 7}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Anime)` 1, `(Manga)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `skip_patterns`

Survey time: 0.0s.
