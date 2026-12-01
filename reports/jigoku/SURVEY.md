# Structure survey: `jigoku`

Store `series/jigoku/facts.db`: 392 documents, 2,310 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 141 | 45,562 | infobox (chapter) |
| character | 70 | 160,441 | infobox (character) |
| technique | 65 | 12,767 | infobox (technique) |
| episode | 25 | 38,419 | infobox (episode) |
| unknown | 18 | 7,401 |  |
| volume | 16 | 2,728 | infobox (volume) |
| weapon | 12 | 1,529 | infobox (weapon) |
| location | 7 | 5,137 | infobox (location) |
| organization | 6 | 8,382 | infobox (organization) |
| race | 5 | 4,908 | infobox (race) |
| arc | 4 | 29,148 | arc infobox |
| character_image_gallery | 4 | 2,459 | subpage of Yuzuriha |
| item | 4 | 1,536 | item infobox |
| anime | 3 | 2,126 | infobox (anime) |
| concept_character | 3 | 259 | infobox (concept character) |
| blu_ray_dvd | 2 | 464 | blu-ray&dvd |
| character_relationships | 2 | 10,919 | subpage of Yamada Asaemon Sagiri |
| event | 2 | 576 | infobox (event) |
| music | 2 | 1,540 | infobox (music) |
| album | 1 | 464 | infobox (album) |

- `unknown` share: 4.59% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **320,641** (about 1,923,846 chars).
- Page leads over 200 chars: 122 pages, 68,789 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 159,746 (52.8%); under other, non-furniture headings: **142,947 (47.2%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Appearance` 78, `Personality` 65, `Abilities and Powers` 64, `Past` 38, `Physical Abilities` 26, `Illustrations` 26, `Anime Notes` 25, `Episode Previews` 25, `Keyframes` 25, `Poll` 25, `Tao` 24, `Video Preview` 24, `Kenjutsu` 20, `Edo Period` 16, `Relationships` 15, `Video Games` 14, `Weapons` 14, `Cover Character(s)` 14, `Creation and Conception` 13, `Author's Notes` 13, `Site Navigation` 13, `Techniques` 12, `Quotes` 12, `Other` 11, `Epilogue` 11, `Regeneration` 11, `Omake` 11, `Intelligence` 10, `Ninjutsu` 10, `Enemies` 10

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 141 | next,prev,chapter,date | no |
| episode | 25 | air date,chapters,arc,next,prev | no |
| volume | 16 | date,prev,next,chapter | no |
| arc | 4 | chapters,prev,episodes,next | yes |
| anime | 3 | air date,next,previous | no |
| music | 2 | episodes,date,prev | no |
| blu_ray_dvd | 2 | episodes,next,previous | no |
| event | 1 | date | yes |
| album | 1 | date | no |

## S5: time-axis signals

- Date-like keys: `date` 149, `air date` 28
- Chain keys: `prev` 178, `next` 176, `previous` 2
- `date` value shapes (sample of 149): {'Month D, YYYY': 134, 'has-year': 15}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(disambiguation)` 2, `(legend)` 1, `(predecessor)` 1, `(race)` 1, `(anime)` 1, `(manga)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `citation_ref_tags`, `content_sections`, `episode_map`, `events`, `gallery_captions`, `line_classes`, `line_classes_by_opening`, `line_classes_by_page_type`, `poem_text`, `skip_patterns`, `template_inline`

Survey time: 0.0s.
