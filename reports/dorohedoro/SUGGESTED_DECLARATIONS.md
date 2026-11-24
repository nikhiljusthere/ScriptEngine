# Suggested declarations: `dorohedoro`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 28, 6 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 23 | `[https://www.viz.com/read/manga/dorohedoro-volume-N/product/N]` |
| 1 | `https://www.animenewsnetwork.com/news/N-N-N/dorohedoro-sequel-season-reveals-returning-staff-N-debut-in-new-vi` |
| 1 | `[[Chapter N|<sub>Chapter N</sub>]]` |
| 1 | `[[Chapter N]]` |
| 1 | `https://mangabrog.wordpress.com/N/N/N/interview-with-dorohedoro-artist-q-hayashida/` |
| 1 | `''[[Chapter N]]''` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '''''[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):


## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Lyrics` | certain | verse: a <poem> block under 3 of 3 sections of this name, on 3 pages |
| `line_classes_by_page_type.trivia` | `character_image_gallery` | certain | 4 of 4 pages are <gallery> blocks or caption lists and nothing else; 9 caption lines in the store |
| `events.axis.chapter_axis` | page_types: ['chapter'] | needs a person: this wiki has no arc pages, so the chapter is the only order it states; still read S5 of SURVEY.md before declaring | no field of the 191 `chapter` pages holds the chapter's number (it is in the page title): `number_key` has nothing to read; `previous chapter` names the previous page by its page title on 189 of 190 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `Chapters` | needs a person: is this where a page lists the chapters it adapts? | on 23 pages that are not `chapter` pages, 191 of 191 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `chapters` | needs a person: is this where a page lists the chapters it adapts? | on 12 pages that are not `chapter` pages, 48 of 48 links under it go to `chapter` pages |
