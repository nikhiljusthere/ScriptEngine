# Status: `tengoku`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 206 | 226 on the wiki | 91.15% |
| pages typed | 191 | 206 | 92.72% |
| rendered article sentences held word for word | 2938 | 2960 | 99.26% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 190 | 0.00% |
| sentences with a meaning row | 0 | 3022 (258 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 2258 infobox facts, 3100 edges (883 typed, 0 from categories), 554 aliases, 2416 chunks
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

- no content: 20

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 1.9 |
| index | ok | 1.3 |
| audit | ok | 0.6 |
| containment | ok | 0.2 |
| fidelity | ok | 3.1 |
| structure | ok | 0.5 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
