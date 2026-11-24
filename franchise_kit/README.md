# Franchise kit: onboarding a new anime / fandom wiki to 100%

Everything needed to take a new franchise from "a wiki URL" to **a franchise brain**: every line understood, recallable and traceable, plus grounded reasoning over it (match-ups, hypotheticals, trajectories, with facts cited and assumptions labeled). It reuses the engine the earlier campaigns built. Distilled from JJK, CSM and Marvel/MCU (2026-09).

**Start with [`PLAYBOOK_V2.md`](PLAYBOOK_V2.md)** to run a series: the order `pipeline` runs, what each step costs, which savings were tested, and what to know about each of the thirteen wikis set up on 2026-11-23. `RUNBOOK_100.md` is what 100% means, who does what, the GPU modes and the gates.

## What's here

| file | what it is |
|---|---|
| `PLAYBOOK_V2.md` | **How to run a series** (2026-11-24): the order as `pipeline` runs it, the cost of each step on Made in Abyss, what was done the cheap way, ten further savings tested with their verdicts, the thirteen wikis' before-you-start lists |
| `RUNBOOK_100.md` | **The definition and the roles**: the 100% = brain definition, roles (owner / Claude architect / opencode worker), GPU resource modes, the phases in order (acquire → survey and declare → understand → verify → declare), gates, and the time-saving rules |
| `DECISION_one_engine.md` | The structural decision: one shared engine; every wiki difference declared in `series/<name>/overrides.yaml`; new shapes become generic mechanisms + override keys (defaults inert); no per-franchise code |
| `OVERRIDES_REFERENCE.md` | Every `overrides.yaml` key: the code that reads it, its purpose, an example |
| `overrides.template.yaml` | An annotated starting `overrides.yaml` for a new wiki |
| `PLAN_TEMPLATE.md` | The campaign-plan skeleton (`plan/<NAME>_100_PLAN.md`) |
| `LESSONS.md` | Traps already paid for: the symptom, how to detect it in minutes, the fix |
| `CAMPAIGN_TOOLS.md` | Which `tools/marvel/*` scripts to reuse (promote to `tools/franchise/` with `--series`) and which are Marvel-only |
| `prompts/WORKER_PROMPT.template.md` | The opencode worker prompt skeleton |
| `tools/survey_wiki.py` | **Structure survey** (model-free, read-only, seconds): types, where the narrative lives, missed headings, placement types, time-axis signals, reality/partition, disambiguation hazards, speed indexes. Writes `reports/<series>/SURVEY.md` + suggested overrides |
| `tools/suggest_declarations.py` | **Declarations proposed with their evidence**: how the wiki cites, templates holding dropped text (these ask the wiki), and from the store alone the quote, lyric, gallery and chronology sections, the chapter pages' fields and group pages. Writes `reports/<series>/SUGGESTED_DECLARATIONS.md` and, under a marker, `SURVEY_suggested_overrides.yaml` |
| `tools/closing_packets.py`, `tools/review_packets.py`, `workflows/` | packets for stronger readers (every event and relationship row for two readers; audit, fix, worked-out, narrative, screen), what comes back, and `brief`: what to start next and what it costs |
| `RUBRIC.template.md` | what counts as a right row, to copy to `series/<name>/RUBRIC.md` and fit to the wiki before the first reader step |
| `tools/oc_status.py` | The worker's state from opencode's own session records (WORKING / STOPPED + last message) |
| `tools/oc_send.sh` | Type a reply into the worker's TUI (idle-only), then verify delivery in opencode.db |

## Quick start (new franchise `<name>`)

```bash
cp franchise_kit/overrides.template.yaml series/<name>/overrides.yaml
python -m scriptengine.cli pipeline --series <name> --start-url <any wiki page>   # crawl to structure, then `survey`, which stops
# read reports/<name>/SURVEY.md and SURVEY_suggested_overrides.yaml, edit series/<name>/overrides.yaml
python -m scriptengine.cli pipeline --series <name> --from templates              # if a declaration changes the text; it stops at `survey` again
python -m scriptengine.cli pipeline --series <name>                               # carries on; stops wherever readers are needed
python -m scriptengine.cli pipeline --series <name> --plan                        # where it stands
```

The order, the hand-overs and the costs are `PLAYBOOK_V2.md` section 1.

The engine code itself lives in `scriptengine/` and is versioned in git. This folder holds the method, the templates and the architect's tools, not a copy of the engine.


