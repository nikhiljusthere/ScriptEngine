# Inkling 2 Mini against Qwen 3.8 27B, pass by pass (2026-11-25)

Every model pass of `PLAYBOOK_V2.md` run on the same bounded Made in Abyss
sample, once with each model, each pass in its own fresh copy of the
known-answer store (the store's rows the readers kept, plus the 172 event and
63 relationship rows the readers removed, put back so a rerun can be caught
writing them again). One RTX 5090 for each run.

- Inkling: vLLM nightly `0.34.1rc1.dev73` (`install.sh`), NVFP4 checkpoint, fp8
  KV, 32 sequences, DSpark speculation at depth 7 (`serve_extract_inkling.sh`),
  behind `budget_proxy.py` (thinking capped per request; `none` is true
  no-thinking).
- Qwen: ninfer, 8 lanes, 131k KV (`serve_extract_27b.sh`), behind
  `reasoning_low_proxy.py`, except the passes asked at effort `none`, which
  went straight to :18081 (see the last section: the proxy turns `none` into
  low).

## The table

Times are wall-clock seconds for the sample. "Known rows" are rows readers
ruled on. Every known event and relationship row came from Qwen's own earlier
run, and the anime store's speakers and scenes were built from Qwen's passes:
a Qwen rerun reproduces them partly by being the same model, so its recall
and agreement there are flattered, and its known-wrong count is not.

| pass | sample | Inkling | Qwen | speed | quality |
|---|---|---|---|---|---|
| events | 40 pages | 176 s (budget 1000) | 1,033 s | 5.9x | recall .75 against .79; of 70 known-wrong rows wrote 29 against 36 (precision on known rows .91 against .89); 83 rows in neither list against 51, not read |
| events at budget 300 | same | 101 s | | 10x | recall .64, 26 wrong, 95 unlisted |
| verify | all 1,388 rows, `none` | 37 s | 148 s | 4.0x | a different trade-off: yes on 77% of right rows and 51% of wrong; Qwen 43% and 23%. A yes is right 91.4% against 92.9% |
| meaning | 993 lines | 26 s (budget 300) | 106 s | 4.1x | class agrees with the reader-corrected class .963 against .977 |
| claims | 954 lines | 78 s (budget 1000) | 357 s | 4.6x | loose match .67 precision / .55 recall against .84 / .82 (300: .66 / .52). It breaks the prompt's own rules 85 and 86: "they" kept as one end, a person left inside the predicate's object |
| relationships | the same 40 characters, 145 known-right and 56 known-wrong rows | 477 s (budget 1000) | 944 s | 2.0x | recall .77 against .97 (budget 300: .81); known-wrong written 28 against 52 (precision on known rows .80 against .73); 92 rows in neither list against 3, about half wrong in a read of 16 |
| pronouns | 137 rows, `none` | 8 s | 34 s | 4.3x | agrees with the stored reading 61% against Qwen's 81%; names 124 and leaves 12, Qwen names 91 and leaves 46 (no reader truth) |
| read-check (claims) | 544 rows, `none` | 13 s | 36 s | 2.8x | agrees with the stored verdicts 81% against 91%; proposes a correction on 18% of rows against 8%, some of them "fill the empty object", which `claims-extract --fill-clauses` does without a model |
| names (worked-out subject) | 1,410 requests, budget 300 | 377 s | 556 s | 1.5x | mixed: finds more of the readers' corrections (13/17/16 against 10/13/12) and overrides more right names (34 to 41 against 25 to 26) |
| manga (vision) | 3 workers, budget 300 | 198 s | 464 s | 2.3x | rows the readers changed, named right: 4 of 14 against 8 |
| anime scenes (first pass) | S1E02, ~311 shots, budget 300 | 65 s | 181 s | 2.8x | speaker in the final cast .68 against .684; the two agree on .807 of casts |
| anime group | S1E02, budget 300 | 21 s | 61 s | 2.9x | 19 of 32 stored scene starts against 29 |
| anime speakers | 60 scenes, budget 300 | 64 s | 238 s | 3.7x | matches the settled speaker on 1,237 of 1,570 lines (79%) against 1,680 of 1,693 (99%) |
| anime second look | 40 shots, budget 300 | 57 s | 139 s | 2.4x | same cast as the final cast .65 against .75 |
| abilities | | | | | no model on Made in Abyss (heading lists) |

## What it means for the thirteen wikis

Inkling runs every pass about 1.5 to 6 times faster. As a rough, unweighted
guess (the anime and names passes were timed at budget 300, not the 1000
default), the 26 hours of Qwen text passes become 6 to 8, and the 38 hours of
anime passes about 13.

It is less accurate on most passes: claims, meaning, relationship recall,
manga, and every anime pass. Some results are not losses:

- precision on known event and relationship rows is a little higher;
- verify is a different trade-off (more yes, about equally right);
- names is mixed;
- its 83 extra event rows were never read.

Biggest losses:

- **claims**: it does not follow the prompt's rules on who the ends are (rules
  85 and 86), and more thinking does not fix it.
- **relationships**: recall .77 against .97, and 92 rows nobody listed, about
  half wrong under the rubric (a guardian read as family, a refused invitation
  read as an alliance).
- **manga and anime grouping**: half of Qwen's right corrections, and fewer
  scene boundaries matched.

Under the rule that a saving is adopted only when the loss on known rows is
zero (`PLAYBOOK_V2.md`), no pass moves to Inkling. Qwen stays the default.
Inkling is a tested option for a fast first draft that readers will check in
full anyway.

## Settings found along the way

- `--kv-cache-dtype fp8`: 51.5k KV tokens against 38k for bf16, no accuracy
  change on the events check. 32 sequences: 4.16 requests/s. Without DSpark the
  speed halves.
- Thinking must be capped (`thinking_token_budget`, which needs
  `--reasoning-config`): at "low" Inkling thought 1,140 tokens a request
  against Qwen's 424. Budget 0 is broken (no content). The proxy defaults to
  1000, which beat 300 on events and claims. On relationship recall 300 was a
  little better (.81 against .77) but wrote 143 unlisted rows against 92.
- `none` must be true no-thinking (an empty assistant turn the server
  continues), and the turn must stop at `<|end_message|>` (200010), which this
  checkpoint does not treat as end of sequence. Without the stop, 519 of
  1,388 verify answers ran on into a new turn and were dropped as truncated.
- llama.cpp Q8 GGUF, best found: 0.53 requests/s (16 lanes, draft model at
  depth 3), about an eighth of vLLM.

## A trap found on Qwen's side (fixed)

`reasoning_low_proxy.py` on :18080 turned `reasoning_effort: none` into low.
`events-verify` answers in four tokens, so through :18080 Qwen answered none
of 1,388 rows: the thinking used the whole budget. The pipeline itself was
safe, because `.env` points it at :18081.

The proxy (`~/ninfer-work/`, outside the repo; the old copy is
`reasoning_low_proxy.py.bak-2026-11-25`) now lets an explicit `none` through
and still forces low on every other effort. Re-measured through :18080: 1,388
of 1,388 answered, 566 yes and 822 no, the same as :18081, in 148 s.

## Which passes moved to Inkling

None. Asked to swap the passes where Inkling is both better and faster: it is
faster on every pass and better on none. Where it gains (precision on known
event and relationship rows) it loses more recall on the same pass.
