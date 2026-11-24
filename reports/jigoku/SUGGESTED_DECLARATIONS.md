# Suggested declarations: `jigoku`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 297, 41 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 83 | `''[[Jigokuraku Kaitai Shinsho]]'', page N` |
| 82 | `''Jigokuraku'' Chapter N, page N` |
| 30 | `''Jigokuraku'' Chapter N, page N-N` |
| 10 | `''Jigokuraku'' [[Chapter N]], page N` |
| 8 | `''Jigokuraku'' [[Chapter N]]` |
| 8 | `''[[Jigokuraku: Namima no Tsuioku]]'' Chapter N` |
| 8 | `''[[Utakata no Yume]]'', page N` |
| 5 | `''[[Jigokuraku: Utakata no Yume]]'' Chapter N` |
| 5 | `[[Bandit, Aza Tōma's Infiltration Journal]]` |
| 4 | `[[Death Row Convict Chapter]]` |
| 4 | `''Jigokuraku'' chapter N, page N` |
| 3 | `''Jigokuraku'' [[Chapter N]], page N-N` |
| 3 | `[[Iwagakure's Involuntarily Chronicles]]` |
| 3 | `[[Chapter N]], Page N` |
| 3 | `''[[Yamada Asaemon Dōjō Tour]]''` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '''''Jigokuraku''''[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '''''  Jigokuraku[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '''''  Jigokuraku  Utakata no Yume  ''''[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):

- `References`: 4; (positional) x4

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Quotes` | certain | quotations: 28 of 28 lines open with a quotation mark, on 7 pages |
| `line_classes.trivia` | `Lyrics` | certain | verse: a <poem> block under 2 of 2 sections of this name, on 2 pages |
| `line_classes_by_page_type.trivia` | `character_image_gallery` | certain | 4 of 4 pages are <gallery> blocks or caption lists and nothing else; 372 caption lines in the store |
| `line_classes_by_opening.trivia` | `“ |` | certain | opens a lead line on 20 pages, e.g. '“ | Shut up already.' |
| `events.axis.chapter_axis` | page_types: ['chapter'], number_key: chapter, previous_key: prev, title_key: name | needs a person: this wiki also has arc pages (`arc` (4)): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md | `chapter` is a whole number on 127 of 141 `chapter` pages, each its own; `prev` names another page's `name` on 136 of 137 pages that have it; a `next` field is there too |
| `events.axis.chapter_axis.adapted_sections` | `Adapted From` | needs a person: is this where a page lists the chapters it adapts? | on 25 pages that are not `chapter` pages, 109 of 110 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Chapters` | needs a person: is this where a page lists the chapters it adapts? | on 17 pages that are not `chapter` pages, 135 of 135 links under it go to `chapter` pages |
