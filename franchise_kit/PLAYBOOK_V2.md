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

## 4. Ten further savings, tested (2026-11-24)

Each idea below was measured on a copy of the Made in Abyss store, against
the rows a reader ruled on or changed, the ledger, and the stored anime
looks. The rule: a saving that costs accuracy is rejected unless the loss on
the known rows is zero. One was adopted, in a narrower form than proposed.
Nine were not. The test scripts are not in the repo; each entry says what was
run so it can be run again.

| | idea | verdict | the number that decided it |
|---|---|---|---|
| A | skip lines a declaration already answers | **adopted, narrower**: the declared class is set before the claims pass; the class pass still reads the lines | class the same on 643 of 643; names the same on 207 of 643 if the class pass is skipped |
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
rows, 1,551 check readings, and 120 corrections in the ledger to put them
back (50 of them a reader's). No ruled event sits inside a declared section.
Two forms were tested. Skipping the class pass for them gives the same class
on 643 of 643, but the names a rule can give (the ones the line writes) are
the stored names on only 207 of 643, and the check had added a name on 71:
not adopted. Setting the declared class at the end of the class pass, before
the claims pass reads which lines are events, changes no request for any
other line: adopted and built in (`meaning-extract` ends with it;
`scriptengine/ingest/declared.py` is the one definition, proven to give the
same 13,825 class rows as the code it replaced). The saving is the claims,
readings and corrections above: about a hundredth of the reading and
checking, not 7%. The larger gain is the one section 1 already has: declare
these at survey time, which `suggest_declarations.py` now proposes.

**B. One reading request a section.** 60 units (506 lines) holding a
reader-written claim, drawn with a fixed seed from 591; both arms run the
same day at low effort on 8 lanes. Class then claims as two requests: 120
requests, 245,836 decoded tokens, 211 s. One merged request: 60 requests,
241,915 decoded tokens, 216 s. The server decodes about 1,000 tokens a second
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
