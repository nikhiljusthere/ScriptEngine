# Made in Abyss: the road from "read" to "right"

Owner instruction, 2026-11-22 15:58 IST: "I want MIA 100% correct no matter
what. Use Qwen's default extra high thinking for spot checking everything by
serving fandom/manga/anime or whatever you can after these door sweeps and
gates. And get it to 100%."

Owner, a minute later: "Don't ask anything before doing 100% but do not use
more Opus 5.5 readers, give Qwen more context, more lines instead. Figure it
out."

So: no further Claude reader runs, no questions on the way, and the checker
is Qwen at the server's default depth with far more evidence in front of it
than the extraction had. The session's own reading is kept for small samples
at the end.

This file is the working plan for that instruction and the state it starts
from. It is written to be picked up cold. Run everything through
`tools/mia/se` (stores live in the main checkout's `series/mia/`); push only
to the private repo: `git push v2 claude/mia-completeness-qwen-035504:main`.

## Where things stand (2026-11-22 16:00)

| layer | rows | how it was checked |
|---|---:|---|
| events | 1,216 | every row ruled on by two Claude readers; `series/mia/ledger.jsonl` |
| relations | 167 | every row ruled on by two Claude readers |
| abilities | 110 | all names verified as headings (model-free) |
| claims (what happens in each event line) | 13,605 on 6,313 of 6,432 lines | sample audit 36 of 36; 121 written by one reader |
| line classes (`meaning`) | 13,825 | sample audits 53 and 57 of 60 |
| anime shots | 13,489 of 13,497 described; 1,225 scenes; 11,550 of 12,991 lines with a speaker | about 60 shots checked by eye, nothing at scale |
| recall, qa door | 10,911 of 11,645 sentences served (93.7%) | full sweep, `scratchpad/t1_qa` |
| recall, narrative and roster doors | sweeping | first batches served 16% and 2% |

Not yet run: the four standing gates. Not built: state timeline, canonical
state-change verbs, two times for a flashback.

What is measured about Qwen as a judge (do not skip this): as a verifier with
a thin prompt at low effort it rejected 13 of 50 right relationship rows and
kept 2 of 10 wrong ones; the events verifier's "yes" was right 41 times in 43
and its "no" was wrong 16 times in 21. A reader under the rubric at the
server's default depth has NOT been measured: the test was started and
stopped by the owner. The two-reader verdicts now in the ledger (1,404 rows)
are the gold to measure it on.

## Measured 2026-11-22 17:20: sweeps and gates

| check | result |
|---|---|
| qa door, word for word | 10,911 of 11,645 served (93.7%) |
| qa door, page named (`--mode scoped`) | 11,114 of 11,645 (95.4%): 431 page retrieved and line absent, 99 page not retrieved |
| narrative door, word for word | 1,531 of 11,645 (13.1%) |
| roster door, word for word | 137 of 11,645 (1.2%) |
| gate 1, `pytest tests/ -q` | 1,658 passed, 14 failed |
| gate 2, `eval --series jjk` | 31 of 31 |
| gate 3, `span-recall --series jjk --probe 400` | 48,572 of 48,572 offline; 398 of 400 live (99.5%) |
| gate 4, `canon-run --series opm --skip-eval` | refused the first time (the API was older than the source); re-run after an API restart, log `scratchpad/gate_canon.log` |

The 14 test failures, none from this work: `test_blind_panel_universe` 1
(a Marvel file moved to the other drive), `test_student_set` 5 (training files
not on disk), `test_sft_mask` 3 (the Qwen3.5-4B cache on the NTFS drive, same
broken links as the embedder had), `test_continuity` 3 and `test_timeaxis` 2
(pinned to JJK event rows that were re-extracted in September).

**The cause of the qa misses (corrected 2026-11-22 evening).** The paragraph
that stood here blamed long sections. That was a correlation: long arc sections
are where the wiki copies its narration from page to page. Traced stage by
stage on 40 of the 431 "page retrieved, line absent" probes, the passage
holding the line was at BM25 rank 1 to 4 and rerank 2 to 7, and was then
dropped. What was wrong, in the order found:

1. **The API ran with four workers and three of them had no vectors.** Local
   Qdrant gives its directory to one process; the others failed to open it,
   the failure was swallowed, and they answered from the lexical and graph
   legs. Every number measured on 2026-11-22 before 17:30 (the sweeps, gates 2
   to 4) was a mix. Run the API with one worker. The failure is now logged
   and the first open is under a lock.
2. **The near-duplicate filter kept another page's copy.** The wiki retells an
   arc on each character's History, the chapter's Synopsis, the episode's and
   the film's, each reworded a little. The reranker's favourite survived and
   the asked page's wording was dropped (38 of 40). Declared for this wiki:
   `near_duplicates_keep_asked_page`.
3. **A scoped probe was answered for another page.** The engine takes the
   longest page title it finds in the query, so "Faputa: ... a member of Hail
   Hex ..." was answered for the page that phrase redirects to: 29% of scoped
   probes, and all 99 "page not retrieved". The sweep's scoped mode now passes
   the page as `/context`'s `subject`.
4. **A two-word entry swallowed the passage that names it.** "Orb Piercer" (a
   bestiary index line) ranked above the synopsis and made it a "duplicate".
   General fix in `_deduplicate`.
5. **Short lines on long pages never reached the shortlist.** Declared:
   `asked_page_lexical_leg`, a BM25 search kept to the asked page.

Re-probe of the 531 missed lines, one worker: 9 served before, 499 after; 600
control lines served before and after. The 32 left: 24 are lines the panel's
sentence splitter joins across a chunk boundary (lyrics, quote blocks, list
items with a Japanese gloss: every word is served, in two chunks), 8 are short
generic lines inside packed list chunks (seven item descriptions of the game
page such as "It is used as a fragrance.", one row of the language table).
The full sweep and gates 2 to 4 on this code: see the results table once
`scratchpad/final_sweep.log` says CHAIN DONE.

## What "100% correct" can mean here

A model cannot certify itself. What can be made true and shown:

1. **Every stored row has been checked against its cited sentence by something
   other than the pass that wrote it**, and every disagreement was settled by
   the written rubric (`series/mia/RUBRIC.md`).
2. **Every sentence of the wiki is served** on the qa door, or the exception is
   named with its cause.
3. **A final blind audit of each layer finds no wrong row** in a sample large
   enough to say so (0 wrong in 300 puts the error rate under 1% at 95%).

Evidence, in order of authority: the cited wiki sentence; other wiki pages
telling the same chapter (to resolve a pronoun or re-anchor a true fact); the
anime's subtitles and shot descriptions (corroboration only: they are model
output, and adaptations differ). There is no manga text on disk, only the
wiki's chapter pages.

## The order of work

**0. Finish what is running.** Narrative and roster sweeps, then the four
gates (`pytest tests/ -q`, `eval --series jjk`, `span-recall --series jjk`
with `--probe 400`, `canon-run --series opm`). The API is up on :8000 with 4
workers (`scratchpad/api.log`); the model cache needs
`HF_HUB_CACHE=~/.cache/hf_resolved/hub` (the wrapper sets it).

**1. Recall to 100% on the qa door.** Group the 734 misses in
`t1_qa/.../sweep_qa_*.jsonl` by page type, section and verdict
(`MISS_DOC` 459, `MISS_SPAN` 275). A cause explains many misses: fix the
cause (chunker, router, a declaration in `overrides.yaml`), re-index, re-probe
the missed rows. Never rephrase the probe. Stop when every sentence is served
or each remaining one is named.

**2. Build the Qwen reader and measure it on the two-reader gold.** Stop the
API, start the extraction server (`franchise_kit/tools/serve_extract_27b.sh`).
The reader is a new pass, `scriptengine/ingest/reader.py` + `cli read-check`:

- system prompt: the series' rubric and the annotation guideline, whole;
- effort: none sent, the server's default depth; answer budget 20,480;
- evidence, much more than the extraction saw: the whole section the row
  cites (not a window), the two sections around it, the lead of the page, and
  the same story told elsewhere: sentences on other pages that cite the same
  chapter and name the same ends, the chapter page's synopsis, and the anime
  scene summaries of the episode that adapts that chapter;
- it copies the sentence first, then rules keep / remove / correct with the
  rubric ruling it relied on.

Measure it on rows whose verdict two Claude readers already agreed on (the
ledger's `keep` and `remove` lines; removed rows can be put back in a scratch
copy of the store from `scratchpad/mia_facts_before_ledger.db`). Report: of
rows the readers removed, the share it removes; of rows they kept, the share
it wrongly removes. Tune the evidence and the wording on half of them and
quote the number from the other half.

**3. Two readings, opposed, for every row of every table.** One Qwen reading
is one opinion. Each row gets two at default depth that cannot share a
mistake: reading K is asked to find the sentence that states the row and
quote it; reading R is asked to find the strongest reason the row is wrong.
The evidence is given in a different order to each.

- both keep: `confirmed`;
- both remove, or one corrects and the other removes: removed;
- split: a third reading sees both arguments and rules; still split after
  that, the row is removed (the guideline's rule 14: precision first) and
  listed, so nothing doubtful is served and nothing vanishes silently.

Verdicts go in the ledger with `readers: ["qwen-K", "qwen-R"]`. Tables, in
this order: `claims` (13,605), `meaning` classes (13,825), then events (1,216)
and relations (167) as a cross-check of the two-reader verdicts: a row Qwen
disputes there is a row for this session to read, not to change on Qwen's
word. `scriptengine/ledger.py` needs `remove` and `correct` for claims and a
`meaning` layer (class corrections).

**4. Recall the same way.** For each section, Qwen at default depth is given
the whole section and the rows stored on it, and asked what the section
states that no row carries (events of the store's verbs; claims for event
lines). Proposals pass the guards, then get the two opposed readings like any
other row before they stand.

**5. The anime layer.** Per scene: the shots' descriptions, characters and
the lines' speakers, with the episode synopsis, the adapted chapters'
synopses and the subtitle text of that stretch. Qwen at default depth flags
contradictions (a speaker not in the scene, a character the synopsis places
elsewhere, a line given to someone it is addressed to). A flagged shot is
described again from its frames at full size, one shot a request, and the two
descriptions are reconciled by the opposed-readings rule. The 8 undescribed
shots (S2E01 2, S2E11 6) go through the same single-shot request.

**6. Final blind audits, read by this session.** `row_audit.py draw --n 100`
per layer with a fresh seed. A wrong row is a cause to find; fix the cause,
re-run the affected rows, draw again. The claim made at the end is the audit
result with its interval, per layer, next to the recall number.

**7. Document and clean up.** `docs/PIPELINE.md` gets this workflow as steps
of the pipeline; `status --series mia --write`; then the repo clean-up the
owner asked for at the start.

## What the sweeps and gates do not see (owner's question, 16:35)

- **Nothing the model passes wrote is served.** `/context` returns chunks of
  wiki text; events are off by default (`SCRIPTENGINE_EVENTS_ORDER`), and
  `claims`, `relations`, `meaning` and the anime store have no door at all
  beyond their own `cli` commands. So a recall sweep cannot go up or down
  because of any of that work, and a script writer does not get it. Build:
  a section of the bundle that carries, for the entities the question names,
  their checked events in story order, their claims and their relations, each
  with its sentence; then a test that asks about a sample of rows and looks
  for them in the bundle.
- **The narrative and roster doors need their own tests**, not a sentence
  sweep: for narrative, are a chapter's events returned in order; for roster,
  does each of the 28 declared rosters come back whole.
- **The standing gates run against stores indexed by old code**, so they
  check the retrieval and citation code, not the parser. The parser check is
  the scratch re-index diff (`scratchpad/jjk_root`, 20 sections changed, 94
  lines gained, none lost). Run both once, after the last engine change, not
  after every step.

## Costs to keep in view

- The model server decodes about 1,000 tokens a second in total. One job at
  a time. Default depth is about four times the tokens of low effort: budget
  hours, not minutes, for 27,000 rows.
- No more Claude reader runs (owner, 2026-11-22). The 87 runs already made
  took 8.8 million tokens and about 53 points of one 5-hour window.
- Two default-depth readings of about 29,000 rows is roughly 60,000 requests
  with long prompts: at the server's rate that is on the order of a day of
  model time. Run it as one resumable job per table with a watcher, largest
  value first, and report progress with a meter and an estimate.
- This session runs on Fable, the owner's tightest weekly limit (74% used at
  15:12). Keep its turns few: batch work, use background watchers, one
  workflow for many readers.

## Where it ended, 2026-11-23 14:15

Live numbers: `reports/mia/STATUS.md`. The method as it should be run next
time (about sixteen times cheaper than it was run here): `docs/PIPELINE.md`,
"Checking what was read, and what it should cost".

| what | result |
|---|---|
| qa door, page named | 11,608 of 11,645 lines served (99.7%); the 37 others named in `reports/mia/recall/qa_scoped_residue.jsonl`; re-probed after the last change, identical |
| narrative door | 80 of 80 chapters in the page's order |
| roster door | 27 of 28 rosters whole, 605 of 606 members (Seeker Camp is filed under Flora by the wiki) |
| stored rows served | 1,216 of 1,216 reviewed events, 1,000 of 1,000 sampled claims |
| events | 1,216, every row ruled on by two Claude readers; blind audit 100 of 100 |
| relationships | 167, the same; blind audit 60 of 60 |
| claims | 13,711; read twice by Qwen, 163 corrected, 37 added on empty lines; blind audit 60 of 60 stored claims |
| line classes | 13,825; read twice, 493 corrected; blind audit 98 of 100, both misses fixed |
| state timeline | 925 rows, 714 checked |
| anime | 13,497 shots, all described; 501 flagged shots looked at again, 103 changed, 100 speakers changed |
| tests | 1,688 passed; the same 14 environmental failures as before this work |

Not done, each a known limit and not a silent gap:

- the manga pass, held until the owner has marked the panels by hand;
- the 1,418 lines whose two class readings split, left as they were;
- 335 claims that name one side only by the line's pronoun;
- 417 anime shots still flagged, most for a character the wiki's synopsis
  does not mention though three looks name them; and about 13,000 shots
  checked only mechanically;
- flashback "two times" (when told, when it happened);
- the JJK live-recall and OPM canon gates for the last change (the
  `understood` section, off unless declared): stopped at the owner's word on
  2026-11-23. All three gates passed at baseline after the retrieval fixes of
  2026-11-22, and JJK eval passed again (31 of 31) on the final code. Run
  them before JJK work resumes;
- the repo clean-up the owner asked for at the start: needs his word on what
  goes.

## Where it stands, 2026-11-23 evening (supersedes the section above)

After the owner approved the card again and then asked for Opus 5.5 readers at
medium effort for what the model could not settle. What is open, each with
its count and its reason: `reports/mia/RESIDUE.md`. The blind audits:
`reports/mia/audits/final_blind_2026-11-23.md`,
`claims_blind_after_worked_out_2026-11-23.md`,
`full_read_states_flashback_2026-11-23.md`. The method as it should be run:
`docs/PIPELINE.md`, "Closing a series".

Done in this stretch: the third reading on split line classes (counted only
with one of the first two); the pronoun pass; side stories placed on the
axis; the flashback layer; images (3,321 of 3,321 the wiki has); the anime
flag fixed (417 flagged shots to 133) and speakers by two witnesses; readers
on pronoun ends, disputed claims, empty event lines, abilities, every state
change and flashback line, the worked-out part of the claims (4,012) and the
story lines not classed as events (582); the clause rule.

Not done, and why:

- about 8,570 claims and 13,240 line classes that no reader has read (about
  3 faults in 100 each by blind audit): a full read is about 16M reader
  tokens and the plan's 5-hour window was at 74% when the last reader run
  ended. The owner's call.
- who is in each anime shot, beyond the flagged ones: a full second and
  third look is about 15 hours of the card.
- (done 20:15) the question-door and roster checks were re-run after the
  store changed: the same 37 lines miss, 600 of 600 controls served, rosters
  27 of 28, chapters 80 of 80, stored rows served.
- (done 20:10) anime speakers: 9,681 of 12,991 lines have the words and a
  look agreeing; the table is in `reports/mia/RESIDUE.md`.
- the manga, on hold for the owner's marks.

**Saved for later (owner, 2026-11-23): who is in each shot, bounded by the manga.**
Instead of a second look at every shot: find the manga chapters a shot
adapts (shot x of episode 3 comes from chapters 13 to 15), take the cast of
those chapters from the wiki's chapter pages (where a page gives none, read
that chapter's manga pages closely), and a shot can only hold some of those
characters. A name outside that cast is wrong or needs a look, and the
vision prompt's cast list can be cut to it. Today the pass is given the cast
of the whole episode page. Not built.

## Where it stands, 2026-11-24 morning (supersedes the two sections above)

The owner asked for everything left to be handled as efficiently as it can
be. Done since the evening section:

- the unread claims and line classes: screened without a model, piloted,
  then readers on 394 claims and two class patterns declared as rules. Final
  blind sample: claims 292 of 298 right, line classes 290 of 300
  (`reports/mia/audits/claims_classes_blind_final_2026-11-24.md`). The rest
  was left on purpose: a reader there changes about one row in a hundred.
- the four standing gates, run on the free card for the first time since
  the engine changes: tests 1,695 passed with the 16 known environment
  failures (and one fixed), JJK suite 31 of 31, JJK coverage 100% offline
  and 398 of 400 live, One-Punch Man canon 236 of 236 at 79.0%. All at
  baseline.
- the `check` and `anime-check` pipeline steps, each run end to end as one
  command (8.6 and 4.4 minutes).
- who is in each anime shot: the owner's chapter-cast bound measured (97 of
  16,196 names outside it) and three disagreeing shots read by eye (the
  first pass right each time); later looks no longer swap names in.

Open: the manga (the owner's marks); about 2 claims and 3 line classes in
100 by the last sample; 1,804 anime lines where the looks and the words
name different speakers; merging this branch into the main checkout; the
clean-up groups B and C. Each is in `reports/mia/RESIDUE.md`.

