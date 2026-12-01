# Status: `kn8`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 323 | 327 on the wiki | 98.78% |
| pages typed | 316 | 323 | 97.83% |
| rendered article sentences held word for word | 4809 | 4859 | 98.97% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 320 | 320 | 100.00% |
| sentences with a meaning row | 5060 | 5060 (423 in leads) | 100.00% |
| meaning rows given a class | 5060 | 5060 stored | 100.00% |
| events on the time axis | 447 | 564 | 79.26% |
| event lines on the time axis | 2161 | 2487 | 86.89% |
| event lines read for what happens | 2446 | 2487 | 98.35% |
| event lines with at least one claim | 2410 | 2446 read | 98.53% |

## Rows

- structure: 2690 infobox facts, 7282 edges (1328 typed, 0 from categories), 630 aliases, 3388 chunks
- events: 564 (fought 192, met 180, saved 93, killed 37, arrived 35, awakened 24, departed 3); 0 with an unresolved participant
- meaning: event 2487, trivia 985, trait 818, standing state 770; 4799 with participants, 2623 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 59 on 19 characters
- claims: 5613 (2215 with both ends a wiki page, 2942 with one, 456 with neither); 631 stand as a reader corrected or added them, 110 took their clause from the line by rule
- second reading (`verified`): events 260 yes, 178 no; relations 51 yes, 6 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 549 | 0 | 0 | 15 |
| relations | 57 | 1 | 1 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 100 | 4550 | 741 | 155 | 29 | 0 | 38 |
| meaning | 12 | 4096 | 0 | 947 | 2 | 0 | 3 |
| states | 93 | 1 | 0 | 0 | 0 | 0 | 84 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| order | 3 | 3 | 3 |
| words | 39 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 51 | 22 |
| form | 54 | 33 |
| holds | 37 | 17 |
| life | 62 | 59 |
| place | 47 | 47 |
| all | 251 | 178 |

## Event lines with no place on the time axis

- no citation: 326

## Pages not on disk

- no content: 4

## Pipeline

| step | state | seconds |
|---|---|---:|
| index | ok | 1.5 |
| fidelity | ok | 2.6 |
| structure | ok | 0.4 |
| audit | ok | 0.7 |
| containment | ok | 0.2 |
| templates | ok | 0.1 |
| survey | ok | 0.4 |
| images | ok | 8.2 |
| read | ok | 10694.0 |
| axis | ok | 0.8 |
| ledger | ok | 0.2 |
| review | ok | 0.3 |
| first-audit | ok | 0.7 |
| check | ok | 18924.5 |
| readers | ok | 1.2 |
| final-audit | ok | 6.0 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
