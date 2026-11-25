#!/bin/bash
# Inkling 2 Mini (NVFP4, looped MoE, 3.5B active) for extraction batches, on vLLM.
#
#   franchise_kit/tools/inkling_vllm/serve_extract_inkling.sh        listens on :18081 like serve_extract_27b.sh,
#                                                                    so reasoning_low_proxy.py on :18080 and every
#                                                                    SCRIPTENGINE_LLM_BASE_URL in the kit work unchanged.
#
# Measured 2026-11-25 on the 5090 (see franchise_kit/tools/inkling_vllm/README.md): 32 sequences at fp8 KV
# gave 4.2 requests/s on events-sized prompts; fp8 KV matched bf16 KV on the known-answer check.
#   SEQS      requests decoded at once (default 32)
#   CTX       one request's prompt + answer (default 32768; the KV pool is ~51k tokens at fp8, so a
#             long request costs the others their room)
#   KVDTYPE   fp8 (default) or auto (bf16)
# Speculation depth is fixed at 7 by the checkpoint ("Inkling2 DSpark requires num_speculative_tokens = 7"); turning
# speculation off halves the speed. --gpu-memory-utilization 0.95 leaves ~1.5 GiB: the card is the model's alone,
# so stop the :8000 API and any other GPU job first (CLAUDE.md "the extraction model owns the GPU").
set -eu
VENV="${VENV:-$HOME/vllm-inkling/venv}"
MODEL_DIR="${MODEL_DIR:-/mnt/PROJECTS/AI/vllm-inkling/Inkling-2-Mini}"
[ -f "$MODEL_DIR/config.json" ] || { echo "no checkpoint at $MODEL_DIR: run install.sh" >&2; exit 1; }
. "$VENV/bin/activate"
export HF_HUB_OFFLINE=1
exec vllm serve "$MODEL_DIR" --served-model-name "${MODEL_ID:-inkling}" \
  --host 0.0.0.0 --port "${PORT:-18081}" \
  --tensor-parallel-size 1 --reasoning-parser inkling \
  --max-model-len "${CTX:-32768}" --max-num-seqs "${SEQS:-32}" \
  --gpu-memory-utilization "${UTIL:-0.95}" --kv-cache-dtype "${KVDTYPE:-fp8}" \
  --reasoning-config '{"reasoning_parser":"inkling","reasoning_start_str":"<|content_thinking|>","reasoning_end_str":"<|end_message|><|message_model|><|content_text|>"}' \
  --speculative-config '{"method":"dspark","num_speculative_tokens":7,"draft_sample_method":"probabilistic"}'
