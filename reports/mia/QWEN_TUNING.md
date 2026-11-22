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

Two things follow. A request that sends no effort is not a request at low
effort: on the two longest windows the default thought for 5,085 tokens and
then ran out of budget at 8,192 without answering. And only the events pass
sends `reasoning_effort` itself; `abilities`, `relations` and `classify` do
not. So every pass goes through `reasoning_low_proxy.py` on `:18080`, which
sets it on each request, and the proxy and a direct `low` gave the same token
counts on all six windows.

This server build does not write the effort into its request log (the field is
absent, not "low"), so the log cannot confirm it; the token counts above are
the evidence.

## Running a pass

    LANES=8 KV=131072 franchise_kit/tools/serve_extract_27b.sh        # :18081
    python3 ~/ninfer-work/reasoning_low_proxy.py 18080 18081          # if not already up

    export SCRIPTENGINE_LLM_BACKEND=local
    export SCRIPTENGINE_LLM_BASE_URL=http://127.0.0.1:18080/v1
    export SCRIPTENGINE_LLM_MODEL=qwen3.8-27b-ninfer
    export SCRIPTENGINE_EVENTS_WINDOW_WORKERS=3
    python -m scriptengine.cli events-extract --series mia --scope all --workers 8

`--workers 8` pages with 3 windows each is 24 in flight. More than that only
lengthens the queue; fewer leaves lanes idle when a long page is the only one
left.
