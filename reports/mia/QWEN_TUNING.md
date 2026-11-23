# Qwen 3.8 27B for extraction: what was measured (2026-11-22)

Server: `ninfer-serve`, `qwen3_8_27b_nvfp4.ninfer`, RTX 5090 32 GB. Profile:
`franchise_kit/tools/serve_extract_27b.sh`. Client: the events pass, low
reasoning effort, answer budget 8,192 tokens, temperature 0.

Workload: Made in Abyss, `events-extract --scope all`: 6,604 windows, 1.50 M
characters, median window 154 characters, 95th percentile 637. Every request
carries the same ~1,230-token system prompt, so a request is about 1,300
prompt tokens and, at low effort, about 310 completion tokens (thinking
included).

## The number

| run | windows | wall | windows/s | completion tok/s | failures |
|---|---:|---:|---:|---:|---:|
| engine pilot, 45 pages, `--workers 8`, window workers 4 | 463 | 195 s | 2.37 | 936 | 0 |
| replay, 600 windows stratified by length, 24 in flight | 600 | 214 s | 2.81 | 874 | 0 |
| replay, same, `--draft-tokens 4` | 600 | 208 s | 2.89 | 905 | 0 |
| replay, same, `--host-kv-cache-mib 4096` | 600 | 222 s | 2.70 | 839 | 0 |

So the events pass over the whole wiki is **about 40 minutes** at low effort.
The engine pilot is slower than the replay because its last minute is one long
page draining on a few lanes; the replay has no tail.

## What moves it and what does not

- **Lanes: 8 is the engine's maximum.** `--max-concurrency` above 8 is refused
  at start-up (`must be in [1,8]`), so 12, 16 and 24 could not be measured and
  the memory left over at 8 lanes (3.6 GiB) buys nothing.
- **The request queue is the setting that matters.** By default the server
  holds about as many waiting requests as it has lanes and answers the next
  one 429. The engine reads a 429 as a rate limit and stops the run: the first
  pilot died after 54 answers with 129 rejections. `--max-pending-requests 512`
  lets the client keep 24 requests in flight on 8 lanes, which is what keeps
  every lane decoding (`running=8 waiting=16` for the whole run).
- **The shared system prompt is not reused.** Every request logs
  `reuse=full_reset cache=0`, with or without a host KV cache: prefix reuse
  follows one conversation, not one prefix across conversations. Prefill is
  ~1,300 tokens a request at 3,000 to 11,000 tok/s, so it costs a few tenths of
  a second against two to three seconds of decoding. Not worth chasing.
- **Draft length (MTP) 3 against 4: 2.81 against 2.89 windows/s**, inside the
  run-to-run difference (the host-KV run, which changes nothing that matters,
  came in at 2.70). Left at 3. Draft acceptance at 3 is 74%, 3.2 tokens a round.
- **Vision stays on.** It holds about 3 GiB the extraction does not need, but
  the shorts pipeline uses the same server through `:18080` and sends images;
  with 8 lanes as the ceiling, the memory would not turn into speed anyway.

## Reasoning effort

Checked on six windows from short to long, same prompt, completion tokens
(thinking + answer):

| effort | tokens per window | seconds (one at a time) |
|---|---|---|
| none | 6 to 204 | 0.1 to 0.9 |
| **low** | 153 to 707 | 0.7 to 3.0 |
| medium | 197 to 1,477 | 1.0 to 6.6 |
| not sent (server default) | 249 to 8,192 | 1.2 to 42 |
| high | rejected, HTTP 400 | |

A request that sends no effort is not a request at low effort: on the two
longest windows the default thought for 5,085 tokens and then ran out of
budget at 8,192 without answering.

Every pass now names its own effort in the request (`events`, `meaning`,
`claims`, `relations`, `anime-scenes`), so the model URL is the server itself,
`:18081`. The proxy on `:18080` that rewrote every request to low is no longer
in the path, and must not be: behind it a careful reading silently becomes a
second cheap one. `abilities` (the model pass) and `classify` still send no
effort and run at the server's depth.

## Accuracy: what the effort and the prompt buy (2026-11-22)

Speed was measured first and accuracy second, which was the wrong order: the
first full Made in Abyss run used the events pass's prompt at low effort, and
on gold that is recall .62, precision .66.

Scored with `tools/eval_extraction.py` on two JJK sets, run by
`tools/gold_bench.py`. **dev** is the 269 bake-off windows (173 gold events);
the annotation guideline's rulings were written while adjudicating them, so a
prompt built from the guideline is flattered there. **blind** is the 100
windows of `gold_v6_blind` (71 gold events), which no rule was written from.
Temperature 0. Completion tokens are for the whole set and include thinking.

| system prompt | effort | dev R / P / F1 | blind R / P / F1 | completion tokens, dev |
|---|---|---|---|---:|
| events pass (`events-2026-09-30.1`) | none | .688 / .510 / .586 | .606 / .407 / .487 | 26,691 |
| events pass | low | .624 / .655 / .639 | .690 / .725 / .707 | 183,809 |
| events pass | medium | .665 / .669 / .667 | | 252,326 |
| events pass | server default | .699 / .698 / .698 | | 764,192 |
| events + line classes in one answer | none | .676 / .488 / .567 | | 64,646 |
| events + line classes in one answer | low | .705 / .615 / .657 | | 400,005 |
| annotation guideline | none | .705 / .715 / .710 | | 15,496 |
| **annotation guideline** | **low** | **.902 / .851 / .876** | **.831 / .868 / .849** | 241,990 |

What this settles:

- **The prompt is the lever, not the effort.** The events pass's prompt gains
  six F1 points from low to the server's full depth for four times the
  tokens, and stops at .70. The guideline at low effort is at .85 on blind.
- **The stored "27B" baseline (.757 / .873 on dev) was the guideline, not
  depth.** It was produced by `tools/train/qwen_worker.py`, whose system
  prompt is the guideline, at the server's default depth and temperature 0.6.
  Reading it as "the events prompt, thought about harder" is what sent the
  first design of the second reading the wrong way.
- **One answer for classes and events is not worth it** with the short
  prompt: twice the tokens and lower precision. Untested with a long prompt.
- **A screen costs recall.** A cheap first reading that only decides whether a
  window holds anything, with the guideline on the windows it flags:

  | screen in front of guideline at low | dev R / P | blind R / P | windows re-read (blind) |
  |---|---|---|---:|
  | none (every window read) | .902 / .851 | .831 / .868 | 100 |
  | events prompt, thinking off | .873 / .853 | .761 / .870 | 42 |
  | events prompt, low | .867 / .860 | .803 / .887 | 34 |
  | either of the two | .896 / .853 | .803 / .877 | 46 |

  On blind the thinking-off screen let go of 5 of the 32 windows the guideline
  finds events in. So the pipeline reads every window with the guideline, and
  the screen stays as an option (`--screen-effort none`) for a corpus where an
  18,000-character prompt on every window is too much. These rows are computed
  from real runs of each leg by `tools/gold_two_stage.py`, not run end to end.

The gold is Jujutsu Kaisen's. None of this is a measurement of Made in Abyss;
there the evidence is the row audit of the stored events
(`reports/mia/audits/`).

### The other passes

- **Line classes (`meaning`) stay at low effort.** With thinking off, on the
  dev windows, 22% of 1,030 lines changed class against the low-effort answer
  (most often a state or trait called an event) and 36 lines got no answer.
- **Vision (`anime-scenes`) stays at low effort.** Three sheets of an episode
  no prompt was tuned on (S2E03, 23 shots), read by eye: no wrong name and no
  invented detail at low effort; with thinking off, a quarter of the tokens,
  two lines given to the wrong speaker, sweat read as a tear and a red object
  as blood. `reports/mia/vision_probe/byeye.md`.
- **Relationships:** see the audit; the first run (low effort, the model
  turning each relation to the page's side) was 39 of 60 right.

## Running a pass

    LANES=8 KV=131072 franchise_kit/tools/serve_extract_27b.sh        # :18081

    export SCRIPTENGINE_LLM_BACKEND=local
    export SCRIPTENGINE_LLM_BASE_URL=http://127.0.0.1:18081/v1        # the server itself
    export SCRIPTENGINE_LLM_MODEL=qwen3.8-27b-ninfer
    export SCRIPTENGINE_EVENTS_WINDOW_WORKERS=3
    python -m scriptengine.cli events-extract --series mia --scope all --workers 8 --read-effort low

or the whole reading step: `python -m scriptengine.cli pipeline --series mia --from read`.

`--workers 8` pages with 3 windows each is 24 in flight. More than that only
lengthens the queue; fewer leaves lanes idle when a long page is the only one
left.

**One model job at a time.** The server decodes about 1,000 tokens a second
in total however many clients ask. Five jobs at once (a benchmark, two
relation runs, the line classes and the vision pass) left each request
waiting 20 to 40 seconds in the queue, and a run that takes ten minutes alone
had stored nothing after twenty-three. The vision pass in particular holds a
lane for most of a minute per sheet.

## Checking stored rows (`read-check`), 2026-11-23

Rows with a known answer: 240 claims with a planted fault (sides swapped, or
a wrong name as subject or object) beside 360 untouched; 200 line classes
changed to a wrong class beside 300 untouched and the 103 audited lines.
One reading of each row with its whole section in view.

| layer | effort | planted faults caught | right rows changed | run time (300 rows) |
|---|---|---|---|---|
| claims | default | 113 of 119 | 16 of 180 | 7.5 min |
| claims | low | 120 of 120 | 22 of 179 | 5.5 min, sharing the model |
| claims | none | 119 of 120 | 30 of 179 | 42 s |
| line classes | default | 93 of 108 | 26 of 194 | 7.5 min |
| line classes | low | 93 of 109 | 25 of 194 | 8.5 min, sharing the model |

Planted faults are cruder than real ones, so the catch rates are an upper
bound; the comparison between efforts is the finding. Depth bought nothing.

The full run at default depth, two opposed readings of every row: 17.5 hours
of a saturated server, 69.7 million tokens decoded (about 1,100 a row a
reading; the extraction had cost about 270 a claim). The two readings gave
the same verdict on 95.5% of 13,605 claims.

Against the two Claude readers' verdicts on events and relations the same
reader, at default depth, agreed on about 90% of rows they kept and would
have kept 44% of the events they removed. It is not their equal on the
events rubric, and its verdicts were not applied there.

