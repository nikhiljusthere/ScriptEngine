# Making Qwen 3.8 27B's review verdicts correct: what was tried and what it measured

Started 2026-12-01. The question is in `plan/QWEN_REVIEW_100_PROMPT.md`. The runs are made by `audit_lab.py`
and `review_lab.py` in this folder and scored by `score.py` and `score_review.py`. Verdict files are in
`~/.cache/se-campaign/exp/review100/`.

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
- **04:05, what goes to H2, written before any H2 row was scored.** No single run met the adoption rule on H1.
  These go to H2 because they came nearest or show the clearest trade: `names3`, `examples`, `stanceK`,
  `stanceR`, `hear_names1`, and one recipe put together after reading H1 by layer:
  - `layered`: events and relations are wrong only when both `stanceK` and `stanceR` say wrong; every other
    layer keeps the `names1` verdict.
  - `layered+hearing`: the same, with the other layers taken from `hear_names1`.
  On H1 these two are not blind (93.6% and 94.1% against 92.3%). H2 is their test.
