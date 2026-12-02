#!/bin/bash
# Round 2 precision ablation: Qwen 3.8 27B FP8 (official checkpoint) through vLLM on :18081, text only.
#
#   systemd-run --user --unit=se-fp8-lab bash franchise_kit/tools/qwen_lab/serve_fp8_lab.sh
#
# The weights the text model uses are about 27.4 GiB of the card's 31.8, so: no vision tower (mm limits 0),
# a short context (an audit request is ~10k tokens plus a low-effort answer), few sequences, and an fp8 KV
# cache (only 16 of the 64 layers keep one). ninfer's 27B runs int8 KV with MTP drafting; vLLM here runs fp8 KV
# without drafting: recorded in RESULTS.md, not matched. Caches go to /mnt/PROJECTS (root is nearly full).
set -eu
VENV="${VENV:-$HOME/vllm-inkling/venv}"
MODEL_DIR="${MODEL_DIR:-/mnt/PROJECTS/models/qwen38_27b_fp8}"
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True HF_HUB_OFFLINE=1 VLLM_CACHE_ROOT=/mnt/PROJECTS/models/.vllm_cache XDG_CACHE_HOME=/mnt/PROJECTS/models/.cache
. "$VENV/bin/activate"
exec vllm serve "$MODEL_DIR" --served-model-name qwen3.8-27b-ninfer \
  --host 127.0.0.1 --port "${PORT:-18081}" \
  --max-model-len "${CTX:-20480}" --max-num-seqs "${SEQS:-4}" \
  --kv-cache-memory "${KVMEM:-1450000000}" --kv-cache-dtype fp8 \
  --language-model-only \
  --reasoning-parser qwen3 \
  --generation-config vllm \
  --enforce-eager \
  --enable-log-requests
