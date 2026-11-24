# Status: `jigoku`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 392 | 396 on the wiki | 98.99% |
| pages typed | 374 | 392 | 95.41% |
| rendered article sentences held word for word | 13148 | 13438 | 97.84% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 323 | 0.00% |
| sentences with a meaning row | 0 | 14188 (986 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 3383 infobox facts, 8015 edges (1452 typed, 0 from categories), 702 aliases, 4969 chunks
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

- no content: 4

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 185.9 |
| index | ok | 1.9 |
| fidelity | ok | 3.7 |
| structure | ok | 0.5 |
| audit | failed | 1.1 |
| containment | ok | 0.4 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
