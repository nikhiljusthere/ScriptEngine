# Status: `vagabond`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 396 | 396 on the wiki | 100.00% |
| pages typed | 374 | 396 | 94.44% |
| rendered article sentences held word for word | 3009 | 3083 | 97.60% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 72 | 0.00% |
| sentences with a meaning row | 0 | 3777 (474 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 2921 infobox facts, 1749 edges (419 typed, 0 from categories), 512 aliases, 1398 chunks
- events: 0 (); 0 with an unresolved participant
- meaning: ; 0 with participants, 0 with a chapter
- abilities: 0 on 0 characters (0 read from headings)
- relations: 0 on 0 characters

## Rows a reader has ruled on

A row counts here when a verdict in the series' `ledger.jsonl` was applied to it. `unread` rows are as the model wrote them.

| table | kept | corrected | added | unread |
|---|---:|---:|---:|---:|
| events | 0 | 0 | 0 | 0 |

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 25.6 |
| index | ok | 1.4 |
| fidelity | ok | 11.9 |
| structure | ok | 0.5 |
| audit | failed | 0.5 |
| containment | ok | 0.2 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
