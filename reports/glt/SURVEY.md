# Structure survey: `glt`

Store `series/glt/facts.db`: 104 documents, 196 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 47 | 2,158 | infobox chapter |
| unknown | 15 | 2,498 |  |
| episode | 12 | 1,405 | infobox episode |
| character | 7 | 1,638 | infobox character |
| book | 6 | 593 | infobox book |
| character_gallery | 6 | 141 | subpage of Yuuri |
| character_quotes | 5 | 2,706 | subpage of Yuuri |
| soundtrack | 3 | 2,093 | infobox soundtrack |
| anime | 1 | 556 | infobox anime |
| character_history | 1 | 90 | subpage of Chito |
| episode_gallery | 1 | 2 | subpage of Episode 1 |

- `unknown` share: 14.42% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **8,779** (about 52,674 chars).
- Page leads over 200 chars: 26 pages, 24,047 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 3,636 (48.3%); under other, non-furniture headings: **3,889 (51.7%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Appearance` 8, `Personality` 6, `Lyrics` 3, `Trivia & Equipment` 2, `Appearance in the Anime` 2, `Volume 1` 1, `Volume 2` 1, `Images` 1, `"Starry Sky, War" Gallery` 1, `Synposis` 1, `Videos` 1, `Theme Songs` 1, `Soundtrack` 1, `External Links` 1, `Welcome to the Girls' Last Tour Wiki` 1, `Girls' Last Tour Community Discord Server` 1, `Tsukumizu's Twitter` 1, `Communities` 1, `Maps in the Anime` 1, `Video` 1

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| episode | 12 | releasedate | no |

## S5: time-axis signals

- Date-like keys: `releasedate` 12
- Chain keys: none
- `date` value shapes (sample of 0): {}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(I)` 1, `(II)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `content_sections`, `events`, `gallery_captions`, `line_classes`, `line_classes_by_page_type`, `poem_text`, `skip_patterns`, `structural_infoboxes`, `template_inline`

Survey time: 0.0s.
