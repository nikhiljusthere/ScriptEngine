# Structure survey: `vagabond`

Store `series/vagabond/facts.db`: 115 documents, 566 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| character | 47 | 30,028 | character |
| chapter | 46 | 7,475 | chapter |
| unknown | 22 | 10,945 |  |

- `unknown` share: 19.13% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **45,913** (about 275,478 chars).
- Page leads over 200 chars: 31 pages, 11,001 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 17,506 (39.0%); under other, non-furniture headings: **27,344 (61.0%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Site Navigation` 58, `Appearance` 43, `Personality` 42, `Biography` 42, `Abilities` 35, `Etymology` 17, `Duration` 10, `Epilogue` 5, `Relationships` 5, `Past` 4, `Matahachi's situation` 3, `Wanderings` 3, `Equipment` 3, `First challenge` 2, `Interlude` 2, `Early Years` 2, `Quotes` 2, `Early Life` 2, `Kojiro's Upbringing` 2, `Ittosai's Return` 2, `Survival Mission` 2, `Kojiro vs. Sadakore's Squad` 2, `Last Manga exhibition` 2, `Original Novel` 1, `Musashi's training` 1, `Hon'iden troubles, preluding fights` 1, `Musashi meets Baiken, their fight` 1, `Background and Pretext` 1, `Volumes 1–10` 1, `Volumes 11–20` 1

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 46 | story arc,chapter,date | no |
| character | 42 | first | no |

## S5: time-axis signals

- Date-like keys: `date` 2
- Chain keys: none
- `date` value shapes (sample of 2): {'Month D, YYYY': 2}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: 
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `content_sections`, `gallery_captions`, `skip_patterns`

Survey time: 0.0s.
