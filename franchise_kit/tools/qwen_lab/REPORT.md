# Qwen 27B as the reviewer: what was tested, what it showed, and why it stays below Opus

Written 2026-12-02. The task is `plan/QWEN_REVIEW_100_PROMPT.md`; every table and correction behind this report is
in `RESULTS.md` beside it; the workflow's version is `franchise_kit/PLAYBOOK_V2.md` section 9.

Qwen 3.8 27B gives the same answer as an Opus reader on 92–93% of audit rows. Two Opus readers give the same
answer as each other on 97.7%. A blind adjudication puts Qwen's real accuracy near 94.5% and Opus's near 98%.

None of the 20-odd things tested closes that gap without trading one kind of error for the other. The gap comes
from how Qwen weighs a row against the rules, not from what it is given or how hard it thinks. Every change only
moved it along the same trade-off.

## 1. How it was measured

**What "truth" means.** Truth is the verdicts Opus readers gave on rows the pipeline stored. There are six
layers: claims, events, line classes, relations, states and flashbacks.

**Which wikis.**
- **Working wiki:** kn8. Ideas were shaped and settings were tuned here only.
- **Held-back wikis:** glt, cotn, tengoku, zom100 and vagabond, in two samples:
  - **H1:** 1,737 first-audit rows, 126 of them wrong by Opus.
  - **H2:** 1,566 final-audit rows, 63 wrong.
- **Review hand-over:** the keep / correct / remove rulings of two Opus readers and their adjudicator. That is
  1,086 event rows and 329 relation rows held back, plus kn8.

**The rule for adopting anything.** It had to find no fewer of Opus's faults and mark no more right rows wrong,
on both samples. This was written down before any held-back row was scored.

**Conditions.** One model was on the card at a time, at temperature 0, with the same request for every model.

### What the models are given

They search nothing: no tools, no lookups, no access to `facts.db` or other pages. Everything is pasted into one
request:

1. **The instructions** (2,600 characters for claims and line classes, 28,000 for events and relations): the
   audit task (right, wrong or unsure against the passage only; "do not be lenient and do not hunt for
   faults"; JSON with a short note on every wrong row), a one-line note on the series, and for events and
   relations the whole annotation guideline and the wiki's `RUBRIC.md`.
2. **One passage and up to 10 rows**, for example:

   ```
   ### Page: Kafka Hibino | Section: Powers & Abilities / Abilities / Fighting Style
   Passage (lines 1 to 12 of 12):
   1. Despite having a fortitude level of 9.8 as a Kaiju, Kafka has the lowest recorded released force ...
   4. As Kaiju No. 8, Kafka combined strength and technique to prove a sufficient match for Kaiju No. 9, but ...
   Rows:
   [EV1] (line 4): Kafka Hibino | fought | Kaiju No. 9 -- quote: "Kafka combined strength and technique ..."
   ```

   Claims rows look like `[CL2] (line 4): Isao | settles on using as a living weapon | Kafka Hibino`; line
   classes like `[MN1] (line 10): class: event; about: Soshiro Hoshina`.
3. **The names note**: the wiki's other names for the pages in the passage, from the alias table
   (`"kafka" is the page Kafka Hibino; "leno" is the page Reno Ichikawa ...`).

The review hand-over gets the same passage and rows, but rules keep, correct or remove. It reads every row twice
under two opposite stances ("keep unless clearly wrong", "remove unless clearly supported"); a third reading
settles the rows where the two differ. Opus got the same packet, guideline and RUBRIC through `blind_audit.js`.

## 2. The tests and their results

### A. The ceiling: Opus against Opus

1,801 rows were read by one Opus reader in the first audit and another in the final audit, unchanged in between.

| layer | rows | same verdict |
|---|---:|---:|
| events | 1,107 | 98.1% |
| relations | 338 | 97.0% |
| line classes | 260 | 96.2% |
| all | 1,801 | 97.7% |

Each Opus reader finds 66–74% of the faults the other marks. So "100% against Opus" is not reachable even by Opus.

### B. Qwen's baseline (the audit tool as committed, low effort, names note)

| layer | H1: agrees | faults found | right rows marked wrong | H2: agrees | faults found | right rows marked wrong |
|---|---:|---:|---:|---:|---:|---:|
| claims | 93.4% | 42 of 53 | 19 | 95.6% | 14 of 22 | 13 |
| events | 91.8% | 2 of 9 | 26 | 92.6% | 1 of 7 | 22 |
| line classes | 91.2% | 33 of 45 | 31 | 90.3% | 19 of 30 | 37 |
| relations | 93.0% | 3 of 5 | 12 | 91.0% | 2 of 4 | 16 |
| states | 93.3% | 5 of 14 | 3 | n/a | n/a | n/a |
| **all** | **92.3%** | **85 of 126** | **91** | **92.6%** | **36 of 63** | **88** |

On events and relations, Opus marks almost nothing wrong. Nearly every Qwen "wrong" there is a false alarm.

### C. Who is right when they disagree

Two Claude adjudicators ruled blind on all 132 H1 disagreements.

| | sided with Opus | sided with Qwen |
|---|---:|---:|
| Qwen said wrong, Opus said right | 68 | 23 |
| Qwen said right, Opus said wrong | 27 | 14 |
| all | 95 | 37 |

- Qwen's real error rate is about 5.5%, so its accuracy is near 94.5%.
- Opus's error rate is about 2.1%, which matches the 2.3% two Opus readers disagree on.
- A quarter of Qwen's "false wrongs" are real faults Opus missed.
- The adjudication cost about 460,000 Claude tokens. It is a measurement of the truth, not a campaign reading.

### D. Ten ways of asking (H1, against the committed tool)

| idea | agrees | faults found | right rows marked wrong | verdict |
|---|---:|---:|---:|---|
| committed tool (names note) | 92.3% | 85 | 91 | reference |
| no names note | 90.8% | 86 | 116 | note kept |
| rewritten names note | 91.4% | 85 | 102 | won on kn8, lost here |
| rewritten note, original wording | 92.6% | 90 | 93 | trade, flat on H2 |
| one row per request | 91.5% | 85 | 106 | worse, 60% slower |
| medium effort | 91.7% | 72 | 89 | 13 fewer faults |
| evidence written before the verdict | 91.1% | 75 | 102 | worse |
| each fault asked as a yes/no checklist | 88.7% | 86 | 155 | flags far too much |
| worked examples from kn8 rulings | 92.6% | 94 | 95 | trade |
| "keep unless clearly wrong" stance | 92.7% | 77 | 76 | trade |
| "wrong unless clearly right" stance | 91.1% | 82 | 107 | worse |
| three sampled readings, majority vote | 92.7% | 79 | 79 | 3× cost, same reader |
| second reading of its own wrong verdicts | 93.2% | 80 | 71 | trade, repeated on H2 |
| second reading of every row flagged anywhere | 89.0% | 96 | 161 | upholds almost everything |

**Votes across eight different prompts**, H1:

| how many prompts must say wrong | faults found | right rows marked wrong |
|---|---:|---:|
| 1 of 8 | 111 | 243 |
| 4 of 8 | 86 | 87 |
| 8 of 8 | 51 | 19 |

### E. Two readings must agree, events and relations only

| | one reading | two readings must agree |
|---|---|---|
| events H1 | 91.8%, 2 of 9 faults, 26 right rows marked wrong | 95.0%, 2 of 9, 13 |
| events H2 | 92.6%, 1 of 7, 22 | 96.2%, 1 of 7, 9 |
| relations H1 | 93.0%, 3 of 5, 12 | 97.0%, 2 of 5, 3 |
| relations H2 | 91.0%, 2 of 4, 16 | 97.0%, 2 of 4, 4 |

- **Against Opus,** events meet the rule.
- **By the adjudication,** it drops 3 of the 6 real event faults only Qwen had caught.
- **Status:** an option, `qwen_audit.py --two-readings`, off by default.

### F. The review hand-over

Rulings are keep, correct or remove, measured on the held-back wikis.

| layer | same ruling | of Opus's removals, found | kept rows removed |
|---|---:|---:|---:|
| events | 87.7% | 41 of 103 | 26 |
| relations | 78.1% | 28 of 54 | 27 |

**The names note on review relations** scored 82.4% and 80.9% in two runs, against 78.1% and 79.0% without it.
The review tool itself moves 23 of 329 relation rulings between two runs with nothing changed (the audit repeats
174 of 174), so the gap is inside the noise. On events the note hurts: 87.7% falls to 85.5%. Status: an option,
`qwen_review.py --names-note`, off by default.

**The audit's request used on review rows** looked better on kn8 and was worse held back: 50 of 163 not-kept
event rows found, against the review tool's 83.

### G. Second models

| reader | minutes, both samples | agrees | faults found | right rows marked wrong |
|---|---:|---:|---:|---:|
| Qwen 27B, low | 26.4 | 92.3 / 92.6% | 85 / 36 | 91 / 88 |
| Inkling 2 Mini | 6.8 | 88.7 / 88.4% | 79 / 40 | 147 / 148 |
| 35B-A3B, thinking cut at 512, penalty 0 | 16.2 | 87.9 / 89.7% | 48 / 25 | 127 / 124 |
| 35B-A3B, first run (uncapped thinking, presence penalty 1.5) | 39.9 | 89.9 / 90.6% | 63 / 34 | 113 / 118 |
| 2 of 3: two 27B readings + 35B | 71.3 | 92.9 / 94.1% | 81 / 37 | 79 / 67 |
| 2 of 3: three 27B readings | 78.9 | 92.8 / 93.5% | 81 / 39 | 80 / 78 |

- **Alone:** both are faster and weaker.
- **As a second vote:** on events and relations each does what another 27B reading does. Over every layer,
  requiring the 27B and the 35B to agree loses far more faults than two 27B readings do (38 and 19 found against
  70 and 35).
- **The first 35B run was not comparable.** Its ninfer build ignored `reasoning_effort: low` (all 3,446 requests
  show `thinking_control_applied: false`) and sampled with a presence penalty of 1.5 on 4 lanes. The rerun capped
  thinking at the server (`--default-thinking-budget 512`, which cut 99% of requests), set the penalty to 0 and
  used 8 lanes. The serving facts are in playbook section 9.
- **One lead, not adopted:** at its first-run settings the 35B found event faults the 27B misses (5 of 9 and 6 of
  7 against 2 and 1). At matched settings that holds on one sample only, and the first run differed in thinking
  and penalty together, so which one matters is not known.

## 3. What Qwen gets wrong

Of its 95 real errors on H1, 68 are right rows marked wrong and 27 are faults missed.

### Right rows called wrong: it holds rows to a stricter standard than the rules

Some false alarms are on rows a written ruling settles. Rules in the RUBRIC or guideline it overrides:
- **A verb that isn't in the list.** "Robin had been defeated by Maru" stored as `fought`: it wants `defeated`,
  which doesn't exist in the layer.
- **"Former" read as "not current".** "Former Student" stored as mentor: it wants "former mentor", but the
  RUBRIC counts a stated former relation.
- **A joint act given an object.** "Maki and Kenichirou engaged in…": it wants Kenichirou as the object, but the
  rule is one row per person.
- **A dropped speech clause.** "Seri explains" with no object: it wants the speech filled in, but the policy says
  a dropped said-clause is left-out detail.

It also judges by its own taste where the rules leave room:
- **Either class is fair.** A place's harsh winters: it insists on "trait" over "standing state".
- **A list.** Every name in a list must be listed, so it flags the row for missing "Kaito's Father".
- **"She" read wrongly.** "When she arrives on the island, Momoika recognizes Nata": it decides "she" is the
  previous character.
- **Meta-description rejected.** "A compilation of the people Kou has met" is, by its reading, not a meeting.

### Faults missed: it accepts a row whose words match the line when the meaning doesn't

- **Presence taken as a meeting.** "Kondo met Maru" when Maru is a newborn in the room. The RUBRIC has a ruling on
  exactly this (A10), and it is in the request.
- **A threat taken as the act.** "Yoneda kills Mizuhashi" when he only says he will, then helps her escape.
- **A predicate cut short.** "Seri saw Akihito" from "saw him as a nuisance".
- **A pointing word left unnamed.** "Leaves the couple" when the same line names them.
- **The wrong people as subject.** The real subject (Gonzou, Ittosai) is missing, or a name is carried over from
  the line before.
- **One act as a standing relation.** One battle stored as "enemy of".

### In the review: it keeps what should go

It keeps rows that store:
- a purpose or a hedge as done ("took action to save", "apparent departure");
- mere presence as `met`;
- `killed` with no death;
- `arrived` with no place;
- a group as one end.

It also "corrects" right names to wrong ones (Leno to Reno).

## 4. Why Qwen doesn't approach Opus

Each candidate cause was tested, and the evidence rules out most of them.

**1. It isn't missing information.**
- Opus got the same packet, guideline and RUBRIC.
- More context made no difference. Other pages' tellings, anime scenes and manga pages moved its answers a few
  cases each way (playbook section 8).
- The names note fixed one specific false-alarm type, and that is the only input change that helped.

**2. It isn't effort.**
- Medium effort found 13 fewer faults.
- The 35B thinking at full length is still below the 27B at low.
- Writing out the evidence first, and one row at a time, were both slightly worse.

**3. It isn't randomness.**
- At temperature 0 the audit gives the same verdict on 174 of 174 rows.
- Three sampled readings are the same reader.
- Its errors are systematic, so voting with itself can't cancel them.

**4. It sees the faults but can't rank them.**
- At least one of eight prompts marks 111 of Opus's 126 faults, together with 243 right rows.
- Every change (stances, checklists, votes, second readings, second models) moved it along the same trade-off:
  fewer false alarms meant fewer faults found.
- No change moved it off that trade-off. A wording problem would show up as one prompt landing off it. What
  every prompt varied was where on the trade-off it landed, not the trade-off itself.
- What it lacks is the ability to tell a real fault from a plausible-looking one. Opus has more of that.

**5. It doesn't apply written rules with the right scope.**
- About a third of its real errors (31 of 95) are on rows an explicit ruling settles: the newborn rule, one row
  per person, the said-clause rule, "former" relations.
- The events request carries 28,000 characters of guideline with layered precedents. Qwen applies a rule where it
  doesn't belong (wanting an object on a joint act) and misses it where it does (the newborn).
- Opus has the same text and applies it the way the people who wrote the rulings meant.

**6. The rest is reading comprehension at the edges.** The other two-thirds are judgement calls with no written
rule:
- whose "she" a clause refers to;
- whether "saw him as a nuisance" is still "saw";
- whether a stated intention counts as an act;
- when two classes are both fair.

These are exactly what a larger model does better.

**7. Not tested, and possibly part of it:** the 27B runs quantized to NVFP4. A full-precision 27B was not compared.

**8. Part of the gap is the yardstick.** Opus disagrees with itself on 2.3% of rows, and about 2% of its verdicts
are wrong. Qwen's agreement with Opus therefore understates it by about 2 points.

## 5. What this leaves

The 27B stays the reader, unchanged by default. Its scores are labelled "Qwen-read" and read against the 97.7%
ceiling. A difference of a point or two between two Qwen review runs is inside the tool's own movement.

Nothing in the space of prompts, effort, votes or second models closes the gap. The only things that moved both
kinds of error the right way were the names note and, slightly, worked examples from reader rulings. That points
to two things not yet tried:

- **Train Qwen on the reader-ruled rows.** Thousands exist across mia, kn8 and the five Opus-read wikis, and it can
  be scored on the same held-back samples with no reader tokens. The worked-examples result (a few more faults
  found from forty examples) is a hint that the convention can be taught, not proof.
- **Take the commonest misses out of the model's hands.** Purpose and hedge words ("tried to", "apparent",
  "would"), presence-only lines and threats are findable in code. Ask the model about each one alone, with the one
  rule that settles it, instead of asking it to apply a 28,000-character guideline to ten rows at once.

A new idea needs wikis not used here: H1 and H2 have now been looked at too often to give a blind number.
