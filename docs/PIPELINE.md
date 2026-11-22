# The pipeline: a wiki and its anime, end to end

How a franchise goes from a wiki address to a store a script can be written
and cut from. This is the method Made in Abyss was built with (2026-11-22),
written so the next franchise is the same commands with a different
`overrides.yaml`. Every setting below that is a choice has the measurement
that made it; the numbers are in `reports/mia/QWEN_TUNING.md`.

    python -m scriptengine.cli pipeline --series <name> --start-url <any page of the wiki>
    python -m scriptengine.cli pipeline --series <name> --plan        # the steps and their state
    python -m scriptengine.cli pipeline --series <name> --from read   # this step and everything after it
    python -m scriptengine.cli status   --series <name> --write       # what is held, as numerator over denominator

`pipeline` runs ordinary `cli` commands as their own processes, in the one
order that works, and keeps what ran in `series/<name>/pipeline.json`. A step
that finished is skipped next time; a step asked for again marks everything
after it stale. Each step can also be run by hand.

## What is per-wiki and what is not

Nothing about a series is in a `.py` file. A wiki's shapes are declared in
`series/<name>/overrides.yaml`, each with the reason it is there
(`series/mia/overrides.yaml` is the worked example,
`franchise_kit/OVERRIDES_REFERENCE.md` the reference). Every mechanism the
declarations switch on is off until declared, so a new wiki cannot change an
old one.

Before declaring anything, run `franchise_kit/tools/survey_wiki.py --series
<name>` (seconds, no model): page types, where the prose lives, citation
shapes, time-axis signals.

## The steps

| step | what it does | model | how it is checked |
|---|---|---|---|
| `crawl` | every page through the MediaWiki API; restores raw wikitext | | accounting closes: pages on the wiki = on disk + skipped, each skip with a cause |
| `templates` | splices the wiki's own rendering of the inline templates the series declared (`template_inline`), repeated until none is left | | the `fidelity` step |
| `index` | facts, graph, sections, chunks. Extraction rows are remapped to the new sections by content, not wiped | | `audit`, `containment` |
| `audit` | what the extractor understood; how many sentences carry a chapter or an episode | | thresholds; read the two citation numbers on a new wiki |
| `containment` | tier 0: every sentence sits whole inside some chunk | | must be 0 unreachable |
| `fidelity` | asks the wiki to render each page and looks for every rendered sentence in the engine's text (`franchise_kit/tools/render_diff.py`) | | article-body sentences held; every miss is listed with its page |
| `structure` | what the wiki states by filing: category relations, aliases, and abilities where each has its own heading | | counts; no model, so no judgement to audit |
| `read` | the model reads the corpus: events, a class and participants for every line, relationships | yes | row audits (below) |
| `axis` | places rows on the time axis and runs the comprehension gate | | every eventive row placed or counted; the gate's coverage has a denominator |
| `embed` | the same index with vectors. Needs the card, so the extraction server is stopped first | GPU | |
| `anime-import` | subtitles and chapter marks out of the video files | | lines per video against the subtitle stream |
| `anime-shots` | every cut, frame-accurate (TransNetV2) | GPU | |
| `anime-sheets` | each shot as one to four stamped frames, laid out as panels | | |
| `anime-scenes` | the vision model describes every shot and says who speaks each line | yes | by-eye readings of sheets against the answer |
| `anime-group` | shots grouped into scenes, on cut boundaries | yes | |
| `anime-build` | `anime.db`: shots, scenes and lines with exact times; `cli footage` reads it | | |

The order is not a preference. A crawl restores raw wikitext, so the templates
are spliced after every one or the text goes back to "Reg is the deuteragonist
of ." with no error. Extraction before the text is final stores quotes that no
longer match their passage. A recall sweep before the last re-index measures a
build that is gone.

## The reading step, and why each pass is set as it is

One server, `franchise_kit/tools/serve_extract_27b.sh` (Qwen 3.8 27B on
ninfer, 8 lanes, `--max-pending-requests 512`). Every request names its own
effort, so `SCRIPTENGINE_LLM_BASE_URL` must be the server itself. A proxy that
rewrites the effort makes the careful reading a second screen and nothing
reports it.

**Events: the annotation guideline, low effort, every window.** The events
pass has a short prompt of its own, and on gold that prompt stops at recall
.70, precision .70 however hard the model thinks. The guideline the gold was
adjudicated under (`scriptengine/ingest/event_guideline.md`, 18,000
characters) given as the system prompt scores .83 / .87 on the blind set at
low effort. `--read-effort` switches it on:

    events-extract --series <name> --scope all --read-effort low

A thinking-off screen can be put in front (`--screen-effort none`), so the
long prompt is spent only on windows that hold something. It let go of 5 of
the 32 blind windows that have events (recall .76), so it is off by default
and kept for a corpus too large to read whole. The table is in
`QWEN_TUNING.md`. The gold is Jujutsu Kaisen's; on another wiki the evidence
is the row audit.

**Line classes (`meaning-extract`): low effort, its own request.** Every
sentence gets one of event / standing state / trait / trivia and the wiki
entities it is about. With thinking off, 22% of lines changed class against
the low-effort answer and 36 lines got no answer at all. Asked for in the
same answer as the events, it cost twice the tokens and the events lost six
points of precision. A sentence with a line break inside it is written on one
prompt line; numbered as it stood, the rest of the request was answered one
line off.

**What happens in each event line (`claims-extract`).** The events table
holds twelve verbs. On Made in Abyss 6,244 lines are classed as events and 581
of them carry an events row: most of what a wiki says happened (turned into,
lost, was given, built, taught) has no verb to be stored under. This pass
stores, for every event line, `subject | predicate | object` with the
predicate copied from the line. The line is the quote, so the model writes
none. The sentence's order is kept (a passive stays passive), a predicate that
is not in the line word for word is dropped, and a line that yields nothing
gets a row saying why, so "read" can be counted. It runs after
`meaning-extract`, whose classes it reads, and its place in time is the
`meaning` row's. It names no canonical verb: there is no gold for any verb
beyond the twelve.

**Relationships (`relations --verify`).** The model states "who is the
relation of whom" in the order the sentence has it, and the row is turned to
the page's side in code. Asked to do the turning itself it reversed the paired
relations (creator and creation, superior and subordinate): 39 of 60 audited
rows were right before, 50 of 60 after. What is left wrong is over-reading (a
pet filed as romantic), and a second request per row, "does this quote say
this of these two?", catches most of it but rejects a quarter of the right
rows as well. So its answer is stored in `verified` and nothing is deleted: a
reader that wants only checked rows takes `verified = 1`.

**Abilities.** Where a wiki gives each ability its own heading
(`ability_named_by: headings`), they are read from the headings and no model
is called. The model pass on Made in Abyss produced 14 rows, most of them
wrong; the headings give 110. `kind` and `acquired` on those rows are the
declared defaults, not something read.

**Vision (`anime-scenes`): low effort, panels.** The server shrinks every
image to about one megapixel, so a 4x4 sheet of sixteen frames loses a child's
glasses. Each sheet goes up as four images of 2x2 frames at 960x540, after a
reference image of the cast's portraits. With thinking off it is four times
cheaper and gives lines to the wrong speaker and invents detail (a tear for
sweat, blood for a red object), so it stays at low.

## Checking that rows are right

Every count above is coverage. Whether a stored row is true takes reading it
beside its source:

    python franchise_kit/tools/row_audit.py draw   --series <name> --table events --n 60
    python franchise_kit/tools/row_audit.py report --series <name> --table events

`draw` takes a seeded sample spread evenly across the table's classes, each
row with the sentence it came from. The reader (a person, or an assistant that
is not the model that wrote the rows) writes one verdict a row; `report`
states the share right with its interval and lists every wrong row with the
reason. The reports are in `reports/<name>/audits/` and `status` lists them.
A layer with no audit has a coverage number and no correctness number, and
`status` says so.

The audits on Made in Abyss found four defects no count showed, each one a
cause and not noise, each fixed above: relationship rows with the direction
reversed; line rows carrying the participants of the line before (a sentence
with a line break in it, numbered once and read as two); names written as
possessives never matched ("Lyza's whistle" did not name Lyza); and a guard
in the what-happened pass that refused "says" for "say" and emptied one event
line in fourteen. Read the sample before the full run, not after: the last of
these was found on a 50-request pilot.

## Running several passes on one store

One model job at a time is fastest: the server decodes about 1,000 tokens a
second in total however many clients ask, and five jobs at once left every
request waiting a minute or more in the queue.

Passes may write to one store at the same time, and each must commit in short
transactions. One that held a transaction open for four minutes killed an
events run beside it with "database is locked" after 1,972 windows. The store
now waits two minutes on a lock, and a pass that crashes resumes from the
pages it had stored.

## Recall and the standing gates

After `embed`, with the extraction server stopped and the API up on the card:

    python -m scriptengine.cli chunk-containment --series <name> --make-panel <panel.json>
    python -m scriptengine.cli chunk-containment --series <name> --panel <panel.json> --door qa
    (and --door narrative, --door roster)

Then the four standing gates (`CLAUDE.md`), because the parser and the
citation reader are shared with every other series.

## What the store holds at the end

- `facts.db`: documents, sections, chunks, infobox facts, the link graph,
  `events` (who did what to whom, with the quote and a place on the time
  axis), `meaning` (a class and participants for every sentence, leads
  included), `claims` (what happens in every event line, in its own words),
  `relations`, `abilities`.
- `transcripts.db` and `transcripts/<key>.json`: every subtitle line with its
  time.
- `anime.db`: every shot with its frames, framing, place, who is in it and
  what happens; every scene; every line with its speaker. `cli footage --series
  <name> "<what you want to see>"` returns shots with exact in and out times.
  The editing workflow that would use them is not built.
