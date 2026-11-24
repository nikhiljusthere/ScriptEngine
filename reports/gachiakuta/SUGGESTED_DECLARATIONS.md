# Suggested declarations: `gachiakuta`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 1142, 58 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 793 | `[[Chapter N]]` |
| 115 | `Manga [[Chapter N]]` |
| 90 | `Vol.N Character Profile` |
| 35 | `[[Volume N]]` |
| 18 | `[[Chapter N.N]]` |
| 14 | `Chapter N` |
| 8 | `[https://x.com/KEI_URANA/status/N Body Odor]` |
| 5 | `[[Volume N]] Character Profiles` |
| 4 | `https://gachiakuta-anime.com/en/music/` |
| 2 | `https://x.com/KMANGA_KODANSHA/status/N` |
| 2 | `Chapter N & N` |
| 2 | `[https://x.com/KMANGA_KODANSHA/status/N Hiatus]` |
| 2 | `[https://www.animenewsnetwork.com/news/N-N-N/kei-urana-gachiakuta-manga-resumes-on-november-N/.N Hiatus End]` |
| 2 | `[[https://x.com/KMANGA_KODANSHA/status/N Team Akuta's Days Off]` |
| 2 | `[[Chapter N|Chapter N]]` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: 'Manga[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):

- `Cite`: 8; (positional) x8

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Lyrics` | certain | verse: 466 of 583 lines are short and unstopped, on 2 pages; its parts Full Version, Kanji are verse in two scripts |
| `line_classes_by_page_type.trivia` | `character_gallery` | certain | 15 of 15 pages are <gallery> blocks or caption lists and nothing else; 887 caption lines in the store |
| `chronology_sections` | not `Synopsis` |  | on 28 pages with three or more cited parts, 82 of 97 steps from one part to the next do not fall back (85%); 8.9 cited lines a part |
| `events.axis.chapter_axis` | page_types: ['chapter'], number_key: chapter | needs a person: this wiki also has arc pages (`story_arcs` (10)): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md | `chapter` is a whole number on 175 of 179 `chapter` pages, each its own; 4 pages carry a number that is not a whole number (numbered apart from the main run): these are what `previous_key` places; `preceded` names the previous page by its page title on 178 of 179 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `adapted from` | needs a person: is this where a page lists the chapters it adapts? | on 24 pages that are not `chapter` pages, 93 of 93 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Manga` | needs a person: is this where a page lists the chapters it adapts? | on 21 pages that are not `chapter` pages, 38 of 38 links under it go to `chapter` pages |
