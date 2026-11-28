# Structure survey: `gachiakuta`

Store `series/gachiakuta/facts.db`: 427 documents, 2,689 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 179 | 50,897 | chapter |
| character | 53 | 61,384 | character |
| item | 34 | 9,223 | item |
| episode | 24 | 10,332 | episode |
| location | 22 | 6,841 | location |
| unknown | 20 | 12,384 |  |
| volume_box | 19 | 4,181 | volume box |
| character_gallery | 15 | 3,364 | subpage of Zanka Nijiku |
| event | 11 | 2,842 | event infobox |
| story_arcs | 10 | 18,153 | story arcs infobox |
| character_synopsis | 9 | 19,758 | subpage of Zodyl Typhon |
| character_relationships | 7 | 6,771 | subpage of Zanka Nijiku |
| groups | 6 | 3,079 | groups |
| group | 5 | 1,311 | group |
| music | 5 | 3,935 | music |
| blu_ray_dvd | 4 | 321 | blu-ray&dvd |
| non_human | 3 | 228 | non human |
| episode_transcript | 1 | 213 | subpage of Episode 1 |

- `unknown` share: 4.68% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **195,823** (about 1,174,938 chars).
- Page leads over 200 chars: 166 pages, 79,898 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 104,670 (56.3%); under other, non-furniture headings: **81,117 (43.7%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Characters` 213, `Appearances` 176, `Appearance` 90, `Abilities` 71, `Etymology` 50, `Personality` 50, `Vital Instrument` 35, `Site Navigation` 25, `Manga/Anime Differences` 22, `Relationships` 19, `Author Quote` 19, `Extras` 19, `Cover and Illustration` 18, `Prologue` 11, `Aftermath` 11, `Cleaners` 10, `Event` 10, `Rudo Surebrec` 9, `Terminologies` 9, `Equipment` 8, `Usage` 7, `Enjin` 7, `Zanka Nijiku` 7, `Members` 7, `Terminology` 7, `Inhabitants` 6, `Description` 5, `Follo Tunito` 5, `Riyo Reaper` 5, `Music` 5

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 179 | chapter,arc | no |
| episode | 24 | air date,arc,next,previous | no |
| volume_box | 19 | chapters,date,previous,next | no |
| event | 11 | arc | yes |
| story_arcs | 10 | chapters,previous,next,episodes | yes |
| blu_ray_dvd | 4 | episodes,previous,next | no |

## S5: time-axis signals

- Date-like keys: `air date` 24, `date` 19
- Chain keys: `next` 57, `previous` 55
- `date` value shapes (sample of 19): {'has-year': 19}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Vital Instrument)` 1, `(Anime)` 1, `(disambiguation)` 1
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
