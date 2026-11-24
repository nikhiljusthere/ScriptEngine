# Structure survey: `dandadan`

Store `series/dandadan/facts.db`: 826 documents, 6,330 sections. Read-only; engine constants imported from `scriptengine/ingest/events.py`.

## S1: page types and suspicious folds

| page_type | pages | words | an infobox template |
|---|---:|---:|---|
| chapter | 291 | 124,342 | infobox (chapter) |
| unknown | 170 | 126,217 | Infobox |
| battle | 54 | 85,907 | infobox (battle) |
| tabs | 48 | 31,974 | tabs |
| object | 46 | 28,390 | infobox (object) |
| location | 40 | 22,645 | infobox (location) |
| species | 29 | 20,640 | infobox (species) |
| volume | 27 | 5,798 | infobox (volume) |
| episode | 24 | 28,190 | infobox (episode) |
| arc | 13 | 76,559 | infobox (arc) |
| organization | 13 | 10,605 | infobox (organization) |
| subpage | 10 | 21,823 | infobox (subpage) |
| event | 9 | 34,205 | infobox (event) |
| blu_ray_dvd | 8 | 366 | infobox (blu-ray&dvd) |
| anime | 6 | 1,915 | infobox (anime) |
| music | 5 | 320 | infobox (music) |
| aira_shiratori_subpage | 3 | 14,787 | aira shiratori infobox (subpage) |
| bamora_subpage | 3 | 6,778 | bamora infobox (subpage) |
| momo_ayase_subpage | 3 | 45,058 | momo ayase infobox (subpage) |
| okarun_subpage | 3 | 27,934 | okarun infobox (subpage) |
| rin_sawaki_subpage | 3 | 4,444 | rin sawaki infobox (subpage) |
| tabs3 | 3 | 2,585 | tabs3 |
| unji_zuma_subpage | 3 | 4,807 | unji zuma infobox (subpage) |
| kinta_sakata_subpage | 2 | 6,703 | kinta sakata infobox (subpage) |
| saga | 2 | 169 | infobox (saga) |
| turbo_granny_subpage | 2 | 5,733 | turbo granny infobox (subpage) |
| videogame | 2 | 1,631 | infobox (videogame) |
| evil_eye_subpage | 1 | 1,572 | evil eye infobox (subpage) |
| exhibition | 1 | 282 | infobox (exhibition) |
| manga | 1 | 478 | infobox (manga) |

- `unknown` share: 20.58% (GATE A wants < 5% among infobox pages).

## S2: where the narrative lives

- Section words: **714,776** (about 4,288,656 chars).
- Page leads over 200 chars: 218 pages, 108,221 chars.
- Long infobox fact values (avg > 300 chars, n >= 20): **0 chars** across 0 keys.

## S3: section headings outside the narrative-title test

- Words under narrative-titled headings: 375,280 (54.3%); under other, non-furniture headings: **315,544 (45.7%)**.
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

Declared top-level keys: `content_sections`, `gallery_captions`, `skip_patterns`

Survey time: 0.0s.
