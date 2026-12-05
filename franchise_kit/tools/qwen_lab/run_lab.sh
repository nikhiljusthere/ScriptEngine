#!/bin/bash
# usage: run_lab.sh <name> <sample> <root> <model> [extra-json]
. /home/goblin/.cache/se-campaign/exp/review100/env.sh
export SCRIPTENGINE_LLM_MODEL=$4
s=$(date +%s)
$py franchise_kit/tools/qwen_lab/audit_lab.py run --variant names1 --name $1 --sample $2 --root $3 --workers 8 --effort low ${5:+--extra "$5"}
echo "ELAPSED $(( $(date +%s)-s ))"
