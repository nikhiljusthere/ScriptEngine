# Structure survey: `parasyte`

Store `series/parasyte/facts.db`: 287 documents, 1,348 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 91 | 43,232 | chapter box |
| character | 88 | 47,533 | character |
| episode | 30 | 20,184 | episode box |
| unknown | 29 | 5,689 |  |
| subpage | 18 | 8,201 | subpage of Sandbox |
| volume | 12 | 2,269 | volume box |
| cast | 9 | 765 | cast |
| crew | 2 | 121 | crew |
| game | 2 | 480 | game |
| live_action | 2 | 513 | live-action |
| movie | 2 | 220 | movie |
| music | 2 | 916 | music |

- `unknown` share: 10.10% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **122,676** (about 736,056 chars).
- Page leads over 200 chars: 46 pages, 15,853 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 88,616 (75.0%); under other, non-furniture headings: **29,484 (25.0%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters` 117, `Appearance` 108, `Personality` 107, `Weaknesses` 32, `Etymology` 27, `Abilities & Powers` 20, `External links` 15, `Description` 14, `General overview` 11, `Powers & Abilities` 10, `Cover Characters` 10, `Other editions` 10, `Parasyte: The Grey` 9, `Cast` 9, `Narrative analysis` 9, `Starring` 7, `Guest-Starring` 7, `Co-Starring` 6, `Promotional Stills` 6, `External link` 6, `BTS Images` 5, `Members` 5, `See also` 5, `Powers and Abilities` 3, `Special Appearances by` 2, `TV Version Lyrics` 2, `Full/Single Version` 2, `Apperance` 2, `Gameplay` 2, `Links` 2

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 91 | chapter,previous,next,episode,date | no |
| episode | 30 | episode,airdate,next,chapters,previous | no |
| volume | 12 | date,previous,next | no |
| movie | 2 | date,next,previous | no |
| live_action | 1 | episodes | no |

## S5: time-axis signals

- Date-like keys: `date` 79, `airdate` 6
- Chain keys: `previous` 134, `next` 134
- `date` value shapes (sample of 79): {'has-year': 77, 'Month D, YYYY': 2}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Parasyte: The Grey)` 6, `(Anime)` 2, `(Parasite)` 1, `(Movie)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `content_sections`, `events`, `gallery_captions`, `keep_infobox_only_pages`, `line_classes`, `manga_file_pattern`, `name_aliases`, `poem_text`, `skip_categories`, `skip_patterns`, `type_aliases`

Survey time: 0.0s.
