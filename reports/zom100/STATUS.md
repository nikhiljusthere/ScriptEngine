# Status: `zom100`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 215 | 216 on the wiki | 99.54% |
| pages typed | 201 | 215 | 93.49% |
| rendered article sentences held word for word | 3063 | 3896 | 78.62% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 191 | 0.00% |
| sentences with a meaning row | 0 | 2871 (747 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 1624 infobox facts, 2004 edges (650 typed, 0 from categories), 671 aliases, 1925 chunks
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

- no content: 1

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 23.0 |
| index | ok | 1.4 |
| fidelity | ok | 2.2 |
| structure | ok | 0.5 |
| audit | failed | 0.6 |
| containment | ok | 0.2 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
