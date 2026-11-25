#!/bin/bash
# Rebuild the vLLM environment that serves Inkling 2 Mini (written 2026-11-25).
#
# Why it is pinned to the letter: the recipe on recipes.vllm.ai says "nightly".
# The CUDA 13.0 nightly (0.34.0) has no `Inkling2LoopForConditionalGeneration`,
# so vLLM falls back to Transformers' generic backend and dies on
# `Inkling2Processor._get_num_multimodal_tokens`. The CUDA 13.2 nightly named
# below has the model; it also needs Transformers from source (5.22.2 on PyPI
# does not know `inkling2_loop`). Nightly wheels are pruned, so the wheel is
# kept in $BACKUP as well and used first when it is there.
#
#   bash franchise_kit/tools/inkling_vllm/install.sh
#
# The venv MUST live on a Linux filesystem: /mnt/PROJECTS (NTFS) fails at
# `uv pip install` with "Invalid argument (os error 22)". The 19 GB checkpoint
# is fine there.
set -eu
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="${VENV:-$HOME/vllm-inkling/venv}"
BACKUP="${BACKUP:-/mnt/PROJECTS/AI/vllm-inkling/backup}"
MODEL_DIR="${MODEL_DIR:-/mnt/PROJECTS/AI/vllm-inkling/Inkling-2-Mini}"
WHEEL=vllm-0.34.1rc1.dev73+g38e4d7ac1-cp38-abi3-manylinux_2_28_x86_64.whl
WHEEL_URL="https://wheels.vllm.ai/38e4d7ac17878b8006a21af1e56cfcf6d4ecc316/vllm-0.34.1rc1.dev73%2Bg38e4d7ac1-cp38-abi3-manylinux_2_28_x86_64.whl"
TRANSFORMERS_SHA=fa9c04ea60c5e1d2ecc38064442973fa1ddccc72
CHECKPOINT_SHA=c9d028302cd0f035fdf8e7e91f089a4ce94d2195   # thinkingmachines/Inkling-2-Mini, 2026-11-24
export UV_LINK_MODE=copy UV_HTTP_TIMEOUT=900

mkdir -p "$(dirname "$VENV")"
[ -d "$VENV" ] || uv venv --python 3.12 "$VENV"
. "$VENV/bin/activate"
if [ -f "$BACKUP/$WHEEL" ]; then SRC="$BACKUP/$WHEEL"; else SRC="vllm @ $WHEEL_URL"; fi
uv pip install --no-cache "$SRC" \
  --extra-index-url https://wheels.vllm.ai/nightly/cu132 \
  --extra-index-url https://download.pytorch.org/whl/cu132 --index-strategy unsafe-best-match
uv pip install --no-cache "transformers @ git+https://github.com/huggingface/transformers@$TRANSFORMERS_SHA" huggingface_hub
[ -f "$MODEL_DIR/config.json" ] || hf download thinkingmachines/Inkling-2-Mini --revision "$CHECKPOINT_SHA" --local-dir "$MODEL_DIR"
python -c "import vllm,torch,transformers;print('vllm',vllm.__version__,'torch',torch.__version__,torch.version.cuda,'transformers',transformers.__version__)"
echo "exact versions of everything: $HERE/requirements.lock"
