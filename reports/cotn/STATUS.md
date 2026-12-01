# Status: `cotn`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 284 | 284 on the wiki | 100.00% |
| pages typed | 276 | 284 | 97.18% |
| rendered article sentences held word for word | 3469 | 3478 | 99.74% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 284 | 284 | 100.00% |
| sentences with a meaning row | 3321 | 3321 (438 in leads) | 100.00% |
| meaning rows given a class | 3321 | 3321 stored | 100.00% |
| events on the time axis | 78 | 200 | 39.00% |
| event lines on the time axis | 951 | 1633 | 58.24% |
| event lines read for what happens | 1617 | 1633 | 99.02% |
| event lines with at least one claim | 1607 | 1617 read | 99.38% |

## Rows

- structure: 1943 infobox facts, 2771 edges (952 typed, 0 from categories), 515 aliases, 1789 chunks
- events: 200 (met 110, fought 42, saved 14, arrived 13, awakened 12, departed 6, killed 3); 1 with an unresolved participant
- meaning: event 1633, trivia 643, trait 619, standing state 426; 3155 with participants, 301 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 159 on 23 characters
- claims: 3361 (1150 with both ends a wiki page, 1949 with one, 262 with neither); 648 stand as a reader corrected or added them, 160 took their clause from the line by rule
- second reading (`verified`): events 85 yes, 95 no; relations 137 yes, 19 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 178 | 6 | 14 | 2 |
| relations | 156 | 1 | 2 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 111 | 2342 | 808 | 75 | 3 | 0 | 22 |
| meaning | 19 | 2618 | 0 | 680 | 3 | 0 | 1 |
| states | 20 | 0 | 0 | 0 | 0 | 0 | 49 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 14 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 9 | 2 |
| form | 31 | 8 |
| holds | 18 | 7 |
| life | 12 | 7 |
| place | 21 | 21 |
| all | 91 | 45 |

## Event lines with no place on the time axis

- no citation: 678
- a numbered chapter the axis has no page for: 4

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 18.6 |
| index | ok | 1.3 |
| fidelity | ok | 4.8 |
| structure | ok | 0.4 |
| audit | ok | 0.5 |
| containment | ok | 0.2 |
| survey | ok | 0.4 |
| images | ok | 6.7 |
| read | ok | 6643.8 |
| axis | ok | 0.8 |
| ledger | ok | 0.1 |
| review | ok | 0.3 |
| first-audit | ok | 0.6 |
| check | ok | 13388.1 |
| readers | ok | 1.0 |
| final-audit | ok | 4.9 |

## Row audits

- `audits/final-audit.md`
- `audits/first-audit.md`
