# Qwen4-35B-A3B on the final audit (kn8 `DEVS`), 2026-12-05

**What was tested: the Q4_K_M quant, not Q6.** Q6 does not fit the 32 GB card beside its KV cache, so the owner
chose the best Q4. The folder the run was written to is still called `qwen4_35b_q6` (the name the task gave);
read it as Q4_K_M. Q6 (unsloth UD-Q6_K, 51 GB) and the NVFP4 build were being downloaded and are **not tested**.

## Model, quant, source

- Qwen4-35B-A3B: a mixture of experts, 35B total and 3B active parameters, plus a 20B n-gram table
  (`per_layer_token_embd`, about 30% of a 4-bit quant) and a 2B draft head for multi-token prediction (MTP).
  Hybrid Gated DeltaNet and sparse attention, 1M context.
- Quant: `Qwen4-35B-A3B-Q4_K_M` from `ggml-org/Qwen4-35B-A3B-GGUF` (3 shards, about 33 GB), MTP head
  `mtp-Qwen4-35B-A3B-Q4_0.gguf` (1.07 GB). All four files match the repo's SHA-256 hashes.
- ggml-org re-uploaded the repo on 2026-12-04 at 13:45 UTC: the single-file Q4_K_M I had been downloading was
  replaced by 3 shards and is gone from every commit, so that partial was thrown away and fetched again.
- Files: `/mnt/PROJECTS/models/qwen4_ggml_v2/`. Runtime: mainline llama.cpp commit a4e5552, CUDA arch 120, built
  at `/mnt/PROJECTS/llama.cpp-qwen4`.

## Settings, and where each came from

```
llama-server -m Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -md mtp-Qwen4-35B-A3B-Q4_0.gguf
  --spec-type draft-mtp --spec-draft-n-max 2
  -ngl 99 -ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on
  -fa on -ctk q8_0 -ctv q8_0 -c 65536 -np 4 --jinja
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0
  --alias qwen4-35b-q4 --port 18081          (systemd user unit qwen4-q4)
```

| Setting | Value | Source |
|---|---|---|
| Sampling, thinking mode | temp 1.0, top_p 0.95, top_k 20, min_p 0, presence 0 | Qwen4 model card and unsloth's Qwen4 guide |
| Sampling, non-thinking | temp 0.7, top_p 0.8, top_k 20, presence 1.5 | the same two pages (not used here) |
| n-gram table on the CPU | `-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on` | unsloth's guide; it keeps the 11.5 GB table in RAM and reads it on demand |
| MTP draft | `--spec-type draft-mtp --spec-draft-n-max 2` | unsloth's guide (about 175 tok/s without MTP, 224 with, on a 5090) |
| Thinking control | `reasoning_effort` low / high / xhigh | model card; llama.cpp `--reasoning-effort` |

- **The subreddit threads gave no sampling values.** Reddit was blocked to my fetches, so the owner pasted two
  threads (the Strata one and the Basalt one). They discuss serving and NVFP4 but name no sampling settings.
  Every value above is from the model card and unsloth's guide.
- **Checked on the running server** (`/props`): temperature 1.0, top_p 0.95, top_k 20, min_p 0, presence 0, and
  the chat template accepts `reasoning_effort` (low, high, xhigh). The lab's own requests pin temperature to 0.0,
  as they did for the 27B, so the server's temperature is not what the audit ran at.
- **Was thinking controlled? Only partly confirmed.** This build writes no per-request line saying it applied
  the effort, unlike the 27B's `thinking_control_applied`. On a small question, low, high and no field gave 370,
  508 and 406 completion tokens, so the field changes the length a little. A trivial question at low spent 16
  tokens. I did not prove that low is applied at full strength on the audit prompts.

## Speed

| | Qwen4-35B Q4_K_M | 27B (`names1`) |
|---|---:|---:|
| Lanes | 4 (server limit; the lab default is 8 workers, I passed 4) | 8 |
| Run time on `DEVS` | 6.1 min | about 4 min |
| Requests | 308 | |
| Answer tokens in all | 103k | |
| Answer tokens a request | about 334 | about 715 |
| Decode speed a request | about 127 tok/s mean (150 to 180 while busy; 229 on a single short request) | |
| Draft head acceptance | 61% to 72% on the long requests, 75% on the first test | |
| GPU memory | 23.6 GB | |

- The server decodes fast, but the run took about 50% longer than the 27B because it had half the lanes, and a
  few `events` and `meaning` requests ran to 4,000 to 5,000 tokens.
- The 4-lane limit was mine (`-np 4` with `-c 65536`, so each lane has 16k of context). At 8 lanes the run
  would probably come close to the 27B's time. I did not test it.

## Scores (kn8 `DEVS`, 464 scored rows)

| run | agree | faults found (of 28) | right rows marked wrong | unsure | minutes | answer tokens a request |
|---|---:|---:|---:|---:|---:|---:|
| Qwen4-35B Q4_K_M | 91.6% | 15 | 20 | 6 | 6.1 | about 334 |
| 27B `names1` | 91.6% | 13 | 23 | 1 | about 4 | about 715 |

Per layer, the model's own verdict counts were: events 88 right, 8 wrong, 4 unsure (100 rows); relations
50 right, 9 wrong; claims 97 right, 4 wrong; meaning 88 right, 12 wrong; states 100 right, 3 wrong, 2 unsure.

## Second round: 8 lanes and less thinking (2026-12-05, same sample, same Q4_K_M)

Server restarted with `-np 8 -c 131072` (16k a lane), 8 workers. The thinking-off setting on this model is
`reasoning_effort: off` (`enable_thinking: false` with a low effort is rejected by the chat template with a 500,
which my first attempt hit and which scored every row unsure in two seconds; that run was discarded).

| run | agree | faults found (of 28) | right rows marked wrong | unsure | minutes | answer tokens | tokens a request |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 lanes, low | 91.6% | 15 | 20 | 6 | 6.1 | 103k | 334 |
| 8 lanes, low | 92.0% | 13 | 15 | 7 | 8.4 | 111k | 362 |
| 8 lanes, thinking off | 86.9% | 11 | 44 | 0 | 1.4 | 14k | 45 |
| 8 lanes, low, thinking capped at 512 (`--reasoning-budget 512`) | 91.6% | 9 | 20 | 0 | 2.8 | 61k | 197 |
| 27B `names1`, 8 lanes | 91.6% | 13 | 23 | 1 | about 4 | | about 715 |

- **More lanes did not make it faster.** 8 lanes took 8.4 minutes against 6.1 on 4. The `NVFP4` download was
  writing to the same drive during these runs and the n-gram table is read on demand from the mmap, so I
  cannot say which one is the cause. Not separated.
- **Thinking off is the fast and worse setting:** 1.4 minutes, but 44 right rows marked wrong against 15 to 23.
- **A 512-token cap is the fast setting that keeps agreement** (91.6%, 2.8 minutes, under half the tokens), at
  the price of fewer faults found (9 against 13 to 15). That matches the earlier 35B finding on the cap.
- **No run is separable from the 27B on this sample** (`fixed / broken` is 0 / 0 for all, p 1.00).

## Third round: NVFP4 on Basalt (2026-12-05), and what the owner's pasted thread says about a 5090

**Basalt NVFP4 loaded and decodes fast, but it does not hold the lab's answer format with thinking on, so it has no
score.** Pack `Plaguekind/Qwen4-35B-A3B-NVFP4-basalt` (45.36 GB, SHA-256 matches), Basalt `qwen4exp` build, config
`/mnt/PROJECTS/models/qwen4_nvfp4/basalt_config.json` (`gpu 0`, `kv int8`, `max-context 65536`; the model takes no
`parallel` setting, it sizes slots from its KV pool). Basalt's server needs the `regex` package and the other pinned
requirements, so it runs from a venv at `~/.cache/basalt-venv` (put first on `PATH` in the unit).

- **Load:** 14 to 22 seconds. Weights 19.7 GiB, all experts resident in VRAM (19.2 GiB on the card, 0.5 GiB RAM),
  21.5 GB of VRAM in all. The n-gram table is read from the SSD.
- **Speed:** a single short request decoded at 423 tok/s with the MTP drafter (131 of 175 draft tokens accepted).
  The Basalt doc gives 417 single-stream and 924 aggregate at 8 requests on an RTX 5090.
- **Format:** on kn8 `events` the strict run read only 38 to 41 of 100 rows (54 to 57 unsure, "qwen gave no
  reading"). Replaying one request showed why: the model answers with `"verdict": "correct"` in one reply and an
  invented `{"validation": [{"id", "valid": true}]}` object in another, instead of `right`/`wrong`/`unsure`.
  A mapping of `correct` to `right` did not fix it (54 still unread). Three requests each, one block, same prompt:

  | request | answer in the lab's format |
  |---|---|
  | `reasoning_effort: low` | 0 of 3 |
  | no effort field | 0 of 3 |
  | low, plus the format sentence repeated at the end of the user turn | 2 of 3 (9.4k tokens each: it thinks far longer) |
  | `reasoning_effort: off` | 3 of 3 (147 tokens) |

  I did not find why. Candidates are Basalt rendering the 28k-character system prompt with Qwen's own encoder
  (llama.cpp used the Jinja template and kept the format), or the NVFP4 rounding. I did not test either. The runs were
  stopped, so there are no NVFP4 scores. The strict partial is in `dev/qwen4_nvfp4_strict_partial`.

### Why the NVFP4 breaks the format: not found (2026-12-05)

What was ruled out and what was seen, all on kn8 `events`/`relations` requests at low effort:

- **Not the prompt layout.** Basalt's Qwen encoder and the GGUF's own Jinja template render the same text for the same
  messages: a first system turn "Reasoning effort is set to low." then the caller's system turn, then the user turn
  (checked on a short example, both give the same string up to the generation prefix).
- **The format sentence is early.** In the audit's 28,029-character system prompt it sits at character 971, then 27k
  characters of rules. The model's reasoning ends with "I will return an empty list of issues" and it answers
  `{"issues": []}` or `{"validation": [...]}`: formats that appear nowhere in the prompt. Its content also starts with a
  stray `</think>` in those replies (a reasoning-splitting quirk in Basalt, not checked further).
- **Moving the sentence helped one block and not the run.** On one events block, repeating the sentence at the end of
  the system prompt gave the right format 3 of 3 times (about 1.6k tokens), at the end of the user turn 3 of 3 (about
  9.4k tokens), at both ends 2 of 2. But the full run with the sentence added at the end of the system prompt still
  left 29 of 100 events rows and 47 of 59 relations rows unread, so it was stopped. No NVFP4 score was produced.
- **Not separated:** Basalt's engine, the NVFP4 rounding of this pack (Plaguekind, dense layers Q6_K/Q8_0, n-gram table
  Q8_0), or the long-context handling. The same prompt on llama.cpp Q4_K_M keeps the format (4 to 7 unsure rows of 464).
  Telling them apart needs the same weights in both engines, which I do not have.
- **Thinking off is the one setting that held the format** (3 of 3, 147 tokens), but that setting scored 86.9%
  on the llama.cpp Q4.

### Best 5090 setup, from the owner's pasted thread (r/LocalLLaMA, 2026-12-04) plus these runs

Reddit blocks the fetch tool, so this is read from the text the owner pasted, not from the live page. Comment
claims are the commenters' own, unverified.

- **Fastest on a 5090 is Basalt with the NVFP4 pack:** the doc's 417 tok/s single and 924 aggregate at 8; the
  thread has a 5080 (16 GB) on Basalt at 182 tok/s on a 198k prompt, 8,860 tok/s prefill, later 280 to 300 tok/s,
  and a 5090 user calling Basalt NVFP4 "crazy" (no numbers). Our one request gave 423.
- **Best llama.cpp 5090 report:** unsloth Q4 (UD-Q4_K_XL) at about 250 tok/s, 320k context fits (one comment).
  Our Q4_K_M with MTP gave 229 tok/s on one request.
- **Flags the thread agrees on:** `--spec-type draft-mtp --spec-draft-n-max 2` (3 was slower on prose, 1 was
  30% better on old P100s); `-ot per_layer_token_embd=CPU`; `--load-mode none` with `--lazy-mode off` was faster than
  mmap with lazy loading when the n-gram table fits RAM (109.7 against 98.5 tok/s on a 3090); mmap on a file
  bigger than RAM halved prefill; q8_0 KV cache is enough (the KV cache is light, about 17.5 GB for two 262k
  slots on f16).
- **Sampling and thinking:** temperature 1.0, top_p 0.95, top_k 20, min_p 0, presence 0 (every commenter). Use
  low effort. `high` thinks "forever" (7 of 20 Aider cases hit a 16k cap). The template rejects `medium`. Keep
  `max_tokens` well above the reasoning budget or you get empty replies; one comment saw hard coding tasks think
  13k to 29k tokens and wanted a 32k cap.
- **Quant:** a Q6 beat Q4 on a 26-task suite in one comment (22/26 against a Q4 that missed Rust and binary
  framing), but Q6 (51 GB) does not fit the 5090 without moving experts to RAM. UD-Q4_K_XL (24.7 GB plus the 11.5 GB
  table in RAM) is the largest that fits whole.
- **What I would run for the audit job:** llama.cpp, Q4 (K_XL or our K_M), the flags above with `--load-mode none`
  and the table in RAM, low effort, 8 lanes, and a 512-token thinking cap, which kept agreement at 91.6% in 2.8
  minutes on kn8. Basalt once its format problem is understood.

## Fourth round: `--load-mode none` with the n-gram table in RAM (2026-12-05)

The thread's advice, tested on the same Q4_K_M, 8 lanes, low effort, `-c 131072`: `--load-mode none --lazy-mode off`
instead of `--load-mode mmap --lazy-mode on`. The table is copied into RAM at load (RAM used 19 GB, VRAM 24.7 GB)
and the server was up in 38 seconds. The Q6 download was running on the same drive in both runs.

| run | agree | faults found (of 28) | right rows marked wrong | unsure | minutes | answer tokens |
|---|---:|---:|---:|---:|---:|---:|
| 8 lanes, mmap + lazy, low | 92.0% | 13 | 15 | 7 | 8.4 | 111k |
| 8 lanes, load-mode none, low | 89.9% | 14 | 28 | 5 | 5.5 | 102k |

- **About 35% faster** (5.5 minutes against 8.4), so the on-demand reads of the table from the NTFS drive were
  costing time, as the thread's commenters found. It is now faster than the 4-lane run (6.1) too.
- **Agreement moved the other way by 2 points** (13 more right rows marked wrong). Requests are at temperature 0
  in both runs, but the runs are not identical (the draft head and batching change the numbers a little), and
  `score.py` still reports no row fixed or broken with p 1.00, so I read this as run-to-run spread, not a cost of
  the setting. Not repeated.
- Needs the RAM: the table is 11.5 GB for Q4 and about 21 GB for Q6, against 30 GB in this machine.

## What this does and does not show

- **The same agreement, with two more faults found and three fewer right rows marked wrong, on one small
  sample.** `score.py` reports no row fixed or broken against the 27B (p 1.00), so there is no evidence of a
  difference in either direction. Both runs are on kn8 alone and the held-back samples were not run.
- It spent about half the answer tokens a request that the 27B did (334 against 715). Its 6 unsure verdicts
  against the 27B's 1 are a difference worth a look before relying on it.
- **Not tested:** Q6, NVFP4 on Basalt, 8 lanes, and the held-back samples (`H1`, `H2`). Against the lab's
  adoption rule this changes nothing until it is run on those.

## Reproduce

```
source ~/.cache/se-campaign/exp/review100/env.sh; export PYTHONPATH=$W:$W/franchise_kit/tools
export SCRIPTENGINE_LLM_BASE_URL=http://127.0.0.1:18081/v1 SCRIPTENGINE_LLM_MODEL=qwen4-35b-q4
$py franchise_kit/tools/qwen_lab/audit_lab.py run --variant names1 --sample DEVS --root $X/dev --name qwen4_35b_q6 --workers 4
$py franchise_kit/tools/qwen_lab/score.py --sample DEVS --root $X/dev --variants qwen4_35b_q6 names1
```

## Fifth round (2026-12-05): Basalt rebuilt, every pass against the 27B, and the Q6

**The format break was Basalt's, and a rebuild fixed it.** Our Basalt was built from `e0f33153` (2026-12-04 06:57);
upstream had since landed a run of `qwen4exp` fixes, among them `9c970028` (the sparse-attention indexer's commit
rotates the kept rows by the window's rotary offset: a long-prompt fault) and `ed511041`. Rebuilt at `a52b5798`
(`-DBASALT_MODELS=qwen4exp`, CUDA arch 120), same pack (SHA-256 `5b97ad6c…`, which is still the file on Hugging
Face): **0 unread rows of 464 on `DEVS`, where the old build left 54 to 57 of 100 events rows unread.** The prompt
wording was not changed. Two runs gave byte-identical scores (deterministic at temperature 0).

Basalt config now (`/mnt/PROJECTS/models/qwen4_nvfp4/basalt_config.json`): `engine: {ram-reserve-mib: 6144,
checkpoint-pool-mib: 1024, reasoning-effort: low}`, model `kv int8, max-context 65536, vision dynamic`. Without the
two RAM settings Basalt held 25 of the 30 GB of RAM (a Reddit user, thread 1yd158a, reported the same on 32 GB).
`reasoning-effort: low` makes a request with no effort field think like `low` (40 tokens on a probe; `high` 80).

What was compared, and how each maps onto the workflow:

- **final audit** (`audit_lab.py names1`, kn8 `DEVS`, 464 rows, 8 workers, low): the final-audit hand-over.
- **second reviewer** (`audit_lab.py names1`, kn8 `RVDEV`, 598 review rows laid out as audit packets): the
  review hand-over, the reader of rows already extracted. The 27B figure is the stored run, not re-run today.
- **first pass** (`tools/gold_bench.py guide:low --set blind`, 100 JJK windows, 71 gold events, hand-annotated):
  the extraction pass. `gold_bench.py` gained `--model` for this.
- **vision** (`qwen_lab/vision_bench.py`, mia S1E02, 41 sheets, 291 shots, 3 workers, low): the anime describe
  pass. Its truth is the store's final cast and settled speakers, **built from the 27B's own looks**, so the 27B
  is flattered there and two 27B runs already differ on about 7% of shots.

| pass | Basalt NVFP4 | 27B (ninfer) | llama.cpp UD-Q6_K |
|---|---|---|---|
| final audit, agree / faults found / false wrongs | 91.8% / 13 of 28 / 23, 3.3 min | 91.6% / 13 / 23, about 4 min | 90.7% / 14 / 25, 25.6 min |
| second reviewer, agree / faults found / false wrongs | 88.1% / **75 of 106** / 40, 6.1 min | 87.1% / 51 / 22, 11.4 min (stored) | not run |
| first pass, recall / precision / F1 | .831 / .915 / **.871**, 34 s | .817 / .857 / .837, 99 s | .746 / .910 / .820, 189 s |
| vision, cast exact / name F1 / speaker agrees with settled | .825 / .901 / .875, 318 s | .849 / .920 / .895, 279 s | not run |

- `score.py --ref names1`: neither Qwen4 run is separable from the 27B on the final audit (fixed/broken 18/17 for
  Basalt, p 1.00; 17/21 for Q6, p 0.63).
- **Second reviewer:** Basalt finds 24 more of Opus's faults and marks 18 more right rows wrong. It is a different
  trade-off, not a plain win.
- **First pass:** one more gold event found and 5 fewer extras on 71 events; small, on one blind set.
- **Vision:** the 27B leads by about 2 points against a truth it built; that is inside its own rerun spread. Not
  read by eye yet.
- **Q6:** it does not fit the card. The 29.2 GB of weights (MTP head built in) plus the KV pool needed
  `--n-cpu-moe 10`, and the second shard is the n-gram table at Q8_0 (21.76 GB, the size of unsloth's
  `engram/…Q8_0`), which cannot sit in RAM beside it in 30 GB, so it was memory-mapped from the NTFS drive. It ran
  at about 47 tokens/s a lane with 940 answer tokens a request, and lost both screens, so review and vision were
  not run on it. The timings overlapped the Parasyte crawl and a manga reorganisation on the same drives.
  unsloth also ships the table at IQ4_NL (11.5 GB) and Q5_1 (15.4 GB), which would fit in RAM: not tried.
- Q6 hashes: shard 1 `51a62faf…`, shard 2 `537fac73…`, both match the repo. mmproj-BF16 downloaded beside them.

**Verdict:** Basalt NVFP4 is the Qwen4 to use: as good as the 27B on the final audit, better on the first pass,
2 to 3 times faster, close on vision. On review it finds more faults and marks more right rows wrong.

## Sixth round (2026-12-06): Basalt at `6f472f6f`, and the DFlash 2 drafter

Upstream had moved 99 commits past `a52b5798`: DFlash 2 support for `qwen4exp`, new A3B kernels, `--reproducible`
and a revert of a prefill regression (`6f472f6f`). Rebuilt at `6f472f6f`, same flags, same config. Then the DFlash 2
drafter (`Qwen4-35B-A3B-Dflash2`, 790 MB safetensors) was added to the pack with
`tools/convert/convert.py --drafter <dir> --into <pack> --undo-dir /mnt/PROJECTS/models/qwen4_nvfp4/undo_dflash2`
(the undo folder must not exist yet; 17 sections, 46.16 GB after). With it in the pack it is the drafter Basalt
loads (`engine.log`: `dflash2: 1823.7 MiB on the device`); `--drafter mtp` would pick the pack's MTP head again.

The same four passes as the fifth round, 8 workers (vision 3), low effort:

| pass | fifth round (`a52b5798`, MTP) | `6f472f6f`, MTP | `6f472f6f`, DFlash 2 |
|---|---|---|---|
| final audit, kn8 `DEVS` | 91.8% / 13 of 28 / 23, 3.3 min | same rows, 3.4 min | same rows, 3.3 min |
| review, kn8 `RVDEV` | 88.1% / 75 of 106 / 40, 6.1 min | same rows, 6.0 min | same rows, 6.1 min |
| first pass, JJK blind | F1 .871, 34 s | .871, 25,268 tokens, 34 s | .871, 25,268 tokens, 34 s |
| vision, mia S1E02 | .825 / .901 / .875, 318 s | same, 149,564 tokens, 322 s | same, 149,564 tokens, **280 s** |

- `score.py` against the run before it: 0 fixed, 0 broken on both audit samples, at both steps. The drafter
  changes no verdict and no token count, as Basalt documents for greedy decoding.
- **Speed only moves where few requests run at once.** At 8 lanes the card is busy with the batch and drafting
  saves nothing (3.3 against 3.4 min, 6.1 against 6.0). At 3 lanes (vision) DFlash 2 is 13% faster. Drafts kept
  averaged 69% over the 296 requests of the audit passes (DFlash 2's own claim, 97%, is single-request
  structured output).
- DFlash 2 takes 1.8 GB of the card; the expert cache still placed 10,240 slots.
- **Kept: DFlash 2**, since it is never slower and nothing changed. `--roll-back` with the undo folder restores
  the pack without it.
