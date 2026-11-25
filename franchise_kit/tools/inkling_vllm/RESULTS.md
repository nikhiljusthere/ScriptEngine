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
  `reasoning_low_proxy.py`.

## The table

Times are wall-clock seconds for the sample. "Known rows" are rows readers
ruled on. Every known event and relationship row came from Qwen's own earlier
run, so a Qwen rerun finds them and repeats the wrong ones partly by being
the same model: its recall is flattered and its wrong-row count is not.

| pass | sample | Inkling | Qwen | speed | quality on known rows |
|---|---|---|---|---|---|
| events | 40 pages | 176 s (budget 1000) | 1,033 s | 5.9x | recall .75 against .79; of 70 known-wrong rows wrote 29 against 36; 83 unlisted rows against 51 |
| events at budget 300 | same | 101 s | | 10x | recall .64, 26 wrong, 95 unlisted |
| verify | all 1,388 rows | 37 s | 148 s | 4.0x | yes on 77% of right rows and 51% of wrong; Qwen 43% and 23%. A yes is right 91.4% (Qwen 92.9%) |
| meaning | 993 lines | 26 s (budget 300) | 106 s | 4.1x | class agrees with the reader-corrected class .963 against .977 |
| claims | 954 lines | 78 s (budget 1000) | 357 s | 4.6x | loose match .67 precision / .55 recall against .84 / .82. Thinking budget barely moves it (300: .66 / .52) |
| relationships | 40 characters | 477 s (budget 1000) | 944 s | 2.0x | recall .90 against .97; of 52 known-wrong rows wrote 28 against 52; 92 unlisted rows against 3, about half wrong in a read of 16 |
| pronouns | 137 rows | 8 s | 60 s | 7.5x | agrees with Qwen's stored reading 61%; Qwen with itself 64% (no reader truth) |
| read-check (claims) | 544 rows | 13 s | 81 s | 6.2x | 81% agree with Qwen's stored verdicts (Qwen 94%); proposes a correction on 18% of rows against 4%. The ones read were mostly reasonable |
| names (worked-out subject) | 1,410 requests | 377 s | 556 s | 1.5x | finds more of the readers' corrections (13/17/16 against 10/13/12), overrides more right names (34 to 41 against 25 to 26) |
| manga (vision) | 3 workers | 198 s | 464 s | 2.3x | rows the readers changed, named right: 4 of 14 against 8 |
| anime scenes (first pass) | S1E02, ~311 shots | 65 s | 181 s | 2.8x | speaker in the final cast .68 against .684; the two agree on .807 of casts |
| anime group | S1E02 | 21 s | 61 s | 2.9x | 19 of 32 stored scene starts against 29 (Qwen built the stored ones) |
| anime speakers | 60 scenes | 64 s | 238 s | 3.7x | 69% equal to the stored (Qwen-built) speakers |
| anime second look | 40 shots | 57 s | 139 s | 2.4x | same cast as the final cast 65% against 80% (circular for Qwen) |
| abilities | | | | | no model on Made in Abyss (heading lists) |

## What it means for the thirteen wikis

Inkling runs every pass 2 to 7 times faster: roughly 26 hours of Qwen text
passes become about 6, and 38 hours of anime passes about 13. It loses
accuracy on every pass with fair truth except the precision of events and
relationships on known rows. Biggest losses:

- **claims**: Inkling does not follow the layer's own rules. It leaves "them"
  as one claim where the rule names Reg, Nanachi and Riko, and keeps a nested
  clause whole where the rule gives it its own claim. More thinking does not
  fix it.
- **relationships**: more rows nobody listed, about half wrong under the rubric
  (a guardian read as family, a refused invitation read as an alliance).
- **manga and the anime group pass**: half of Qwen's right corrections, and
  fewer scene boundaries matched.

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
  against Qwen's 424. Budget 0 is broken (no content). 1000 is the proxy
  default, because it beat 300 on events, claims and relationships.
- `none` must be true no-thinking (an empty assistant turn the server
  continues), and the turn must stop at `<|end_message|>` (200010), which this
  checkpoint does not treat as end of sequence. Without the stop, 519 of
  1,388 verify answers ran on into a new turn and were dropped as truncated.
- llama.cpp Q8 GGUF, best found: 0.53 requests/s (16 lanes, draft model at
  depth 3), about an eighth of vLLM.
