# Prompt: make the local Qwen 3.8 27B review every row correctly

Written 2026-12-01 for a fresh session (Claude Code or pi). Paste everything below the line.

---

You are taking over one question in the ScriptEngine thirteen-wiki campaign. The question: how can the local
**Qwen 3.8 27B** (ninfer, NVFP4, on the one RTX 5090) review a wiki's stored rows so that its verdicts are
**100% correct**? Today it is near 90%. Work in the worktree
`/home/goblin/ScriptEngine/.claude/worktrees/flawless-dataset-step-3-91beac` (branch `claude/v2-workflow-82be79`).
Before you change anything, read `CLAUDE.md`, `franchise_kit/PLAYBOOK_V2.md` and `plan/THIRTEEN_CAMPAIGN.md`
(the log, newest at the bottom).

## What "review" means here

The PLAYBOOK pipeline stops at hand-overs where a reader rules on rows a model wrote:
- **review**: each events or relations packet row is kept, corrected or removed;
- **readers**: the check step's proposals go into `series/<s>/ledger.jsonl`;
- **first audit and final audit**: a blind sample across claims, events, line classes (meaning), relations,
  states and flashbacks, each row marked right, wrong or unsure.

Since 2026-11-26 the owner has ruled that every one of these is read by Qwen ("everything we work on for now will
use qwen, don't queue any opus reviewers for later"). The tools that do it:
- `franchise_kit/tools/qwen_review.py`: reads under K, then R, then J on splits, then `review_packets.py collect`.
- `franchise_kit/tools/qwen_audit.py`: runs `blind_audit.js`'s own task text with the guideline and RUBRIC.md
  inlined, 10 rows a request, and writes `<packet>.out.json`; then `closing_packets.py score`.
- `~/.cache/se-campaign/qwen_readers.sh` and `qwen_finish.sh`: chain the pipeline and these hand-overs for a wiki.

The source material is all on disk for every wiki. Everything an anime depends on is there too:
- the Fandom pages: `series/<s>/wikitext`, `rendered`, `facts.db`, including the alias table;
- the manga pages, where imported;
- the anime, where imported.

A reviewer that rules wrong is not missing information. It is reading what it has badly.

## Progress so far

**Wikis.** Their final audits:
- **Read by Opus** (the last ones before the Qwen-only rule): glt, cotn, tengoku, zom100, vagabond and kn8.
- **Read by Qwen**: gachiakuta and hnk.

Where the rest stand:
- dorohedoro was in its final audit;
- jigoku and berserk2 were reading;
- sakamoto and dandadan were past their survey.

All work was stopped on 2026-11-28 at the owner's word. The server now runs the 200k profile with low thinking:
unit `se-qwen200k` on :18081, and `se-qwenproxy` (`reasoning_low_proxy.py`) on :18080. Point clients at :18080.
The campaign ran at 64k context with 8 lanes (`se-qwen`, `franchise_kit/tools/serve_extract_27b.sh`). See the log
for how to resume.

**Scores.** "Model" and "reader" are the two claims scores.

| wiki | audit | claims (model / reader) | events | line classes | relations |
|---|---|---:|---:|---:|---:|
| glt | final, Opus | 98.9 | 100 | 97.3 | 100 |
| cotn | final, Opus | 96.1 | 98.7 | 93.3 | 99.4 |
| tengoku | final, Opus | 91.7 | 97.0 | 94.3 | 97.4 |
| zom100 | final, Opus | 94.4 | 99.6 | 93.7 | 95.3 |
| vagabond | final, Opus | 95.6 | 97.3 | 92.7 | not scored |
| kn8 | final, Opus | 90.6 | 100 | 89.0 | 93.2 |
| dorohedoro | first, Qwen | 87.2 | 90.2 | 86.6 | 90.7 |
| gachiakuta | final, Qwen | 87.2 / 88.3 | 91.6 | 94.0 | 90.0 |
| hnk | final, Qwen | 89.4 / 92.5 | 88.5 | 87.8 | 85.9 |

**How good Qwen is as a reviewer, measured against Opus on kn8.**
- **Final audit.** 1,067 rows with Opus answers: `series/kn8/packets/final-audit/*.out.json`.
  - Qwen agrees with Opus on 90.4%.
  - Opus marks 68 rows wrong and Qwen 87. Both mark the same 29. So Qwen finds 43% of the faults Opus finds, and
    its score lands near Opus's level for a different set of faults.
- **Review.** Opus rulings are in `reports/kn8/review/`.
  - Events: 432 of 516 final rulings agree.
  - Relations: 59 of 82 agree.
  - Qwen keeps 46 of the 85 rows Opus removed.
  - It misses the purpose and hedge rules of `RUBRIC.md`.
  - It "corrects" a right name to a wrong one: Leno to Reno.
- **Stability.** The same prompt asked twice gives the same verdict on 101 of 102 rows. Verdicts are stable and
  move only when the prompt moves.
- **False wrongs on names.** Qwen marks a row wrong when it gives the page name and the passage uses another of
  the wiki's names for that page. Examples on hnk: Kongo / "Sensei", Phosphophyllite / "Phos",
  Aechmea / "Yama", Diamond / "Dia".
  - A first fix, the `Names` note in `qwen_audit.py` (not committed), adds the alias table's matches to each
    request.
  - On hnk's events packets it turned 11, 13 and 3 false wrongs right. It also moved 4 right rows to wrong.
  - On kn8 events_1 to 2 against Opus: agreement went from 185 of 200 to 188 of 200, and Qwen-only wrongs from
    12 to 10.
  - The full kn8 run was cut off. Partial output is in `~/.cache/se-campaign/exp/kn8_names/`, compared by
    `~/.cache/se-campaign/exp/qaudit_compare.py <opus dir> <qwen dir>`.
- **A rule not yet settled.** On hnk the audit contradicts itself on whether shattering is death.
- **Cost.** Every pass runs at low effort. The server was saturated at about 1,160 tokens/s with 8 lanes. A
  thinking cap saves little: 15% at 2,048 tokens.

**Other models, already measured.** See `franchise_kit/tools/inkling_vllm/RESULTS.md`.
- **Inkling 2 Mini** (NVFP4, vLLM, 19 GB) runs every pass 1.5 to 6 times faster, but is less accurate on most
  of them:
  - relations recall .77 against .97;
  - claims .55 against .82;
  - read-check agrees with stored verdicts 81% against 91%.
  - Its precision on known event and relation rows is a little higher. On worked-out names it is mixed: it finds
    more of the readers' corrections, but overrides more right names.
- **Qwen 3.6 35B-A3B** (`/mnt/PROJECTS/ninfer-transfer/models/qwen3_6_35b_a3b.ninfer`, 22.8 GB, served by
  `~/ninfer-work/serve_35b_vision.sh`) was the frozen event drafter in October: dev F1 .943, blind .812.
- Neither has been tried as a second reader beside the 27B.

**Truth sets to measure against.** Never score an idea on the rows it was built from.
- kn8's Opus final and first audits: `series/kn8/packets/{final-audit,first-audit}`.
- kn8's Opus review rulings: `reports/kn8/review/`.
- The final audits Opus read for glt, cotn, tengoku, zom100 and vagabond: `series/<s>/packets/final-audit`.
- Made in Abyss's reader rulings and blind audits: `series/mia/ledger.jsonl`, `reports/mia/audits/`.

## Your task

1. **Come up with 5 to 8 different ideas** for making Qwen 27B's review verdicts correct. Then test each one on
   known answers:
   - Hold back a sample no idea was tuned on.
   - Report agreement with the truth, how many faults it still finds, and how many right rows it now calls wrong.
   - Adopt an idea only when it loses nothing on known rows (the PLAYBOOK rule). Give each idea its own measured
     line in a results file.
2. **Separately, test pairings:** Inkling 2 Mini with Qwen 27B, and Qwen 3.6 35B-A3B with Qwen 27B. The question
   is whether a second model makes the 27B's review better than the 27B alone, at the same truth and on the same
   held-back sample.
   - Only one model fits on the card at a time (27B 18.3 GB file + KV, Inkling 19 GB, 35B-A3B 22.8 GB), so run
     the passes in sequence with one model loaded.
   - Report time and quality for each pairing.

## Rules that hold while you work

- **Qwen only for the campaign's reading.** Opus or Claude never stands in as the reviewer. Claude may run
  experiments and measure.
- **One model on the GPU.** No `:8000` beside a Qwen batch, and no model work on CPU.
- **Killing processes.** Kill by exact PID or unit name, never `pgrep -f`.
- **No series names in a `.py` file.** Per-wiki facts go in `series/<s>/overrides.yaml` or `RUBRIC.md`.
- **Always set `SCRIPTENGINE_SERIES_ROOT=/home/goblin/ScriptEngine/series`.** Without it the tests create empty
  stores in the worktree.
- **Commits.** Commit to this branch. Push only on the owner's word, and only to `v2`, never origin.
- **Honest measurement.** A dev number is not a blind number (the drafter fell from .943 to .812). Show a progress
  meter with a time estimate on every wait. Log each result in `plan/THIRTEEN_CAMPAIGN.md`.
- **JJK is the baseline.** If an engine file changes, the four gates are owed: pytest, `eval`, `span-recall` and
  `canon-run`.
