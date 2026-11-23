# Status: `dorohedoro`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 402 | 414 on the wiki | 97.10% |
| pages typed | 314 | 402 | 78.11% |
| rendered article sentences held word for word | 6851 | 6862 | 99.84% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 341 | 0.00% |
| sentences with a meaning row | 0 | 6648 (683 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 2448 infobox facts, 5333 edges (887 typed, 0 from categories), 609 aliases, 3820 chunks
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

- no content: 12

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 11.5 |
| index | ok | 1.3 |
| fidelity | ok | 1.7 |
| structure | ok | 0.5 |
| audit | failed | 0.6 |
| containment | ok | 0.2 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
