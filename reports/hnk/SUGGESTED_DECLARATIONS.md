# Suggested declarations: `hnk`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 60, 43 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 5 | `[https://kodanshacomics.com/volume/land-lustrous-N/]` |
| 5 | `[https://kodanshacomics.com/volume/land-of-the-lustrous-N/]` |
| 3 | `Translations sourced from [https://bakemeats.tumblr.com/post/N/houseki-no-kuni-encyclopedia-translations-part ` |
| 3 | `Chapter N: [[Chapter N|Phosphophyllite]]` |
| 3 | `[https://kodansha.us/volume/land-of-the-lustrous-N/]` |
| 2 | `Chapter N: [[Chapter N|N Years]]` |
| 2 | `Chapter N: [[Chapter N|Cinnabar]]` |
| 2 | `[[Chapter N]]` |
| 1 | `English volume N translator's notes` |
| 1 | `http://land-of-the-lustrous.com/chara/cinnabar.html` |
| 1 | `https://twitter.com/KMANGA_KODANSHA/status/N` |
| 1 | `Houseki No Kuni Volume N Chapter N` |
| 1 | `Translations sourced from [https://bakemeats.tumblr.com/post/N/houseki-no-kuni-encyclopedia-translations-N Hou` |
| 1 | `Ligwi uses "uchi" (うち) here, which is considered a primarily feminine form of "I".` |
| 1 | `The word Quieta says is "Sēbo" (セーボ), which appears to be referencing "Seibo Maria" (聖母マリア), the Japanese term` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: 'Houseki[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):

- `ref`: 12; (positional) x12
- `Reflist`: 2; (positional) x2

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Quote` | certain | quotations: 17 of 19 lines open with a quotation mark, on 4 pages |
| `line_classes.trivia` | `Quotes` | certain | quotations: 19 of 19 lines open with a quotation mark, on 6 pages |
| `line_classes.trivia` | `Lyrics` | certain | verse: a <poem> block under 2 of 2 sections of this name, on 2 pages |
| `events.axis.chapter_axis` | page_types: ['chapter'] | needs a person: this wiki also has arc pages (`story_arcs` (12)): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md | no field of the 108 `chapter` pages holds the chapter's number (it is in the page title): `number_key` has nothing to read; `previous` names the previous page by its page title on 107 of 107 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `Chapter List` | needs a person: is this where a page lists the chapters it adapts? | on 13 pages that are not `chapter` pages, 108 of 108 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Manga` | needs a person: is this where a page lists the chapters it adapts? | on 12 pages that are not `chapter` pages, 24 of 24 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `chapters adapted` | needs a person: is this where a page lists the chapters it adapts? | on 12 pages that are not `chapter` pages, 37 of 38 links under it go to `chapter` pages |
