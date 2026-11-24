# Structure survey: `kn8`

Store `series/kn8/facts.db`: 323 documents, 2,244 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter_box | 141 | 20,225 | chapter box |
| character | 65 | 47,903 | character |
| episode | 23 | 5,013 | episode infobox |
| tabs | 17 | 21,214 | tabs |
| volume | 16 | 1,991 | volume |
| organization | 10 | 4,774 | organization |
| location | 9 | 1,286 | location |
| storyarc | 9 | 1,361 | storyarc |
| bddvd | 8 | 354 | bddvd |
| unknown | 7 | 1,783 |  |
| character_relationships | 4 | 625 | subpage of Isao Shinomiya |
| manga | 3 | 1,049 | manga |
| song | 3 | 68 | song infobox |
| anime | 2 | 1,052 | anime |
| game | 2 | 1,717 | game |
| subpage | 2 | 15 | subpage of Timeline |
| character_known_species_types | 1 | 3,833 | subpage of Kaiju |
| character_plot | 1 | 954 | subpage of Isao Shinomiya |

- `unknown` share: 2.17% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **108,573** (about 651,438 chars).
- Page leads over 200 chars: 31 pages, 13,264 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 49,745 (48.5%); under other, non-furniture headings: **52,746 (51.5%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters by Appearance` 118, `Appearance` 63, `Personality` 60, `Etymology` 39, `Appearances` 37, `Chapter Notes` 32, `Equipment` 28, `Power & Abilities` 26, `Characters` 25, `Powers & Abilities` 23, `Episode Previews` 23, `Video Preview` 23, `Site Navigation` 23, `Powers` 22, `Abilities` 21, `Extra Pages` 16, `Debut` 15, `Anatomy` 15, `Behaviour` 10, `Defense Force` 9, `Kafka Hibino` 9, `Kikoru Shinomiya` 9, `Key Events` 9, `Soshiro Hoshina` 8, `Benefits` 8, `Known Members` 8, `Fighting Style` 8, `Third Division` 8, `Reference` 8, `Mina Ashiro` 6

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter_box | 141 | chapter,date,previous,next,arc | no |
| episode | 23 | air date,arc,previous,next | no |
| volume | 16 | next,previous | no |
| storyarc | 8 | next | no |
| bddvd | 8 | episode,next,prev | no |
| manga | 2 | chapters | no |
| anime | 2 | episodes | no |

## S5: time-axis signals

- Date-like keys: `date` 141, `air date` 23
- Chain keys: `next` 191, `previous` 179, `prev` 7
- `date` value shapes (sample of 141): {'Month D, YYYY': 141}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(B-Side)` 12, `(anime)` 1, `(manga)` 1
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
