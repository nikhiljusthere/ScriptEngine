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
| events on the time axis | 1126 | 1216 | 92.60% |
| event lines on the time axis | 6134 | 6479 | 94.68% |
| event lines read for what happens | 6474 | 6475 | 99.98% |
| event lines with at least one claim | 6468 | 6474 read | 99.91% |

## Rows

- structure: 4824 infobox facts, 11388 edges (1710 typed, 43 from categories), 1779 aliases, 7436 chunks
- events: 1216 (met 398, arrived 247, fought 242, awakened 131, saved 95, departed 74, killed 28, sealed 1); 0 with an unresolved participant
- meaning: event 6479, trivia 3093, standing state 2764, trait 1489; 12992 with participants, 7014 with a chapter
- abilities: 108 on 54 characters (108 read from headings)
- relations: 167 on 44 characters
- claims: 14343 (6741 with both ends a wiki page, 6951 with one, 651 with neither); 1841 stand as a reader corrected or added them, 325 took their clause from the line by rule
- second reading (`verified`): events 734 yes, 246 no; relations 144 yes, 14 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 980 | 9 | 227 | 0 |
| relations | 158 | 9 | 0 | 0 |
| abilities | 48 | 60 | 0 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 12264 | 1944 | 0 | 105 | 30 | 0 | 0 |
| meaning | 11344 | 4 | 0 | 2475 | 2 | 0 | 0 |
| states | 347 | 0 | 0 | 0 | 0 | 0 | 96 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| heading | 148 | 136 | 125 |
| order | 151 | 149 | 151 |
| words | 49 | 38 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 24 | 16 |
| form | 105 | 64 |
| holds | 82 | 56 |
| life | 67 | 65 |
| place | 515 | 500 |
| all | 793 | 701 |

## Event lines with no place on the time axis

- no citation: 345

## Pages not on disk

- no content: 108

## Anime

| | have | of | share |
|---|---:|---:|---:|
| shots described | 13497 | 13497 | 100.00% |
| shots in a scene | 13497 | 13497 | 100.00% |
| spoken lines with a speaker | 12081 | 12991 | 93.00% |
| spoken lines where the words alone and a look at the frames name the same speaker | 9802 | 12991 | 75.45% |
| spoken lines where two looks agree and the words gave no name | 213 | 12991 | 1.64% |
| spoken lines where two looks agree against the words (left as they were) | 1804 | 12991 | 13.89% |
| shots a check still flags (answered by two later looks: 113 flags) | 147 | 13497 | 1.09% |

33 videos, 16.55 hours, 1225 scenes. The looks at the frames are one kind of witness (the same model, the same frames); the reading of the words alone is the other.

## Pipeline

| step | state | seconds |
|---|---|---:|
| index | ok | 2.8 |
| audit | ok | 1.6 |
| containment | ok | 0.3 |
| fidelity | ok | 6.3 |
| structure | ok | 1.0 |
| check | ok | 514.3 |
| anime-check | ok | 262.9 |

## Row audits

- `audits/abilities_2026-11-22_s1.md`
- `audits/claims_2026-11-22_s1.md`
- `audits/claims_2026-11-22_s3.md`
- `audits/claims_2026-11-23_s23.md`
- `audits/claims_blind_after_worked_out_2026-11-23.md`
- `audits/claims_classes_blind_final_2026-11-24.md`
- `audits/events_2026-11-22_s1.md`
- `audits/events_2026-11-23_s23.md`
- `audits/final_blind_2026-11-23.md`
- `audits/full_read_states_flashback_2026-11-23.md`
- `audits/meaning_2026-11-22_s1.md`
- `audits/meaning_2026-11-22_s2.md`
- `audits/meaning_2026-11-23_s23.md`
- `audits/relations_2026-11-22_s1.md`
- `audits/relations_2026-11-22_s2.md`
- `audits/relations_2026-11-23_s23.md`
