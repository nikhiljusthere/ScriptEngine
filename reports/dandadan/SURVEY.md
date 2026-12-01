# Structure survey: `dandadan`

Store `series/dandadan/facts.db`: 826 documents, 6,343 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 291 | 124,342 | infobox (chapter) |
| character | 171 | 177,985 | Infobox |
| battle | 54 | 85,988 | infobox (battle) |
| object | 46 | 35,317 | infobox (object) |
| location | 40 | 23,162 | infobox (location) |
| species | 29 | 21,666 | infobox (species) |
| volume | 27 | 5,798 | infobox (volume) |
| episode | 24 | 28,190 | infobox (episode) |
| arc | 13 | 79,069 | infobox (arc) |
| organization | 13 | 10,815 | infobox (organization) |
| subpage | 12 | 22,057 | subpage of Characters/Minor |
| unknown | 12 | 11,777 |  |
| character_battles_events | 11 | 5,138 | subpage of Unji Zuma |
| character_image_gallery | 9 | 120 | subpage of Unji Zuma |
| character_image_gallery_manga | 9 | 3,901 | subpage of Unji Zuma/Image Gallery |
| event | 9 | 34,205 | infobox (event) |
| blu_ray_dvd | 8 | 366 | infobox (blu-ray&dvd) |
| anime | 6 | 2,987 | infobox (anime) |
| character_image_gallery_anime | 6 | 1,146 | subpage of Rin Sawaki/Image Gallery |
| music | 5 | 4,045 | infobox (music) |
| aira_shiratori_subpage | 3 | 14,808 | aira shiratori infobox (subpage) |
| bamora_subpage | 3 | 6,787 | bamora infobox (subpage) |
| momo_ayase_subpage | 3 | 45,074 | momo ayase infobox (subpage) |
| okarun_subpage | 3 | 27,956 | okarun infobox (subpage) |
| rin_sawaki_subpage | 3 | 4,445 | rin sawaki infobox (subpage) |
| unji_zuma_subpage | 3 | 4,810 | unji zuma infobox (subpage) |
| kinta_sakata_subpage | 2 | 6,709 | kinta sakata infobox (subpage) |
| saga | 2 | 409 | infobox (saga) |
| turbo_granny_subpage | 2 | 5,736 | turbo granny infobox (subpage) |
| videogame | 2 | 1,631 | infobox (videogame) |

- `unknown` share: 1.45% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **770,325** (about 4,621,950 chars).
- Page leads over 200 chars: 219 pages, 112,829 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 379,023 (51.2%); under other, non-furniture headings: **361,036 (48.8%)**.
- A heading allow-list reads only the first share. The 100% scope is heading-agnostic (every prose section; an explicit, counted furniture list is the only exclusion).

Top headings outside the narrative test (decide each: prose to read, or furniture to declare):

`Site Navigation` 736, `Kintama Hunt Saga` 256, `Events` 256, `Ultimate Yokai Saga` 228, `Appearance` 201, `Chapter Appearances` 161, `Personality` 128, `Abilities and Powers` 82, `Spiritual Power` 67, `Aftermath` 62, `Bonus Appearances` 59, `Anime Appearances` 58, `Prologue` 54, `Battle` 54, `Supernatural Abilities` 52, `Notes` 51, `Etymology` 41, `Equipment` 40, `Natural Abilities` 28, `Author's Notes` 28, `Past` 27, `Extra Pages` 27, `Skill Set` 26, `Bonus` 25, `Anime Notes` 24, `Poll` 24, `Capabilities` 23, `Episode Previews` 23, `Keyframes` 23, `Video Preview` 22

## S4: placement-page candidates (types that carry order signals)

Engine default placement types: `['arc', 'battle', 'event', 'saga', 'story_arcs']`.

| page_type | pages with order keys | keys | in defaults |
|---|---:|---|---|
| chapter | 290 | previous,next,release date,story arc,arc | no |
| battle | 54 | arc,chapters,previous,next,episodes | yes |
| volume | 27 | release date,next,previous | no |
| episode | 24 | air date,chapters,arc,next,prev | no |
| arc | 13 | chapters,episodes,prev,next | yes |
| event | 9 | arc,chapters,previous,next | yes |
| blu_ray_dvd | 8 | date,episodes,next,previous | no |
| anime | 6 | air date,episodes,previous,next | no |
| music | 5 | episodes,date,prev,next | no |
| saga | 2 | chapters,episodes,next,prev | yes |
| exhibition | 1 | date | no |

## S5: time-axis signals

- Date-like keys: `release date` 282, `air date` 30, `date` 14
- Chain keys: `next` 418, `previous` 381, `prev` 38
- `date` value shapes (sample of 14): {'Month D, YYYY': 13, 'has-year': 1}. A no-year value is residue: counted, never guessed.
- The engine's manga-shaped axis (arc chain, `arc` fact, `chapters` fact) orders nothing on wikis like MCU/Marvel. Declare `events: axis:` and verify `temporal` coverage after re-derivation.

## S6: partition (multiverse / reality) signals

- Title suffix shapes in a 20,000-title sample: `(Volume #)` 24, `(Nichijo Daizukan)` 10, `(Exosuit)` 10, `(Disambiguation)` 4, `(Type)` 3, `(Advance Unit)` 2, `(Knife)` 1, `(Kogai)` 1
- Partition-like fact keys: none

## S7: disambiguation and participant-resolution hazards

- Disambiguation-typed pages: 0.

## S8: index health (keeps `/context` fast on big stores)

- `idx_nodes_name_nocase`: present
- `idx_nodes_label_nocase`: present
- `idx_categories_name_nocase`: present

## Declared today vs suggested

Declared top-level keys: `audit_accept`, `chronology_sections`, `citation_positional`, `content_sections`, `episode_map`, `events`, `gallery_captions`, `line_classes`, `line_classes_by_page_type`, `poem_text`, `skip_patterns`, `structural_infoboxes`, `template_inline`, `type_aliases`

Survey time: 0.0s.
