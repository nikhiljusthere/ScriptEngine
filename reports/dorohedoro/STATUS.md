# Status: `dorohedoro`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 402 | 414 on the wiki | 97.10% |
| pages typed | 314 | 402 | 78.11% |
| rendered article sentences held word for word | 6851 | 6862 | 99.84% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 397 | 397 | 100.00% |
| sentences with a meaning row | 6648 | 6648 (683 in leads) | 100.00% |
| meaning rows given a class | 6648 | 6648 stored | 100.00% |
| events on the time axis | 489 | 1186 | 41.23% |
| event lines on the time axis | 2242 | 4338 | 51.68% |
| event lines read for what happens | 4322 | 4338 | 99.63% |
| event lines with at least one claim | 4266 | 4322 read | 98.70% |

## Rows

- structure: 2448 infobox facts, 5333 edges (887 typed, 0 from categories), 609 aliases, 3820 chunks
- events: 1186 (met 367, fought 340, saved 144, awakened 105, arrived 102, killed 100, departed 26, sealed 2); 1 with an unresolved participant
- meaning: event 4338, standing state 888, trivia 749, trait 673; 6454 with participants, 12 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 140 on 44 characters
- claims: 12281 (5031 with both ends a wiki page, 6266 with one, 984 with neither); 1551 stand as a reader corrected or added them, 180 took their clause from the line by rule
- second reading (`verified`): events 462 yes, 696 no; relations 129 yes, 6 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 1164 | 18 | 0 | 4 |
| relations | 133 | 5 | 0 | 2 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 406 | 10069 | 1552 | 186 | 68 | 0 | 0 |
| meaning | 15 | 5800 | 0 | 833 | 0 | 0 | 0 |
| states | 187 | 0 | 0 | 0 | 0 | 0 | 131 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 54 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 15 | 8 |
| form | 114 | 66 |
| holds | 43 | 19 |
| life | 234 | 196 |
| place | 134 | 134 |
| all | 540 | 423 |

## Event lines with no place on the time axis

- no citation: 2096

## Pages not on disk

- no content: 12

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 11.5 |
| index | ok | 1.3 |
| fidelity | ok | 1.6 |
| structure | ok | 0.4 |
| audit | ok | 0.6 |
| containment | ok | 0.2 |
| survey | ok | 0.4 |
| images | ok | 11.1 |
| read | ok | 11158.3 |
| axis | ok | 0.8 |
| ledger | ok | 0.2 |
| review | ok | 0.3 |
| first-audit | ok | 1.0 |
| check | ok | 3776.9 |
| readers | ok | 1.7 |
| final-audit | ok | 9.4 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
