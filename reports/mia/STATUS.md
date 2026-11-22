# Status: `mia`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 659 | 767 on the wiki | 85.92% |
| pages typed | 639 | 659 | 96.97% |
| rendered article sentences held word for word | 12104 | 12134 | 99.75% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 650 | 650 | 100.00% |
| sentences with a meaning row | 13825 | 13825 (1667 in leads) | 100.00% |
| meaning rows given a class | 13824 | 13825 stored | 99.99% |
| events on the time axis | 1074 | 1216 | 88.32% |
| event lines on the time axis | 5667 | 6460 | 87.72% |
| event lines read for what happens | 6432 | 6432 | 100.00% |
| event lines with at least one claim | 6313 | 6432 read | 98.15% |

## Rows

- structure: 4824 infobox facts, 11388 edges (1710 typed, 43 from categories), 1779 aliases, 7436 chunks
- events: 1216 (met 398, arrived 247, fought 242, awakened 131, saved 95, departed 74, killed 28, sealed 1); 0 with an unresolved participant
- meaning: event 6460, standing state 2937, trivia 2835, trait 1592, unclassified 1; 12847 with participants, 7014 with a chapter
- abilities: 110 on 54 characters (110 read from headings)
- relations: 167 on 44 characters
- claims: 13605 (6235 with both ends a wiki page, 6586 with one, 784 with neither)
- second reading (`verified`): events 734 yes, 246 no; relations 144 yes, 14 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 980 | 9 | 227 | 0 |
| relations | 158 | 9 | 0 | 0 |
| abilities | 0 | 0 | 0 | 110 |

## Event lines with no place on the time axis

- no citation: 585
- cites Side Story: 208

## Pages not on disk

- no content: 108

## Anime

| | have | of | share |
|---|---:|---:|---:|
| shots described | 13489 | 13497 | 99.94% |
| shots in a scene | 13497 | 13497 | 100.00% |
| spoken lines with a speaker | 11550 | 12991 | 88.91% |

33 videos, 16.55 hours, 1225 scenes.

## Pipeline

| step | state | seconds |
|---|---|---:|
| index | ok | 2.8 |
| audit | ok | 1.6 |
| containment | ok | 0.3 |
| fidelity | ok | 6.3 |
| structure | ok | 1.0 |

## Row audits

- `audits/abilities_2026-11-22_s1.md`
- `audits/claims_2026-11-22_s1.md`
- `audits/claims_2026-11-22_s3.md`
- `audits/events_2026-11-22_s1.md`
- `audits/meaning_2026-11-22_s1.md`
- `audits/meaning_2026-11-22_s2.md`
- `audits/relations_2026-11-22_s1.md`
- `audits/relations_2026-11-22_s2.md`
