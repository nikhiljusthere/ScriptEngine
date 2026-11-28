# Status: `gachiakuta`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 427 | 428 on the wiki | 99.77% |
| pages typed | 407 | 427 | 95.32% |
| rendered article sentences held word for word | 8443 | 8570 | 98.52% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 422 | 422 | 100.00% |
| sentences with a meaning row | 9605 | 9605 (1693 in leads) | 100.00% |
| meaning rows given a class | 9605 | 9605 stored | 100.00% |
| events on the time axis | 533 | 688 | 77.47% |
| event lines on the time axis | 3801 | 4811 | 79.01% |
| event lines read for what happens | 4792 | 4810 | 99.63% |
| event lines with at least one claim | 4685 | 4792 read | 97.77% |

## Rows

- structure: 4145 infobox facts, 8186 edges (1686 typed, 0 from categories), 809 aliases, 4672 chunks
- events: 688 (met 277, fought 205, arrived 71, saved 60, awakened 57, killed 9, departed 7, sealed 2); 0 with an unresolved participant
- meaning: event 4811, trivia 2182, standing state 1437, trait 1175; 9030 with participants, 2913 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 80 on 23 characters
- claims: 11745 (4447 with both ends a wiki page, 6424 with one, 874 with neither); 1275 stand as a reader corrected or added them, 606 took their clause from the line by rule
- second reading (`verified`): events 358 yes, 322 no; relations 70 yes, 7 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 675 | 8 | 0 | 5 |
| relations | 76 | 3 | 0 | 1 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 266 | 9900 | 1276 | 215 | 87 | 1 | 0 |
| meaning | 24 | 8408 | 0 | 1166 | 7 | 0 | 0 |
| states | 121 | 0 | 0 | 0 | 0 | 0 | 119 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 65 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 36 | 24 |
| form | 87 | 31 |
| holds | 59 | 32 |
| life | 29 | 19 |
| place | 118 | 114 |
| all | 329 | 220 |

## Event lines with no place on the time axis

- no citation: 1010

## Pages not on disk

- no content: 1

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 29.3 |
| index | ok | 1.7 |
| fidelity | ok | 4.8 |
| structure | ok | 0.4 |
| audit | ok | 1.0 |
| containment | ok | 0.3 |
| survey | ok | 0.5 |
| images | ok | 17.2 |
| read | ok | 9160.5 |
| axis | ok | 1.1 |
| ledger | ok | 0.2 |
| review | ok | 0.3 |
| first-audit | ok | 0.8 |
| check | ok | 3132.6 |
| readers | ok | 1.8 |
| final-audit | ok | 11.2 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
