# Suggested declarations: `sakamoto`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 707, 101 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 198 | `''Sakamoto Days'' Manga: Chapter N (Page N)` |
| 102 | `''Sakamoto Days'' Manga: Chapter N (Pages N-N)` |
| 54 | `''Sakamoto Days'' Manga: Chapter N` |
| 47 | `''Sakamoto Days'' Manga: [[Chapter N]] (Page N)` |
| 22 | `[https://www.netflix.com/title/N Netflix Synopsis]` |
| 22 | `[https://sakamotodays.jp/story/?episode=N Official Page Synopsis]` |
| 21 | `''Sakamoto Days'' Manga: Chapter N (Page N-N)` |
| 17 | `''Sakamoto Days'' Manga: [[Chapter N]]` |
| 13 | `''Sakamoto Days'' Manga: Chapter N (page N)` |
| 13 | `[https://x.com/SAKAMOTO_STORE/status/N Twitter Sakamoto Days]` |
| 11 | `[[:File:Character Profile N.png|Character Profile]]` |
| 9 | `Sakamoto Days, Chapter N` |
| 9 | `''Sakamoto Days'' Manga: [[Chapter N]] (Pages N-N)` |
| 8 | `''Sakamoto Days'' Manga, Chapter N` |
| 8 | `''Sakamoto Days Official Fan Book'' Manga: Chapter N (Page N)` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '''''Sakamoto Days'''' Manga[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: 'Sakamoto Days[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '''Sakamoto Days Official Fan Book'''' Manga[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):


## Templates whose expansion holds sentences the engine lacks

Rendered sentences missing from the engine on 11 pages; 99 template calls expanded.

| template | sentences it holds | pages |
|---|---:|---:|
| `Volumes` | 47 | 1 |
| `Portal` | 14 | 1 |
| `SakamotoWiki` | 6 | 1 |
| `Introduction` | 5 | 1 |
| `Contribute` | 3 | 1 |
| `nihongo` | 3 | 1 |
| `Affiliates` | 1 | 1 |
| `w:JumpWikis` | 1 | 1 |
| `Amusement Park Arc Chapters` | 1 | 1 |
| `Quote` | 1 | 1 |
| `New JAA Arc Chapters` | 1 | 1 |

```yaml
template_inline:
  - Volumes
  - Portal
  - SakamotoWiki
  - Introduction
  - Contribute
  - nihongo
  - Affiliates
  - w:JumpWikis
  - Amusement Park Arc Chapters
  - Quote
  - New JAA Arc Chapters
```

An infobox that writes the page's own opening line shows up here too. Do NOT splice it: the call would stop being an infobox and its facts would be lost.

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Lyrics` | certain | verse: 658 of 704 lines are short and unstopped, 196 of them in kana, kanji or hangul, on 6 pages |
| `line_classes_by_page_type.trivia` | `character_gallery` | certain | 37 of 37 pages are <gallery> blocks or caption lists and nothing else; 895 caption lines in the store |
| `events.axis.chapter_axis` | page_types: ['chapter'] | needs a person: this wiki also has arc pages (`story_arc` (10)): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md | no field of the 290 `chapter` pages holds the chapter's number (it is in the page title): `number_key` has nothing to read; `previous` names the previous page by its page title on 288 of 288 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `Chapters` | needs a person: is this where a page lists the chapters it adapts? | on 29 pages that are not `chapter` pages, 264 of 264 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Manga` | needs a person: is this where a page lists the chapters it adapts? | on 26 pages that are not `chapter` pages, 45 of 45 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `adapted_from` | needs a person: is this where a page lists the chapters it adapts? | on 22 pages that are not `chapter` pages, 80 of 80 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `manga_chapters | needs a person: is this where a page lists the chapters it adapts? | on 10 pages that are not `chapter` pages, 20 of 20 links under it go to `chapter` pages |
