#!/bin/bash
# Qwen 3.6 35B-A3B for the lab's audit requests: no vision, LANES lanes (the agent profile, serve_35b_vision.sh, has 2).
#
#   systemd-run --user --unit se-qwen35 --setenv=PATH="$PATH" --setenv=LANES=8 --setenv=THINK=512 \
#       /usr/bin/bash <whole path>/franchise_kit/tools/qwen_lab/serve_35b_lab.sh
#
# Listens on :18081, model id qwen3.6-35b-a3b-ninfer. 8 lanes at this context use 24 GB. Send `presence_penalty: 0`
# with each request (`audit_lab.py --extra`): the model's own default is 1.5 and the 27B's is 0.
# THINK caps the model's thinking at that many tokens for every request. This build ignores `reasoning_effort`
# (low and no field give the same 1,575 tokens, 1,550 of them thinking; measured 2026-12-02) and a `thinking_budget`
# field in the request, so a cap near the 27B's low effort has to be set here. (The binary's messages name a
# `thinking.budget_tokens` field of at least 1,024; not tried.) THINK=512 cut the thinking on 99% of audit requests.
cd /home/goblin/ninfer-work
THINK_FLAG=()
[ -n "${THINK:-}" ] && THINK_FLAG=(--default-thinking-budget "$THINK")
exec ./ninfer/build35/apps/ninfer-serve /mnt/PROJECTS/ninfer-transfer/models/qwen3_6_35b_a3b.ninfer \
  --host 127.0.0.1 --port 18081 --model-id qwen3.6-35b-a3b-ninfer \
  --max-context ${CTX:-24576} --kv-capacity ${KV:-65536} --max-concurrency ${LANES:-4} \
  --max-pending-requests 512 --pending-timeout-ms 600000 --default-max-tokens 12288 --prefill-chunk 4096 \
  "${THINK_FLAG[@]}" \
  --kv-dtype int8 --spec mtp --draft-tokens 3 --lm-head-draft --preserve-thinking --cors \
  --log-stats-interval-ms 5000 --request-log-jsonl /home/goblin/ninfer-work/logs/requests_35b_lab.jsonl
