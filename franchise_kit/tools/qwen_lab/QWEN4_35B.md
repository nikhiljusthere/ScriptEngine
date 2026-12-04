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
