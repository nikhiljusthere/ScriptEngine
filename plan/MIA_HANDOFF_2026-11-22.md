# Made in Abyss to 100%: handoff, 2026-11-22 06:35 IST

Written for the session that takes this over. The owner asked for the work to
move to a new session and for the old one not to be used again.

Read `series/mia/overrides.yaml` first. Every rule in it says why it is there,
and it is the best single description of what this wiki needed.

## What the owner asked for (their words, in order, all same day)

1. "Make the MIA 100% complete according to our definition, through the
   extractions plus the data you can already get from the formatted pages."
   Use Qwen 3.8 27B at low thinking effort; "optimise" it for this.
2. "Include trivia for MIA, and check if the 200 or so pages you left from
   fandom has some important details or not."
3. Learn the characters' pictures from the galleries "so that you can spot
   their appearances"; downloading the images was approved ("download them").
4. "You can make all the changes you want to optimize the 100% plan in any way."
5. The anime and films are at `/media/goblin/HDD/Anime Resources/Made in Abyss`.
   "Do the caption work like JJK or make it better", and go through all of it
   visually so Qwen "understands the anime same as 100% plan, which scene
   happens where, what is in that scene."
6. Use "the episode descriptions, and the chapters that episode movie has been
   adapted from to get extra information of who said what."
7. Qwen "should know where the scene is cut, and what happens in those scenes
   ... all the information to edit the video according to the scenes correctly.
   Don't build the editing workflow for now, just the cut knowledge and every
   scenes knowledge."
8. After the work is done and the 100% claim is verified: "delete all the
   useless files from Scriptengine repo, all old reports, workflows etc. Keep
   only the way you did this 100% work right now, and make it universal for all
   future franchises." And: "all windows should be flawless and checked. All
   workflows should be optimized to their maximum."
9. "Keep it in a new private repo name it Scriptengine V2."

Do item 8 last, and only after verification. It deletes things.

## Where everything is

| what | where |
|---|---|
| code, this branch | worktree `/home/goblin/ScriptEngine/.claude/worktrees/mia-completeness-qwen-035504`, branch `claude/mia-completeness-qwen-035504` |
| remote | `v2` = `github.com/nikhiljusthere/Scriptengine-V2` (PRIVATE), branch pushed as `main`. **Never push this branch to `origin`: that repo is public.** |
| stores | MAIN checkout: `/home/goblin/ScriptEngine/series/mia/` (`facts.db`, `wikitext/`, `transcripts/`, `transcripts.db`, `rendered/`, `template_inline_cache.json`, `events_trace_2026-11-22.jsonl`) |
| anime data | `series/mia/anime/` -> `/mnt/PROJECTS/ScriptEngine-offload/series/mia_anime/` (`shots/`, `sheets/`, `described/`, `cast/`, later `scenes/`) |
| images | `series/mia/images/images.jsonl` (index), files at `/mnt/PROJECTS/ScriptEngine-offload/series/mia_images/files/` |
| Marvel/MCU files | moved to `/mnt/PROJECTS/ScriptEngine-offload/{questions,reports}`; never pushed |
| run wrapper | `tools/mia/se` (worktree code, main checkout's stores). `LLM=1 tools/mia/se ...` points at Qwen through the low-effort proxy |
| rebuild | `tools/mia/rebuild.sh mia https://madeinabyss.fandom.com/wiki/Reg` |
| records | `reports/mia/QWEN_TUNING.md`, `reports/mia/RENDER_DIFF.md`, `reports/mia/SURVEY.md` |

`python -m pip install --no-deps transnetv2-pytorch` and `pillow` are already
in the venv at `/home/goblin/ScriptEngine/scriptengine/.venv`.

## Qwen server

Running: `ninfer-serve` on :18081 (pid 391390 at handoff), 8 lanes, vision on,
started with `LANES=8 KV=131072 franchise_kit/tools/serve_extract_27b.sh`.
The proxy on :18080 (`~/ninfer-work/reasoning_low_proxy.py`, owned by the
Shorts Mania project) forces low effort on every request. Only `events-extract`
sends an effort itself, so every other pass must go through :18080.

The Shorts Mania project shares this server and may call its `gpu.sh off`.
`ninfer-stop.sh` refuses only while a process named `events-extract` runs.

Embeddings and the tier-1 sweep need the card: stop Qwen first, by exact PID
(read it from `ss -ltnp | grep 18081`), never `pkill -f`.

## Jobs running at handoff

Started by the old session; they keep running, and their logs are in its
scratchpad, `/tmp/claude-1000/-home-goblin-ScriptEngine--claude-worktrees-mia-completeness-qwen-035504/61f24c1d-ed20-44d5-9c4a-34dc0ca48e30/scratchpad/`.
Check each before starting anything that touches the same files.

1. **Text chain** (`chain.sh` there, copy at `tools/mia/chain_2026-11-22.sh.txt`;
   log `chain.out`). Done: events, re-crawl with the map, category relations,
   abilities. In progress at 06:34: `relations --workers 8`. Still to come, in
   order: `meaning-extract --workers 24` (2,653+ requests, about 40 min), then
   `comprehension-gate`. Ends with the line `CHAIN DONE`.
   **Read each step's table, not the last line.** Passes other than
   events-extract die with `LLMUnavailable` if the server is stopped under them.
2. **`anime-shots` then `anime-sheets`** for all 33 videos (log
   `anime_shots_sheets.log`). 8 of 33 shot lists were on disk at 06:34; the
   three films went first. S1E01 was done earlier as the test.
3. **Image download** (`franchise_kit/tools/fetch_images.py --download`,
   log `fetch_images.log`): 1,652 of 3,331 at 06:34. Fandom throttles it.
4. **Portrait fetch** (an inline script, pid 416013): stuck at 194 of 352
   infobox portraits since 06:21, starved by job 3. Reg, Riko and Shiggy were
   still missing. If it is still stuck, stop it and fetch those few directly
   (Referer `https://madeinabyss.fandom.com/` and `&format=original` on the
   URL from `images.jsonl`; without them the host answers 403 or a WebP).

## State of the text side

- Crawl: 767 articles on the wiki, 659 on disk, 108 skipped with no content
  (107 galleries without a caption, one empty page). Interactive map read.
- Fidelity: `franchise_kit/tools/render_diff.py --series mia` held 12,104 of
  12,134 article sentences (99.75%) **before** the map was added. Re-run it
  with `--fetch` after the last rebuild; the cache is `series/mia/rendered/`.
- Tier 0: `chunk-containment` 11,864 / 11,864, 0 unreachable.
- Events: 650 pages, 6,604 windows, 0 failed, 41.8 min. 806 rows after the
  second run; 697 on the chapter axis.
- Audit: sentences with a chapter 52.3%, with an episode 36.8%, 48 chapters
  mapped to episodes.
- Category relations: 43 edges, 127 facts.
- Abilities: 55 characters, **14 rows, several wrong** ("Last Dive" as a
  technique). This wiki names abilities as sub-headings under `Abilities`; the
  prompt wants names inside the prose. The roster door reads headings under
  the declared `ability_sections`, so "every ability of Reg" may already be
  served from the 166 sections. Not yet checked. Check it, and decide whether
  the 14 rows should be dropped.

## State of the anime side

- `anime-import`: 33 videos, 16.55 h, 12,991 spoken lines, 3,241 signs, with
  start/end and chapter marks, in `series/mia/transcripts/<key>.json`. Keys:
  `S1E01..13`, `S2E01..12`, `M1..3`, `OVA1..4`, `SP1`. No speaker labels in the
  subtitle track; the vision pass fills them.
- `anime-shots`: TransNetV2, frame-accurate. S1E01 has 299 shots; its cuts
  were checked against frames by eye and match.
- `anime-sheets`: one to four frames a shot, each tile stamped
  `shot N  mm:ss.s`.
- `anime-scenes` (the vision pass): tested on 24 sheets of S1E01 **before**
  the portrait reference existed. Structure right, 179 shots described, 1
  skipped. But it named Shiggy "Nat" throughout that sheet and got speakers
  wrong with it. `cast_sheet` (labelled portraits as a first image) was added
  to fix that and **has not been run**: the portraits for Reg, Riko and Shiggy
  were not on disk yet.
- `anime-group` (shots into scenes), `anime-build` (`anime.db`), `footage`
  (lookup): written, unit-tested, never run on real data.

## What to do next, in order

1. Let the text chain finish. Then record row counts for events, meaning,
   abilities, relations, and read the meaning table's class split.
2. Get the missing portraits. Rebuild `anime/cast/S1E01.jpg`, look at it.
3. Re-run `anime-scenes --only S1E01 --refresh --limit 24` and compare sheet
   `S1E01_0021.jpg` with this reading of it, made by eye:
   shot 152 Shiggy below the tower looking up at Kiyui in the window;
   153 Shiggy (glasses, dark hair) gesturing; 154 Kiyui close-up;
   155 Riko and Nat peeking from behind a wall; 156 and 157 Belchero;
   158 Kiyui waving from the balcony. Speakers: "Kiyui!" and "Shh!" are
   Shiggy's. If names are still wrong, fix the prompt or the reference before
   running anything at scale. Look at more sheets yourself; do not accept the
   pass on one.
4. When it is right: `anime-scenes` for everything (about 1,700 sheets;
   24 sheets took 79 s with 6 workers while the text chain shared the lanes),
   then `anime-group`, then `anime-build`, then try `footage`.
5. Stop Qwen. `index --series mia --force` with embeddings. Compare the four
   row counts with step 1: the remap covers events and meaning only.
6. Start `:8000` and run the tier-1 sweep per door
   (`span-recall --panel ... --door qa|narrative|roster`). This has never been
   run exhaustively for any series; it is the real recallability number.
7. Run the four standing gates (`franchise_kit/RUNBOOK_100.md` section 4):
   pytest, `eval --series jjk` = 31/31, `span-recall --series jjk`,
   `canon-run --series opm`. They have **not** been run since these changes:
   - `scriptengine/retrieve/citations.py` (two-word works, `episode_work`) is
     live for every series at query time.
   - `wikitext.py`: ordinals in `<sup>`, and table cells that start on the
     next line, changed for every wiki on its next index.
   Known baseline: 9 pytest failures predate this (blind_panel 1, continuity
   3, mcp 3, timeaxis 2).
8. Verify, then report honestly. See below.
9. Only then: the repo clean-up and making the method universal (item 8).
   `franchise_kit/` is the method; this campaign added to it and to the engine.

## Known gaps, to state when reporting

- **Page leads are not in the `meaning` table**: 1,286 of about 13,200
  countable sentences. The table keys a row on a section id, foreign keys are
  on, and the re-index remap goes through sections. Covering leads needs a
  schema and remap change. Report coverage with leads in the denominator.
- **Gate reading**: `arc_index` on this wiki is a chapter number, finer than
  the arc-level check the gate was built for. Its cross-page "disagreements"
  include the same pair meeting in different chapters; the raw count is not a
  violation count. The gate's coverage line reads 0 beats here because it is
  keyed to arc pages, which this wiki does not have.
- **Low effort was only measured for speed.** One medium-effort run of the
  600-window benchmark (`tools/mia/make_bench.py`, `bench.py`) against the low
  run's 199 events would say what it costs in recall. Not done.
- A page that yields no events is re-read by every `events-extract` run (443
  pages the second time): no row, so no "current" marker. Costs time only.
- The reasoning bank and the owner's blind question set do not exist for MIA.
  By the runbook, 100% is declared on those too.
- "All windows flawless and checked" cannot be claimed from a pass having
  run. It needs rows read against their source. Nothing has been sampled yet
  beyond the pilots.

## How this was verified so far, and what was not

Checked against the live wiki or by eye: the page list (767 = 767), every
skipped page fetched and read, rendered pages against parsed text, the
citation grammar against the wiki's own `Template:Ref` documentation, one shot
sheet against the cut list, one sheet of Qwen's descriptions.

Not checked: any extracted row at scale; the meaning pass beyond two pilots of
40 requests; the anime pass beyond 24 sheets; anything served through
`/context`.

## Opus session findings, 2026-11-22 06:55 IST

### (a) Measured or observed

- **Text chain results** (`chain.out`): relations done at 06:44, 60 considered,
  56 extracted, **4 failed**, 347 relation rows. `meaning-extract` started 06:44
  (pid 438004 at 06:54). The category-relations, alias-align and link tables in
  `chain.out` are cut by `tail`; the visible lines are all 0. Not checked
  against `facts.db`.
- **Portraits:** the inline fetch (pid 416013) was still stuck, so I killed it
  by exact PID and fetched the missing infobox images for every
  character/creature page directly (144 pages, 205 files, 0 failures, Referer
  plus `format=original`). Sha1 not re-checked. `portraits()` now finds 310
  pages. The cast sheet `anime/cast/S1E01.jpg` shows all 7 cast members with
  the right faces (Belchero, Jiruo, Kiyui, Nat, Reg, Riko, Shiggy). I looked at it.
- **Cast reference alone does not fix naming.** `anime-scenes --only S1E01
  --refresh --limit 24 --workers 6` (old 4x4 sheets, with the cast image):
  24 sheets, 180 shots, 0 failed. Sheet 21 still named Shiggy "Nat" on shots
  152 and 153, and gave "Kiyui!"/"Shh!" to Nat.
- **Image size is the cause (the main finding).** ninfer resizes every image
  to at most about 1 megapixel (`image_max_pixels`, from the model's
  `preprocessor_config.json` `longest_edge`; source
  `ninfer/src/models/common/qwen/frontend/{resources.h,processor.cpp}`
  `smart_resize_image`). There is no server flag for it. Measured by prompt
  tokens: cast image plus one 1920x1080 image is about 2.9k prompt tokens, so
  about 1k tokens per image. On a 4x4 sheet each 480x270 tile gets about 1/16
  of that, and a child's glasses are a few pixels. Asked directly about the
  4x4 sheet, the model said the child in 153 wears no glasses. Asked about the
  full 1920x1080 frame of shot 153 (09:24.8), it saw the glasses. With a
  contrastive description (Nat: no glasses; Shiggy: round glasses) it then
  answered Shiggy at both low and medium effort.
- **What worked:** the same 16 tiles sent as **four images of 2x2 tiles at
  960x540** (about 12k prompt tokens and 2.7k to 4.7k completion tokens per
  sheet), plus a prompt rule: match the face, not the uniform, and leave a
  person unnamed if two fit. Shot 153 came back Shiggy in all four panel runs
  (low, medium, and two prompt variants). The same prompt on the old 4x4 sheet
  still said Nat. So resolution and the rule are both needed.
- **Still wrong:** shot 152 (the same boy seen from behind) was "Nat" in all
  six runs, whatever the prompt or effort, including a "people first" variant
  (`sys4.txt`) that asks the model to settle identities for the sheet before
  describing shots. Speakers follow that name, so lines 101 "Kiyui!" and
  103 "Shh!" stay Nat's. Medium effort did not change it.
- **By-eye check of sheets 10, 21 and 30**, with my readings written *before*
  the run (`reports/mia/vision_probe/byeye.md`), using `sys4.txt` + panels:
  sheet 10 (Riko alone, a creature) matches (Riko named in 7 shots, sky shot
  unnamed); sheet 30 (Reg in the chair) matches (Riko, Shiggy, Nat, Kiyui, Reg
  in the right shots; Shiggy identified by glasses in 214). Sheet 21 is right
  except 152 and its two lines. Sheet 30's speakers (lines 199 to 213) were
  printed, but I did not judge them against the dialogue before stopping.
- Not looked at: any sheet outside S1E01 (no other video had sheets yet), a
  dark scene, season 2 creatures, a film's cast sheet. `cast_for` caps the
  cast at 24 in no stated order, so a film's reference may drop people and
  shrink faces. Not checked.

### (b) Changed, and why (commit 63556806, not pushed)

`scriptengine/anime_scenes.py`:
- Sheets decode at 960x540. Each sheet is still up to 16 tiles; it writes the
  4x4 overview `<key>_NNNN.jpg` (tiles shrunk to 480x270, for people to look
  at) **and** panels `<key>_NNNN_p1..p4.jpg` (2x2 tiles at 960x540). Index rows
  gain `"panels"`. Stamp font 36.
- `sheet_images()` sends the panels when the index has them, else the old sheet.
- The `done` set counts a sheet only if its row has the current
  `PROMPT_VERSION`. **But PROMPT_VERSION was not bumped** (still
  `shots-2026-11-22.2`), so the 24 S1E01 rows from the old sheets will still
  count as done. Bump it, or use `--refresh`, before the full run.
- **The prompt change is NOT in the code.** It was tried only from
  `reports/mia/vision_probe/sys3.txt` (the face rule, back-view continuity, and
  "a name called out is said by someone else") and `sys4.txt` (sys3 plus a
  `people` object first). `sys4` gave the results above. Put the chosen one
  into `SYSTEM` and bump the version. `parse_answer` already ignores the flat
  `people` object.
- `tests/test_anime.py`: 12 passed. No test covers panels yet.
- `S1E01` sheets were rebuilt with the new layout (`anime-sheets --only S1E01
  --refresh`: 42 sheets, 210 files, 3 min 19 s).

### (c) Still running (I started none of these; all were left as they are)

- Text chain `chain.sh` pid 398902, now in `meaning-extract` (pid 438004),
  log `.../61f24c1d-.../scratchpad/chain.out`.
- `anime-shots` pid 420700 (parent shell 420698): 32 of 33 shot lists at
  06:54. **Its queued `anime-sheets --workers 3` step runs the worktree code,
  so it will build the new panel layout** (about 3.3 min of decode per video
  at one worker; panels about 4x the disk of the old sheets). Log
  `.../61f24c1d-.../scratchpad/anime_shots_sheets.log`.
- `fetch_images.py --download` pid 380815, log `fetch_images.log` (empty);
  1,686 files on disk at 06:35.
- I started no background process. The direct portrait fetch and the probes
  ran in the foreground and have ended. The 24-sheet S1E01 run left rows
  under the old version in `anime/described/S1E01.jsonl`.

### (d) What I was about to do next

1. Judge sheet 30's speakers against lines 199 to 213 (for example, 201
   "There's something I want to ask" and 203 "Where am I?" are Reg's; 208 and
   209 sound like Nat or Shiggy).
2. Build a by-eye set of 8 to 10 sheets once other videos have panels:
   a Riko/Reg sheet from mid season 1, a dark scene, a season 2 sheet with
   creatures, a film sheet (look at its cast image too).
3. Decide on 152-type back views: accept unnamed rather than wrong if no
   variant fixes it, and count wrong names and wrong speakers apart from
   unnamed ones.
4. Put the chosen prompt into `SYSTEM`, bump `PROMPT_VERSION`, add a panel
   test, re-time 24 sheets **after** `meaning-extract` frees the lanes (each
   request is now about 12k prompt tokens), then run all videos.
