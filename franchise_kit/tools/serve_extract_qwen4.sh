#!/bin/bash
# Qwen4-35B-A3B NVFP4 on Basalt for extraction and reading passes, on :18081 like the 27B
# (measured 2026-12-05, franchise_kit/tools/qwen_lab/QWEN4_35B.md, PLAYBOOK_V2 section 10).
#
#   setsid nohup bash franchise_kit/tools/serve_extract_qwen4.sh > /tmp/qwen4.log 2>&1 < /dev/null &
#   LLM=1 LLM_MODEL=qwen4-nvfp4 SE_COPY="<id>" tools/mia/se -m scriptengine.cli pipeline --series <id>
#
# The pack carries the DFlash 2 drafter (added 2026-12-06 with convert.py --drafter; same verdicts,
# 13% faster at 3 lanes). Needs Basalt at a52b5798 or later: the build from 2026-12-04 (e0f33153) broke the
# answer format on long prompts (54 of 100 audit rows unread); upstream's qwen4exp
# fixes of 2026-12-04/05 cured it with the same pack.
# The config sets reasoning-effort low for requests that name none (there is no
# :18080 proxy in front of Basalt), ram-reserve-mib 6144 and checkpoint-pool-mib 1024
# (without them Basalt held 25 of the 30 GB of RAM), and vision dynamic.
BASALT="${BASALT:-/mnt/PROJECTS/basalt-src}"
CONFIG="${CONFIG:-/mnt/PROJECTS/models/qwen4_nvfp4/basalt_config.json}"
# Basalt's server needs the pinned requirements (regex, ...): a venv on the home disk.
export PATH="$HOME/.cache/basalt-venv/bin:$PATH"
cd "$BASALT" && exec bin/basalt serve --config "$CONFIG"
