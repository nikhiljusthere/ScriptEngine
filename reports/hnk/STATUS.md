# Status: `hnk`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 273 | 273 on the wiki | 100.00% |
| pages typed | 250 | 273 | 91.58% |
| rendered article sentences held word for word | 6944 | 6965 | 99.70% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 269 | 269 | 100.00% |
| sentences with a meaning row | 9457 | 9476 (550 in leads) | 99.80% |
| meaning rows given a class | 9456 | 9457 stored | 99.99% |
| events on the time axis | 217 | 647 | 33.54% |
| event lines on the time axis | 1618 | 4434 | 36.49% |
| event lines read for what happens | 4335 | 4420 | 98.08% |
| event lines with at least one claim | 4151 | 4335 read | 95.76% |

## Rows

- structure: 2410 infobox facts, 4865 edges (1119 typed, 0 from categories), 581 aliases, 4466 chunks
- events: 647 (met 240, fought 131, awakened 82, saved 79, arrived 65, killed 28, departed 15, betrayed 4, sealed 3); 0 with an unresolved participant
- meaning: event 4434, standing state 2065, trait 1514, trivia 1443, unclassified 1; 8373 with participants, 8 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 71 on 33 characters
- claims: 8773 (3714 with both ends a wiki page, 4360 with one, 699 with neither); 966 stand as a reader corrected or added them, 271 took their clause from the line by rule
- second reading (`verified`): events 242 yes, 394 no; relations 59 yes, 10 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 638 | 9 | 0 | 0 |
| relations | 66 | 2 | 0 | 3 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 496 | 6968 | 966 | 268 | 75 | 0 | 0 |
| meaning | 49 | 8002 | 0 | 1390 | 15 | 0 | 0 |
| states | 84 | 0 | 0 | 0 | 0 | 0 | 105 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 22 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 21 | 12 |
| form | 93 | 49 |
| holds | 74 | 27 |
| life | 32 | 32 |
| place | 80 | 80 |
| all | 300 | 200 |

## Event lines with no place on the time axis

- no citation: 2816

## Pipeline

| step | state | seconds |
|---|---|---:|
| index | ok | 1.2 |
| fidelity | ok | 2.2 |
| structure | ok | 0.4 |
| audit | ok | 0.6 |
| containment | ok | 0.2 |
| templates | ok | 0.2 |
| survey | ok | 0.4 |
| images | ok | 9.4 |
| read | ok | 8280.5 |
| axis | ok | 0.8 |
| ledger | ok | 0.2 |
| review | ok | 0.3 |
| first-audit | ok | 0.8 |
| check | ok | 3793.7 |
| readers | ok | 1.5 |
| final-audit | ok | 8.2 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
