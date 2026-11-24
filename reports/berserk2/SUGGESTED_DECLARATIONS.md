# Suggested declarations: `berserk2`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 5342, 410 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 163 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N-N (Manga)|Guardian Angels of Desire (N)]]"` |
| 136 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N-N (Manga)|Golden Age (N)]]"` |
| 123 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Battle to Capture Doldrey (N)]]"` |
| 64 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|To the Holy Ground (N)]]"` |
| 63 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Demon Dog (N)]]"` |
| 62 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Revelation (N)]]"` |
| 58 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|War Cry of the Wind (N)]]"` |
| 57 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Assassin (N)]]"` |
| 51 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N-N (Manga)|Black Swordsman]]"` |
| 46 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Village of Witches]]"` |
| 41 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Shadow of Idea (N)]]"` |
| 41 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Elementals]]"` |
| 40 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Sword Master (N)]]"` |
| 39 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Moment of Glory]]"` |
| 38 | `[[Berserk (Manga)|Berserk]] :: Volume N, "[[Episode N (Manga)|Astral World]]"` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: 'Berserk  Manga  Berserk      Volume[^\n]{0,12}?\[?\[?Episode\s+([\d.\-]+)'
    as: episode
```

Citation templates called (name: calls; parameter sets seen):

- `cite web`: 39; ['lastaccess', 'publisher', 'title', 'url'] x20, ['author', 'last access', 'publisher', 'title', 'url'] x9, ['publisher', 'title', 'url'] x6, ['last access', 'publisher', 'title', 'url'] x3
- `References`: 27; (positional) x27

### `Template:Cite web` (the wiki's own grammar)

```
<includeonly>{{#if:{{{publisher|}}}
  |{{#if:{{{author|}}}|{{{publisher}}} (by {{{author}}})|{{{publisher}}}}}
  |{{#if:{{{author|}}}
    |{{{author}}}|}}|}}<!--
-->&nbsp;::&nbsp;<!--
-->[{{{url}}} {{#if:{{{title|}}}|{{{title|}}}|{{{url|}}}}}]<!--
-->{{#if:{{{last access|}}}|&nbsp;<small>(last accessed {{{last access}}})</small>|}}<includeonly><noinclude>
[[Category:Templates]]</noinclude>
```

## Templates whose expansion holds sentences the engine lacks

Rendered sentences missing from the engine on 544 pages; 150 template calls expanded.

| template | sentences it holds | pages |
|---|---:|---:|
| `Episode` | 279 | 2 |
| `Episode List` | 207 | 1 |
| `Did You Know` | 6 | 1 |
| `BOG notice` | 2 | 2 |
| `Community` | 2 | 1 |
| `Cont` | 2 | 1 |
| `Main` | 1 | 1 |
| `Featured Images` | 1 | 1 |
| `Updates` | 1 | 1 |

```yaml
template_inline:
  - Episode
  - Episode List
  - Did You Know
  - BOG notice
  - Community
  - Cont
  - Main
  - Featured Images
  - Updates
```

An infobox that writes the page's own opening line shows up here too. Do NOT splice it: the call would stop being an infobox and its facts would be lost.

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `events.axis.chapter_axis` | page_types: ['episode_manga'], number_key: episode | needs a person: this wiki also has arc pages (`arc` (5)): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md | `episode` is a whole number on 386 of 402 `episode_manga` pages, each its own; 16 pages carry a number that is not a whole number (numbered apart from the main run): these are what `previous_key` places; a `prev` field exists; its values match a title field on few pages (best: `episode`, 0 of 2) |
| `events.axis.chapter_axis.adapted_sections` | `Last seen` | needs a person: is this where a page lists the chapters it adapts? | on 9 pages that are not `episode_manga` pages, 14 of 14 links under it go to `episode_manga` pages |
