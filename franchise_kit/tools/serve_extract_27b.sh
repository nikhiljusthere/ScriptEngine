#!/bin/bash
# Qwen 3.8 27B (ninfer, NVFP4) for extraction batches: many small one-shot calls.
#
#   LANES=8 KV=131072 franchise_kit/tools/serve_extract_27b.sh      (8 is the engine's maximum)
#
# Listens on :18081. `reasoning_low_proxy.py` on :18080 forwards to it and sets
# reasoning effort to low on every request, which is what the passes that send
# no `reasoning_effort` of their own (abilities, relations, classify) rely on:
# point SCRIPTENGINE_LLM_BASE_URL at :18080, not here.
#
# An extraction window is a few hundred characters behind a ~1.5k-token system
# prompt, so the 262k-context agent profile (3 lanes, one long session each) is
# the wrong shape: what a batch wants is lanes. Each lane costs GPU memory of its
# own on top of the shared KV pool, so LANES and KV trade against each other on
# a 32 GB card; the measured sweep is in reports/mia/QWEN_TUNING.md.
#
# --vision stays on by default (VISION=0 drops it and frees ~3 GiB): the shorts
# pipeline shares this server through :18080 and sends images. A server it finds
# already up is a server it uses, and without the vision tower its calls fail.
#
# --max-context caps ONE request (prompt + answer). The answer budget is 8,192
# tokens and the retry budget 20,480, so 32,768 clears both.
#
# --max-pending-requests: the server's default queue holds about as many
# requests as it has lanes and answers the next one 429 "inference request queue
# is full". The engine reads a 429 as a rate limit and stops the whole run, so
# the first MIA pilot (8 pages x 4 windows in flight on 8 lanes) died after 54
# answers with 129 rejections. A deep queue lets the client oversubscribe, which
# is what keeps every lane busy while one long page drains.
#
# Stop it with ~/ninfer-work/ninfer-stop.sh, which refuses while an
# `events-extract` is in flight.
set -u
NW=/home/goblin/ninfer-work
cd "$NW" || exit 1
mkdir -p logs
VISION_FLAG=()
[ "${VISION:-1}" = 1 ] && VISION_FLAG=(--vision)
HOSTKV_FLAG=()
[ "${HOSTKV:-0}" != 0 ] && HOSTKV_FLAG=(--host-kv-cache-mib "$HOSTKV")
exec ./ninfer/build/apps/ninfer-serve /mnt/PROJECTS/ninfer-transfer/models/qwen3_8_27b_nvfp4.ninfer \
  --host 0.0.0.0 --port "${PORT:-18081}" \
  --model-id qwen3.8-27b-ninfer \
  "${VISION_FLAG[@]}" \
  --max-context "${CTX:-32768}" \
  --kv-capacity "${KV:-131072}" \
  --max-concurrency "${LANES:-8}" \
  "${HOSTKV_FLAG[@]}" \
  --max-pending-requests "${PENDING:-512}" \
  --pending-timeout-ms 600000 \
  --default-max-tokens 20480 \
  --prefill-chunk 4096 \
  --kv-dtype int8 \
  --spec mtp --draft-tokens "${DRAFT:-3}" --lm-head-draft \
  --preserve-thinking \
  --cors \
  --log-stats-interval-ms 1000 \
  --request-log-jsonl "$NW/logs/requests.jsonl"
