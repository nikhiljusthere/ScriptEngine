# Suggested declarations: `dandadan`

Suggestions only. Read each rule against the template source printed with it.

## How the wiki cites

`<ref>` bodies: 171, 59 distinct shapes (digits folded).

| count | shape |
|---:|---|
| 40 | `''Dandadan Daizukan'', Page N` |
| 19 | `''Dandadan'' - Volume N, Chapter N` |
| 16 | `''Dandadan'' Volume N Extra Page` |
| 13 | `''Dandadan'' Volume N: Extra Page` |
| 4 | `[https://x.com/VIZMedia/status/N Twitter]` |
| 4 | `[https://www.aniplex.co.jp/dandadan/Nst.html#packageN BD&DVD Volume N] on the [https://anime-dandadan.com/ off` |
| 4 | `[https://www.aniplex.co.jp/dandadan/Nnd.html#packageN BD&DVD Volume N] on the [https://anime-dandadan.com/ off` |
| 4 | `[[Volume N]] Extra Page` |
| 4 | `Jiji is in a second-year class at [[Kami High]], suggesting that his age is N or N.` |
| 4 | `''Dandadan'' Manga: [[Chapter N]], Page N` |
| 3 | `''Dandadan'' Volume N: [[Omake (Volume N)|Omake]], Pages N-N` |
| 3 | `''[[Dandadan Daizukan]]'' Page N` |
| 2 | `[[Volume N]] Omake` |
| 2 | `''[[Dandadan Daizukan]]'', Page N` |
| 2 | `''Dandadan'' Volume N: [[Omake (Volume N)|Omake]]` |

Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):

```yaml
citation_ref_tags:
  - match: '''''Dandadan''''   Volume[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
  - match: '''''Dandadan'''' Manga[^\n]{0,12}?\[?\[?Chapter\s+([\d.\-]+)'
    as: chapter
```

Citation templates called (name: calls; parameter sets seen):

- `Ref`: 924; (positional) x924
- `Reflist`: 70; (positional) x70
- `References`: 37; (positional) x37

### `Template:Ref` (the wiki's own grammar)

```
<span title="{{Ref/Content|{{{1|}}}|{{{2|}}}|{{{3|}}}}}">{{#tag:ref|{{Ref/Content|{{{1|}}}|{{{2|}}}|{{{3|}}}}}|name={{Ref/Name|{{{1|}}}|{{{2|}}}|{{{3|}}}}}}}</span><noinclude> ← Default

<pre>
{{ref
|<manga (m)/anime (a)/Dandadan Daizukan (d)/omake (o)>
|<chapter/episode/page/volume>
|<page number> (manga and omake only)
}}
</pre>

==Usage==
===Manga===
<pre>
{{Ref|m|Chapter|Page}}
</pre>

===Anime===
<pre>
{{Ref|a|Episode}}
</pre>

===Dandadan Daizukan===
<pre>
{{Ref|d|Page}}
</pre>

===Omake===
<pre>
{{Ref|o|Volume|Page}}
</pre>

{{References}}

[[Category:Templates/Reference]]
</noinclude>
```

### `Template:Ref/Content` (the wiki's own grammar)

```
{{#switch:{{{1|}}}
|e=Dandadan: {{{2|}}}
|d=''Dandadan Daizukan'', Page {{{2|}}}
|v=''Dandadan'' Volume {{{2|}}}, Extra Page{{#if:{{#explode:{{{3|}}}|-|1}}|s}} {{{3|}}}
|o=''Dandadan'' [[Volume {{{2|}}}|Volume {{{2|}}}]]: [[Omake (Volume {{{2|}}})|Omake]], Page{{#if:{{#explode:{{{3|}}}|-|1}}|s}} {{{3|}}}
|{{#switch:{{{1|}}}
  |{{#explode:a m| |{{#expr:0+{{#switch:{{{1|}}}|m=1|0}}}}}}=''Dandadan'' {{#switch:{{{1|}}}|m=Manga|a=Anime}}: [[{{#switch:{{{1|}}}|m=Chapter|a=Episode}} {{{2|}}}]]{{#switch:{{{1|}}}|m={{#switch:{{{3|}}}|0=&nbsp;Cover Page|{{#if:{{{3|}}}|, Page{{#if:{{#explode:{{{3|}}}|-|1}}|s}} {{{3|}}}}}}}}}
  |{{{1|}}}
}}}}
```

## Templates whose expansion holds sentences the engine lacks

Rendered sentences missing from the engine on 130 pages; 250 template calls expanded.

| template | sentences it holds | pages |
|---|---:|---:|
| `List of Spiritual Powers` | 41 | 1 |
| `News` | 33 | 1 |
| `Red Baron/Abilities` | 26 | 1 |
| `BD&DVD` | 20 | 1 |
| `Red Baron/Equipment` | 18 | 1 |
| `Kintama Hunt Saga Arcs` | 15 | 1 |
| `Six Curses Arc Battles & Events` | 12 | 2 |
| `Kozuka Knives Arc Battles & Events` | 11 | 2 |
| `Cursed House Arc Chapters` | 11 | 1 |
| `Space Globalists Arc Battles & Events` | 10 | 2 |
| `Six Curses Arc Chapters` | 10 | 1 |
| `Space Globalists Arc Chapters` | 10 | 1 |
| `Masked Eyepatch Dragon Knight/Abilities` | 9 | 1 |
| `Rin Sawaki/Collaborations` | 9 | 1 |
| `Episode` | 8 | 1 |
| `Serpo Inventions` | 8 | 1 |
| `Shimane Arc Battles & Events` | 7 | 2 |
| `Cursed House Arc Episodes` | 7 | 1 |
| `Kaiju Arc Battles & Events` | 6 | 2 |
| `Danmara Arc Battles & Events` | 6 | 2 |
| `Vlad/Alice/Abilities` | 6 | 1 |
| `Serpo Arc Chapters` | 6 | 1 |
| `Turbo Granny Arc Chapters` | 6 | 1 |
| `Turbo Granny Arc Episodes` | 6 | 1 |
| `Countdown/Announcements` | 5 | 1 |
| `Contribute` | 5 | 1 |
| `Serpo Arc Battles & Events` | 5 | 2 |
| `Vlad/Hansel and Gretel/Abilities` | 5 | 1 |
| `Jack Wisp/Abilities` | 5 | 1 |
| `Maintop` | 4 | 1 |
| `Turbo Granny Arc Battles & Events` | 4 | 2 |
| `Vlad/Lord of the Flies/Abilities` | 4 | 1 |
| `Vlad/Little Red Riding Hood/Abilities` | 4 | 1 |
| `Kozuka Knives Arc Chapters` | 4 | 1 |
| `Kaiju Arc Chapters` | 4 | 1 |
| `Evil Eye Arc Chapters` | 4 | 1 |
| `Evil Eye Arc Episodes` | 4 | 1 |
| `Kamikure/Abilities` | 4 | 1 |
| `Ultimate Yokai Saga Arcs` | 4 | 1 |
| `Red Baron/Other Abilities` | 3 | 1 |

```yaml
template_inline:
  - List of Spiritual Powers
  - News
  - Red Baron/Abilities
  - BD&DVD
  - Red Baron/Equipment
  - Kintama Hunt Saga Arcs
  - Six Curses Arc Battles & Events
  - Kozuka Knives Arc Battles & Events
  - Cursed House Arc Chapters
  - Space Globalists Arc Battles & Events
  - Six Curses Arc Chapters
  - Space Globalists Arc Chapters
  - Masked Eyepatch Dragon Knight/Abilities
  - Rin Sawaki/Collaborations
  - Episode
  - Serpo Inventions
  - Shimane Arc Battles & Events
  - Cursed House Arc Episodes
  - Kaiju Arc Battles & Events
  - Danmara Arc Battles & Events
  - Vlad/Alice/Abilities
  - Serpo Arc Chapters
  - Turbo Granny Arc Chapters
  - Turbo Granny Arc Episodes
  - Countdown/Announcements
  - Contribute
  - Serpo Arc Battles & Events
  - Vlad/Hansel and Gretel/Abilities
  - Jack Wisp/Abilities
  - Maintop
  - Turbo Granny Arc Battles & Events
  - Vlad/Lord of the Flies/Abilities
  - Vlad/Little Red Riding Hood/Abilities
  - Kozuka Knives Arc Chapters
  - Kaiju Arc Chapters
  - Evil Eye Arc Chapters
  - Evil Eye Arc Episodes
  - Kamikure/Abilities
  - Ultimate Yokai Saga Arcs
  - Red Baron/Other Abilities
```

An infobox that writes the page's own opening line shows up here too. Do NOT splice it: the call would stop being an infobox and its facts would be lost.

## What the reading passes need declared (from the store alone)

`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.

| key | value | mark | evidence |
|---|---|---|---|
| `line_classes.trivia` | `Lyrics` | certain | verse: 879 of 942 lines are short and unstopped, 188 of them in kana, kanji or hangul, on 5 pages |
| `line_classes_by_page_type.trivia` | `character_image_gallery` | certain | 9 of 9 pages are <gallery> blocks or caption lists and nothing else; 18 caption lines in the store |
| `chronology_sections` | `Synopsis` | certain | on 8 pages with three or more cited parts, 25 of 28 steps from one part to the next do not fall back (89%); 10.4 cited lines a part |
| `events.axis.chapter_axis` | page_types: ['chapter'] | needs a person: this wiki also has arc pages (`arc` (13), `saga` (2)): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md | no field of the 291 `chapter` pages holds the chapter's number (it is in the page title): `number_key` has nothing to read; `previous` names the previous page by its page title on 277 of 286 pages: there is no title field for `title_key` to name |
| `events.axis.chapter_axis.adapted_sections` | `Chapter(s)` | needs a person: is this where a page lists the chapters it adapts? | on 52 pages that are not `chapter` pages, 96 of 96 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `Adapted From` | needs a person: is this where a page lists the chapters it adapts? | on 24 pages that are not `chapter` pages, 82 of 84 links under it go to `chapter` pages |
| `events.axis.chapter_axis.adapted_sections` | `chapters` | needs a person: is this where a page lists the chapters it adapts? | on 11 pages that are not `chapter` pages, 20 of 20 links under it go to `chapter` pages |
