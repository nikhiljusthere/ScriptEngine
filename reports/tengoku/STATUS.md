# Status: `tengoku`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 206 | 226 on the wiki | 91.15% |
| pages typed | 191 | 206 | 92.72% |
| rendered article sentences held word for word | 2938 | 2960 | 99.26% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 204 | 204 | 100.00% |
| sentences with a meaning row | 3022 | 3022 (258 in leads) | 100.00% |
| meaning rows given a class | 3022 | 3022 stored | 100.00% |
| events on the time axis | 0 | 360 | 0.00% |
| event lines on the time axis | 3 | 1474 | 0.20% |
| event lines read for what happens | 1468 | 1474 | 99.59% |
| event lines with at least one claim | 1434 | 1468 read | 97.68% |

## Rows

- structure: 2258 infobox facts, 3100 edges (883 typed, 0 from categories), 554 aliases, 2416 chunks
- events: 360 (met 201, fought 63, saved 38, awakened 20, killed 18, arrived 11, sealed 6, departed 3); 0 with an unresolved participant
- meaning: event 1474, trivia 589, standing state 581, trait 378; 2877 with participants, 0 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 76 on 38 characters
- claims: 3378 (1333 with both ends a wiki page, 1795 with one, 250 with neither); 358 stand as a reader corrected or added them, 77 took their clause from the line by rule
- second reading (`verified`): events 111 yes, 193 no; relations 70 yes, 4 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 301 | 13 | 43 | 3 |
| relations | 74 | 2 | 0 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 95 | 2724 | 435 | 68 | 20 | 0 | 36 |
| meaning | 11 | 2672 | 0 | 337 | 0 | 1 | 1 |
| states | 52 | 0 | 0 | 0 | 0 | 0 | 36 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 9 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 16 | 11 |
| form | 30 | 18 |
| holds | 19 | 14 |
| life | 42 | 36 |
| place | 16 | 15 |
| all | 123 | 94 |

## Event lines with no place on the time axis

- no citation: 1471

## Pages not on disk

- no content: 20

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 1.9 |
| index | ok | 1.4 |
| audit | ok | 0.6 |
| containment | ok | 0.2 |
| fidelity | ok | 3.3 |
| structure | ok | 0.5 |
| survey | ok | 0.4 |
| images | ok | 8.9 |
| read | ok | 7536.8 |
| axis | ok | 0.4 |
| ledger | ok | 0.2 |
| review | ok | 0.3 |
| first-audit | ok | 0.6 |
| check | ok | 14993.8 |
| readers | ok | 0.9 |
| final-audit | ok | 2.5 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
