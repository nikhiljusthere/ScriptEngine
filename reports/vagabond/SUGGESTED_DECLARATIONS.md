# Suggested declarations: `vagabond`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 11, 1 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 11 | `Chapter N` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):

- `Reflist`: 3; (positional) x3

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `events.axis.chapter_axis` | page_types: ['chapter'], number_key: chapter | needs a person: this wiki has no arc pages, so the chapter is the only order it states; still read S5 of SURVEY.md before declaring | `chapter` is a whole number on 327 of 327 `chapter` pages, each its own; the pages carry no previous or next field |
