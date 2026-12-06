# Parasyte manga pilot: the owner's 206 marked pages (2026-12-06)

The pages the owner marked in the Panel Marker (volume 1, chapters 1 to 7 and the start of 8), imported with
`franchise_kit/tools/import_panel_marks.py` (1,221 panels, 55 of them polygons), then every stage of
`manga-read --marked-only` on Qwen4-35B NVFP4 (Basalt, DFlash 2), low effort, 6 workers.

| stage | what it did | time |
|---|---|---|
| read | every panel: place, who, action, balloons word for word | 20 min |
| zoom | every panel read again close up (1,221 of 1,221) | 37 min |
| identify | people named from the face sheet (manga portraits first) and the wiki chapter summary | 13 min |
| digest | 7 chapter digests from the wiki summaries and the pages | 1 min |
| flow | what each panel adds, continues and refers back to; a page story | 32 min |
| ground | each panel against the wiki summary; balloons against the anime's subtitles | 9 min |

`manga.db` after `--build`: 206 pages read, 1,623 lines, 580 people named and 249 left unsettled, 204 of 206 pages
with a flow (2 wait for chapter 8, which runs past the marked pages), 390 balloons matched to an anime line,
134 speakers settled by two witnesses.

**Ground, per panel:** 556 agree with the wiki, 617 are not in its summary, 37 contradict it.
Per page: 107 agree, 74 mixed, 22 not covered, 1 contradicts.

## Read by eye

- **Page 43 (chapter 2 opens):** panel order (right to left), every balloon and every action right. The one flag is
  fair: the wiki gives the repeated "Morning!" to Migi, the page draws Shinichi kicking his legs; the picture
  cannot settle it.
- **Page 42 (end of chapter 1): a misreading, caught.** The page shows the parasite in Fujii's body, in bloody
  pajamas over his wife's remains, learning to talk from the evening news. The read named him Shinichi Izumi
  (lookalike young men), and the flow wrote the page as Shinichi coming home. The ground stage flagged the panel
  against the wiki ("the wiki identifies the mutilated body as the father's wife").
- **Page 8:** Migi's arrival as a spiky ball, panel by panel, sound effects kept apart from speech.

So: the reading of what happens is good, naming confuses look-alike men, and the contradiction flags land on real
errors as well as on places the wiki and the page simply differ. 37 flagged panels (3%) are the place to look
again before the full pass.

## Fixed on the way

- `manga-read --stage identify` fell through to the read/zoom code (`2e993c4b`).
- Four flow pages ran to the 6,000-token cap on every try (the same thinking at temperature 0). The second try of
  any story-stage request now goes with thinking off; all four answered.

## Not done

The full manga pass (2,230 pages) waits for the owner's go: not every page is marked yet.
