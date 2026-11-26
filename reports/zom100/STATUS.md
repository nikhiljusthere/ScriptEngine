# Status: `zom100`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 215 | 216 on the wiki | 99.54% |
| pages typed | 201 | 215 | 93.49% |
| rendered article sentences held word for word | 3062 | 3094 | 98.97% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 210 | 210 | 100.00% |
| sentences with a meaning row | 2871 | 2871 (747 in leads) | 100.00% |
| meaning rows given a class | 2871 | 2871 stored | 100.00% |
| events on the time axis | 57 | 246 | 23.17% |
| event lines on the time axis | 542 | 1464 | 37.02% |
| event lines read for what happens | 1443 | 1464 | 98.57% |
| event lines with at least one claim | 1385 | 1443 read | 95.98% |

## Rows

- structure: 1624 infobox facts, 2004 edges (650 typed, 0 from categories), 671 aliases, 1925 chunks
- events: 246 (met 149, saved 53, fought 18, killed 12, awakened 12, departed 2); 0 with an unresolved participant
- meaning: event 1464, trivia 886, trait 311, standing state 210; 2407 with participants, 0 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 43 on 27 characters
- claims: 4461 (1116 with both ends a wiki page, 2727 with one, 618 with neither); 505 stand as a reader corrected or added them, 85 took their clause from the line by rule
- second reading (`verified`): events 102 yes, 104 no; relations 34 yes, 3 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 206 | 6 | 34 | 0 |
| relations | 37 | 4 | 2 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 160 | 3640 | 590 | 33 | 14 | 0 | 24 |
| meaning | 14 | 2294 | 0 | 562 | 0 | 0 | 1 |
| states | 36 | 0 | 0 | 0 | 0 | 0 | 54 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 12 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 16 | 9 |
| form | 27 | 8 |
| holds | 26 | 4 |
| life | 33 | 30 |
| place | 2 | 2 |
| all | 104 | 53 |

## Event lines with no place on the time axis

- no citation: 922

## Pages not on disk

- no content: 1

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 23.0 |
| index | ok | 1.3 |
| fidelity | ok | 2.1 |
| structure | ok | 0.4 |
| audit | ok | 0.5 |
| containment | ok | 0.2 |
| survey | ok | 0.4 |
| images | ok | 1038.3 |
| read | ok | 6454.1 |
| axis | ok | 0.6 |
| ledger | ok | 0.2 |
| review | ok | 0.3 |
| first-audit | ok | 0.6 |
| check | ok | 16710.3 |
| readers | ok | 1.0 |
| final-audit | ok | 4.2 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
