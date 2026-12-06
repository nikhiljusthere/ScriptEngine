# Status: `parasyte`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 287 | 288 on the wiki | 99.65% |
| pages typed | 258 | 287 | 89.90% |
| rendered article sentences held word for word | 6916 | 7142 | 96.84% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 273 | 273 | 100.00% |
| sentences with a meaning row | 6856 | 6856 (443 in leads) | 100.00% |
| meaning rows given a class | 6856 | 6856 stored | 100.00% |
| events on the time axis | 207 | 473 | 43.76% |
| event lines on the time axis | 2516 | 4980 | 50.52% |
| event lines read for what happens | 4978 | 4979 | 99.98% |
| event lines with at least one claim | 4832 | 4978 read | 97.07% |

## Rows

- structure: 2897 infobox facts, 4044 edges (964 typed, 0 from categories), 471 aliases, 3252 chunks
- events: 473 (met 171, fought 161, killed 58, awakened 38, saved 33, arrived 9, betrayed 2, departed 1); 0 with an unresolved participant
- meaning: event 4980, trait 767, trivia 686, standing state 423; 6264 with participants, 0 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 2 on 2 characters
- claims: 10617 (4206 with both ends a wiki page, 5438 with one, 973 with neither); 1394 stand as a reader corrected or added them, 403 took their clause from the line by rule
- second reading (`verified`): events 423 yes, 43 no; relations 2 yes, 0 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 464 | 7 | 0 | 2 |
| relations | 2 | 0 | 0 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 689 | 8274 | 1394 | 212 | 48 | 0 | 0 |
| meaning | 76 | 6095 | 0 | 674 | 0 | 7 | 4 |
| states | 112 | 0 | 0 | 0 | 0 | 0 | 94 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 34 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 9 | 7 |
| form | 52 | 11 |
| holds | 29 | 14 |
| life | 168 | 135 |
| place | 10 | 10 |
| all | 268 | 177 |

## Event lines with no place on the time axis

- no citation: 2464

## Pages not on disk

- no content: 1

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 0.3 |
| index | ok | 1.8 |
| audit | ok | 0.9 |
| containment | ok | 0.3 |
| fidelity | ok | 2.8 |
| structure | ok | 0.6 |
| survey | ok | 0.7 |
| read | ok | 2420.5 |
| axis | ok | 0.8 |
| ledger | ok | 0.2 |
| review | ok | 0.3 |
| first-audit | ok | 0.6 |
| check | ok | 1212.9 |
| readers | ok | 1.5 |
| final-audit | ok | 8.6 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
