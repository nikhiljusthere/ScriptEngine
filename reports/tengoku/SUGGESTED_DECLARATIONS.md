# Suggested declarations: `tengoku`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 397, 53 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 105 | `Chapter N (page N)` |
| 96 | `Chapter N (pages N-N)` |
| 42 | `Chapter N (page N-N)` |
| 31 | `[[Heavenly Delusion Official Comic Guide|''Heavenly Delusion Official Comic Guide'']] (page N)` |
| 21 | `Chapter N (pages N–N)` |
| 18 | `[[Chapter N]] (pages N-N)` |
| 18 | `[[Chapter N]] (page N)` |
| 7 | `[[Chapter N]] (pages N–N)` |
| 5 | `Volume N - Extra N` |
| 3 | `https://www.youtube.com/watch?v=SCGiEpENxA&t=Ns` |
| 2 | `Chapter N` |
| 2 | `''Comic Natalie'' - [https://natalie.mu/comic/pp/tengokudaimakyo/page/N 「天国大魔境」特集 石黒正数インタビュー] Page N (in Japan` |
| 2 | `''VGMdb'' - [https://vgmdb.net/album/N Tengoku Daimakyo Original Soundtrack selected vol.N]` |
| 2 | `''Soremachi Fansite'' - [https://soremachi.wordpress.com/N/N/N/Nth-soremachi-anniversary-qa-with-masakazu-ishi` |
| 2 | `https://popkulturowykociolek.pl/wywiad-z-masakazu-ishiguro/` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):

- `Reflist`: 10; (positional) x10

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Quotes` | certain | quotations: 8 of 13 lines open with a quotation mark, on 9 pages |
| `line_classes_by_page_type.trivia` | `character_gallery` | certain | 2 of 2 pages are <gallery> blocks or caption lists and nothing else; 7 caption lines in the store |
| `events.axis.chapter_axis` | page_types: ['chapter'] | needs a person: this wiki has no arc pages, so the chapter is the only order it states; still read S5 of SURVEY.md before declaring | no field of the 16 `chapter` pages holds the chapter's number (it is in the page title): `number_key` has nothing to read; `before` names the previous page by its page title on 9 of 9 pages: there is no title field for `title_key` to name |
