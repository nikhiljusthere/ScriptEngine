#!/bin/bash
cd /home/goblin/ScriptEngine/.claude/worktrees/flawless-dataset-step-3-91beac
export SCRIPTENGINE_SERIES_ROOT=/tmp/claude-1000/-home-goblin-ScriptEngine--claude-worktrees-flawless-dataset-step-3-91beac/395e8de1-319a-4e6d-8982-2352f0342ab8/scratchpad/ink/series PYTHONPATH=/home/goblin/ScriptEngine/.claude/worktrees/flawless-dataset-step-3-91beac SCRIPTENGINE_LLM_BACKEND=local SCRIPTENGINE_LLM_BASE_URL=http://127.0.0.1:18081/v1 SCRIPTENGINE_LLM_MODEL=qwen3.8-27b-ninfer
/home/goblin/ScriptEngine/scriptengine/.venv/bin/python /tmp/claude-1000/-home-goblin-ScriptEngine--claude-worktrees-flawless-dataset-step-3-91beac/395e8de1-319a-4e6d-8982-2352f0342ab8/scratchpad/e7_agent.py "$1" "$2" > "$3" 2>&1
echo done >> "$3"
