# Suggested declarations: `cotn`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 173, 53 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 69 | `''[[Call of the Night (manga)|Call of the Night]]'' Manga: [[Chapter N]]` |
| 22 | `[https://twitter.com/yofukashi_pr/status/N よふかしのうた ミニ #N] on the official Twitter account` |
| 14 | `[https://www.viz.com/read/manga/call-of-the-night-vol-N-volume-N/product/N ''Call of the Night'', Vol. N on Vi` |
| 4 | `[https://twitter.com/yofukashi_pr/status/N @yofukashi_pr Tweet]` |
| 3 | `[https://www.matsurinerd.com/de/art-character-fan-book/N-CALL-OF-THE-NIGHT-Yofukashi-no-Uta-Official-Fan-Book-` |
| 3 | `[https://x.com/yofukashi_pr/status/N ''CALL OF THE NIGHT'' ''Yofukashi no Uta'' Official Twitter]` |
| 3 | `[[Call of the Night (manga)|''Call of the Night'']] Manga: [[Chapter N]]` |
| 3 | `''[[Call of the Night (Anime)|Call of the Night]]'' Anime: [[Episode N]]` |
| 3 | `''[[Call of the Night (manga)|Call of the Night]]'' Manga: [[Volume N]]` |
| 3 | `[https://www.amazon.com/Call-Night-Vol-N/dp/N/ Volume N] on [https://www.amazon.com/ Amazon]` |
| 2 | `[https://www.viz.com/manga-books/manga/call-of-the-night-vol-N-volume-N/product/N ''Call of the Night'', Vol. ` |
| 2 | `[https://twitter.com/yofukashi_pr/status/N #CreepyNuts さんの 新曲『 #堕天 』解禁] on the official Twitter account` |
| 2 | `''[[Call of the Night (manga)|Call of the Night]]'' Manga: [[Volume N]] [[Chapter N]]` |
| 1 | `''[[Call of the Night (manga)|Call of the Night]]'' manga: [[Chapter N]]` |
| 1 | `[https://www.viz.com/read/manga/call-of-the-night-vol-N-volume-N/product/N/paperback ''Call of the Night'', Vo` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '''''  Call of the[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: 'Call of the[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '''''  Call of the[^\n]{0,12}?\[?\[?Episode\s+([\d.\-]+)'
    as: episode
```

Citation templates called (name: calls; parameter sets seen):

- `Reflist`: 1; (positional) x1

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Quotes` | certain | quotations: 32 of 39 lines open with a quotation mark, on 18 pages |
| `line_classes.trivia` | `Lyrics` | certain | verse: 681 of 741 lines are short and unstopped, 191 of them in kana, kanji or hangul, on 2 pages |
| `events.axis.chapter_axis` | page_types: ['chapter'] | needs a person: this wiki has no arc pages, so the chapter is the only order it states; still read S5 of SURVEY.md before declaring | no field of the 203 `chapter` pages holds the chapter's number (it is in the page title): `number_key` has nothing to read; `previous` names the previous page by its page title on 172 of 202 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `chapters` | needs a person: is this where a page lists the chapters it adapts? | on 31 pages that are not `chapter` pages, 81 of 81 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Chapters` | needs a person: is this where a page lists the chapters it adapts? | on 19 pages that are not `chapter` pages, 192 of 192 links under it go to `chapter` pages |
