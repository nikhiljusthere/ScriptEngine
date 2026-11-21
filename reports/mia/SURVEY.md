# Structure survey: `mia`

Store `series/mia/facts.db`: 567 documents, 3,484 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| item | 87 | 15,741 | infobox item |
| chapter | 80 | 39,348 | chapter |
| creature | 73 | 12,613 | bestiary |
| character | 71 | 83,356 | character |
| recipe | 65 | 3,499 | recipe |
| character_relationships | 58 | 10,141 | subpage of Zapo |
| episode | 37 | 29,940 | infobox episode |
| location | 30 | 7,560 | infobox location |
| unknown | 20 | 13,070 |  |
| volume | 16 | 3,528 | volume infobox |
| musicinfobox | 11 | 548 | musicinfobox |
| layer | 7 | 3,257 | layer |
| album | 5 | 1,661 | infobox album |
| game | 2 | 1,248 | Game Infobox |
| series | 2 | 2,096 | series |
| subpage | 2 | 327 | subpage of List of Made in Abyss Episode |
| location_interactive_map | 1 | 38 | subpage of The Abyss |

- `unknown` share: 3.53% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **211,249** (about 1,267,494 chars).
- Page leads over 200 chars: 139 pages, 61,608 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 116,876 (59.0%); under other, non-furniture headings: **81,359 (41.0%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Site Navigation` 488, `Description` 248, `Character Appearances` 114, `Bestiary Indexing` 96, `Other Languages` 85, `Ingredients` 65, `Adapted To` 62, `Appearance` 61, `Personality` 60, `Abilities` 56, `Quotes` 38, `Referbacks` 30, `Adapted From` 29, `Early Life` 27, `Background Music` 27, `Continuity` 21, `Riko` 17, `Flora Indexing` 17, `Volume Extras` 15, `External Links` 14, `Lyrics` 12, `Faputa` 12, `Ozen` 12, `Srajo` 11, `External links` 11, `Jiruo` 10, `Relic Indexing` 10, `Points of Interest` 9, `Bondrewd` 9, `Reg` 9

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 80 | chapter | no |
| episode | 37 | airdate | no |
| volume | 15 | chapters,next | no |
| musicinfobox | 5 | episodes | no |

## S5: time-axis signals

- Date-like keys: `airdate` 37
- Chain keys: `next` 1
- `date` value shapes (sample of 0): {}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Anime)` 1, `(Franchise)` 1, `(Granulated)` 1, `(Currency)` 1, `(Hail Hex)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `citation_positional`, `redirect_aliases`, `semantic_types`, `skip_patterns`, `structural_infoboxes`, `type_aliases`

Survey time: 0.0s.
