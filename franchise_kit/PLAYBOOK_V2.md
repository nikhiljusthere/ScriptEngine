# The V2 playbook: one series from wiki to closed

**This is the default method for taking any franchise to 100%** (owner,
2026-11-24). `pipeline` runs it in this order with these settings; a series
that needs something else declares it in its `overrides.yaml`.

Written 2026-11-24 from the Made in Abyss run (2026-11-22 to 24), the first
series taken through the whole method, anime included. This is the entry
document for running a series: what done means, the order, what each step
cost, what was done the cheap way, which further savings were tested and what
they showed, and what to know about each of the thirteen wikis set up on
2026-11-23 before starting it. The measurements behind each setting are in `docs/PIPELINE.md`;
the traps are in `franchise_kit/LESSONS.md`; every `overrides.yaml` key is in
`franchise_kit/OVERRIDES_REFERENCE.md`.

Status of this file: sections 1 to 5 are measured. Section 6 is counted from
each store. Section 7 is what was not tested or is not certain. Section 8 is
what was measured about running with fewer stronger readers, or none.
Section 9 is what was measured about Qwen reading the hand-overs in their
place (2026-12-02): how to read such a score, and what did and did not make
it more correct.

## 0. What done means, and how each part is shown

The definition is `RUNBOOK_100.md` section 0: every line recallable,
understood and traceable, and the store complete enough to reason from. A
model cannot certify itself, so each layer is closed by something other than
the pass that wrote it, and what is left open is named in
`reports/<id>/RESIDUE.md`, never left silent. Where Made in Abyss ended is
the bar a series is run to:

| layer | how it is closed | where Made in Abyss ended |
|---|---|---|
| the wiki's text | every page on disk or skipped with a cause; every rendered sentence held or read one by one; no sentence outside a chunk | 30 of 12,134 sentences not held, none of them story |
| recall | every sentence asked of the question door with its page named; every roster whole, every chapter in order | 37 of 11,645 lines not served, each named; 27 of 28 rosters; 80 of 80 chapters |
| events, relationships | every row ruled on by two readers under the series' `RUBRIC.md`, splits settled by a third; then a blind sample | 297 of 299; 160 of 161 |
| abilities, state changes, lines told later than they happened | every row read by a reader | read in full |
| claims, line classes | read by the model, checked by the model twice and a third time on splits, then readers on the parts where an audit says the faults are; a final blind sample | 292 of 298; 290 of 300. Not 100, and said so |
| the anime | every shot described; a line's speaker stands when two unlike witnesses agree; the rest counted by how it stands | 9,802 of 12,991 lines by the words and a look |
| the engine | the four standing gates at baseline after every engine change | at baseline |

## 1. The order, which is what `pipeline` runs

    python -m scriptengine.cli pipeline --series <id> --plan     # the table below, with this series' state
    python -m scriptengine.cli pipeline --series <id>            # runs what is owed, up to the next hand-over

| # | what | `pipeline` steps | who | Made in Abyss, as it should be run |
|---|---|---|---|---|
| 1 | the wiki's text | `crawl`, `templates`, `index`, `audit`, `containment`, `fidelity`, `structure` | no model | under an hour, mostly the crawl |
| 2 | survey the wiki and declare what it needs | `survey` (writes `reports/<id>/SURVEY.md`, `SUGGESTED_DECLARATIONS.md`, `SURVEY_suggested_overrides.yaml`), then you edit `series/<id>/overrides.yaml` | you | seconds, then your reading |
| 3 | images | `images` | no model | under an hour for 3,321 files (two workers, a pause after each) |
| 4 | read: events, line classes, claims, relationships | `read` | Qwen, low | about 1 h |
| 5 | place on the time axis, flashbacks, apply the ledger | `axis`, `ledger` | no model | seconds |
| 6 | every event and relationship row ruled on by two readers | `review` (packets and what to start) | readers | 1,174 events and 230 relationships read twice; not metered, about 2 to 3M tokens |
| 7 | blind audit of every layer, 300 rows each | `first-audit` (applies the review, then packets and what to start) | readers | 2 min, 1 to 2M tokens |
| 8 | rules for what the audit shows | you edit `overrides.yaml` | you | |
| 9 | check: screen, second reading, third on splits, pronouns, unnamed ends (`resolve`), state timeline | `check` | Qwen, off and low | 9 min once the rows are mostly read; under 1 h from scratch; `resolve` about 1 s an end |
| 10 | readers on what the model cannot settle | `readers` (four packet folders and what to start) | readers | 1 to 2 min a run; 0.7 to 1.2 thousand tokens a row |
| 11 | apply, rebuild states and flashbacks, final blind audit | `final-audit` | readers | 2 min, about 0.9M tokens for two layers |
| 12 | embed, recall: scoped question door once, then door checks | `embed`, `recall` (asked for by name) | GPU, the API | 42 min once; 2 to 5 min after any later change |
| 13 | anime: import, shots, sheets, describe, group, build | `anime-import` ... `anime-build` | Qwen vision, low | about 2.5 h for 13,497 shots |
| 14 | anime: speakers from the words, then looks where unsettled | `anime-check` | Qwen | about 20 min for the words, up to 2 h 47 min for the looks |
| 15 | status, residue, gates | `status`; the four gates by hand | GPU for the gates | 35 min, in the background |

How a run goes. Four steps hand work to stronger readers (`review`,
`first-audit`, `readers`, `final-audit`) and one to you (`survey`). Each of
those builds what is needed, prints what to start and what it will cost, and
stops the run; `pipeline --series <id>` again carries on from the step
after. So a series is about seven invocations with reading in between, not
one. A wiki already crawled by hand is not crawled again: `--plan` shows its
crawl as "on disk".

Who reads the hand-overs. Since 2026-11-26 the owner's rule is that Qwen
reads all four. `franchise_kit/tools/qwen_review.py` reads the review and
`franchise_kit/tools/qwen_audit.py` the two audits; both write the files the
stronger readers' workflows write, so `collect` and `score` are unchanged.
A score read this way says "Qwen-read" and is not the same thing as an
Opus-read one: section 9 says how far apart they are, which settings were
tested, and what to check before a second model is compared with the 27B.

The rubric. Before the first reader step a series needs
`series/<id>/RUBRIC.md`: what counts as a right row on this wiki, where the
annotation guideline leaves it open. It starts from
`franchise_kit/RUBRIC.template.md` (the rulings Made in Abyss needed, with
its names taken out) and gains a numbered ruling every time two readers
split. Readers of the review and of the audit are told to read it, and so
are the model's own checking readings.

The review (step 6) is what made the events right. The model's events pass
reaches .83 recall and .87 precision, measured on the Jujutsu Kaisen gold;
there is no gold for another wiki, so its rows are read. On Made in Abyss
two readers ruled on each of the 1,174 event rows the model had written and
a third settled the 88 they split on: 979 kept, 21 corrected, 174 removed,
and 335 added that the model had missed (227 by both readers, 108 by one).
Of 230 relationship rows, 158 were kept, 9 corrected and 63 removed. The
tables then held 1,216 events and 167 relationships, and the blind audit
found 297 of 299 and 160 of 161 right. The two layers are small, so they
are read whole, not sampled. The step comes before the check, which builds
the state timeline from the events a reader has ruled on: with `--skip
review` that timeline is built from claims alone, with no ruled event in
it. Packets are never rebuilt over answers: a packet folder that holds
readers' verdicts is set aside under a dated name when its step runs again,
and review packets with verdicts on disk are left as the readers saw them. `--skip <step>` leaves a step out for a run with no reader
budget. `embed` and `recall` are asked for by name because the card holds the
extraction server or the retrieval API, never both.

Steps 7 and 8 come BEFORE the long checking, not after. On Made in Abyss the
audit came last and found in two minutes three causes a day of checking had
not: "finds" stored as gaining, "Early Life" sections that run on into the
present, quotes and captions classed as events. Step 2 comes before any
model for the same reason: a line a declaration answers should never be
sent.

What a reader step prints: the workflow script
(`franchise_kit/workflows/blind_audit.js` or `reader_fixes.js`), its
arguments ready to paste (the packet folder, the repo, the series, the
packet list; you add one or two sentences of `notes` on how the wiki
writes), rows and readers, the token range at 0.7 to 1.2 thousand a row, and
the command that brings the verdicts back (`closing_packets.py score` or
`collect`). After `collect`: read a sample, append the lines to
`series/<id>/ledger.jsonl`, run `pipeline` again.

Running it from a worktree against the stores in the main checkout:

    SE_COPY="<id>" tools/mia/se -m scriptengine.cli pipeline --series <id> --plan
    LANES=8 KV=131072 setsid nohup bash franchise_kit/tools/serve_extract_27b.sh > /tmp/qwen.log 2>&1 < /dev/null &
    LLM=1 SE_COPY="<id>" tools/mia/se -m scriptengine.cli pipeline --series <id>

`SE_COPY` names the series whose `overrides.yaml` and ledger this checkout
authors; without it the wrapper copies every series' files beside the stores,
including older copies of ones another checkout is editing. Stop the server
by the PID that listens (`ss -ltnp | grep 18081`), never by name.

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
| setting up 13 wikis | by hand, one at a time, in the campaign session | a second session on a cheaper model with a brief and no model steps | each wiki's `series/<id>/overrides.yaml` says what was found; section 6 |
| quote, lyric, gallery and chronology declarations | found at the end, from what readers changed | proposed from the store before any model pass, with the evidence | `suggest_declarations.py --no-network`, the `survey` step |
| a wiki that fails an audit threshold for a reason of its own | `--skip audit` on every run | declared once with the reason | `audit_accept` |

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
- Read a reader's score against how far two readers of that kind agree with
  each other. Two Opus readers on the same 1,801 rows agree on 97.7%, and one
  finds about 70% of the faults the other marks. No reader reaches 100%
  against one of them.
- A gain on the working wiki is not a gain. Two changes that won on kn8 lost
  on five wikis nothing had been built on. Hold wikis back, write the rule
  for adopting before scoring them, and score them once.
- Before believing a gap between two runs, run the unchanged thing twice. The
  review tool moved 23 of 329 relation rulings on a rerun with nothing
  changed; the audit tool repeated 174 of 174.
- Requiring two readings to agree removes real faults along with the false
  ones. Before calling it free, have the dropped rows read against their
  source: against Opus's verdicts it lost nothing on events, and it had
  dropped 3 of the 6 real faults only Qwen had caught.
- Before comparing two models, read each server's request log for what it
  applied, not what was asked: thinking, sampler, lanes. The 35B's server
  took `reasoning_effort: low` and thought at full length, with a presence
  penalty of 1.5. The comparison first reported it as slower than the 27B;
  at the 27B's settings it is 1.6 times faster.

## 4. Ten further savings, tested (2026-11-24)

Each idea below was measured on a copy of the Made in Abyss store, against
the rows a reader ruled on or changed, the ledger, and the stored anime
looks. The rule: a saving that costs accuracy is rejected unless the loss on
the known rows is zero. One was adopted, in a narrower form than proposed.
Nine were not. The test scripts are not in the repo (they are one-off and
read a scratch copy); each entry says what was run so it can be run again,
and the scripts and raw outputs are kept in the sessions' shared notes folder
under `v2-workflow_section4_tests/`.

| | idea | verdict | the number that decided it |
|---|---|---|---|
| A | skip lines a declaration already answers | **adopted, narrower**: a declared section's or page type's class is set before the claims pass; the class pass and the class check still read the lines | class the same on 643 of 643; names the same on 207 of 643 if the class pass is skipped |
| B | one reading request a section instead of three | rejected | 216 s against 211 s: nothing saved |
| C | model checking only where a claim can be wrong | rejected | 195 standing corrections on copied rows that no reader pass covered |
| D | drop the model's pronoun pass when readers are available | not testable on stored rows; kept | its 87 lines were never given to a reader; six minutes at stake |
| E | the clause rule inside the claims pass | rejected | 10 of 52 objects would differ from what a reading or a reader chose |
| F | far fewer anime looks | rejected | the narrow set holds 656 of 1,231 settled lines; no third look loses 122 speakers and 237 names |
| G | a later look shown the sheet | rejected | sided with the first pass 13 times, the second look 11, neither 16; by eye right 2 of 4 |
| H | fewer frames for short shots | rejected | 34% faster, 19 more names missed of 334 |
| I | events netted from claims | rejected | 549 of 1,216 ruled events found, with a net that catches 4,148 claims |
| J | one recall sweep, then re-probes | already the rule | |

**A. Lines a declaration already answers.** The declared lines are 721 of
13,825, not about 1,000: 643 in 61 whole sections and gallery pages (166 of
the class pass's 3,316 requests, 3% of the words read) and 78 opening quotes
inside page leads. What was spent on the 643: the class pass, 138 claims
rows, 171 readings of those claims and 1,380 of the lines' classes in the
check, and 120 corrections in the ledger to put them back (50 of them a
reader's). No ruled event sits inside a declared section. Two forms were
tested. Skipping the class pass for them gives the same class on 643 of
643, but the names a rule can give (the ones the line writes) are the stored
names on only 207 of 643, and the check had added a name on 71: not adopted.
Setting the class of a declared section or page type at the end of the class
pass, before the claims pass reads which lines are events, is adopted and
built in (`meaning-extract` ends with it; `scriptengine/ingest/declared.py`
is the one definition, proven to give the same 13,825 class rows as the code
it replaced). It changes no request for any other line, because a declared
section or page is a request of its own. The 78 opening quotes are left to
`ledger-apply` as before: each sits inside a lead among other lines, and
taking it out of what the claims pass is asked would change that lead's
request, which was not measured. What the adopted form saves is the 138
claims rows, the 171 readings of them, and the readers' rulings on those
lines. The 1,380 class readings in the check are not saved (the check still
reads the lines, for their names). That is about a hundredth of the reading
and checking, not 7%. The larger gain is the one section 1 already has:
declare these at survey time, which `suggest_declarations.py` now proposes.

**B. One reading request a section.** 60 units (506 lines) holding a
reader-written claim, drawn with a fixed seed from 591; both arms run the
same day at low effort on 8 lanes. Class then claims as two requests: 120
requests, 245,836 decoded tokens, 211 s. One merged request: 60 requests,
241,915 decoded tokens, 216 s, one of the 60 failing to answer. The server decodes about 1,000 tokens a second
however many requests ask, and the merged answer is as long as the two
together, so nothing is saved. Quality, for the record, with the bias of each
number: class equal to the final store on 483 against 468 of 506 lines, and
lines called events that the final store does not hold as events 4 against
13; stored claims found again 790 against 583 of 1,004 (favours the separate
pass, which the store was built from); reader-written claims found 4 against
30 of 186 (favours anything that is not the separate pass, since those are
the rows it got wrong). Events asked together with classes was already
measured and lost six points of precision (`docs/PIPELINE.md`).

**C. Model checking only where a claim can be wrong.** Counted from the
ledger: 357 claim corrections were applied on the model's readings (264 on
two, 93 needing the third). 242 were on rows that copy both ends from the
line (192 an object filled in, 46 a change of who, 4 a pointing word named)
and 115 on worked-out rows. Of the 357, a reader later changed one, a reader
independently made the same change on 67, and 289 no reader pass ever
covered, 195 of them on copied rows. Without the second reading on copied
rows those 195 are lost; sending the screen's flagged rows to readers instead
keeps them and costs about a million reader tokens to save a quarter of an
hour of the card. Same count on line classes: 1,151 of the 2,254 class
corrections applied needed the third reading, so "no third reading" in
earlier notes was wrong and the third reading on splits stays.

**D. The model's pronoun pass.** It left 87 ledger lines (77 names, 10
added rows). No reader later changed one, and a reader independently made 5
of them; but those rows were never put in front of a reader, so their
accuracy cannot be scored from what is stored. The pass takes six minutes
of the card and the readers' `fix` packets take what it leaves. Kept.

**E. The clause rule at write time.** `--fill-clauses` fills an empty
object with the line's own clause. 52 object fills in the ledger (31 by two
model readings, 21 by a reader) sit on lines where the rule would also have
written a clause. The rule's words are the same as the chosen ones on 22,
longer and holding them on 17, shorter on 3, and different on 10, four of
those a reader's ("asks | Riko" where the rule writes "if she is okay"). At
write time the rule's words would stand and the ledger line would no longer
find its row. So the rule stays after the readings, where it only fills what
nobody filled, and runs once more before the final audit.

**F. Fewer anime looks.** On disk: 3,649 second looks and 1,516 third
looks. Lines where the words and a look name the same speaker: 8,571 with no
later look, 9,802 with them, so the looks settled 1,231 lines (1,106 by the
second look, 125 only by the third). The narrow set as proposed (8
undescribed shots, 294 flagged, 792 where the words name a speaker and the
first pass gave none: 1,045 shots) holds 656 of the 1,231. Replaying
`--reconcile` from the stored looks reproduces the stored corrections
exactly (1,264 speakers, 161 shots); with no third look it gives 1,142
speakers and none of the 237 names added to shots, which need two later
looks. One narrower rule does hold every speaker: look again only where the
words name a speaker the first pass does not give, plus flagged and
undescribed shots. That is 2,680 second and 1,193 third looks, a quarter
fewer, all 1,264 speaker corrections the same, 210 of 237 added names. Five
of the 27 names it loses were read by eye and all five were right (Moogie
three times, Meinya on Riko's helmet, Riko's hand holding a Neritantan), so
by the rule above it is not the default; it is the option to take if the
card is short. Also read: 8 of the settled lines against their dialogue.
Six were right, one wrong ("this kid came rushing over to us sobbing" given
to Marulk, who is the kid), one unsure. The words and a look agreeing is
strong, not proof.

**G. A later look shown the sheet.** 777 shots have a second look that
names other people than the first pass. 40 of them were looked at again with
the whole sheet the first pass saw and the shot's own frames at full size.
The answer matched the first pass on 13, the second look on 11 and neither
on 16. Four where it sided with the second look were read by eye: right
twice (Mitty where the first pass had Maaa; Riko added to a hug), wrong
twice (Nanachi seen from behind called Mitty; Mepopohon dropped from a
group). It is one more look by the same model, no better than the others,
and each request carries twice the pictures.

**H. Fewer frames.** The describing pass already uses one frame for a shot
under two seconds, two under six, three under fourteen, four beyond: 27,652
frames for 13,497 shots, 60% of them in the two-to-six-second class. Tested
on one episode (323 shots): one frame for every shot under six seconds,
against the stored sheets described again the same day. 26 sheets against
42, 91 s against 138 s. Same people as the stored description on 251 against
265 of 286 shots; stored names found again 303 against 322 of 334; the
speaker of the 248 lines that the words and a look agree on, 231 against
236. The loss is where the frames were taken away (130 against 145 of the
155 two-to-six-second shots).

**I. Events from claims.** A deliberately wide net of verb patterns over
claim predicates catches 4,148 claims. For 549 of the 1,216 ruled events it
holds a claim with the verb's words and the same two ends (102 of them
turned around by a passive); 374 events are told in words no net of that
kind holds ("walks in on" for met, "sews Water-shrooms onto Riko's arm" for
saved), 168 name another end, 125 have no claim on their line. It would also
bring back 70 of the 174 events the readers removed. The events pass stays.

**J. One sweep, then re-probes.** Already the rule; stated so the 42-minute
sweep is run once a series, after the last re-index, and never again unless
chunking or retrieval code changes.

## 5. What Made in Abyss cost, for planning the next ones

- The card: about 1 h reading, under 1 h checking (as it should be run),
  2.5 h describing shots, 20 min reading speakers from the words and up to
  2 h 47 min of looks (all of them stay, see 4F), 42 min recall, 35 min gates.
- Readers on events and relationships (two readers a row, 2026-11-22):
  1,404 rows read twice, not metered; at the later runs' rate, 2 to 3M
  tokens.
- Readers (Opus 5.5, medium) on everything after that: about 10M tokens in all over two days: 949
  residue rows, 698 rows of two small layers in full, 4,012 worked-out
  claims, 582 story lines, 394 screened claims, 260 pilot rows, and 2,567
  audited rows in four audits. An earlier version of this file said a series
  run in this order should need about half of that. Counted row by row it
  does not: the review (2,808 readings), the first audit (1,367 rows), the
  readers' packets (about 6,200 rows), the two small layers read whole (698)
  and the final audit (about 600) come to about 11,700 readings, about 12M
  tokens for a wiki of Made in Abyss's size. Section 8 says which part of
  that buys the least.
- Where it ended: events 297 of 299, relationships 160 of 161, claims 292 of
  298, line classes 290 of 300 by blind sample; state changes, flashback
  lines and abilities read in full. The open items are in
  `reports/mia/RESIDUE.md`.

Scaling to another wiki. The reading and the checking go with the number of
lines (Made in Abyss: 13,825), the readers with the number of claims, which
goes with the lines too, and the anime with the number of shots (13,497 in
33 files; a 24-minute episode is about 320 shots, 3 to 4 minutes of
describing and up to as much again in looks).

## 6. The thirteen wikis: before you start

All thirteen were crawled, indexed, audited, checked for containment and
fidelity, and had their structure read on 2026-11-23. No model has read any
of them. On 2026-11-24 the declarations of step 2 that the store shows
mechanically were added (below), `pipeline --from index --until structure`
was run again on all thirteen with them, and nothing moved in any store
(pages, sections, chunks, facts, edges, aliases and the fidelity share are
the same to the row): these declarations act on rows the model passes write.

Sizes, and what each step should take scaled from Made in Abyss by lines:

| id | wiki | pages | lines | read | check | readers, rough | episode pages |
|---|---|---:|---:|---|---|---|---:|
| `tengoku` | Heavenly Delusion | 206 | 3,022 | 13 min | under 15 min | 5M | 13 |
| `glt` | Girls' Last Tour | 104 | 717 | 3 min | minutes | 3M | 13 |
| `hnk` | Land of the Lustrous | 273 | 9,476 | 41 min | under 45 min | 9M | 12 |
| `jigoku` | Hell's Paradise | 392 | 14,188 | 1 h | under 1 h | 13M | 25 |
| `dorohedoro` | Dorohedoro | 402 | 6,648 | 29 min | under 30 min | 7M | 13 |
| `kn8` | Kaiju No. 8 | 323 | 5,060 | 22 min | under 25 min | 6M | 23 |
| `gachiakuta` | Gachiakuta | 427 | 9,605 | 42 min | under 45 min | 9M | 25 |
| `sakamoto` | Sakamoto Days | 602 | 14,350 | 1 h | under 1 h | 13M | 22 |
| `dandadan` | Dandadan | 826 | 32,411 | 2 h 20 | under 2 h 20 | 26M | 24 |
| `cotn` | Call of the Night | 284 | 3,321 | 14 min | under 15 min | 5M | 13 |
| `zom100` | Zom 100 | 215 | 2,871 | 12 min | under 15 min | 4M | 12 |
| `vagabond` | Vagabond | 396 | 3,777 | 16 min | under 20 min | 5M | 0 |
| `berserk2` | Berserk | 796 | 29,205 | 2 h 7 | under 2 h 10 | 24M | 52 |
| | all thirteen | 5,246 | 134,651 | 9.7 h | under 10 h | 110 to 130M | |

The readers column is the row count of each reader step on Made in Abyss
(section 5: about 12M for a wiki of its size) with the parts that grow with
the text scaled by lines and the two blind audits held at their fixed size.
An earlier version of this table said 49M, from the "half of 10M" figure
that section 5 now corrects. 110 to 130M is nine or ten full five-hour plan
windows: the thirteen cannot have their reader steps run back to back.
Section 8 gives a reduced run of about 45 to 55M. The card time is under a
day for the reading and checking of all of them; with the recall sweeps and
embedding, about 26 hours.

What every one of the thirteen still lacks, and only a person can decide.
None of these stops a run; each changes what the model passes store, so they
are decided before `read`, at the `survey` hand-over:

- `events.participant_exclude_types` and `events.place_types`: which page
  types can do something and where one can arrive. Without them a name
  resolves to any page of that name (an item, a volume, a song).
- the time axis (`events.axis`): arc pages or the chapter. The fields each
  wiki's chapter pages offer are in its
  `reports/<id>/SURVEY_suggested_overrides.yaml`; the choice is S4 and S5 of
  its `SURVEY.md`. Seven of the thirteen keep the chapter's number only in
  the page title, which `chapter_axis.number_key` cannot read.
- `ability_sections` and `ability_named_by`, `relation_sections` (only
  `berserk2` declares them), `rosters`, `category_relations`.
- `events.lead_only_pages`, `story_sections` (the top-level sections that
  tell the story, for the `narrative` and `screen` packets; the default is
  Synopsis, History, Plot), and `reader_aliases` (no page on these wikis has
  an alias that names a group; add one when readers start writing "X's
  group").
- `anime: works:` and the video files, without which steps 13 and 14 are
  not in the plan at all.
- `serve_understood`, `near_duplicates_keep_asked_page`,
  `asked_page_lexical_leg`: off until a series' rows have been checked.

Per wiki. "Declared 11-24" is what was added from the store; "audit" is the
check that fails on every run until you fix its cause or accept it with one
line (`audit_accept: {<check name>: <why>}`).

**`tengoku`** (Heavenly Delusion). Declared 11-24: `line_classes: trivia:
[Quotes]` (8 of 13 lines quoted, on 9 pages) and the page type
`character_gallery` (2 pages). Audit passes. Odd: no sentence carries a
chapter (the wiki does not cite instalments), so nothing it stores can be
tagged by citation and `chronology_sections` has nothing to read; 15 pages
are untyped; only 16 chapter pages exist, of 12 to 59 words each.

**`glt`** (Girls' Last Tour). Declared 11-24: `Lyrics`, and the page type
`character_quotes` (173 of 238 lines quoted, on 5 pages). Audit: `pages
typed` 0.856 (15 of 104 pages have no infobox). Odd: the smallest wiki here,
717 lines; fidelity 96.0%; a chapter page names the previous one in a field
(`previouschapter`), but its number is in `webmanga` as "Chapter 020".

**`hnk`** (Land of the Lustrous). Declared 11-24: `Quote`, `Quotes`,
`Lyrics`. Audit: `prose sentences sourced` 0.001: the wiki cites one
sentence in a thousand. Odd: the character infobox is called `Test`
(declared); it has `story_arcs` pages (12), so an arc axis is possible.

**`jigoku`** (Hell's Paradise). Declared 11-24: `Quotes`, `Lyrics`, and the
quote template's opening mark `“ |` (it opens the lead of 20 pages, as on
Made in Abyss), and the page type `character_image_gallery` (4 pages, 372
caption lines). Audit: `prose sentences sourced` 0.094. Odd: two spin-off
works are kept apart in the citation rules and one is deliberately not
mapped; chapter pages chain by `prev` to `name` (136 of 137) and carry a
whole-number `chapter` on 127 of 141, so the chapter axis is fully declared
by fields if you choose it; `Adapted From` on 25 episode pages lists the
chapters.

**`dorohedoro`**. Declared 11-24: `Lyrics` and the page type
`character_image_gallery` (4 pages). Audit: `pages typed` 0.781: 88
of 402 pages are untyped, the largest share here, and worth a look for a
missing `type_aliases` entry before accepting. Odd: 0.2% of sentences carry
a chapter; chapter numbers are in page titles only.

**`kn8`** (Kaiju No. 8). Declared 11-24: `Lyrics`, the page type
`character_image_gallery` (3 pages), and `chronology_sections: [Plot]` (on
29 pages, 108 of 109 steps from one arc to the next do not fall back). Audit passes; half its sentences carry a chapter, the best of the
thirteen. Odd: 12 of 141 chapter pages repeat another's number (the B-Side
spin-off, which the citation rules already keep apart): a chapter axis would
need those told apart first.

**`gachiakuta`**. Declared 11-24: `Lyrics`, and the page type
`character_gallery` (15 pages, 887 caption lines). Audit passes; 31.5% of
sentences carry a chapter. Odd: `Synopsis` rises on 85% of steps (82 of
97), just under the bar, so it is listed and not declared: read two pages and
decide; 4 chapters are numbered apart (140.2 and the like).

**`sakamoto`** (Sakamoto Days). Declared 11-24: `Lyrics` and the page type
`character_gallery` (37 pages, 895 caption lines). Audit passes at 10.6% of
sentences with a chapter. Odd: the story is on 27 `character_synopsis`
subpages, by arc under `Synopsis`, but too few of their parts are cited for
the order to be shown (fewer than five pages have three cited parts), so
`chronology_sections` is not declared: read two of them and decide.

**`dandadan`**. Declared 11-24: `Lyrics`, the page type
`character_image_gallery` (9 pages), and `chronology_sections: [Synopsis]`
(8 pages, 25 of 28 steps). Audit: `prose sentences sourced`
0.111. Odd: the largest text here (32,411 lines, 2.3 times Made in Abyss);
189 inline templates are spliced; several characters have their own
subpage types; citation mediums `d`, `o`, `v`, `e` are deliberately
unmapped.

**`cotn`** (Call of the Night). Declared 11-24: `Quotes`, `Lyrics`. Audit:
`prose sentences sourced` 0.107. Odd: 75 of 366 pictures are not on disk
(the `images` step will fetch what it can); chapter pages chain by page
title.

**`zom100`** (Zom 100). Declared 11-24: `Lyrics` and the page type
`character_gallery` (10 pages, 128 caption lines). Audit: `prose sentences
sourced` 0.002 and `citation parameters understood` 0.519. The second is a
setup gap, not the wiki's shape: `external` and `post` are web references by
the wiki's own Template:Ref and belong in `citation_ignored_params`; `text`
(230 uses) is not explained in the notes and has to be read in the template
before it is ignored. Odd: no picture is on disk yet (0 of 229); 8 chapters
are numbered apart ("Bonus").

**`vagabond`**. Declared 11-24: nothing (no quote, lyric or gallery section,
no cited sections to order). Audit: `prose sentences sourced` 0.003. Odd:
327 of 396 pages are chapters whose only prose is the line the infobox
writes (`render_fill`); the events pass has 72 pages to read; no anime; no
arc pages, and `chapter` is a whole number on all 327, so the chapter is the
only order the wiki states.

**`berserk2`** (Berserk). Declared 11-24: nothing. Audit: `pages typed`
0.866 (107 untyped) and `prose sentences sourced` 0.0: this wiki cites
cover art and interviews, not instalments, so no stored line can carry a
chapter by citation. Odd: its chapters are called episodes
(`episode_manga`, 402 pages), 16 of them numbered apart; fidelity 96.8%, the
lowest of the large wikis; it is the only one of the thirteen that already
declares ability and relation sections.

## 7. What was not tested, and what is not certain

- **4D** cannot be scored from stored rows; it was kept on arithmetic.
- **4B's quality numbers are biased both ways** and are given as such; the
  verdict rests on the time alone.
- **4G and 4H** were judged on 40 shots and one episode, with four frames
  sets read by eye for G. H's loss is measured against the stored first
  pass, which is itself not a known answer; a second run of the unchanged
  sheets differed from it on 21 of 286 shots, so about half of the variant's
  35 differing shots is run-to-run noise. The speaker count (231 against 236
  of 248 settled lines) is the firmer number.
- **4F's "words and a look agree" lines** were read on 8 lines only: 6
  right, 1 wrong, 1 unsure.
- **The new pipeline steps have run on a copy of Made in Abyss** (`survey`,
  `review`, `first-audit` and `readers`; the audit step builds the same
  1,367 rows the campaign's audit read) **and on the thirteen: `index` to
  `structure` on all, `images` on one (`glt`, 3.6 s with its files on
  disk). `final-audit` and `status` were not run through the pipeline**,
  and no model step was run through it on a new wiki.
- **`franchise_kit/workflows/row_review.js` has not been run.** The review
  of 2026-11-22 was done by readers started by hand; the script is written
  from that and from the two scripts that have run. Pilot it on one packet.
- **The thirteen `RUBRIC.md` files are the template with the wiki's name
  on it.** No reader has ruled on those wikis, so none has a ruling of its
  own yet.
- **The reader-token estimates of section 6 are Made in Abyss scaled by
  lines.** A wiki with few cited, story-telling lines (Vagabond, Girls' Last
  Tour) will need far less than its line count suggests.
- **`Full Version` on Made in Abyss.** The suggestion tool finds lyrics
  under that heading on 3 song pages (323 lines) which its `line_classes`
  does not name; the last blind sample's "lyric outside the declared
  headings" faults are these. Its overrides were left as they are.
- **The four standing gates, after this branch's engine changes**
  (`ledger.apply_declared_classes`, `meaning-extract`, `audit`, `pipeline`),
  all at baseline. `pytest` at commit `f30aabb6`: 1,727 passed and 16
  failed, the same 16 as the baseline (3 for the API being down, 3 for a
  missing model cache, 5 for missing dataset files, 5 pinned Jujutsu Kaisen
  counts). What was added after that commit (the `review` step, the two
  `brief` commands, the guard on answered packets) is covered by the tests
  of `tests/test_pipeline_plan.py` and `tests/test_closing_passes.py`,
  which pass; the whole suite was not run again after them. At commit
  `82e86da6`, 2026-11-24 to 25: `eval --series jjk` 31 of 31; `span-recall
  --series jjk` 48,572 of 48,572 offline and 398 of 400 on the live probe;
  `canon-run --series opm` 10 of 16 exact, 236 of 236 canon items, 79.0%
  precision.
- **Made in Abyss's own `pipeline.json` records only the steps that were
  run through `pipeline`** (index to structure, `check`, `anime-check`); its
  reading passes were run by hand. A bare `pipeline --series mia` would
  therefore treat `survey`, `images`, `read` and the rest as owed. Its store
  is finished: use `--plan` and `--only` on it, never a bare run.
- **Memory.** A frame-grabbing test with eight workers ran into another
  job's render and the machine ran out of memory at 17:46 on 2026-11-24;
  the extraction server died with it. Later vision tests ran with three
  workers. It happened again at 23:48 during the live probe, with the same
  other job, and took the API down; the gates were then run as a user unit
  (`systemd-run --user --unit=<name> bash <script>`), which outlives the
  desktop app. A long job on this machine is safer started that way.

## 8. Fewer stronger readers, or none: what was measured (2026-11-25)

The question was whether Qwen can produce right rows directly, or check its
own, so that no stronger reader is needed. Tested on Made in Abyss rows
whose answer readers had already settled, so it cost no reader tokens: the
1,181 event rows that stand and 172 that two readers removed (put back into
a scratch store), the same for 167 and 63 relationship rows, and the 4,012
worked-out claims a reader ruled on. The scripts and row-level outputs are
in the sessions' shared notes folder under `v2-workflow_qwen_only_tests/`.

**Qwen checking its own events and relationships.** "Wrong still served" is
the share of rows left standing that readers had removed; "right lost" is
the share of right rows the check throws out.

| check | wrong still served | right lost |
|---|---:|---:|
| events, no check | 12.7% | 0% |
| two opposed readings, eight rows a request (`read-check` K and R, low) | 6.8% | 9.2% |
| the same at the server's own depth (398 rows read at both) | 17 wrong kept against 20 | 26 right lost against 19 |
| one row a request, the verb's rule, the decision taken in six written steps | 6.0% | 14.6% |
| one row a request, plain (the unseen half: 656 right, 87 wrong) | 5.4% | 9.3% |
| plus 12 of the readers' rulings on that verb as worked examples | 4.7% | 9.9% |
| plus 40 examples | 4.7% | 7.5% |
| served only when all four differently-built checks keep the row | 2.3% | 23.0% |
| relationships, no check | 27.4% | 0% |
| relationships, two opposed readings | 10.4% | 12.0% |

More depth, more steps and one row at a time do not help. The readers' own
rulings as examples are the only thing that moved both numbers the right
way, and by a point or two. Agreement between several checks buys precision
with right rows. The rows every check keeps are not factual mistakes; they
are the readers' convention applied more strictly than Qwen applies it
("the trio leaves" removed because Reg is not named in that sentence,
"Faputa strikes Gaburoon" removed as a flustered smack, a plan to kill read
as a kill). The two readers themselves split on 88 of the 1,174 event rows
and 33 of the 230 relationship rows before a third settled them, so a
single reading of any kind does not reach 100% on these two tables.

**More evidence for who a "they" is.** 470 known cases, each asked three
ways: the passage; plus up to eight lines from other pages that tell the
same chapter; plus the scenes of the anime episode that adapts it.

| group | the passage | + other pages' tellings | + anime scenes |
|---|---:|---:|---:|
| 36 names a reader corrected: Qwen gives the reader's name | 10 | 13 | 12 |
| 150 names a reader kept: Qwen gives that name | 106 | 108 | 108 |
| 184 pointing words a reader named: Qwen gives the reader's name | 37 | 39 | 44 |
| 100 pointing words a reader left: Qwen names someone anyway | 43 | 51 | 50 |

301 of the 470 had tellings to show and 190 had anime scenes. Where the
extra evidence changed the answer it went to the reader's name 20 times,
away from it 9 times, and between two other answers 45 times. Manga pages
as evidence, a small probe (the pages of the cited chapter, eight to a
request, 14 corrected names and 14 kept ones): it reached the reader's name
on 8 of the 14 corrected, and gave another name on 10 of the 14 that were
right. Qwen reads a page less reliably than it reads the wiki's sentence.
More context, in any of these forms, does not close the gap.

**Where Qwen already is.** Of 2,664 names it had worked out, a reader
changed 36 (1.4%) and removed 29 rows for other reasons. Of 1,828 ends it
had left as a pointing word or description, a reader named 184 and left the
rest. Rows that copy both ends from the line were wrong about once in
seventy. So the large layer is about 2% false statements without any
reader, plus a few percent of true rows with a "they" left unnamed. Two
checks that need no model sharpen that: where another page's telling of the
same chapter (same verb) names the same one, 7 of 712 were changed or
removed against 27 of 718 where the tellings name only others; where
exactly one character is named in the three lines before, 2 of 135.

**What follows.**

- Qwen cannot stand in for readers on events and relationships. They are
  small (1,404 rows on Made in Abyss), so they stay the place reader tokens
  go: step 6, about 2 to 3M for a wiki of that size.
- The readers' pass on worked-out claims is the largest reader cost
  (4,012 rows) and the least productive: 36 wrong names put right and 184
  pronouns named. A reduced run leaves the `worked-out` and `screen` folders
  unsent, keeps `fix` and `narrative`, the review and the two audits. By the
  row counts that is about 45 to 55M reader tokens for the thirteen instead
  of 110 to 130M, with claims left at about 97 to 98%. The `readers` step
  already writes each folder apart, so this is a choice of what to start,
  not a change of code.
- NOT BUILT: storing a worked-out name only where a telling or a single
  nearby character supports it, and otherwise keeping the line's own word
  marked unlinked. It would turn "about 2% false" into "nothing asserted
  that the text does not support", at the cost of more unlinked rows.
- A DEFAULT STEP SINCE 2026-11-25, inside `check` (`reports/mia/resolve_lab/FINDINGS.md`):
  `resolve` settles the claim ends a line does not name ("they", "the team",
  "her arm") one end at a time, after `claims-extract` and `pronouns`. Qwen at
  low effort gets the kind's rule file (`franchise_kit/resolve/`), the
  passage, and lookups over the wiki and the anime store. `line-kinds` and
  `resolve --count` cost nothing. On Made in Abyss's 284 reader-ruled
  pointing words it took about 4 minutes. Outside the group kinds it gave the
  readers' row for 98 of 115 (about 103 by my own reading of the owner's
  2026-11-25 rulings). Group ends come back as the members present, with
  the core right and the edges varying between pages. Ends the readers left
  alone are named about 60% of the time, unchecked. v3 (same day) puts a
  scene card from code in front of Qwen: the chapter, its appearance list,
  the groups' members present and the chapter page's telling. Every answer
  must quote its evidence, which code checks. Against a blind read, other
  ends matched exactly 75% of the time (v2 66%). On a fresh sample of 40
  group ends, groups matched about 42%, where two careful readers agree with
  each other on 67%. Crowd words ("the villagers") are listed where readers
  keep them. Per-wiki words go under `resolve:` in `overrides.yaml`. Its
  output is still proposals. `check` writes them to
  `proposed/resolve.jsonl`, and the group ends apart to
  `proposed/resolve.groups.jsonl`, which is not applied until the crowd-word
  rule has been tested on a new sample. Ends it is not sure of are left out
  of both files; no reader packet picks them up yet. Before `read` on a new
  wiki, `resolve --count` shows how much of the scene card the wiki gives:
  chapter pages, those with a cast list, and group pages with members. Page
  types and section names the defaults miss go under `resolve:`
  (`chapter_types`, `episode_types`, `cast_section`, `member_section`,
  `absent_tags`). On 2026-11-25 the defaults found cast lists on every wiki
  but `glt`, which has none, and `berserk2`, which needed
  `chapter_types: [episode_manga]`. vagabond, cotn and dorohedoro leave the
  list empty on most chapter pages. `claims-extract --by-kind` (the same notes inside extraction)
  tripled the guard's predicate drops and stays opt-in.
- TESTED 2026-12-02 (section 9): a second local model as an unlike witness.
  Inkling 2 Mini and Qwen 3.6 35B-A3B are each faster than the 27B and weaker
  alone. As a second vote on events and relations, or a third vote, each
  does about what another 27B reading does; no pairing meets the rule.
- NOT TESTED: training Qwen on the reader-ruled rows (the worked examples
  are a hint that the convention can be taught: a point or two from forty
  examples). It can be scored on the same settled rows with no reader tokens.
- With no reader at all: text, structure, citations, declared classes and
  flashbacks by order are exact as they are; claims about 97 to 98%; line
  classes about 94 to 97%; events about 93 to 95% right with one right row
  in ten lost and the events the first pass missed (335 on Made in Abyss)
  not recovered; relationships about 90%.

## 9. Qwen reading the hand-overs: what was measured (2026-12-01 to 02)

The question was how to make Qwen 3.8 27B's verdicts correct when it reads
the review and the audits. kn8 was the working wiki. glt, cotn, tengoku,
zom100 and vagabond were held back in two samples that Opus readers had
ruled on: 1,737 first-audit rows and 1,566 final-audit rows. The plan and
the rule for adopting anything (finds no fewer of Opus's faults, marks no
more right rows wrong, on both samples) were written before a held-back row
was scored. Every run, table and correction is in
`franchise_kit/tools/qwen_lab/RESULTS.md`; the runner (`audit_lab.py`,
`review_lab.py`) and the scorers (`score.py`, `score_review.py`) are beside
it, and they refuse a truth file that Qwen wrote.

**How to read a Qwen-read audit score.**

| reader | agrees with an Opus reader | of that reader's faults, found | of its right rows, marked wrong |
|---|---:|---:|---:|
| a second Opus reader (1,801 rows read twice) | 97.7% | about 70% | under 1% |
| Qwen 27B, the audit tool as committed | 92.3% and 92.6% | 67% and 57% | 5.6% and 5.9% |

- Two blind adjudicators ruled on the 132 first-sample rows where Qwen and
  Opus differ: 95 went to Opus and 37 to Qwen. So Qwen's real level is near
  94.5%, and an Opus reader is wrong on about 2% of rows.
- A Qwen-read score lands within a few points of an Opus-read one and is
  made of different rows. It misses a third or more of the faults an Opus
  reader finds, and about one right row in seventeen is marked wrong. Use it
  to compare runs of one wiki. Do not read its wrong rows as the list of
  faults without reading them.
- Qwen sees nearly every fault under some way of asking: at least one of
  eight prompts marks 111 of Opus's 126 wrong rows wrong, and 243 of its
  right rows. What it cannot do is tell a fault from a false alarm.

**What was tried on the audit.** All on the held-back rows, against the tool
as committed (92.3% and 92.6%; 85 of 126 and 36 of 63 faults; 91 and 88
false wrongs).

| way of asking | what it did | kept? |
|---|---|---|
| the wiki's other names in each request (the committed note) | without it, false wrongs 91 to 116 | yes, as before |
| a rewritten names note | won on kn8 (92.2% against 91.4%), lost held back (91.4% against 92.3%) | no |
| one row a request | 91.5%, 15 more false wrongs, 60% more time | no |
| medium effort | 13 fewer faults for 30% more tokens | no |
| the evidence written out before the verdict | 10 fewer faults, 11 more false wrongs | no |
| each fault as its own yes or no question | 155 false wrongs for one more fault | no |
| worked examples from kn8's rulings | 9 and 5 more faults, 4 and 8 more false wrongs | no, a trade |
| three sampled readings, majority | 92.7% at three times the cost | no |
| a second reading of the wrong verdicts | 93.2% and 93.7%, 5 and 4 fewer faults | no, a trade |
| votes across different prompts | the more that must agree, the fewer false wrongs and the fewer faults | no, a trade |
| events and relations read twice under opposed stances, wrong only when both say so | events 91.8% to 95.0% and 92.6% to 96.2% with the same Opus faults; by the adjudication it keeps 3 of 6 real faults only Qwen had caught | an option, off |

More thinking, more steps, one row at a time and more votes do not help,
as section 8 found for Qwen checking its own rows.

**Two options, both off unless asked for.** With neither, both tools ask
what they asked before, so earlier Qwen-read scores stay comparable.

- `qwen_audit.py --two-readings events` (also `relations`). Halves the false
  wrongs on events. It suits a score that is to be compared with an
  Opus-read one, and it does not suit an audit whose job is to find faults.
  A whole audit takes about 45% longer, and an events score read this way
  runs about 3 points higher.
- `qwen_review.py --names-note relations`. Relations scored 82.4% and 80.9%
  with it in two runs, 78.1% and 79.0% without. The gap is the size of the
  tool's own run-to-run movement, so it is unproven. On events the note
  hurts (87.7% to 85.5%).

**The review hand-over fails the other way from the audit.** Against the
final rulings of two Opus readers and their adjudicator on the held-back
wikis:

| layer | rows | same verdict | of the rows Opus removed, found | kept rows removed |
|---|---:|---:|---:|---:|
| events | 1,086 | 87.7% | 41 of 103 | 26 |
| relations | 329 | 78.1% | 28 of 54 | 27 |

What it keeps are rows the guideline's and the RUBRIC's own rules remove: a
purpose or a hedge stored as done, someone merely present stored as `met`,
`killed` with no death stated, `arrived` with no place, a group as an end.
The model has those rules in the request and does not apply them. The
audit's request used on review rows looked better on kn8 and was worse held
back (50 of 163 not-kept rows found against 83).

**A second model beside the 27B.** One model fits on the card, so the
passes run in sequence; a load takes 15 seconds to a minute. Each model
read both held-back samples with the same request.

| reader | minutes for both samples | agrees with Opus | faults found (of 126, of 63) | false wrongs |
|---|---:|---:|---:|---:|
| Qwen 3.8 27B, low effort, 8 lanes | 26.4 | 92.3% and 92.6% | 85 and 36 | 91 and 88 |
| Inkling 2 Mini, thinking capped at 1,000 | 6.8 | 88.7% and 88.4% | 79 and 40 | 147 and 148 |
| Qwen 3.6 35B-A3B, thinking cut at 512, penalty 0, 8 lanes | 16.2 | 87.9% and 89.7% | 48 and 25 | 127 and 124 |
| Qwen 3.6 35B-A3B, first run: thinking uncapped, penalty 1.5, 4 lanes | 39.9 | 89.9% and 90.6% | 63 and 34 | 113 and 118 |
| wrong when the 27B and the capped 35B both say so | 42.6 | 93.2% and 95.3% | 38 and 19 | 30 and 29 |
| wrong when the 27B and Inkling both say so | 33.2 | 93.6% and 95.0% | 68 and 31 | 53 and 47 |
| two 27B readings must agree | 52.4 | 93.8% and 95.1% | 70 and 35 | 51 and 47 |
| 2 of 3: two 27B readings and the capped 35B | 71.3 | 92.9% and 94.1% | 81 and 37 | 79 and 67 |
| 2 of 3: three 27B readings | 78.9 | 92.8% and 93.5% | 81 and 39 | 80 and 78 |

- Both second models are faster than the 27B and neither reviews as well
  alone. No pairing meets the rule on both samples.
- On events and relations, a second model required to agree with the 27B
  does about what a second 27B reading does, in less time. Over every layer
  it costs more faults, the capped 35B most: 38 and 19 found, where two 27B
  readings find 70 and 35. As the third vote beside two 27B readings each
  does about what a third 27B reading does.
- No model swap follows from this. Where time matters more than the last
  point, Inkling as the second reading of events and relations costs about
  3 minutes a sample against 12 for a second 27B pass.
- Two leads, not adopted, both found after the numbers were in. The 35B in
  its first run (uncapped thinking, penalty 1.5) marks event faults the 27B
  misses (5 of 9 and 6 of 7 against 2 and 1, at twice the false wrongs); in
  the matched run the lead holds on one sample only, and which of the two
  settings makes the difference was not separated. And on review relations, a keep-or-not vote of the
  review tool, the 27B with the audit's request and the 35B found more
  removed rows and lost fewer kept ones than the review tool, held back and
  on kn8. Each needs a test on wikis not used here.

**Serving a second model so the comparison is fair.** What the first 35B
run got wrong, and how each is set:

- The 35B's ninfer build (`build35`) accepts `reasoning_effort: low` and
  does not act on it: `low` and no field at all give the same answer, about
  1,550 thinking tokens (`none` does turn thinking off). Cap it at the
  server with
  `--default-thinking-budget N` (`THINK=512` with
  `franchise_kit/tools/qwen_lab/serve_35b_lab.sh`). A cap of 512 cut the
  thinking short on 99% of requests, so it is a hard cut, not the short
  thinking the 27B chooses at low. A `thinking_budget` field in the request
  is ignored. The binary's messages name a `thinking.budget_tokens` field
  of at least 1,024; it was not tried.
- Its sampler defaults to a presence penalty of 1.5; the 27B's is 0. Send
  `presence_penalty: 0` (`audit_lab.py --extra`). With the penalty and the
  cap together it scored 89.9% on kn8, without the penalty 92.2%.
- Thinking off is not a setting to use: 81.0% on kn8 with 64 false wrongs.
- The server's request log says what was applied
  (`thinking_control_applied`, `sampling`, `completion_tokens`). Read it
  after the first twenty requests of any new model.
- Give both models the same lanes. The 35B holds 8 at a 24k context with
  the vision tower off, in 24 GB.
- The 27B takes low effort from the request on :18081; the :18080 proxy
  forces low on everything but `none`.

**What follows for a run.**

- The 27B stays the reader of every hand-over, with the names note in the
  audit. Nothing tested replaces it.
- Say "Qwen-read" beside every such score, and read it by the first table
  of this section.
- A difference of a point or two between two Qwen review runs is inside the
  tool's own movement. Run twice before acting on it.
- NOT TESTED, and where the remaining gap is: what Qwen misses did not move
  with the shape of the request, effort, votes or a second model. The next
  things to try are of another kind: training on the reader-ruled rows, or
  code that finds the purpose and hedge words and asks about each one alone.


## 10. Qwen4-35B-A3B on Basalt: a second model for every pass (2026-12-05)

Qwen4-35B-A3B (35B total, 3B active, a 20B n-gram table, an MTP draft head,
vision) was measured against Qwen 3.8 27B on the same samples, at low effort
and 8 lanes. Everything is in `franchise_kit/tools/qwen_lab/QWEN4_35B.md`.

| pass | sample | Qwen4 NVFP4 on Basalt | Qwen 3.8 27B |
|---|---|---|---|
| final audit | kn8 `DEVS`, 464 rows | 91.8%, 13 of 28 faults, 23 false wrongs, 3.3 min | 91.6%, 13, 23, about 4 min |
| review (second reader) | kn8 `RVDEV`, 598 rows | 88.1%, 75 of 106 faults, 40 false wrongs, 6.1 min | 87.1%, 51, 22, 11.4 min |
| events first pass | JJK blind gold, 100 windows | F1 .871 (recall .831, precision .915), 34 s | .837 (.817, .857), 99 s |
| anime describe (vision) | mia S1E02, 291 shots | cast exact .825, speaker .875, 318 s | .849, .895, 279 s (against its own looks) |

- **Use Basalt with the NVFP4 pack** (`Plaguekind/Qwen4-35B-A3B-NVFP4-basalt`),
  started with `franchise_kit/tools/serve_extract_qwen4.sh`, and run passes
  with `LLM=1 LLM_MODEL=qwen4-nvfp4 SE_COPY=<id> tools/mia/se ...`. Basalt must
  be at `a52b5798` or later: the 2026-12-04 build left half the audit rows
  unread on long prompts (it answered in invented JSON shapes), and only the
  rebuild cured it.
- **Add the DFlash 2 drafter to the pack** (2026-12-06, Basalt `6f472f6f`):
  `tools/convert/convert.py --drafter <Qwen4-35B-A3B-Dflash2 dir> --into
  <pack> --undo-dir <new dir>`. It changed no verdict and no token on any of
  the four passes, is as fast at 8 lanes and 13% faster at 3 (vision).
- **Not llama.cpp Q6.** UD-Q6_K is 29.2 GB of weights plus a 21.8 GB n-gram
  table and does not fit a 32 GB card and 30 GB of RAM: it ran 8 times slower
  and scored below Basalt on both passes tried (final audit 90.7%, first pass
  F1 .820). The Q4_K_M on llama.cpp scored with the 27B (89.9% to 92.0%) at
  2 times Basalt's time.
- **What it changes:** on the review, Qwen4 finds about half again as many
  faults and marks about twice as many right rows wrong, so its review
  verdicts need reading as a different trade-off, not a better reader. On
  vision it is about 2 points behind on a truth the 27B built. Every other
  pass (claims, relations, meaning, pronouns, the manga read) is untested on
  it: run the 50-request pilot and a row read before a full pass, as section 3
  says, and keep the 27B for a pass Qwen4 has not been measured on.
- **Basalt's own traps:** it takes most of the RAM unless `ram-reserve-mib`
  and `checkpoint-pool-mib` are set; it has no :18080 proxy, so the config sets
  `reasoning-effort: low` for requests that name none; its server holds the
  port for a few seconds after a stop, so a new server started at once fails
  to bind.
