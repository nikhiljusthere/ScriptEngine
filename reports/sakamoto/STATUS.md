# Status: `sakamoto`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 602 | 605 on the wiki | 99.50% |
| pages typed | 574 | 602 | 95.35% |
| rendered article sentences held word for word | 13514 | 13623 | 99.20% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 518 | 0.00% |
| sentences with a meaning row | 0 | 14198 (1292 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 5259 infobox facts, 10045 edges (2896 typed, 0 from categories), 1137 aliases, 6176 chunks
- events: 0 (); 0 with an unresolved participant
- meaning: ; 0 with participants, 0 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 0 on 0 characters

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 0 | 0 | 0 | 0 |

## Pages not on disk

- no content: 3

## Pipeline

| step | state | seconds |
|---|---|---:|
| crawl | ok | 8.5 |
| templates | ok | 0.2 |
| index | ok | 2.1 |
| fidelity | ok | 86.8 |
| structure | ok | 0.5 |
| audit | ok | 1.2 |
| containment | ok | 0.3 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
