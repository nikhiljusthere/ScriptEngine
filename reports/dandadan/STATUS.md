# Status: `dandadan`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 826 | 828 on the wiki | 99.76% |
| pages typed | 814 | 826 | 98.55% |
| rendered article sentences held word for word | 30588 | 31571 | 96.89% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 778 | 0.00% |
| sentences with a meaning row | 0 | 32232 (2167 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 7380 infobox facts, 19172 edges (4490 typed, 0 from categories), 2092 aliases, 11516 chunks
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

- no content: 2

## Pipeline

| step | state | seconds |
|---|---|---:|
| templates | ok | 56.5 |
| index | ok | 3.5 |
| fidelity | ok | 20.3 |
| structure | ok | 0.5 |
| audit | failed | 2.4 |
| containment | ok | 0.6 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
