# Status: `berserk2`

Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.

| layer | have | of | share |
|---|---:|---:|---:|
| pages on disk | 796 | 796 on the wiki | 100.00% |
| pages typed | 689 | 796 | 86.56% |
| rendered article sentences held word for word | 25612 | 26461 | 96.79% |
| sentences outside every chunk (tier 0) | 0 | | must be 0 |
| pages read by the events pass | 0 | 776 | 0.00% |
| sentences with a meaning row | 0 | 29205 (1172 in leads) | 0.00% |
| meaning rows given a class | 0 | 0 stored | n/a |
| events on the time axis | 0 | 0 | n/a |
| event lines on the time axis | 0 | 0 | n/a |

## Rows

- structure: 4778 infobox facts, 25323 edges (2025 typed, 0 from categories), 3039 aliases, 11245 chunks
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
| templates | ok | 46.8 |
| index | ok | 3.0 |
| fidelity | ok | 8.5 |
| structure | ok | 0.5 |
| audit | failed | 2.0 |
| containment | ok | 0.5 |

## Row audits

None recorded. Until rows have been read against their source, the shares above are coverage, not correctness.
