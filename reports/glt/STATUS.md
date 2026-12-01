# Status: `glt`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 104 | 115 on the wiki | 90.43% |
| pages typed | 89 | 104 | 85.58% |
| rendered article sentences held word for word | 674 | 702 | 96.01% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 99 | 99 | 100.00% |
| sentences with a meaning row | 717 | 717 (436 in leads) | 100.00% |
| meaning rows given a class | 717 | 717 stored | 100.00% |
| events on the time axis | 2 | 13 | 15.38% |
| event lines on the time axis | 89 | 202 | 44.06% |
| event lines read for what happens | 202 | 202 | 100.00% |
| event lines with at least one claim | 201 | 202 read | 99.50% |

## Rows

- structure: 566 infobox facts, 534 edges (199 typed, 0 from categories), 236 aliases, 378 chunks
- events: 13 (met 13); 0 with an unresolved participant
- meaning: trivia 413, event 202, standing state 54, trait 48; 626 with participants, 3 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 1 on 1 characters
- claims: 550 (128 with both ends a wiki page, 391 with one, 31 with neither); 80 stand as a reader corrected or added them, 4 took their clause from the line by rule
- second reading (`verified`): events 3 yes, 10 no; relations 1 yes, 0 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 13 | 0 | 0 | 0 |
| relations | 1 | 0 | 0 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 6 | 453 | 84 | 5 | 0 | 0 | 2 |
| meaning | 11 | 568 | 0 | 138 | 0 | 0 | 0 |
| states | 1 | 0 | 0 | 0 | 0 | 0 | 6 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| holds | 7 | 1 |
| all | 7 | 1 |

## Event lines with no place on the time axis

- no citation: 113

## Pages not on disk

- no content: 11

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 0.2 |
| index | ok | 1.0 |
| containment | ok | 0.1 |
| fidelity | ok | 0.6 |
| structure | ok | 0.4 |
| audit | ok | 0.3 |
| images | ok | 3.7 |
| survey | ok | 0.3 |
| read | ok | 438.9 |
| axis | ok | 0.4 |
| ledger | ok | 0.1 |
| review | ok | 0.3 |
| first-audit | ok | 0.5 |
| check | ok | 412.7 |
| readers | ok | 0.7 |
| final-audit | ok | 1.2 |

## Row audits

- `audits/final-audit.md`
- `audits/first-audit.md`
