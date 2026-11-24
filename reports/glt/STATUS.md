# Status: `glt`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 104 | 115 on the wiki | 90.43% |
| pages typed | 89 | 104 | 85.58% |
| rendered article sentences held word for word | 674 | 702 | 96.01% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 67 | 0.00% |
| sentences with a meaning row | 0 | 717 (436 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 566 infobox facts, 534 edges (199 typed, 0 from categories), 236 aliases, 378 chunks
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

- no content: 11

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 0.2 |
| index | ok | 0.9 |
| containment | ok | 0.2 |
| fidelity | ok | 0.6 |
| structure | ok | 0.5 |
| audit | failed | 0.3 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
