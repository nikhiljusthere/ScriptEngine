# Suggested declarations: `mia`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 608, 201 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 137 | `[[Made in Abyss: Binary Star Falling into Darkness|''Made in Abyss: Binary Star Falling into Darkness'']]` |
| 27 | `[https://twitter.com/tukushiA/status/N Aug N N, Tsukushi Akihito Twitter]` |
| 23 | `[https://twitter.com/tukushiA/status/N Sep N N, Tsukushi Akihito Twitter]` |
| 21 | `[[:File:Page N.jpg|Binary Star Falling into Darkness Collector's Edition]]` |
| 19 | `[https://twitter.com/tukushiA/status/N Jul N N, Tsukushi Akihito Twitter]` |
| 18 | `''[[Illustrated Made in Abyss Cave Exploration Record#Made_in_Abyss_Pictorial_Record_of_Cave_Raiders|''Made in` |
| 14 | `[https://docs.google.com/document/d/NjhHjIrbtuaJOYZpkMvmqQjPlRhNcPN_hpfChgNQaPo/edit#heading=h.byrNfyjNhbN Onl` |
| 14 | `[https://pastebin.com/suLyNFNN Made in Abyss Movie N Commentary Translations]` |
| 13 | `[[Made in Abyss_Movie N: Dawn of the Deep Soul|''Made in Abyss: Dawn of the Deep Soul'']]` |
| 12 | `[https://docs.google.com/document/d/NjhHjIrbtuaJOYZpkMvmqQjPlRhNcPN_hpfChgNQaPo/edit#heading=h.wNwspsiNrrNy Fe` |
| 12 | `[https://pastebin.com/NxeJjcPD Idofront Film Commentary Note Compilation]` |
| 12 | `[https://docs.google.com/document/d/NjhHjIrbtuaJOYZpkMvmqQjPlRhNcPN_hpfChgNQaPo/edit#heading=h.NuNxNfNlvNse Ma` |
| 9 | `[[Made in Abyss_Movie N: Journey's Dawn|''Made in Abyss: Journey's Dawn'']]` |
| 8 | `[[Made_in_Abyss:_Marulk%Ns_Daily_Life_Episode_N|''Made in Abyss: Marulk's Daily Life Episode N'']]` |
| 6 | `[https://docs.google.com/document/d/NjhHjIrbtuaJOYZpkMvmqQjPlRhNcPN_hpfChgNQaPo/edit#heading=h.qyhwunrpbzN Mad` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: 'Made_in_Abyss _Marulk[^\n]{0,12}?\[?\[?Episode\s+([\d.\-]+)'
    as: episode
```

Citation templates called (name: calls; parameter sets seen):

- `Ref`: 3859; (positional) x3471, ['name'] x388
- `References`: 287; (positional) x196, ['height'] x91
- `Reflist`: 186; (positional) x186
- `ref`: 1; (positional) x1

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Quotes` | certain | quotations: 102 of 121 lines open with a quotation mark, on 38 pages |
| `line_classes.trivia` | `Lyrics` | certain | verse: 892 of 965 lines are short and unstopped, 260 of them in kana, kanji or hangul, on 12 pages |
| `line_classes.trivia` | `Full Version` | certain | verse: 289 of 323 lines are short and unstopped, 108 of them in kana, kanji or hangul, on 3 pages |
| `line_classes_by_page_type.trivia` | `character_image_gallery` | certain | 37 of 37 pages are <gallery> blocks or caption lists and nothing else; 227 caption lines in the store |
| `line_classes_by_page_type.trivia` | `item_image_gallery` | certain | 23 of 23 pages are <gallery> blocks or caption lists and nothing else; 257 caption lines in the store |
| `line_classes_by_page_type.trivia` | `creature_image_gallery` | certain | 20 of 20 pages are <gallery> blocks or caption lists and nothing else; 154 caption lines in the store |
| `line_classes_by_page_type.trivia` | `location_image_gallery` | certain | 6 of 6 pages are <gallery> blocks or caption lists and nothing else; 52 caption lines in the store |
| `line_classes_by_page_type.trivia` | `layer_image_gallery` | certain | 2 of 2 pages are <gallery> blocks or caption lists and nothing else; 8 caption lines in the store |
| `line_classes_by_opening.trivia` | `“ |` | certain | opens a lead line on 76 pages, e.g. '“ | The Golden City.' |
| `chronology_sections` | `History` | certain | on 14 pages with three or more cited parts, 48 of 54 steps from one part to the next do not fall back (89%); 21.6 cited lines a part |
| `chronology_sections` | not `Abilities` |  | on 9 pages with three or more cited parts, 21 of 24 steps from one part to the next do not fall back (88%); 2.9 cited lines a part |
| `events.axis.chapter_axis` | page_types: ['chapter'], number_key: chapter, previous_key: previous_chapter, title_key: title1 | needs a person: this wiki has no arc pages, so the chapter is the only order it states; still read S5 of SURVEY.md before declaring | `chapter` is a whole number on 74 of 80 `chapter` pages, each its own; 6 pages carry a number that is not a whole number (numbered apart from the main run): these are what `previous_key` places; `previous_chapter` names another page's `title1` on 77 of 79 pages that have it; a `next_chapter` field is there too |
| `events.axis.chapter_axis.adapted_sections` | `Adapted From` | needs a person: is this where a page lists the chapters it adapts? | on 29 pages that are not `chapter` pages, 104 of 148 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Chapters` | needs a person: is this where a page lists the chapters it adapts? | on 15 pages that are not `chapter` pages, 79 of 79 links under it go to `chapter` pages |
| `reader_aliases` | `Hello Abyss`: Riko's group, Riko's team, Riko's party, Team Riko, Riko's crew | needs a person: the words are built from the alias | aliases of this page: riko's party, team riko |
