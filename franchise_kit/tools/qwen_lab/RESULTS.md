# Making Qwen 3.8 27B's review verdicts correct: what was tried and what it measured

Started 2026-12-01. The question is in `plan/QWEN_REVIEW_100_PROMPT.md`. The runs are made by `audit_lab.py`
and `review_lab.py` in this folder and scored by `score.py` and `score_review.py`. Verdict files are in
`~/.cache/se-campaign/exp/review100/`.

## What was found (2026-12-02)

- **100% against Opus is not a reachable target.** Two Opus readers ruling on the same 1,801 rows agree on 97.7%,
  and one finds about 70% of the faults the other marks. That is the ceiling a Qwen number should be read against.
- **Where Qwen stands on five wikis no idea was built on.** The audit tool as committed agrees with Opus on 92.3%
  of first-audit rows and 92.6% of final-audit rows. It finds 67% and 57% of Opus's faults, and marks 5.6% to 5.9%
  of Opus's right rows wrong. A blind adjudication of the disagreements puts its real level near 94.5%: a quarter of
  its "errors" are Opus's.
- **Ten ways of asking were measured. One met the rule against Opus's verdicts, and it is still a trade.**
  Reading events twice under two opposed stances, and marking a row wrong only when both say so, halves the false
  wrongs on events and finds the same of Opus's faults on both held-back samples. The blind adjudication shows
  the cost Opus's verdicts hide: of 6 real event faults only Qwen had caught, it keeps 3. So it is an option in
  `qwen_audit.py` (`--two-readings`), off by default, and whether to use it is the owner's call.
- **Everything else is a trade or a loss.** A different names note, one row a request, medium effort, an
  evidence-first answer, a fault checklist, worked examples, sampled votes, votes across prompts and a second
  reading of the wrong verdicts each either lose faults or add false wrongs. Two results that won on kn8 reversed
  on the held-back wikis (the rewritten names note, and the audit's prompt used on review rows).
- **A second model is faster and weaker alone; on events and relations, as a second vote, it does what a
  second 27B reading does.** Inkling 2 Mini reads both samples in 6.8 minutes and Qwen 3.6 35B-A3B, with its
  thinking cut at 512 tokens, in 16.2, against the 27B's 26.4. Each agrees with Opus less than the 27B (88.7%
  and 88.4%; 87.9% and 89.7%; the 27B 92.3% and 92.6%). Required to agree with the 27B, either one drops false
  wrongs on events and relations about as a second 27B reading does. Over every layer that rule costs faults,
  and far more with the 35B: 38 and 19 found, where two 27B readings find 70 and 35 and the 27B with Inkling 68
  and 31. As the third vote beside two 27B readings (the rule fixed in the plan) each beats the 27B alone on
  the final-audit sample on both counts and is a trade or a loss on the first-audit sample; a third 27B reading
  does much the same.
- **The 35B's first run here was not at the 27B's settings, and was corrected (12:21 on 2026-12-02).** Its
  ninfer build ignores `reasoning_effort`, so it thought at full length (1,734 answer tokens a request against
  715), with a presence penalty of 1.5 and on 4 lanes. That run took 39.9 minutes and scored 89.9% and 90.6%.
  Both runs are in the pairings table; the matched one is the comparison with the 27B.
- **One open lead, weaker at matched settings: the 35B-A3B finds event faults the 27B does not.** In its first
  run (uncapped thinking, presence penalty 1.5) it marks 5 of 9 and 6 of 7 of Opus's wrong event rows wrong,
  where a 27B reading finds 1 to 4, at twice the false wrongs; as the third vote beside two 27B readings it
  found 5 of 9 and 2 of 7, where a third 27B reading finds 2 and 1. In the matched run (thinking cut at 512,
  penalty 0) it finds 5 of 9 and 3 of 7 alone, and as the third vote 5 of 9 and 1 of 7: the lead holds on one
  sample. The two runs differ in thinking and in the penalty together, so which of them the difference comes
  from is not known. The vote was fixed in the plan; looking at events alone was chosen afterwards, and it
  rests on 16 faults, so it is a lead and not a result.
- **The review hand-over fails the other way.** Qwen finds 40% of the event rows and 52% of the relation rows
  Opus removed. The names note hurts events and probably helps relations (82.4% and 80.9% in two runs against
  78.1% and 79.0%); it is an option in `qwen_review.py`, off by default. The review tool's rulings also move
  from run to run: unchanged, 23 of 329 relation rulings moved to or from Opus's verdict on a rerun.
- **What changed in the tools.** By default nothing: `qwen_audit.py` and `qwen_review.py` ask what they asked
  before. Each gained one option that is off unless asked for (`--two-readings`, `--names-note`).
- **Not tested, and where the remaining gap is.** What Qwen misses in review are the guideline's own rules on
  purposes, hedges and presence, which it has in the request and does not apply. On claims and line classes
  nothing tested finds more faults without marking more right rows wrong. Neither moved with prompt shape,
  effort, votes or a second model, so the next thing to try is a different kind of change: training on the
  reader-ruled rows, or code that finds the purpose and hedge words and asks about each one alone.

## The plan, written before any held-back row was scored (2026-12-01 23:59)

**Truth.** The verdicts Opus readers gave on the same packets. Rows Opus left unsure are not scored.

**Samples** (`samples.json`):

| sample | what it is | rows | use |
|---|---|---:|---|
| DEV | kn8 final audit, every packet | 1,067 | working the ideas out; never a result |
| DEVS | kn8 final audit, one packet a layer | 465 | smoke tests |
| H1 | glt, cotn, tengoku, zom100, vagabond: the first packet of every layer of the first audit, and the final audit's state rows | 1,745 | every idea is measured here |
| H2 | the same five wikis: the last packet of every other layer of the final audit | 1,571 | only the baseline and what H1 lets through |

kn8 is the wiki the names note and the pilots were built on, so it is the working set. No idea was tuned on H1 or
H2. One slip: while looking for the readers' notes I printed the top of `reports/cotn/audits/final-audit.md` and
saw seven of cotn's final-audit rows with Opus's note. Nothing was changed because of them.

**The readers' notes are missing for the five held-back wikis.** The Opus readers were given a sentence or two on
how each wiki writes; only kn8's note is still on disk. Every Qwen run on H1 and H2 goes without one, the baseline
included, so the comparison between runs is fair and the level against Opus is a little low.

**The baseline** is `qwen_audit.py` as committed (1fd43d8f): the names note of that commit, up to 10 rows a
request, low effort, temperature 0. It is the run `names1`. `nonames` is the tool before that commit.

**What is reported for each run:** agreement with Opus; how many of Opus's wrong rows it marks wrong (faults
found); how many of Opus's right rows it marks wrong (false wrongs); against the reference run, the rows it turned
to agreement (fixed) and away from it (broken) with the exact sign test on the two; minutes, requests and answer
tokens.

**When an idea is adopted** (the PLAYBOOK rule, "loses nothing on known rows"): on H1 it finds at least as many
faults as the reference, marks no more right rows wrong, and fixes more rows than it breaks. Then the same must
hold on H2. An idea that finds more faults and also marks more right rows wrong is a trade and is not adopted on
that alone; it is listed as a trade.

**The ideas**, each one thing changed from the reference (`names2` if it holds up on H1, else the better of
`names1` and `nonames`):

1. `names2`: a names note without the first one's two faults (a name that is itself a page title is left out; a
   name several pages share is given with all of them; the note no longer says the page name "is right").
2. `rows1`: one row a request.
3. `medium`: medium effort instead of low.
4. `evidence`: the answer must first copy the words of the line the row rests on, then say who each end is,
   and only then give the verdict.
5. `stanceK`, `stanceR` and a hearing of the rows they split on (`hear_KR`): the review hand-over's two opposed
   readings, applied to the audit.
6. `checklist`: the layer's rule cut into yes/no questions; the verdict is worked out in code from the answers.
7. `examples`: ten rulings Opus gave on kn8's first audit (a seeded draw, not picked), shown for each layer.
8. `voteA/B/C`: the reference prompt asked three times at temperature 0.7 with the rows in another order; the
   majority.
9. `hear_names2`: every row the reference marks wrong is read once more, alone, with the reason given, and stays
   wrong only if the second reading upholds it. `hear_wide`: the same over every row any of `names2`, `stanceR`,
   `checklist` or `evidence` marks wrong.
10. A vote across different prompts. On DEVS, each single change fixed about as many rows as it broke (10 and 10,
    11 and 11, 13 and 10), but the rows several different prompts mark wrong together were mostly Opus's wrong
    rows. Three rules are fixed here, before H1 is scored, so the best of many is not picked afterwards:
    - `vote5`: wrong when at least 4 of `names2`, `evidence`, `checklist`, `medium`, `stanceR` say wrong;
    - `vote4`: wrong when at least 3 of `names2`, `evidence`, `medium`, `stanceR` say wrong;
    - `vote3`: wrong when at least 2 of `names2`, `evidence`, `stanceR` say wrong.

**Pairings**, on the same H1 rows: Inkling 2 Mini and Qwen 3.6 35B-A3B each read H1 with the reference prompt,
one model on the card at a time. For each, reported alone and with the 27B: wrong when both say wrong, wrong when
either does, and as a third voter beside two 27B readings (`names2`, `stanceR`).

## A ceiling: how far two Opus readers agree with each other

1,801 rows of the six Opus-audited wikis were drawn in both the first and the final audit and were not changed in
between, so two different Opus readers ruled on the same row.

| layer | rows | same verdict | wrong in the first | wrong in the final | wrong in both |
|---|---:|---:|---:|---:|---:|
| events | 1,107 | 98.1% | 19 | 18 | 13 |
| relations | 338 | 97.0% | 8 | 9 | 5 |
| line classes | 260 | 96.2% | 16 | 13 | 10 |
| claims | 96 | 100% | 1 | 1 | 1 |
| all | 1,801 | 97.7% | 44 | 39 | 29 |

So one Opus reader finds 66% to 74% of the faults another marks, and agrees on 97.7% of rows. "100% against Opus"
is not something Opus reaches against itself. The fair reading of a Qwen number is how far it is from 97.7%
agreement and about 70% of faults found.

## Working set (kn8), not results

`names1` 91.4% agreement, 31 of 68 faults, 54 false wrongs. `nonames` 91.0%, 32, 56. `names2` 92.2%, 38, 51. The
first names note told the model `"kaiju" is the page Kaiju No. 9` on rows about the page Kaiju (13 of its 22
false wrongs on line classes) and `"kaiju no. 8" is the page Kaiju No. 8 (anime)` where the line means Kafka
(Opus's commonest fault on kn8, which Qwen then let through).

## Changes to the plan, written as they were made

- **00:42, the reference.** On H1 the first names note (`names1`, 92.3%) beat `names2` (91.4%) and `nonames`
  (90.8%), the reverse of kn8. So `names1`, the tool as committed, is the reference, and every other run carries
  its note. `names3` was added then: `names2`'s choice of names under `names1`'s wording. It was shaped after
  seeing H1, so only its H2 line is blind. The votes use `names1` where the plan says `names2`.
- **03:47, what goes to H2, written before any H2 row was scored.** No single run met the adoption rule on H1.
  These go to H2 because they came nearest or show the clearest trade: `names3`, `examples`, `stanceK`,
  `stanceR`, `hear_names1`, and one recipe put together after reading H1 by layer:
  - `layered`: events and relations are wrong only when both `stanceK` and `stanceR` say wrong; every other
    layer keeps the `names1` verdict.
  - `layered+hearing`: the same, with the other layers taken from `hear_names1`.
  On H1 these two are not blind (93.6% and 94.1% against 92.3%). H2 is their test.
- **2026-12-02 12:21, the 35B-A3B is rerun at the 27B's settings, written before any held-back row is rerun.**
  The owner asked why the 35B came out slower than the 27B. Its server log answers it: all 3,446 of its requests
  asked for low effort and none had it applied (`thinking_control_applied: false`), and all were sampled with a
  presence penalty of 1.5, the model's own default, where the 27B's is 0. One request sent eight ways showed
  the same: low effort and no effort field give the same 1,575 tokens, 1,550 of them thinking. The 27B at low
  spends about 715 a request. So the `q35` runs below compare the 35B at full thinking, with a penalty against
  repeating itself, on 4 lanes, with the 27B at low thinking on 8. They are kept under their names and marked.
  - Settings tried on kn8 only (`DEVS`, 464 scored rows; the 27B has 91.6%, 13 of 28 faults, 23 false wrongs,
    and its runs on these rows take about 4 minutes):

    | 35B setting, 8 lanes | agree | faults found (of 28) | false wrongs | minutes | answer tokens |
    |---|---:|---:|---:|---:|---:|
    | as run before (no cap, penalty 1.5) | 91.2% | 12 | 24 | 6.3 | 457k |
    | no cap, penalty 0 | 90.1% | 13 | 31 | 6.9 | 524k |
    | thinking off, penalty 0 | 81.0% | 13 | 64 | 1.5 | 52k |
    | thinking capped at 512, penalty 1.5 | 89.9% | 9 | 28 | 2.8 | 176k |
    | thinking capped at 512, penalty 0 | 92.2% | 10 | 18 | 2.9 | 187k |
    | thinking capped at 1,024, penalty 0 | 90.1% | 11 | 29 | 4.4 | 316k |

  - What is rerun on H1, H2 and the review rows, as `q35m`: thinking capped at 512 tokens by the server
    (`--default-thinking-budget 512`, the nearest this build offers to the 27B's low), presence penalty 0 as
    the 27B has, 8 lanes as the 27B has. It is chosen because it matches the 27B's settings, and kn8 does not
    speak against it. The second reading of the 27B's wrong verdicts is rerun the same way (`hear_by_q35m`),
    and every pairing line is worked out again from `q35m`.

## Results on H1 (1,737 scored rows, 126 of them wrong by Opus)

Every run is the 27B at low effort unless its name says otherwise. "Fixed / broken" is against `names1`.

| run | rows | agree | faults found | false wrongs | unsure | fixed / broken (p) | minutes | requests | answer tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| names1 | 1737 | 92.3% | 85 of 126 | 91 | 1 | 0 / 0 (1.00) | 13.6 | 934 | 647k |
| nonames | 1737 | 90.8% | 86 of 126 | 116 | 4 | 44 / 71 (0.01) | 13.8 | 934 | 660k |
| names2 | 1737 | 91.4% | 85 of 126 | 102 | 6 | 44 / 60 (0.14) | 14.0 | 935 | 649k |
| names3 | 1737 | 92.6% | 90 of 126 | 93 | 0 | 49 / 45 (0.76) | 14.2 | 933 | 640k |
| rows1 | 1737 | 91.5% | 85 of 126 | 106 | 4 | 34 / 49 (0.12) | 21.8 | 1,750 | 949k |
| medium | 1737 | 91.7% | 72 of 126 | 89 | 4 | 51 / 63 (0.30) | 16.6 | 938 | 842k |
| evidence | 1737 | 91.1% | 75 of 126 | 102 | 4 | 47 / 68 (0.06) | 15.5 | 947 | 799k |
| stanceK | 1737 | 92.7% | 77 of 126 | 76 | 1 | 51 / 44 (0.54) | 12.3 | 934 | 573k |
| stanceR | 1737 | 91.1% | 82 of 126 | 107 | 4 | 44 / 66 (0.04) | 15.5 | 934 | 726k |
| checklist | 1737 | 88.7% | 86 of 126 | 155 | 2 | 48 / 111 (0.00) | 15.8 | 936 | 779k |
| examples | 1737 | 92.6% | 94 of 126 | 95 | 2 | 53 / 49 (0.77) | 14.9 | 936 | 673k |
| voteA | 1737 | 92.7% | 81 of 126 | 82 | 0 | 52 / 46 (0.61) | 13.7 | 932 | 639k |
| voteB | 1737 | 91.3% | 79 of 126 | 101 | 3 | 48 / 66 (0.11) | 13.6 | 933 | 635k |
| voteC | 1737 | 92.1% | 79 of 126 | 90 | 1 | 43 / 48 (0.68) | 14.2 | 932 | 647k |
| hear_names1 | 1737 | 93.2% | 80 of 126 | 71 | 1 | 20 / 5 (0.00) | 4.7 | 177 | 182k |
| hear_KR | 1737 | 91.5% | 85 of 126 | 106 | 0 | 43 / 57 (0.19) | 4.2 | 102 | 130k |
| hear_wide | 1737 | 89.0% | 96 of 126 | 161 | 0 | 32 / 90 (0.00) | 8.7 | 340 | 403k |
| vote_sampled | 1737 | 92.7% | 79 of 126 | 79 | 0 | 44 / 37 (0.51) | 41.5 | 2,797 | 1,921k |
| vote5 | 1737 | 94.0% | 70 of 126 | 49 | 0 | 52 / 24 (0.00) | 77.0 | 4,689 | 3,793k |
| vote4 | 1737 | 93.5% | 74 of 126 | 61 | 0 | 44 / 24 (0.02) | 61.2 | 3,753 | 3,014k |
| vote3 | 1737 | 92.5% | 80 of 126 | 84 | 0 | 32 / 29 (0.80) | 44.5 | 2,815 | 2,172k |
| K_and_R | 1737 | 93.8% | 70 of 126 | 51 | 0 | 58 / 32 (0.01) | 27.7 | 1,868 | 1,299k |
| K_or_R | 1737 | 90.3% | 89 of 126 | 132 | 0 | 37 / 73 (0.00) | 27.7 | 1,868 | 1,299k |
| layered | 1737 | 93.6% | 84 of 126 | 69 | 1 | 25 / 4 (0.00) |  | |  |
| layered+hearing | 1737 | 94.1% | 79 of 126 | 55 | 1 | 39 / 9 (0.00) |  | |  |

What the table says:

- **No single change meets the adoption rule.** Each one moves 34 to 111 rows each way, about as many away from
  Opus as towards it. The nearest are `names3` (5 more faults, 2 more false wrongs) and `examples` (9 more faults, 4 more
  false wrongs). Both are trades.
- **The names note is worth keeping.** Without it (`nonames`) the same prompt marks 116 right rows wrong, with it
  91. The rewritten note that won on kn8 (`names2`) loses on these five wikis: a result on the working set did
  not carry over.
- **More thinking does not help.** `medium` finds 13 fewer faults for 30% more answer tokens. One row a request
  (`rows1`) and the evidence-first answer (`evidence`) are both a little worse than the plain request.
- **The checklist over-flags.** Asked each fault as its own yes/no question, Qwen says yes far more often: 155
  false wrongs against 91, for one more fault found.
- **Asking again at temperature 0.7 is the same reader.** The majority of three sampled readings (`vote_sampled`)
  is 92.7% against 92.3%, at three times the cost.
- **A second reading of the wrong verdicts** (`hear_names1`) drops 25 of 176 wrong verdicts, 20 of them false
  wrongs and 5 of them faults: 93.2%, for a third more time. It is a trade by the rule. The same second reading
  over every row any of four runs marked wrong (`hear_wide`) upholds almost everything and ends at 89.0%.
- **Votes across different prompts move along one curve.** The more prompts must agree, the fewer false wrongs
  and the fewer faults found:

| run | rows | agree | faults found | false wrongs | unsure | fixed / broken (p) | minutes | requests | answer tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| eight: 1 of 8 | 1737 | 85.1% | 111 of 126 | 243 | 0 | 26 / 151 (0.00) |  | |  |
| eight: 2 of 8 | 1737 | 90.1% | 101 of 126 | 147 | 0 | 26 / 65 (0.00) |  | |  |
| eight: 3 of 8 | 1737 | 91.7% | 92 of 126 | 110 | 0 | 28 / 39 (0.22) |  | |  |
| eight: 4 of 8 | 1737 | 92.7% | 86 of 126 | 87 | 0 | 32 / 26 (0.51) |  | |  |
| eight: 5 of 8 | 1737 | 93.6% | 83 of 126 | 68 | 0 | 41 / 19 (0.01) |  | |  |
| eight: 6 of 8 | 1737 | 94.0% | 73 of 126 | 51 | 0 | 48 / 19 (0.00) |  | |  |
| eight: 7 of 8 | 1737 | 94.4% | 63 of 126 | 34 | 0 | 61 / 25 (0.00) |  | |  |
| eight: 8 of 8 | 1737 | 94.6% | 51 of 126 | 19 | 0 | 73 / 34 (0.00) |  | |  |

  At least one of the eight prompts marks 111 of Opus's 126 wrong rows wrong, and 243 of its right rows. Qwen sees
  nearly every fault somewhere; what it cannot do is tell them from the false alarms. Five of eight is the same
  faults as one reading (83 against 85) with a quarter fewer false wrongs, at eight times the cost.

## By layer, and the one recipe that held against Opus's verdicts

On events and relations Opus marks very few rows wrong (9 of 403 and 5 of 200 on H1), so nearly every Qwen
"wrong" there is a false wrong. Requiring two opposed readings to agree (`K_and_R`) removes most of them and
loses almost no fault. On claims, line classes and states the same rule loses real faults (claims 42 to 35 found,
line classes 33 to 29, states 5 to 2 on H1).

`layered` is that observation as a recipe: events and relations are wrong only when both `stanceK` and `stanceR`
say so; every other layer keeps the single reading. It was put together after reading H1, so H2 is its blind test.

**H2 (1,566 scored rows of the final audits, 63 wrong by Opus):**

| run | rows | agree | faults found | false wrongs | unsure | fixed / broken (p) | minutes | requests | answer tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| names1 | 1566 | 92.6% | 36 of 63 | 88 | 1 | 0 / 0 (1.00) | 12.8 | 768 | 569k |
| names3 | 1566 | 92.5% | 38 of 63 | 85 | 7 | 45 / 46 (1.00) | 12.4 | 770 | 578k |
| examples | 1566 | 92.3% | 41 of 63 | 96 | 2 | 43 / 47 (0.75) | 13.7 | 768 | 605k |
| stanceK | 1566 | 93.2% | 39 of 63 | 74 | 9 | 53 / 44 (0.42) | 11.4 | 770 | 531k |
| stanceR | 1566 | 93.4% | 42 of 63 | 80 | 3 | 42 / 30 (0.19) | 13.3 | 768 | 630k |
| hear_names1 | 1566 | 93.7% | 32 of 63 | 66 | 1 | 22 / 4 (0.00) | 4.0 | 126 | 150k |
| K_and_R | 1566 | 95.1% | 35 of 63 | 47 | 1 | 60 / 20 (0.00) | 24.7 | 1,538 | 1,161k |
| layered | 1566 | 94.3% | 36 of 63 | 63 | 0 | 28 / 2 (0.00) |  | |  |
| layered+hearing | 1566 | 95.1% | 32 of 63 | 45 | 0 | 46 / 6 (0.00) |  | |  |

| layer | sample | one reading: agree, faults, false wrongs | two readings must agree | fixed / broken |
|---|---|---|---|---:|
| events | H1 | 91.8%, 2 of 9, 26 | 95.0%, 2 of 9, 13 | 15 / 2 |
| events | H2 | 92.6%, 1 of 7, 22 | 96.2%, 1 of 7, 9 | 14 / 0 |
| relations | H1 | 93.0%, 3 of 5, 12 | 97.0%, 2 of 5, 3 | 10 / 2 |
| relations | H2 | 91.0%, 2 of 4, 16 | 97.0%, 2 of 4, 4 | 14 / 2 |

- **H2 is not all new rows.** The first and final audits drew many of the same rows: 166 of H2's 397 event
  rows and 154 of its 199 relation rows are also in H1 (claims 16 of 480, line classes 28 of 495). Qwen's
  verdict on a repeated row is the same, so there H2 only adds a second Opus reader. On the H2 rows that are not
  in H1 the rule still holds: events (231 rows) 94.3% to 97.8%, 1 of 5 faults both ways, false wrongs 9 to 1;
  relations (45 rows, none wrong) false wrongs 10 to 1.
- **Events: meets the rule against Opus's verdicts, and is a trade by the adjudication.** Same Opus faults found
  on both samples, false wrongs halved or better. But on H1 the 26 rows a single reading marked wrong against
  Opus were adjudicated as 20 false wrongs and 6 real faults Opus had missed. Two readings drop 12 of the 20 and
  3 of the 6. Counting those, a single reading finds 8 of 15 real event faults and two readings find 5.
- **So it is an option, not the default:** `qwen_audit.py --two-readings events`. Run on two final-audit
  packets, the option gave the lab's verdicts on 174 of 174 rows; without it the tool asks what it asked before.
  Cost: events are 46% of an audit's time (their request carries the guideline and the RUBRIC), so a whole audit
  takes about 45% longer. A score read this way runs about 3 points higher on events than a single-reading one.
- **Relations: one row short of the rule.** On H2 it loses nothing. On H1 it loses one of Opus's five faults for
  nine fewer false wrongs, and by the adjudication keeps 2 of 4 real faults Opus had missed while dropping all 8
  false wrongs. `--two-readings events relations` turns it on. It adds 6% to 11% to an audit's time.
- **`layered` as a whole** on H2: 94.3% against 92.6%, the same 36 of 63 faults, 63 false wrongs against 88, 28
  rows fixed and 2 broken. On H1 (not blind): 93.6% against 92.3%, 84 of 126 against 85.
- **The other H2 lines repeat H1.** `names3`, `examples`, `stanceK` and `stanceR` alone are within the noise of
  `names1`. `hear_names1` again trades (4 fewer faults, 22 fewer false wrongs). On line classes alone it lost
  nothing on H2 (19 of 30 both ways, 12 fixed, 0 broken) and three faults on H1, so it is not adopted.

## How much of the disagreement is Opus's

Two blind adjudicators (Claude, not told which reader was which, readers in random order) ruled on all 132 H1
rows where `names1` and Opus disagree. This is a measurement of the truth, not a campaign reading.

| rows | adjudicator agrees with Opus | with Qwen |
|---|---:|---:|
| 91 where Opus said right and Qwen wrong | 68 | 23 |
| 41 where Opus said wrong and Qwen right | 27 | 14 |
| all 132 | 95 | 37 |

- By this, Opus is wrong on about 37 of 1,737 rows (2.1%), which matches the 2.3% two Opus readers disagree on.
- Qwen's single reading is wrong on about 95 (5.5%): its real level on H1 is near 94.5%, not 92.3%.
- A quarter of Qwen's "false wrongs" are faults Opus missed. A filter that drops false wrongs also drops some of
  these: of the 37 rows where Qwen was right, `layered` keeps 32, and it moves 20 of the 95 to Opus's side.
- The adjudicators are Claude models and may lean the way Opus leans; the split is an estimate.
- They used about 460,000 Claude tokens. Both looked in the wikis' `facts.db` or `overrides.yaml` to check
  whether a page or another name exists, which the RUBRIC's rules on ends turn on; nothing else beyond the passage.

## Pairings: a second model beside the 27B

Each second model read H1 and H2 with the reference prompt, alone on the card. Inkling ran behind
`budget_proxy.py` (thinking capped at 1,000 tokens, 24 workers). The 35B-A3B ran on ninfer with no vision
(`serve_35b_lab.sh` in this folder), twice:

- **First run (`q35`), not at the 27B's settings.** 4 lanes. Low effort was asked for and this build did not
  apply it (its log has `thinking_control_applied: false` on all 3,446 requests), so the model thought at full
  length: 1,734 answer tokens a request against the 27B's 715. The presence penalty was 1.5, the model's own
  default, where the 27B's is 0. The owner's question on 2026-12-02 (why is the 35B slower than the 27B?)
  found this.
- **Matched run (`q35m`).** 8 lanes, thinking capped at 512 tokens by the server
  (`--default-thinking-budget 512`), presence penalty 0: 610 answer tokens a request. The settings were fixed
  on kn8 before the rerun ("Changes to the plan"). The server's log confirms they were applied: all 3,487
  requests carry penalty 0 and the 512 budget, and 3,446 of them (99%) were cut at the cap. So "matched" is a
  hard cut on nearly every request, where the 27B at low chooses to think briefly. This build offers nothing
  nearer.
- Inkling's sampler needs no correction: its `generation_config.json` sets no penalty, and the client sends
  temperature 0.

Loading a model takes 15 seconds to a minute each way.

| run | H1 agree | H1 faults (of 126) | H1 false wrongs | H2 agree | H2 faults (of 63) | H2 false wrongs | minutes for both samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| 27B alone (`names1`) | 92.3% | 85 | 91 | 92.6% | 36 | 88 | 26.4 |
| Inkling alone | 88.7% | 79 | 147 | 88.4% | 40 | 148 | 6.8 |
| 35B-A3B alone, matched | 87.9% | 48 | 127 | 89.7% | 25 | 124 | 16.2 |
| 35B-A3B alone, first run | 89.9% | 63 | 113 | 90.6% | 34 | 118 | 39.9 |
| wrong when 27B and Inkling both say so | 93.6% | 68 | 53 | 95.0% | 31 | 47 | 33.2 |
| wrong when 27B and 35B both say so, matched | 93.2% | 38 | 30 | 95.3% | 19 | 29 | 42.6 |
| the same, first run | 94.1% | 53 | 29 | 95.3% | 23 | 33 | 66.3 |
| wrong when either 27B or 35B says so, matched | 87.4% | 95 | 188 | 87.0% | 42 | 183 | 42.6 |
| the same, first run | 88.1% | 95 | 175 | 87.9% | 47 | 173 | 66.3 |
| 2 of 3: 27B, 35B, Inkling, matched | 92.4% | 76 | 82 | 93.2% | 32 | 76 | 49.4 |
| the same, first run | 92.2% | 77 | 87 | 92.3% | 35 | 92 | 73.1 |
| 27B's wrong verdicts heard by Inkling | 93.1% | 80 | 72 | 93.7% | 33 | 67 | 29.6 |
| 27B's wrong verdicts heard by the 35B, matched | 92.5% | 77 | 80 | 93.0% | 34 | 79 | 29.5 |
| the same, first run | 92.7% | 78 | 77 | 93.3% | 35 | 76 | 34.3 |
| for comparison: two 27B readings (`K_and_R`) | 93.8% | 70 | 51 | 95.1% | 35 | 47 | 52.4 |
| planned: 2 of 3 of `names1`, `stanceR`, 35B, matched | 92.9% | 81 | 79 | 94.1% | 37 | 67 | 71.3 |
| the same, first run | 93.0% | 81 | 76 | 94.0% | 38 | 69 | 94.9 |
| planned: 2 of 3 of `names1`, `stanceR`, Inkling | 91.9% | 82 | 97 | 93.7% | 39 | 74 | 61.9 |
| for comparison: 2 of 3 of `names1`, `stanceR`, `stanceK` | 92.8% | 81 | 80 | 93.5% | 39 | 78 | 78.9 |

- **Both second models are faster than the 27B, and neither is as good a reviewer alone.** Inkling is four
  times faster and marks 60% more right rows wrong. The 35B-A3B at the 27B's settings is 1.6 times faster
  (16.2 minutes against 26.4: more tokens a second on the same 8 lanes, 1,084 against 768, and fewer tokens a
  request) and finds far fewer faults: 48 of 126 and 25 of 63 against 85 and 36, with 127 and 124 false wrongs
  against 91 and 88.
- **At the first run's settings (uncapped thinking, penalty 1.5) the 35B finds more faults and is slower than
  the 27B.** The first run found 63 and 34 faults in 39.9 minutes on 4 lanes. On kn8 with 8 lanes the uncapped setting took 6.3 minutes against 2.9
  capped, where a 27B run takes about 4. Still below the 27B on both counts.
- **Required to agree with the 27B, a second model does about what a second 27B reading does on events and
  relations, and loses more faults elsewhere.** Over every layer the 27B and the matched 35B agreeing find 38
  and 19 faults, where two 27B readings find 70 and 35 (table above). On events,
  27B and the matched 35B agreeing gives 94.8% and 96.7% with none of Opus's faults lost (the first run: 96.0%
  and 96.2%); two 27B readings give 95.0% and 96.2%; 27B and Inkling 94.5% and 95.7%. On relations: 97.5% and
  96.0% with one fault fewer on each sample (matched 35B), 97.0% and 94.0% (first run), 97.5% and 98.0%
  (Inkling), 97.0% and 97.0% (two 27B readings). By the adjudication all of them drop real faults along with
  the false wrongs.
- **The 35B sees event faults the 27B does not.** This is the one place a second model adds something:

  | events | H1 faults (of 9) | H1 false wrongs | H2 faults (of 7) | H2 false wrongs |
  |---|---:|---:|---:|---:|
  | 27B, one reading | 2 | 26 | 1 | 22 |
  | 27B, two readings must agree | 2 | 13 | 1 | 9 |
  | 35B alone, first run (uncapped thinking, penalty 1.5) | 5 | 50 | 6 | 56 |
  | 35B alone, matched (thinking cut at 512, penalty 0) | 5 | 55 | 3 | 54 |
  | at least 2 of: 27B stance K, 27B stance R, 35B first run | 5 | 21 | 2 | 9 |
  | at least 2 of: 27B stance K, 27B stance R, 35B matched | 5 | 20 | 1 | 11 |

  With the first run's 35B the vote meets the rule on both samples (more faults, fewer false wrongs; 14 fixed
  and 6 broken, 15 and 0). It was picked after the numbers were in. The vote the plan fixed beforehand (2 of 3
  of `names1`, `stanceR` and the 35B) says the same on events: 5 of 9 with 24 false wrongs, and 2 of 7 with 15,
  where a third 27B reading in the 35B's place finds 2 of 9 and 1 of 7.
  With the matched 35B the lead holds on H1 only: the picked vote finds 5 of 9 and 1 of 7, the planned vote 5
  of 9 with 27 false wrongs and 1 of 7 with 13. The two runs differ in thinking and in the penalty together,
  and no held-back run separates them, so which one found the extra event faults on H2 is not known. The first
  run's settings take longer than the 27B does. All of it rests on 16 faults, and on the 231 H2 event rows that
  are not in H1 the first run's vote is no better than two 27B readings (1 of 5 faults, 1 false wrong, both).
  It is a lead to test on new rows with each setting apart, not something to adopt.
- **As a third vote over every layer, the planned rule passes on H2 and not on H1.** With the matched 35B: H2
  94.1% against 92.6%, 37 faults against 36, 67 false wrongs against 88 (31 fixed, 8 broken); H1 92.9%, 4 fewer
  faults for 12 fewer false wrongs. The first run's 35B gives the same within a row or three. With Inkling: H2
  93.7%, 39 faults, 74 false wrongs; H1 worse than the 27B alone (91.9%). A third 27B reading in their place
  gives 93.5% and 92.8%. So over every layer the second model adds little that a third 27B reading does not,
  and the matched 35B gives it in 16 minutes where a third 27B reading takes 24 to 29.
- **On claims, line classes and states no pairing gains on both samples.** Requiring agreement loses faults;
  taking either model's wrong adds false wrongs faster than faults.
- **Nothing here justifies a model swap yet.** If time matters more than the last point of accuracy, Inkling as
  the second reading of events and relations costs about 3 minutes a sample against 12 for a second 27B pass,
  plus the two loads; the matched 35B about 8.

## The review hand-over (keep, correct or remove)

`qwen_review.py` as it is (`base`) and with the audit's names note added to each request (`names1`), against the
final rulings of the two Opus readers and their adjudicator.

| layer | wikis | run | rows | same verdict | removals found | kept rows removed | kept rows changed | fixed / broken |
|---|---|---|---:|---:|---:|---:|---:|---:|
| events | kn8 (working set) | base | 516 | 83.9% | 28 of 63 | 18 | 16 | |
| events | kn8 | names1 | 516 | 83.3% | 30 of 63 | 24 | 15 | 26 / 29 |
| events | five held-back | base | 1,086 | 87.7% | 41 of 103 | 26 | 18 | |
| events | five held-back | names1 | 1,086 | 85.5% | 40 of 103 | 47 | 4 | 42 / 65 |
| relations | kn8 | base | 82 | 72.0% | 8 of 22 | 4 | 2 | |
| relations | kn8 | names1 | 82 | 78.0% | 10 of 22 | 2 | 1 | 7 / 2 |
| relations | five held-back | base | 329 | 78.1% | 28 of 54 | 27 | 13 | |
| relations | five held-back | names1 | 329 | 82.4% | 31 of 54 | 20 | 9 | 25 / 11 |

- **The review's weak side is the opposite of the audit's.** Qwen finds 40% of the event rows and half of the
  relation rows Opus removed. How the two readings are settled changes little: even taking the stricter of K and
  R every time finds 45 of 103 and 35 of 54, and removes more kept rows (52 against 26 on events).
- **The names note probably helps relations, and hurts events.** On events it stops most wrong name corrections
  (18 to 4) but removes 21 more kept rows. On relations the first pair of runs passed the rule (82.4% against
  78.1%, 25 fixed and 11 broken, and 7 and 2 on kn8).
- **The review tool is not stable from run to run, unlike the audit.** Each relations run was then repeated on the
  held-back wikis with nothing changed:

  | relations, 329 rows | same verdict | removals found (of 54) | kept rows removed | kept rows changed |
  |---|---:|---:|---:|---:|
  | without the note, first run | 78.1% | 28 | 27 | 13 |
  | without the note, second run | 79.0% | 31 | 27 | 13 |
  | with the note, first run | 82.4% | 31 | 20 | 9 |
  | with the note, second run | 80.9% | 35 | 26 | 12 |

  Between the two runs without the note, 23 rows moved to or from Opus's verdict (13 one way, 10 the other). Both runs with the
  note beat both without, but the second pair is 24 fixed against 18 broken, which is no evidence on its own. The
  audit tool, by contrast, repeated 174 of 174 rows.
- **So the note is an option in `qwen_review.py` (`--names-note relations`), off by default.** The tool asks
  what it asked before. Any small difference between two review runs should be read against this noise.
- **What it misses on kn8** (the 31 event and 11 relation removals both readings kept): a purpose or a hedge
  stored as done ("took action to save", "apparent departure"), someone merely present stored as `met`, a place
  as the object of `saved`, `killed` with no death stated, `arrived` with no place named, a group as an end, one
  act read as a standing relation. These are the guideline's and the RUBRIC's own rules; the model has them in
  the request and does not apply them.

## Review rows asked the audit's way, and a second model on them

Finding a row to remove is the review's weak side, so the same rows were laid out as audit packets
(`rv_packets.py`: `keep` is right, `remove` and `correct` are wrong) and read with the audit's request. This only
measures the keep-or-not call. "Not kept, found" is out of the rows the Opus readers removed or corrected.

| layer | run | kn8: agree | kn8: not kept, found | kn8: kept rows marked wrong | five held-back: agree | not kept, found | kept rows marked wrong |
|---|---|---:|---:|---:|---:|---:|---:|
| events | the review tool (`base`) | 84.9% | 37 of 81 | 34 | 88.6% | 83 of 163 | 44 |
| events | 27B, the audit's request | 87.8% | 37 of 81 | 19 | 86.2% | 50 of 163 | 32 |
| events | 27B, the checklist | 88.8% | 42 of 81 | 19 | 87.0% | 59 of 163 | 37 |
| events | 35B-A3B first run, the audit's request | 82.9% | 45 of 81 | 52 | 80.6% | 93 of 163 | 141 |
| events | 35B-A3B matched, the audit's request | 80.8% | 42 of 81 | 60 | 79.5% | 89 of 163 | 149 |
| events | 2 of 3: review tool, 27B audit request, 35B first run | 88.2% | 41 of 81 | 21 | 89.0% | 74 of 163 | 31 |
| events | 2 of 3: review tool, 27B audit request, 35B matched | 86.8% | 36 of 81 | 23 | 88.6% | 74 of 163 | 35 |
| relations | the review tool (`base`) | 76.8% | 12 of 25 | 6 | 81.2% | 39 of 61 | 40 |
| relations | 27B, the audit's request | 82.9% | 14 of 25 | 3 | 83.9% | 39 of 61 | 30 |
| relations | 27B, the checklist | 74.4% | 10 of 25 | 6 | 71.1% | 43 of 61 | 76 |
| relations | 35B-A3B first run, the audit's request | 85.4% | 20 of 25 | 7 | 78.4% | 49 of 61 | 59 |
| relations | 35B-A3B matched, the audit's request | 81.7% | 19 of 25 | 9 | 74.2% | 43 of 61 | 67 |
| relations | 2 of 3: review tool, 27B audit request, 35B first run | 81.7% | 14 of 25 | 4 | 86.6% | 44 of 61 | 27 |
| relations | 2 of 3: review tool, 27B audit request, 35B matched | 80.5% | 14 of 25 | 5 | 83.9% | 42 of 61 | 34 |

- **The audit's request looked better than the review tool on kn8 events and was worse on the held-back wikis**
  (50 of 163 found against 83). The second result from the working set that did not carry over.
- **The 35B flags more of everything, at either thinking setting.** On the held-back events it finds 93 of 163
  not-kept rows and marks 141 kept rows wrong (matched: 89 and 149, in 12 minutes for the five wikis where the
  27B takes 23). The lead from the audit (it sees event faults the 27B misses) is real, and so is its price.
- **A second lead: three different readings voting on relations.** Wrong when at least two of the review tool,
  the 27B with the audit's request and the 35B say so: more not-kept rows found and fewer kept rows marked wrong
  than the review tool, on the held-back wikis (44 against 39, 27 against 40) and on kn8 (14 against 12, 4
  against 6). With the matched 35B the gain is smaller and still on both counts (42 against 39 and 34 against
  40; 14 against 12 and 5 against 6). On events it is a trade on the held-back wikis, and with the matched 35B
  on kn8 too. It was put together after the numbers were in, it gives no correction, only keep or not, and it
  needs a model swap. Worth a test on wikis not used here.

## Round 2 (2026-12-02): testing two outside sets of recommendations — plan written before any scoring

Two sets of recommendations were handed in after the report (`REPORT.md`). Between them they propose: a
Qwen-first router that escalates the uncertain band; a learned arbiter over the prompt votes; a code rule layer
that finds purpose, hedge, threat and presence words and asks the model about each one alone with only the
ruling that settles it; precedents retrieved from adjudicated rows; an FP8/BF16 against NVFP4 ablation;
fine-tuning (SFT/DPO/QLoRA) on reader-ruled rows; and freezing a fresh wiki for a blind number.

**What counts as a sample now.** H1 and H2 have been looked at too often to give a blind number: every result
on them below is a *dev* result. kn8 stays the place triggers, bands and prompts are built. A fresh blind number
needs a wiki no idea has touched (below).

**Pools.** Precedents and any training rows come from kn8 (and mia's reader rulings) only, never from H1/H2,
so the five held-back wikis stay scorable. The 132 adjudicated H1 rows are a measurement, never a training pool.

**Frozen fresh wiki.** dorohedoro: it has first- and final-audit packets built, appears in no lab sample or
experiment folder, and its audits so far were Qwen-read, so it has no Opus truth. A blind number on it needs a
cold stronger-reader read of its audit packets plus an adjudication of the disagreements (owner's call: Claude
tokens). Pass mark written now: at least the stronger reader's faults found at no more than its false-wrong
rate, and an effect of at least 3 points to count.

**Rule for adopting anything (unchanged, plus one).** No fewer of the truth's faults found and no more right rows
marked wrong, on both samples. A result smaller than 3 points of faults found (or of false wrongs, as a share
of the truth's wrong rows) is reported but not called a gain. On H1, results are also scored against the
adjudicated truth (Opus's verdict, replaced by the adjudicators' on the 132 rows they ruled; rows another run
disagrees on that were not adjudicated keep Opus's verdict, which is a known gap).

**Tests, cheapest first.**
1. Vote band and router (offline, stored runs). The five 27B prompts run on both samples (`names1`, `names3`,
   `stanceK`, `stanceR`, `examples`): for each count of "wrong" votes, the share of rows and the error rate.
   The band to escalate is chosen on H1 and reported on H2. Escalation is simulated with the stored stronger
   verdicts; it is the cost of a human or stronger read, not a campaign reading.
2. Learned arbiter (offline). Logistic regression on the votes plus layer, trained leave-one-wiki-out on H1,
   tested on H2.
3. Code rule triggers. Built on kn8 review rulings only; each trigger's precision measured alone (how many
   triggered rows the readers kept) before any model call; then a single-rule question on triggered rows only,
   measured on the held-back review rows, against two runs of the review tool (its rerun noise).
4. Precedents (k-NN). Pool from kn8 and mia rulings only; the closest ruled rows put in the request as worked
   cases. The cheap stand-in for "can training teach this".
5. Precision ablation and training: scoped only until the owner rules on the download and GPU-days.

### Round 2 results (2026-12-02)

All on H1/H2, so all are dev numbers (see the plan above). "Adjudicated" = Opus's verdict replaced by a blind
adjudicator's on the 132 rows of round 1 and on 41 more rows (round 2: every H1 row a vote or the arbiter
disagrees with Opus on that round 1 never saw; the adjudicator sided with Opus on 25 and with the vote on 16).
Tables: `~/.cache/se-campaign/exp/review100/tables_router.md`; tools `router.py`, `adjudicate_more.py`,
`triggers.py`, `micro.py`, `precedents.py`.

**Server check first.** Re-running two stored packets on today's server: claims 99 of 100 verdicts the same,
events 90 of 96. Not the 174 of 174 round 1 saw; batching on 8 lanes is not bit-stable. Treat ±5% movement on an
events packet as rerun noise.

**1. Majority over five different prompts (`names1`, `names3`, `stanceK`, `stanceR`, `examples`; wrong when at
least 3 say so).** Not tuned: a plain majority over the five prompts that were run on both samples.

| | faults found | right rows marked wrong | accuracy |
|---|---:|---:|---:|
| committed tool, H1 vs Opus | 85 of 126 | 91 | 92.4% |
| 3 of 5, H1 vs Opus | 87 of 126 | 79 | 93.2% |
| committed tool, H1 vs adjudicated | 105 of 145 | 71 | 93.6% |
| 3 of 5, H1 vs adjudicated | 109 of 145 | 57 | 94.6% |
| committed tool, H2 vs Opus | 36 of 63 | 88 | 92.7% |
| 3 of 5, H2 vs Opus | 41 of 63 | 77 | 93.7% |

It meets the lose-nothing rule on all three views. On faults found the gain is 1.6, 2.8 and 7.9 points: under
the 3-point bar on two of three. On false wrongs it clears the bar everywhere. Cost: five readings, about 5x
(about 70 minutes for a sample where one reading takes 14). It differs from round 1's "three sampled readings,
majority" (a trade) in that the five readers are *different prompts*, which err differently. **Candidate, not
adopted:** dev only. It goes to the frozen wiki first.

**2. Learned arbiter (logistic regression on the five votes and the layer, fitted on H1).** H2 vs Opus: 38 of
63 found, 65 false wrongs (committed 36 / 88). H1 vs adjudicated: 101 of 145, 45 (committed 105 / 71): it loses
4 real faults. **A trade; not adopted.** It is no better than the plain 3-of-5 majority, which needs no fitting.

**3. Qwen-first router.** The five votes give a confidence band. Rows with 0 votes are 83% of all rows, and
0.7–1.2% of them are wrong. A routed row is read by a stronger reader and counted right here, so these numbers
are an upper bound: the stronger reader is about 98% itself.

| band routed (chosen on H1) | H1 routed | H1 vs adjudicated | H2 routed | H2 vs Opus |
|---|---:|---:|---:|---:|
| 3–4 votes, 5 = wrong | 4.5% | 97.0% | 4.4% | 97.3% |
| 3–5 votes | 9.6% | 97.9% | 7.5% | 98.6% |
| 1–5 votes | 17.3% | 99.4% | 14.7% | 99.1% |

So with 5–10% of rows read by a human or a stronger reader, the combined verdicts reach the level of a single
Opus reader. Under the Qwen-only rule the stronger reader cannot be Opus, so that is the owner's call. The 0-vote
band sets the floor: 10 to 17 faults per sample sit where no prompt flags them, and no router recovers them.

**4. Code finders for purpose, hedge, presence, threat and "no place" rows (built on kn8 review rulings).**
Precision alone (share of fired rows the readers did not keep): 49% on kn8 events, 50% on kn8 relations;
**19% and 27% on the held-back wikis.** Most held-back removals the tool misses are comprehension (an unnamed
"them", an ambiguous savior, "sees" taken as "met", the wrong victim), which no word list finds: the finders
reach 12 of the 58 sampled. With one question per fired row (`micro.py`: that row, its passage and only the one
ruling), folded in as "remove when the question says remove":

| review, held-back | removals found | kept rows removed | fixed / broken |
|---|---:|---:|---:|
| events, review tool | 41 of 103 | 26 | |
| events, + single-rule questions | 50 of 103 | 64 | 9 / 41 |
| relations, review tool (run 1 / run 2) | 28 / 31 of 54 | 27 / 27 | |
| relations, + single-rule questions | 36 / 40 of 54 | 35 / 36 | 8 / 7, 9 / 7 |

On kn8, where the finders were built, it is a trade too (events 17 fixed / 18 broken). **Not adopted.** Asked
about one rule in isolation, Qwen applies it to rows the full reading rightly kept. This is the same over-reach
the checklist showed in round 1.

**5. Precision ablation (FP8 against NVFP4): scoped, not run.**
- The served file is a third-party build of 18.3 GB (`Ostfralla/Qwen3.8-27B-NVFP4-NInfer`), not the
  converter's own 21.5 GB artifact, whose card lists mixed formats (BF16, FP8, NVFP4, Q4/Q5). "4-bit" is a
  partial description.
- ninfer's converter builds only 4–5-bit recipes (`nvfp4`, `groupwise-int`), so FP8 means vLLM: an FP8
  checkpoint of about 28 GB, which is tight on the 32 GB card at one or two lanes. The Inkling venv
  (`~/vllm-inkling/venv`) already runs vLLM.
- To be a clean test, the NVFP4 model must also run through vLLM and reproduce ninfer's verdicts. That avoids
  repeating the 35B settings confound.
- Needs the owner: the download (about 28 GB, plus the NVFP4 checkpoint for vLLM, about 21 GB).

**6. Training (SFT/DPO/QLoRA): scoped, not run.**
- Usable ruled rows outside H1/H2: kn8 audits about 1,650, kn8 review 598, and mia's ledger 7,532. Of the
  ledger, the usable keep/remove part is about 1,700, so about 4k rows in all, with roughly 10% faults.
- The 132 + 41 adjudicated rows are H1, so they are a measurement, not DPO pairs.
- ninfer loads no adapter. An adapter would have to be merged into BF16 weights (a 54 GB download) and
  re-converted, or served through vLLM.
- Needs the owner: GPU-days, with Qwen off the card for the duration.

**7. Logprob confidence gate (Set 2): not available on this server.** ninfer returns `logprobs: null` when
asked. The only confidence signal is the vote count across prompts. vLLM would give logprobs if the ablation's
stack is ever set up.

**8. Is Qwen a differently-wrong reader? (Set 1's claim), H1 vs adjudicated** (`ensemble.py`,
`tables_ensemble.md`).

| | faults found | right rows marked wrong | accuracy |
|---|---:|---:|---:|
| Opus alone | 109 of 145 | 17 | 96.9% |
| Qwen 3 of 5 alone | 109 of 145 | 57 | 94.6% |
| Opus OR Qwen 5 of 5 | 116 | 33 | 96.4% |
| Opus OR Qwen 3 of 5 | 136 | 69 | 95.5% |

- The claim holds in part. The five-prompt vote finds as many of the adjudicated faults as Opus does, and they
  are different faults: the union finds 136 of 145.
- Qwen's whole remaining gap to Opus is false wrongs (57 against 17), not missed faults.
- No union without a third read beats Opus alone. A third read of just the 6.8% of rows where Opus and the vote
  disagree reaches 99.2%, but that number is partly circular: those are exactly the rows the adjudication ruled.
- Read it as "a second, different reader plus a third read of the disagreements finds about a quarter more
  faults". It is not a measured 99%.
- "Opus alone" here is also flattered: its errors can only show where some Qwen run disagreed with it.

**Where the 3-of-5 vote's errors sit:**
- All missed faults are in the 0–2 vote bands (10, 20 and 6). All false wrongs are in the 3–5 bands.
- By layer, the misses concentrate on states (10 of the 14 adjudicated state faults missed) and events (10).
  False wrongs concentrate on line classes (23) and events (16).
- So states is the layer a further idea should target for recall, and line classes for false wrongs.

**FP8 ablation, rule written before any FP8 verdict (2026-12-02).** The owner approved the FP8 download
(`Qwen/Qwen3.8-27B-FP8`, 30.9 GB, to `/mnt/PROJECTS/models/qwen38_27b_fp8`). The FP8 run goes through vLLM,
because ninfer cannot load it. It is scored on H1 and H2 against the committed request (`names1`) run on today's
ninfer server, beside a second same-day `names1` run that gives the rerun noise.
- If FP8 lands within that noise on faults found and on false wrongs, weight precision is not the gap and no
  further control is run.
- Only a gain beyond the noise needs the control (the NVFP4 checkpoint through the same vLLM stack,
  `unsloth/Qwen3.8-27B-NVFP4`, 23.4 GB). That download is asked for, not taken.
- Settings are matched from vLLM's request log on kn8 before any held-back packet runs: thinking length near the
  27B's roughly 715 answer tokens, sampling penalties as ninfer's, and temperature 0.
- Differences that cannot be matched are recorded: KV int8 on ninfer, and MTP drafting on ninfer only.

**9. Precedents (k-NN), `audit_lab.py --variant knn` (`precedents.py`).** Each request gets the 6 closest kn8
Opus rulings in its own layer: TF-IDF over row and line, half rows ruled wrong and half ruled right. Scored
against the stored `names1`; the same-day rerun follows.

| | H1 found / false | H1 adjudicated found / false | H2 found / false |
|---|---:|---:|---:|
| committed (`names1`) | 85 / 91 | 105 / 71 | 36 / 88 |
| 40 static kn8 examples | 94 / 95 | 106 / 83 | 41 / 96 |
| 6 nearest kn8 rulings | 88 / 103 | 109 / 82 | 44 / 99 |

**A trade on every view; not adopted.** Nearest precedents find a few more faults and add about 11 false wrongs
on each sample. That is the same move the static examples made, along the same trade-off. Showing the model
rulings in the request does not move the curve. Whether training would is still untested: in-context examples
are a weak stand-in for weights.

**10. Recall at a fixed false-wrong budget (Set 1's metric)** (`offline2.py`, `tables_offline2.md`).
Every stored 27B audit run, every k-of-5 vote and every pair of prompts that must both agree, read at equal
false alarms.
- **Only the 3-of-5 vote finds no fewer faults with no more false wrongs than the committed tool on all three
  views:** 87/79 against 85/91 (H1, Opus), 109/57 against 105/71 (H1, adjudicated), 41/77 against 36/88 (H2).
- `names3` does so on two of the three views. `stanceK`, `stanceR` and two pair rules do so on H2 only.
- Equal-false-alarm reading confirms the picture: at any budget the best single reader is within a few faults
  of the best vote, and the gain comes from differently-worded prompts voting.

**11. Flag-only triage on the review hand-over (Set 1's deployment answer)**, held-back wikis. A row is flagged
when any Qwen reading (K and R stances and the tool's final ruling, across up to four stored runs) says remove
or correct; nothing is deleted.

| layer | readings | flagged | readers' removals inside | kept rows flagged |
|---|---|---:|---:|---:|
| events | one run | 15% | 49 of 103 | 73 |
| events | four runs | 20% | 61 of 103 | 109 |
| relations | one run | 28% | 41 of 54 | 47 |
| relations | four runs | 34% | 48 of 54 | 60 |

(`base_r2` holds relations only, so "two runs" adds nothing on events and is left out.)
- **Relations:** a person reading a third of the rows would see 89% of the removals.
- **Events:** even four runs flag only 59% of the readers' removals. A person reading only the flags would miss
  42 of 103.
- So "Qwen flags, a person reads the flags" holds for relations but not for review events, where Qwen keeps
  too much to be a high-recall triage.

**12. Learned arbiter over all eight H1 prompts, each wiki held out in turn (Set 1 step 7).** Faults found /
false wrongs: 83 / 62 against Opus and 99 / 46 against the adjudicated truth, where `names1` has 85 / 91 and
105 / 71. **A trade**: 25 to 29 fewer false wrongs for 2 to 6 fewer faults. It is no better than the untrained
3-of-5 vote, which loses no faults.

**13. FP8 ablation: set up, then stopped for speed (owner, 2026-12-02).**
- The official checkpoint was downloaded and verified: 67 weight files against the repo's SHA-256 values.
- It loads in vLLM text-only, with 27.55 GiB of weights on the 31.35 GiB card. That leaves room for only a
  1.45 GB fp8 cache (25k tokens), with CUDA graphs off.
- At 4 or more sequences the 8k-token audit requests evict each other: 14 preemptions and nothing finished in
  six minutes. At 2 sequences it generates about 88 tokens/s, against about 1,160 for ninfer's 27B on 8 lanes.
  Both samples would take many hours.
- The owner stopped it there. No FP8 verdicts exist, so whether NVFP4 costs accuracy stays untested.
- Same-day noise on ninfer, for any later attempt: two `names1` runs a day apart differ by ±1 fault and ±1
  false wrong in total, with about 2% of rows flipping either way.
- The checkpoint stays at `/mnt/PROJECTS/models/qwen38_27b_fp8`; `serve_fp8_lab.sh` is the working launch.
