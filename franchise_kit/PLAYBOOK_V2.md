# The V2 playbook: one series from wiki to closed

Written 2026-11-24 from the Made in Abyss run (2026-11-22 to 24), the first
series taken through the whole method, anime included. This is the order to
run every other series in, what each step cost, what was done the cheap way,
and what could still be cheaper. The measurements behind each setting are in
`docs/PIPELINE.md`; the traps are in `franchise_kit/LESSONS.md`.

Status of this file: sections 1 to 3 are measured. Section 4 is what I think
would save more and has NOT been tested; each item says what test would
settle it. Nothing in section 4 is a default until that test is run.

## 1. The order

| # | step | tool | model | Made in Abyss, as it should be run |
|---|---|---|---|---|
| 1 | survey the wiki, write its declarations | `survey_wiki.py`, `suggest_declarations.py`, `overrides.yaml` | none | minutes |
| 2 | crawl, templates, index, audit, containment, fidelity, structure | `pipeline --until structure` | none | under an hour, mostly the crawl |
| 3 | images | `fetch_images.py --download` | none | under an hour for 3,321 files (two workers, a pause after each) |
| 4 | read: events, line classes, claims, relationships | `pipeline --only read` | Qwen, low | about 1 h |
| 5 | place on the time axis, flashbacks, apply the ledger | `pipeline --only axis`, `--only ledger` | none | seconds |
| 6 | blind audit of every layer, 300 rows each | `closing_packets.py audit`, `workflows/blind_audit.js` | readers | 2 min, about 2M tokens |
| 7 | rules for what the audit shows | `overrides.yaml` | none | |
| 8 | check: screen, second reading, third on splits, state timeline | `pipeline --only check --optional` | Qwen, off and low | 9 min once the rows are mostly read; under 1 h from scratch |
| 9 | readers on what the model cannot settle | `closing_packets.py fix`, `worked-out`, `narrative`, `screen` + `workflows/reader_fixes.js` | readers | 1 to 2 min a run; 0.7 to 1.2 thousand tokens a row |
| 10 | apply, rebuild states and flashbacks, final blind audit | `ledger-apply`, `closing_packets.py audit`, `score` | readers | 2 min, about 0.9M tokens for two layers |
| 11 | embed, recall: scoped question door once, then door checks | `pipeline --only embed`, `--only recall` | GPU | 42 min once; 2 to 5 min after any later change |
| 12 | anime: import, shots, sheets, describe, group, build | `anime-*` | Qwen vision, low | about 2.5 h for 13,497 shots |
| 13 | anime: speakers from the words, then looks only where unsettled | `pipeline --only anime-check --optional` | Qwen | see section 4 before running the looks |
| 14 | status, residue, gates | `status --write`, the four gates | GPU for the gates | 35 min, in the background |

Steps 6 and 7 come BEFORE the long checking, not after. On Made in Abyss the
audit came last and found in two minutes three causes a day of checking had
not: "finds" stored as gaining, "Early Life" sections that run on into the
present, quotes and captions classed as events.

## 2. What was done the cheap way, with the numbers

| what | the dear way | the cheap way | where |
|---|---|---|---|
| checking claims and line classes | 17.5 h, 69.7M decoded tokens: default depth, every row twice, a third reading | under 1 h: thinking-off screen of every row, low-effort second reading of the fifth it would change | `pipeline` step `check` |
| finishing 22,000 rows no reader had read | 16M reader tokens | 1.5M: a no-model screen, a two-packet pilot, 394 rows to readers, two patterns declared as rules | `closing_packets.py screen` |
| reading a small layer | sample 200, argue about the rate | read all of it: 358 state changes and 340 flashback lines for 0.8M tokens | `closing_packets.py audit --layers --size 100000`, `rulings` |
| where the claim faults are | read every claim | the 3 in 10 whose names the line does not write held 9 of 11 faults | `closing_packets.py worked-out` |
| story lines not classed as events | re-read all 13,825 lines | the 582 synopsis and History lines classed otherwise; 160 were events | `closing_packets.py narrative` |
| what was said after "notes", "explains" | a reader, or leaving it empty | a rule from the line's own words: 324 rows, no model | `claims-extract --fill-clauses` |
| quote, lyric and caption lines | readers moved them one by one | declared once | `line_classes`, `line_classes_by_page_type`, `line_classes_by_opening` |
| side-story chapters off the time axis | 300 event lines left unplaced | the wiki's own previous/next chapter fields | `axis.chapter_axis.previous_key` |
| flashbacks | a model pass | the History's own order against the chapters it cites; 50 lines by hand | `flashback --build` |
| recall after a small change | the 42-minute sweep again | re-probe the misses and 600 controls: 2 to 5 min | `docs/PIPELINE.md`, Recall |
| roster and narrative doors | a sentence sweep (35 min, meaningless numbers) | every roster whole, every chapter in order: 1 min | `door_check.py`, `understood_check.py` |
| who speaks an anime line | looks at every shot | the words alone first (about 20 min for 12,991 lines): two lines in three settled with no look | `anime-check --speakers` |
| anime flags | 417 flagged shots | 133 once the wiki's links counted as a mention | `anime_check.check` |
| an idea that sounded strong | build it | measure it on the stored rows first: the chapter-cast bound removed 97 of 16,196 names | section 3 |
| the gates | wait on them | in the background on the free card while readers work | this file, step 14 |
| setting up 13 wikis | by hand, one at a time, in the campaign session | a second session on a cheaper model with a brief and no model steps | `reports/WIKI_SETUP_2026-11-23.md` when written |

## 3. Rules that keep the cheap way right

- Measure a setting on rows whose answer is known before a full run, even a
  setting that arrives as an instruction.
- Read a sample before and after every pass. A two-packet pilot before any
  reader run.
- Nothing is applied on one model reading's word. Never on the model's word
  at all: a removal, a name dropped with nothing in its place, an entity
  swapped for a phrase. A reader's verdict may do the last two.
- Two readings by the same model agreeing is not proof (6% of such claims
  were faulty). Two looks at the same frames agreeing is not proof either.
- A third reading counts only where it sides with one of the first two.
- Agreement between two passes is not accuracy. Read some by eye.
- Everything goes through `ledger.jsonl` or `overrides.yaml`, so a
  re-extraction replays it.
- Check the plan limit before a reader run: 8M reader tokens moved a 5-hour
  window by about 60 points.

## 4. What could still save time (NOT tested)

Ordered by how much I expect each to save. Each needs the named test on Made
in Abyss, whose reader-checked rows are the known answers.

**A. Do not send the model lines a rule already answers.** About 1,000 of
13,825 lines ended up declared trivia (quotes, lyrics, gallery captions,
opening quotes). They were read by the class pass and the claims pass,
checked two or three times, and some got claims that had to be undone. If
`suggest_declarations.py` proposes those declarations at survey time and the
reading passes skip declared lines, that work never happens. Test: declare
first on a copy, re-run the class pass on the rest, compare classes with the
stored ones. Expected: 7% fewer lines through every model pass, and fewer
wrong events.

**B. One reading pass a section instead of three.** `meaning-extract`,
`claims-extract` and `events-extract` each send the same passage with their
own instructions. A single request a section returning class, names and
claims for each line would send the passage once. Test: 50 sections of
reader-checked lines, the merged prompt against the three separate ones, at
low effort; compare class, names and claims with the reader-checked rows.
Expected: a third or more off the reading hour. Risk: the class got worse
when asked together with other things in an earlier, smaller trial of
thinking off, so this may fail; it is cheap to find out.

**C. Check only what can be wrong.** Rows that copy both ends from the line
were wrong about once in seventy; the worked-out three in ten held the
faults. So the model's own second readings are spent mostly where nothing is
wrong, and its judgement is weakest exactly on the worked-out rows. The
alternative: no model check of copied rows beyond the thinking-off screen;
worked-out rows, pointing-word rows and disputed rows go straight to readers
(about 3M tokens for 14,000 claims, two minutes). Test: on Made in Abyss
count how many of the changes the model's R and J readings made were on
copied rows and later stood. Expected: the `check` step's claim work drops
to the screen alone. Cost: it moves work from the card to the plan's tokens.

**D. Drop the model's pronoun pass when readers are available.** Two
readings at two depths settled 72 of 605 pointing-word claims in six
minutes of the card; readers settled 386 of 533 in two and a half minutes.
Keep `pronouns` only for runs with no reader budget.

**E. Put the clause rule inside the claims pass.** `--fill-clauses` is a
separate step run after the fact. Filling at write time removes a step and
the "object missing" rows from every later sample.

**F. Anime looks: far fewer of them.** The second and third looks took
2 h 47 min of the card (2,848 and 1,078 shots) and moved "the words and a
look agree" from 8,392 lines (first pass and words, no look at all) to
9,802, plus 218 names. Read by eye, the later look misread who was on
screen in three shots out of three where it disagreed with the first pass.
So next time: the words-only reading; then a second look ONLY at shots the
first pass left without a description, shots a check still flags, and
lines where the words name a speaker and the first pass gave none. No third
look. Expected: about 600 shots and 30 minutes instead of 3,900 and 2 h 47.
Test: on Made in Abyss count how many of the 1,410 lines gained came from
that narrow set.

**G. Give a later look what the first pass had.** The first pass sees a
sheet of neighbouring shots and names people better than a look at one shot
alone. If a later look is worth running at all it should be shown the
sheet. Test: 100 shots where the looks disagreed, re-looked with the sheet,
read by eye against the frames.

**H. Describe fewer frames.** The describing pass is the largest block of
card time left (2.5 h). Sheets carry up to four frames a shot whatever its
length. Test: one episode described with one frame for shots under two
seconds; compare names and actions with the stored ones.

**I. Events from claims.** The state timeline nets lasting changes out of
claims with verb patterns and then has the few hundred results read. The
eight event verbs (met, arrived, fought, awakened, saved, departed, killed,
sealed) might be netted the same way and read in full by readers, in place
of the events pass and its two-reader ruling of every row. Test: net them
on Made in Abyss and compare with the 1,216 ruled events. This is the
least certain item here.

**J. One sweep, then re-probes.** Already the rule; stated here so the
42-minute sweep is run once a series, after the last re-index, and never
again unless chunking or retrieval code changes.

## 5. What Made in Abyss cost, for planning the next ones

- The card: about 1 h reading, under 1 h checking (as it should be run),
  2.5 h describing shots, up to 3 h of looks (see 4F), 42 min recall, 35 min
  gates.
- Readers (Opus 5.5, medium): about 10M tokens in all over two days: 949
  residue rows, 698 rows of two small layers in full, 4,012 worked-out
  claims, 582 story lines, 394 screened claims, 260 pilot rows, and 2,567
  audited rows in four audits. A series run in this file's order should
  need about half of that: one early audit, one final audit, and the reader
  passes of step 9.
- Where it ended: events 297 of 299, relationships 160 of 161, claims 292 of
  298, line classes 290 of 300 by blind sample; state changes, flashback
  lines and abilities read in full. The open items are in
  `reports/mia/RESIDUE.md`.
