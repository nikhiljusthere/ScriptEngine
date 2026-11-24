# Suggested declarations: `kn8`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 2076, 78 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 1780 | `[[Chapter N]]` |
| 49 | `[[Naoya Matsumoto|Matsumoto, N.]] (N) ''[[Kaiju No. N (manga)|Kaiju No. N]]'', [[Volume N|vol. N]], [[Chapter ` |
| 49 | `[[Episode N]]` |
| 47 | `[[Chapter N (B-Side)]]` |
| 16 | `{{cite web|url=https://www.shueisha.co.jp/books/items/contents.html?isbn=N-N-N-N-N|title=Kaiju No. N volume N|` |
| 14 | `[[Chapter N (B-side)]]` |
| 9 | `[[Kaiju No. N The Game]] Official Website` |
| 8 | `[https://kaiju-noN.net/bddvd/volN.html "Kaiju No. N Vol. N" (Japanese)], [https://kaiju-noN.net Official websi` |
| 8 | `[[:File:Kaiju No. N profile.png|No. N's character profile]]` |
| 8 | `https://x.com/KaijuNoN_O/status/N` |
| 5 | `[[:File:Volume N Extra N.png|Numbers Weapon N info]].` |
| 4 | `[[:File:Aoi Kaguragi profile.png|Aoi's character profile]]` |
| 4 | `[[:File:Defense Force's lethal equipment.png|Defense Force equipment extra]]` |
| 3 | `[[:File:Volume N Extra N.jpg|Iida Cleaners and TScleaning info]].` |
| 2 | `[[:File:Akari Minase profile.png|Akari's character profile]]` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '\[?\[?Episode\s+([\d.\-]+)'
    as: episode
```

Citation templates called (name: calls; parameter sets seen):

- `cite web`: 17; ['accessdate', 'language', 'publisher', 'title', 'url'] x16, ['accessdate', 'publisher', 'title', 'url'] x1

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Lyrics` | certain | verse: a <poem> block under 2 of 2 sections of this name, on 2 pages |
| `line_classes_by_page_type.trivia` | `character_image_gallery` | certain | 3 of 3 pages are <gallery> blocks or caption lists and nothing else; 11 caption lines in the store |
| `chronology_sections` | `Plot` | certain | on 29 pages with three or more cited parts, 108 of 109 steps from one part to the next do not fall back (99%); 6.0 cited lines a part |
| `events.axis.chapter_axis` | page_types: ['chapter'], number_key: chapter | needs a person: this wiki also has arc pages (`storyarc` (9)): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md | `chapter` is a whole number on 141 of 141 `chapter` pages; 12 of them repeat another page's number (a second series of chapters?); `previous` names the previous page by its page title on 139 of 141 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `Chapters` | needs a person: is this where a page lists the chapters it adapts? | on 16 pages that are not `chapter` pages, 129 of 129 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Adapted From` | needs a person: is this where a page lists the chapters it adapts? | on 13 pages that are not `chapter` pages, 47 of 47 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `manga_chapters | needs a person: is this where a page lists the chapters it adapts? | on 9 pages that are not `chapter` pages, 18 of 18 links under it go to `chapter` pages |
