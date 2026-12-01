# Status: `vagabond`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 396 | 396 on the wiki | 100.00% |
| pages typed | 374 | 396 | 94.44% |
| rendered article sentences held word for word | 3009 | 3083 | 97.60% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 395 | 395 | 100.00% |
| sentences with a meaning row | 3767 | 3777 (474 in leads) | 99.74% |
| meaning rows given a class | 3767 | 3767 stored | 100.00% |
| events on the time axis | 28 | 320 | 8.75% |
| event lines on the time axis | 369 | 2003 | 18.42% |
| event lines read for what happens | 1988 | 2003 | 99.25% |
| event lines with at least one claim | 1903 | 1988 read | 95.72% |

## Rows

- structure: 2921 infobox facts, 1749 edges (419 typed, 0 from categories), 522 aliases, 1398 chunks
- events: 320 (met 126, fought 112, killed 30, saved 26, awakened 19, arrived 5, departed 2); 0 with an unresolved participant
- meaning: event 2003, trivia 1174, trait 320, standing state 270; 3039 with participants, 9 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 0 on 0 characters
- claims: 3864 (1011 with both ends a wiki page, 2170 with one, 683 with neither); 533 stand as a reader corrected or added them, 61 took their clause from the line by rule
- second reading (`verified`): events 144 yes, 97 no; relations 0 yes, 0 no. A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 284 | 0 | 19 | 17 |
| relations | 0 | 0 | 0 | 0 |

## Second readings (`read-check`)

Rows read again against their whole section, with opposed tasks. `confirmed`: both readings kept the row. `screened`: the first kept it and the second was not asked (it goes only to rows the first would change). `by a reader`: corrected or added by a reader who outranks the model's own second reading. `corrected` and `removed`: the readings reached that, and the count is of rows still standing as they were, because the ledger's guards passed the change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.

| layer | confirmed | screened | by a reader | corrected | removed | split | unread |
|---|---:|---:|---:|---:|---:|---:|---:|
| claims | 194 | 2905 | 594 | 71 | 21 | 0 | 79 |
| meaning | 26 | 2858 | 0 | 882 | 0 | 0 | 1 |
| states | 57 | 0 | 0 | 0 | 0 | 0 | 54 |

## Told later than it happened

Lines with two times: the chapter that tells them, and the arc they come before. `order`: a subsection of a chronology that cites later chapters than the ones after it. `heading`: a subsection named as backstory. `words`: the line says "flashback" or "years ago"; counted only once ruled on in the ledger.

| found by | lines | counted | with a bound |
|---|---:|---:|---:|
| words | 11 | 0 | 0 |

## State timeline

| change | rows | checked |
|---|---:|---:|
| belongs | 4 | 4 |
| form | 38 | 11 |
| holds | 29 | 10 |
| life | 65 | 58 |
| place | 6 | 6 |
| all | 142 | 89 |

## Event lines with no place on the time axis

- no citation: 1634

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 25.6 |
| index | ok | 1.1 |
| fidelity | ok | 11.0 |
| structure | ok | 0.4 |
| audit | ok | 0.5 |
| containment | ok | 0.2 |
| survey | ok | 0.4 |
| images | ok | 4.2 |
| read | ok | 3585.5 |
| axis | ok | 0.9 |
| ledger | ok | 0.1 |
| review | ok | 0.3 |
| first-audit | ok | 0.7 |
| check | ok | 15999.8 |
| readers | ok | 1.0 |
| final-audit | ok | 4.8 |

## Row audits

- `audits/final_audit.md`
- `audits/first-audit.md`
