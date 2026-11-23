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
| meaning rows given a class | 13825 | 13825 stored | 100.00% |
| events on the time axis | 1074 | 1216 | 88.32% |
| event lines on the time axis | 5678 | 6490 | 87.49% |
| event lines read for what happens | 6461 | 6461 | 100.00% |
| event lines with at least one claim | 6362 | 6461 read | 98.47% |

## Rows

- structure: 4824 infobox facts, 11388 edges (1710 typed, 43 from categories), 1779 aliases, 7436 chunks
- events: 1216 (met 398, arrived 247, fought 242, awakened 131, saved 95, departed 74, killed 28, sealed 1); 0 with an unresolved participant
- meaning: event 6490, standing state 2966, trivia 2806, trait 1563; 12925 with participants, 7014 with a chapter
- abilities: 110 on 54 characters (110 read from headings)
- relations: 167 on 44 characters
- claims: 13711 (6262 with both ends a wiki page, 6646 with one, 803 with neither)
- second reading (`verified`): events 734 yes, 246 no; relations 144 yes, 14 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 980 | 9 | 227 | 0 |
| relations | 158 | 9 | 0 | 0 |
| abilities | 0 | 0 | 0 | 110 |

## Second readings (`read-check`)

Rows read again against their whole section, twice, with opposed tasks. `confirmed`: both kept the row. `corrected` and `removed`: both reached that. `split`: they disagree. What was applied of the changes is in the ledger.

| layer | confirmed | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|
| claims | 13120 | 168 | 20 | 23 | 380 |
| meaning | 11198 | 1183 | 2 | 1418 | 24 |
| states | 336 | 0 | 0 | 33 | 206 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 27 | 20 |
| form | 103 | 59 |
| holds | 222 | 83 |
| life | 68 | 64 |
| place | 505 | 488 |
| all | 925 | 714 |

## Event lines with no place on the time axis

- no citation: 599
- cites Side Story: 213

## Pages not on disk

- no content: 108

## Anime

| | have | of | share |
|---|---:|---:|---:|
| shots described | 13497 | 13497 | 100.00% |
| shots in a scene | 13497 | 13497 | 100.00% |
| spoken lines with a speaker | 11554 | 12991 | 88.94% |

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
- `audits/claims_2026-11-23_s23.md`
- `audits/events_2026-11-22_s1.md`
- `audits/events_2026-11-23_s23.md`
- `audits/meaning_2026-11-22_s1.md`
- `audits/meaning_2026-11-22_s2.md`
- `audits/meaning_2026-11-23_s23.md`
- `audits/relations_2026-11-22_s1.md`
- `audits/relations_2026-11-22_s2.md`
- `audits/relations_2026-11-23_s23.md`
