# Traps already paid for (Marvel/MCU 2026-09-25..28, plus JJK/CSM/OPM)

Each row: the symptom as it first appeared, how to detect it in minutes, and the fix. Most are caught by `tools/survey_wiki.py` before any GPU time is spent.

## Structure and typing

| trap | detect | fix |
|---|---|---|
| Infobox named something other than "Infobox" (`Character`, `Marvel Database:Character Template`) → pages typed `unknown`, zero facts | survey S1 `unknown` share; `audit` | `type_aliases` (template-name colon folding landed in A1c) |
| Main articles typed `list` (MCU `Infobox List`: Daredevil 72,901 words, Iron Man, Thanos) | survey S1 "large pages typed list/hub" | `type_aliases`; re-index |
| Slash-titled pages read as subpages (Marvel comic crossovers `Avengers/Defenders War Vol 1 1` → junk types) | survey S1 "junk page-type ids" | generic separator rule (declarable); re-index |
| Tabber wrapper hides the real infobox (OPM `parent_tab` → Saitama, Garou "unknown") | playbook §1 | `semantic_types` / category fallback |
| A type folded to `event`/`media` can never be a roster member | playbook §1 (`NEVER_MEMBERS`) | `semantic_types` |

## Setting up a wiki (thirteen wikis, 2026-11-23)

| trap | detect | fix |
|---|---|---|
| Default skip list drops "Stubs" / "Gallery" / "Browse" categories as if empty | crawl `SKIP WARNING`; manifest `skipped` | `skip_patterns: []` from the template |
| First crawl of a new id ran with no overrides (the wrapper copied only into an existing store) | pages missing that the overrides should keep | `tools/mia/se` makes the store dir; `pipeline` refuses to crawl without an `overrides.yaml` |
| Page with an infobox but no words dropped as "no content" before it could be typed | `no content` in the manifest on chapter-like pages | `keep_infobox_only_pages: true` |
| Navigation boxes counted as missing article text (Gachiakuta 77.8%, Zom 100 78.6%) | many misses containing " • " | `render_diff` reads bullet link-rows and blocks repeated on 3% of pages as navigation (now 98.5% / 99.0%) |
| Template written text absent (`{{HD}}` the series title, `{{Volume}}` boxes, `{{Translation}}`, per-character `{{X/Abilities}}`) | `render_diff` altered/missing grouped by page | `suggest_declarations.py` credits the template whose expansion holds the sentence; declare `template_inline` |
| Infobox that writes the page's own first line | every page of a type misses its first paragraph | `render_fill`, never `template_inline` (it would drop the facts) |
| Citation grammar read from usage | the wiki documents it in `Template:Ref` | read the template; `suggest_declarations.py` prints it beside the shapes |
| Audit fails on parameters that locate nothing | `citation parameters understood` < 0.99 with `text`/`external` | `citation_ignored_params` |

## Where the text lives (understanding)

| trap | detect | fix |
|---|---|---|
| Story in **infobox fact values**, not sections (Marvel `history` 127k rows, `synopsis1..N`, `solicit`, `powers`…) → a sections-only extractor reads ~5% | survey S2 | `events.narrative_fact_keys`: every long prose key |
| Heading allow-list (`History`/`Synopsis`/"… arc") misses story-named sub-sections (MCU `Biography` → "Battle of Sokovia"): 90% of MCU prose unread | survey S3 | heading-agnostic prose scope + an explicit, counted furniture list |
| Word floors hide real sentences (a 20-word floor hid 21,010 MCU + 3,497 Marvel sentences) | compare against `span_recall.sentences(min_words=6)` | prose test = "contains ≥1 panel-eligible sentence" (the D3 denominator) |
| "≥2 characters" filter silently drops single-entity sections (MCU 2,333) | dry-run per-class counts | route them; they yield standing-state rows or a counted reason |
| Rejections logged at INFO → "0 events" ambiguous (Civil War II, Spider-Verse …) | per-reason counters in the report | count every drop by reason; account every zero-row page |

## Entities, placement, time

| trap | detect | fix |
|---|---|---|
| Bare names resolve to **disambiguation hubs** or wrong-reality variants (Marvel: 48% of event rows; Conan → Earth-16356) | survey S7; SQL on stored rows | reality-aware resolver (disambiguation `main_articleN` + page partition; ambiguous = counted class) |
| Section rows written with the section title in `passage` (not `''`) are dropped as unverified by the rebuild remap (MCU pilot, all 231 rows at risk) | SQL `select passage, count(*) from events group by 1` after any pilot; a survives-`--force` test | writer and remap share one passage vocabulary (`''` / `lead` / `fact:<key>`) |
| Variant subpages and hubs inflate candidate sets (MCU `Thanos` → `Hub:Thanos \| Thanos/Earth-838 \| …`): ~27% of pilot rows ambiguous | per-row candidate lists on pilot rows | exact title wins; variant subpages only via link/context; hubs and disambiguation never participants |
| Placement types named differently (MCU `conflict`, `war`; Marvel `story_arc`) → placement set too small | survey S4 | `events.placement_types` |
| Manga-shaped time axis (arc chain / `arc` / `chapters`) orders nothing (Marvel 20/1,149, MCU 0/6,053 on the axis) | survey S5; `sum(temporal)` | `events.axis` (date / chain / order / partition), re-derive on stored rows |
| Two orders for the same thing (Marvel on-sale `releasedate` vs cover `month/year`) | survey S5 samples | the council picks; never guess |
| `previous`/`next` chains cross types (MCU conflict → event) | chain walk measurement | treat the wiki's placement types as one axis |

## Extraction runs

| trap | detect | fix |
|---|---|---|
| A reasoning model burns the 8,192-token answer budget ("never answered" / truncated JSON) | run report `failed` | retry failed pages at `SCRIPTENGINE_ANSWER_TOKENS=20480`; name any still failing |
| A duplicate extraction on the same pages (a worker ad-hoc run plus its own chain) | `pgrep -af events-extract` | one `events-extract` per series; the watcher reports every new process |
| The extraction LLM env silently defaults to LM-Studio `:1234` | `get_settings()` printout | always export `SCRIPTENGINE_LLM_*` → `:18080` |
| A worker's long uncommitted turn ends mid-reasoning | worker session idle with a dirty tree | commit checkpoints per sub-task |
| Extraction before declaration → re-resolve / re-derive later | — | declare everything in Phase S first |

## Retrieval speed and the D3 sweep

| trap | detect | fix |
|---|---|---|
| "GPU-bound" sweep is ~100% SQLite (Marvel 8.9 s/probe) | per-statement SQL timing of one `/context` | NOCASE indexes, `CROSS JOIN` plan pin, a hop-1 fast path, store memos; prove byte-identity |
| 12 uvicorn workers OOM (reranker ~4 GB each) | `nvidia-smi` | 6 CUDA workers for qa; a model-free stack for narrative/roster |
| Two supervisors race on the tier-0 temp file | rc=1 FileNotFoundError | per-process temp names (fixed `1677c994`) |
| Sweeping a build that extraction will change | — | D3 only on the final build; re-probe diff after any change |
| Probes/s vs s/probe confusion in reports | — | always s/probe plus the speed-up factor |

## Operations

| trap | detect | fix |
|---|---|---|
| `index` re-extraction is single-threaded: Marvel's 236k pages take ~35 min on 1 of 32 cores while the GPU idles | `uptime` load ≈ 1, `nvidia-smi` ≈ 1% | overlap: run the other series' GPU steps (dry-run, pilot) during one series' CPU re-index; parallelize re-extraction across cores (byte-identical proof), as page-sweep sharding already does |
| A worker ends its turn "waiting for a completion notification" (opencode sends none) and idles | session `idle` + a background job still running | the architect's watcher is the wake-up: wait on the job PID, then resume the worker with the next steps |
| `pkill -f <pattern>` kills your own shell (the pattern is in its argv) | exit 144 | kill by PID from `ss -ltnp` / `/proc` |
| `setsid … & echo $!` records the wrapper, not the server | `kill` says no such process | read the listener PID from `ss -ltnp` |
| `FORCE_COLOR=3` in the shell breaks a pytest that asserts on plain text | `test_page_gen` ANSI failure | `env -u FORCE_COLOR` for gates |
| `canon-run` refuses a `:8000` older than the source | "restart it" message | restart `:8000` after edits, before gates |
| A date-dependent test (`blind_panel`: `date.today()`) | fails the day after sealing | pin dates in tests |
| Typing into opencode with `xdotool type --window` is silently ignored | the message is not in `session_message` | activate the window, then type without `--window`, only when idle; verify in the DB |
| `eval` with `:8000` up silently drops dense retrieval: embedded Qdrant is an exclusive lock, and `VectorStore.exists()` swallows the lock error and returns False, so the in-process retriever runs lexical-only (JJK eval 31/31 → 29/31, the Nanami questions, 2026-09-29) | eval reds that retrieve unrelated pages; `QdrantClient(path=…)` raises "already accessed" | run `eval` with `:8000` stopped; span-recall probe and canon-run with it up. Never co-run an in-process retriever with the server on one series |
| A wait loop `pgrep -f "pytest tests/"` inside `bash -c` matches its own command line and never ends (the worker idled 15 min after pytest finished) | load ≈ 0 while a "waiting" loop runs | `pgrep -f '[p]ytest tests/'`, or wait on the PID |
| A worker ran `eval` with `SCRIPTENGINE_DEVICE=cpu` under GPU pressure (2026-09-29) | `pgrep -af DEVICE=cpu` | GPU-only: batch by mode, unload Qwen for the gates instead |
| Extraction chunk-and-wait (`pool.map` over `workers × 4` pages) idles every slot behind the slowest page | Qwen request log: slots idle while a page runs | a sliding window: refill a slot as soon as a page finishes |

## Checking what a model wrote (Made in Abyss, 2026-11-23)

Full account and tables: `docs/PIPELINE.md`, "Checking what was read, and what it should cost".

| trap | detect | fix |
|---|---|---|
| A checking pass run at default depth because the instruction said so: 17.5 h, 69.7M tokens, for 163 corrected claims and 493 corrected lines | compare efforts on 300 rows with known answers (planted faults beside untouched rows) BEFORE the run | thinking off caught 119 of 120 in 42 s; default depth 113 of 119 in 7.5 min. Screen with `--effort none`, read again at low |
| Every row read twice with opposed tasks | the two verdicts agreed on 95.5% of 13,605 rows | the second reading sees only what the first would change: `--needs "K!=keep"` |
| A third reading on every row, at default depth | 93 of 357 applied claim corrections and 1,151 of 2,254 class corrections needed a third reading, all on rows the first two split on (counted from the ledger 2026-11-24; an earlier "nothing only it settled was ever applied" here was wrong) | a third reading at low effort, only on splits, counting only where it sides with one of the two |
| A reading's corrections applied as they come | read 45 of them against their lines: a third made the row worse | apply the strict part only: an object filled in, a same-name change of who, a name added. Never on a reading's word: a removal, a name dropped with nothing in its place, an entity swapped for a phrase |
| A rule in the reader's own instructions did the damage ("a clause is no object" emptied the person asked) | the known-answer run showed it; it was patched in code instead of in the rule | fix the rule and re-measure before the full run |
| Lowering the answer budget to fit more lanes made dense batches fail, and the retry asked the same batch | 11% failed requests, an hour retrying | retry with a smaller batch (`--batch 4`) |
| The API started with four workers: local Qdrant gives its directory to one, the rest answered without vectors, silently | the same question asked 16 times gave two different bundles | one worker; the failure is now logged |
| A sentence sweep run on the roster and narrative doors | 13% and 1% "recall" | `door_check.py`: rosters whole, chapters in order |
| A full sweep repeated after a change that cannot move it | 42 min | re-probe the misses and 600 controls: 5 min |
| Vision: later looks drop right names as readily as they add missing ones | six changed shots read by eye | add on two agreeing looks; take off only with an independent flag |
| Two readings by the extraction model agree, so the row was taken as right | a blind audit by a stronger reader: 6% of claims faulty, 9 of 11 of them rows with a name the line does not write | readers get the worked-out part (`closing_packets.py worked-out`): 3 claims in 10, 8% of them changed |
| "They" for one character read as a group, or as someone else, on every pass and by every checking reading | the same line corrected three ways by three readings | no pronoun answer applied on the model's word unless two depths agree AND the name is written at or before the line; the rest go to readers |
| A third reading asked to rule proposed classes neither first reading had, and took names off | 28 rulings read by eye | it counts only where it sides with one of the two, and never removes a name |
| A size check retried for 33 hours | Fandom's image host strips metadata: 1,306 files a few bytes short of the recorded size, every time | a file that decodes at the recorded width and height is the picture |
| The anime's "wiki does not mention this character" flag | 332 of 417 flagged shots were a pet or a henchman three looks agreed on | the wiki's links with the instalment count, not only its synopsis text |
| Two looks at the same frames gave another speaker for one line in five, on shots no check had flagged | a 300-shot sample of unflagged shots | the words alone are read as a second, unlike witness; a speaker stands when two witnesses agree, and only unsettled shots are looked at again |
| Side-story chapters ("Side Story 4") left 300 event lines off the time axis | `status`: event lines with no place, by cited work | each side-story page names the chapters it was published between: `previous_key` |
| A flashback placed where the story tells it | Nanachi's transformation after the meeting it precedes | a History subsection that cites later chapters than the ones after it (`chronology_sections`) |
| The ledger re-read the side of a claim nobody changed | 87 of 127 reader fixes refused, with a reason about the OTHER side | the unchanged side stays as stored |
| "finds" netted as gaining; "Early Life" running on into the present; quotes classed as events | the audit's wrong rows, grouped by cause before any more reading | a rule each: the net, the bound, `line_classes` |
| Asked to read the 22,000 rows no reader had read (16M tokens) | a no-model screen for likely faults, then a two-packet pilot of what it picked | the pilot showed one claim stratum and two class patterns held the yield: 394 rows to readers, two rules declared, 1.5M tokens |
| "Three shots in four are right" was agreement between two looks, taken as accuracy | three disagreeing shots read by eye: the first pass right each time | the first pass sees a shot among its neighbours and beats a later look at the shot alone; later looks add a name only when they keep every name it gave |
| A bound that sounded strong measured as nearly empty | 97 of 16,196 shot names outside the adapted chapters' cast | measure an idea on the stored rows before building it |

## Savings that sounded right and were measured (Made in Abyss, 2026-11-24)

Numbers and method: `franchise_kit/PLAYBOOK_V2.md`, section 4.

| trap | detect | fix |
|---|---|---|
| Quote, lyric and gallery lines declared at the END of a campaign | 643 such lines had cost 138 claims rows, 171 readings of them and 120 ledger corrections, 50 of them a reader's | `suggest_declarations.py --no-network` proposes them from the store; `meaning-extract` sets a declared section's or page type's class before the claims pass (a line declared by its opening sits inside a lead and waits for `ledger-apply`) |
| "One request for class and claims will be cheaper than two" | 216 s against 211 s on 60 units: the server decodes about 1,000 tokens a second whatever the request count, and the merged answer is as long | count decoded tokens, not requests, before merging passes |
| A comparison scored against the store the baseline built | the separate pass "found" 790 of 1,004 stored claims and 4 of 186 reader-written ones; the merged pass 583 and 30 | say which way each number leans; decide on a number that does not lean (here, time) |
| "The model's second reading is wasted on rows that copy the line" | 242 of 357 applied corrections were on such rows; 195 no reader pass ever covered | count from the ledger where the applied corrections sat before dropping a pass |
| A rule moved to write time to save a step | 10 of 52 objects a reading or a reader chose would have differed from the rule's, and their ledger lines would no longer find the row | a rule that fills what nobody filled runs after the readings |
| "Look again only at the flagged shots" | the narrow set held 656 of 1,231 settled lines; no third look loses every name added to a shot | replay `--reconcile` from the stored looks under the narrower set before running it |
| Fewer frames a shot | 34% faster and 19 more names missed of 334, in the class that lost its frames | measure on one episode against the same sheets described again the same day |
| A net of verb patterns for events | 549 of 1,216 ruled events, with a net that catches 4,148 claims | recall against the ruled rows first; low recall needs no reader to reject |
| "Give the model more context, more steps, more depth and it will check itself" | on 1,353 event rows readers had settled: two readings left 6.8% wrong and lost 9.2% of right rows; six written steps 6.0% and 14.6%; default depth no better; other pages' tellings, anime scenes and manga pages moved "who is they" by a few cases in either direction | readers stay on events and relationships; the readers' own rulings as examples are the one thing that helped (a point or two); `PLAYBOOK_V2.md` section 8 |
| A frame-grabbing test with eight workers beside another job's render | the machine ran out of memory, the extraction server died, the session crashed | three workers for tests that start `ffmpeg`; check `free -g` before a vision test |
| `ledger-apply` exits 2 when a guard refuses a line | a pipeline step that held it failed on every run once a series had refused lines (Made in Abyss: 128, for good) | the pipeline reads that exit code as a report (`pipeline.REPORTS_WITH_CODE_2`) |
| A wiki fails an audit threshold for a reason of its own (cites one sentence in a thousand) | nine of thirteen new wikis stop at `audit` on every default run | read the audit, then `audit_accept: {<check>: <why>}` in overrides.yaml |

## Qwen reading the hand-overs (2026-12-02)

Numbers and method: `franchise_kit/PLAYBOOK_V2.md`, section 9, and `franchise_kit/tools/qwen_lab/RESULTS.md`.

| trap | detect | fix |
|---|---|---|
| "Make the reviewer 100% correct" measured against one stronger reader | two Opus readers on the same 1,801 rows: 97.7% agreement, each finding about 70% of the other's faults | read a score against that ceiling; have the disagreements adjudicated blind before calling them the weaker reader's errors (95 of 132 were, 37 were Opus's) |
| A change that won on the working wiki taken as a win | the rewritten names note: 92.2% against 91.4% on kn8, 91.4% against 92.3% on five held-back wikis; the audit's request on review rows reversed the same way | hold wikis back, write the adoption rule first, score them once; a number from the working wiki is not a result |
| Two readings required to agree "lost no fault" | true against Opus's verdicts; the blind adjudication showed 3 of the 6 real event faults only Qwen had caught were dropped | have the dropped rows read against their source before calling a filter free |
| A 4-point gap between two review runs taken as real | the unchanged tool run twice moved 23 of 329 relation rulings | run the unchanged thing twice first; the audit tool repeats exactly, the review tool does not |
| A second model reported slower and scored at settings it was never meant to run at | the owner asked why; the server's log had `thinking_control_applied: false` and `presence_penalty: 1.5` on all 3,446 requests, and 2.4 times the 27B's tokens a request | read the request log after the first twenty requests of a new model; match thinking, sampler and lanes before any comparison; keep the first run in the table, marked |
| `reasoning_effort: low` assumed to work on every ninfer build | the 35B's build gives the same 1,575 tokens with `low` and with no field | cap its thinking at the server (`--default-thinking-budget`); a token count that does not move with the setting means the setting is not applied |
| `qwen_audit.py` run on a folder of Opus verdicts without `--out` | it writes `<packet>.out.json` over the stronger reader's file | always `--out` on a folder that holds truth; the lab's scorer refuses a truth file whose reader is Qwen |
| `qwen_review.py --dir` on `reports/<id>/review` where Opus's files are | it writes, and may delete, the adjudicator's verdict files | run it on a copy holding only the packets (`review_lab.py` does) |
| A `systemd-run` unit given a script by a path relative to the repo | exit 127 at once: a unit has no working folder | the whole path, and `--setenv=PATH="$PATH"` |
| More effort, a checklist, one row a request, evidence first, sampled votes | each measured on 1,737 held-back rows: fewer faults or more false wrongs every time | the plain request at low effort; the gap is in applying the purpose, hedge and presence rules, which no shape of request moved |

