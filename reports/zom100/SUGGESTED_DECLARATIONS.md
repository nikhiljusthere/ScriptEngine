# Suggested declarations: `zom100`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 44, 10 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 23 | `The volume title appear in English on the Japanese Cover only.` |
| 9 | `BUG FILMS (@BUG_FILMS). [https://twitter.com/BUG_FILMS/status/N TVアニメ『#ゾンN ～ゾンビになるまでにしたいNのこと～』ご視聴ありがとうございました ◤` |
| 3 | `CA is an abbreviation of Cabin Attendant.` |
| 2 | `Hanako Ueda (@hanamaru_hnkc). [https://twitter.com/hanamaru_hnkc/status/N N話ご視聴ありがとうございました～ #ゾンN] (in Japanese` |
| 2 | `The number is N in chapter N, but N in chapter N` |
| 1 | `Hanako Ueda (@hanamaru_hnkc). [https://twitter.com/hanamaru_hnkc/status/N 第N話ご視聴ありがとうございました～！#ゾンN] (in Japanes` |
| 1 | `Hanako Ueda (@hanamaru_hnkc). [https://twitter.com/hanamaru_hnkc/status/N 本日発表されましたアニメ『ゾンN』を副監督させて頂くことになりました！川` |
| 1 | `Håvard Skjeggestad Dale (@Habarudo). [https://twitter.com/Habarudo/status/N Thank you for watching ZomN #N! Wo` |
| 1 | `BUG FILMS (@BUG_FILMS). [https://twitter.com/BUG_FILMS/status/N TVアニメ『#ゾンN ～ゾンビになるまでにしたいNのこと～』最終話、次の目的地へと向かうN人` |
| 1 | `The volume titles appear in English on the Japanese Covers only. The English covers does not have this.` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: 'The number is[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):

- `Ref`: 305; ['text'] x95, ['name', 'text'] x90, ['name'] x89, ['date', 'external', 'post'] x16
- `References`: 136; (positional) x136

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Lyrics` | certain | verse: 305 of 346 lines are short and unstopped, 147 of them in kana, kanji or hangul, on 2 pages |
| `line_classes_by_page_type.trivia` | `character_gallery` | certain | 10 of 10 pages are <gallery> blocks or caption lists and nothing else; 128 caption lines in the store |
| `events.axis.chapter_axis` | page_types: ['chapter'], number_key: chapter | needs a person: this wiki has no arc pages, so the chapter is the only order it states; still read S5 of SURVEY.md before declaring | `chapter` is a whole number on 92 of 100 `chapter` pages, each its own; 8 pages carry a number that is not a whole number (numbered apart from the main run): these are what `previous_key` places; `previous` names the previous page by its page title on 92 of 98 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `Chapters` | needs a person: is this where a page lists the chapters it adapts? | on 23 pages that are not `chapter` pages, 150 of 154 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Chapter(s) Adapted` | needs a person: is this where a page lists the chapters it adapts? | on 12 pages that are not `chapter` pages, 25 of 25 links under it go to `chapter` pages |
