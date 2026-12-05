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

**The order, what each step costs and how a run goes are in
`franchise_kit/PLAYBOOK_V2.md`, which is the entry document for running a
series.** This file is the measurement behind each setting. Five steps hand
over to a person (`survey`) or to stronger readers (`review`, `first-audit`,
`readers`, `final-audit`): each builds what is needed, prints what to start and its
cost, and stops the run; `pipeline` again carries on.

## What is per-wiki and what is not

Nothing about a series is in a `.py` file. A wiki's shapes are declared in
`series/<name>/overrides.yaml`, each with the reason it is there
(`series/mia/overrides.yaml` is the worked example,
`franchise_kit/OVERRIDES_REFERENCE.md` the reference). Every mechanism the
declarations switch on is off until declared, so a new wiki cannot change an
old one.

Before declaring anything, run `franchise_kit/tools/survey_wiki.py --series
<name>` (seconds, no model): page types, where the prose lives, citation
shapes, time-axis signals. Then `franchise_kit/tools/suggest_declarations.py
--series <name>`: how the wiki cites, which templates hold text the parser
dropped (these two ask the wiki), and, from the store alone, what the reading
passes need declared before a model reads a line: quote and lyric sections,
gallery and quote page types, the quote template's opening mark, sections
told in story order, the chapter pages' fields, group pages. Each proposal
carries its evidence and is marked `certain` or `needs a person`. The `survey`
step of the pipeline runs both without the network and stops for you to read
them. On Made in Abyss these were declared last, from what readers had
changed; run on its store the tool returns every one of them.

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
| `survey` | the two tools above, from the store alone; the run stops for a person to read the proposals and edit `overrides.yaml` | | every proposal has its evidence beside it |
| `images` | the wiki's pictures with the labels it gives them (`fetch_images.py --download`) | | files on disk against the image index |
| `read` | the model reads the corpus: events, a class and participants for every line (ending with the declared class for every line of a declared section or page type), what happens in each event line, relationships | yes, low effort | a 50-request pilot and a 60-row audit before the full run |
| `axis` | places rows on the time axis (a chapter numbered apart from the main run sits where its infobox says it was published) and runs the comprehension gate; marks the lines told later than they happened (`flashback --build`) | | every eventive row placed or counted; the gate's coverage has a denominator |
| `ledger` | applies the verdicts in `series/<name>/ledger.jsonl` by content; a no-op without one, safe to run again | | applied twice, the second run changes nothing |
| `review` | every event and relationship row as packets for two readers each, who rule under `series/<name>/RUBRIC.md` without seeing each other; prints the workflow to start and its cost; the run stops | readers | what both agree on goes to the ledger, what they split on to a third person, and each kind of split becomes a ruling in the rubric |
| `first-audit` | applies the review's rulings; a blind sample of every layer, 300 rows each, as packets for stronger readers; prints the workflow to start and its cost; the run stops | readers | the scored audit; its wrong rows are read for a cause a rule removes BEFORE the check |
| `check` | stored claims, line classes and state changes read again against their whole section: a cheap screen of every row, a second reading of what it would change, a low-effort third only where those two split; who a claim's "they" or "it" is, asked at two depths; writes `proposed/<layer>.jsonl` and applies nothing | yes, thinking off and low | a sample of the proposals read by a person; then the readers' pass below |
| `readers` | packets of what the cheap model cannot settle (`fix`, `worked-out`, `narrative`, `screen`); prints what to start and its cost; the run stops | readers | two packets piloted before the rest; a sample of the collected ledger lines read |
| `final-audit` | applies the readers' lines, fills clauses, rebuilds flashbacks and the state timeline, then the final blind sample as packets; the run stops | readers | the scored audit is the series' correctness number |
| `embed` | the same index with vectors. Needs the card, so the extraction server is stopped first | GPU | |
| `recall` | every sentence asked of the qa door with its page named; every roster whole and every chapter in order; stored rows served | GPU, the API with one worker | the misses, each named with its cause |
| `anime-import` | subtitles and chapter marks out of the video files | | lines per video against the subtitle stream |
| `anime-shots` | every cut, frame-accurate (TransNetV2) | GPU | |
| `anime-sheets` | each shot as one to four stamped frames, laid out as panels | | |
| `anime-scenes` | the vision model describes every shot and says who speaks each line | yes, low effort | by-eye readings of sheets against the answer |
| `anime-group` | shots grouped into scenes, on cut boundaries | yes | |
| `anime-build` | `anime.db`: shots, scenes and lines with exact times; `cli footage` reads it | | |
| `anime-check` | who speaks each line, read first from the words and the wiki alone; then a second and third look, at full frame size, at flagged shots and at shots holding a line no two witnesses agree on | yes, low | the share of lines two witnesses agree on; six or more changed shots read by eye before the corrections count |

The last step is `status` (`status --write`). Outside the `pipeline`
command, each run by hand when its input exists: `manga-import` and
`manga-read` (the pages), the reader workflows the hand-over steps print,
appending what a person has read to `ledger.jsonl`, and the four standing
gates.

## What a run costs

Model time on one 32 GB card, Qwen 3.8 27B, eight lanes. The first column is
what Made in Abyss took as it was first run; the second is the same work with
the settings this file now prescribes, from the measurements below.

| stage | as first run | as prescribed |
|---|---|---|
| read: events, line classes, claims, relationships | about 1 h | about 1 h |
| check: claims and line classes | about 16 h (default depth, every row twice, a third reading) | under 1 h (screen, a second reading of about a fifth, a third only where those two split) |
| state timeline: build and two readings | not built | 5 min |
| anime: describe 13,497 shots, group, build | about 2.5 h | about 2.5 h |
| anime: second and third looks at 501 flagged shots | 1 h at default depth | 35 min, low effort first |
| anime: who speaks, from the words alone, then looks at every shot holding an unsettled line | not run | 20 min, then up to 2 h 47 min (3,649 second looks, 1,516 third) |
| recall sweep, 11,645 probes | 42 min, one API worker | 42 min; a few minutes after a small change (re-probe the misses and 600 controls) |
| manga, 2,234 pages | not run | 8 to 9 h one call a panel; about 3 h if a page's panels go in one call (to be measured on one volume) |

The rule the second column comes from: **filter without a model where you
can, screen cheaply, read again only what the screen would change, think
harder only on a disagreement, and measure any setting on rows whose answer
is known before a full run**, including a setting that arrives as an
instruction.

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

## Checking what was read, and what it should cost

A stored row is checked by reading it again against its whole section
(`read-check`). The first time this was done on Made in Abyss it took a day
of model time for two layers, and almost all of that was avoidable. What was
measured, on rows whose answer was known (planted faults beside untouched
rows, `QWEN_TUNING.md`):

| reading | 300 claims took | planted faults caught | right rows it would change |
|---|---|---|---|
| default depth | 7.5 min | 113 of 119 | 9% |
| low effort | 5.5 min, sharing the model | 120 of 120 | 12% |
| thinking off | 42 s | 119 of 120 | 17% |

And on the full run: a second reading with the opposite task (find a fault,
where the first had to find the words) agreed with the first on 95.5% of
13,605 claims. A change is only applied where two readings agree, so the
second one is needed exactly on the rows the first wants changed.

So the order is:

1. **A mechanical filter where there is one.** Every object the readings
   filled in, and 59% of the names they corrected, sat on the 41% of claims
   whose name is not spelled in the line or whose object is empty.
2. **Screen every row with thinking off** (`--effort none`).
3. **Read again, at low effort, only what the screen wants changed**
   (`--stance R --effort low --needs "K!=keep"`).
4. **A third reading, at low effort, only where those two split** (`--stance
   J`). It counts only where it sides with one of them and never removes a
   name. An earlier version of this file said no third reading was needed
   because nothing only it settled had been applied. Counted from the ledger
   on 2026-11-24 that was wrong: 93 of the 357 claim corrections and 1,151
   of the 2,254 class corrections applied on Made in Abyss carry the third
   reading. What stays true is that it is never read at default depth and
   never on rows the first two agree on.
5. **Apply what the readings agree on, under the guards, and nothing else.**

    read-check --series <name> --layer claims --stance K --effort none
    read-check --series <name> --layer claims --stance R --effort low --needs "K!=keep"
    read-check --series <name> --layer claims --stance J --effort low
    read-check --series <name> --layer claims --report --to-ledger <file>
    ledger-apply --series <name>

Whether the second reading could be dropped for rows that copy both ends
from the line was counted too (playbook 4C): 242 of those 357 corrections
were on such rows, 195 of them never covered by a reader pass, and one of the
357 was later changed by a reader. It stays for every row.

Read a sample of what the readings would change before applying any of it.
On Made in Abyss that sample is what stopped a third of the first result
from going in: it would have emptied the person asked in "asks Vueko whether
...", and put "This" where "Riko" was. What is applied is the strict part:

- an object filled in where the row had none;
- a change of who, where both readings reached the same name on their own;
- for a line: its class, a name added (wiki entities only), a name replaced.

Never applied on a reading's word: a removal, a name taken off with nothing
in its place, a wiki entity swapped for a phrase. In every layer, text and
picture alike, the readings add what was missed far more reliably than they
take away what was there.

Then the blind audit (`row_audit.py draw --n 100`, a fresh seed), read by
someone who is not the model. Made in Abyss, 2026-11-23: events 100 of 100,
relationships 60 of 60, stored claims 60 of 60, line classes 98 of 100.

**The state timeline (`states`).** Lasting changes, one row each: who died,
became what, came to hold or lose what, joined whom, entered or left where.
Reviewed events enter as checked rows; claims caught by a short net of change
verbs enter unchecked and are read twice like any layer; `states --settle`
keeps what both readings confirm. `states --series <name> "<entity>"` prints
a timeline.

**The anime store (`anime-check`).** What can be checked without a frame is
checked first: a speaker no shot of the scene shows, a character the wiki
never mentions for the instalment, a subtitle file's style label stored as a
speaker, a line that calls out its own speaker. Only the flagged shots (3.7%
on Made in Abyss) are looked at again, alone and at full frame size, and a
third time where the second look differs. A name is added when both later
looks give it; one is taken off only when a check had flagged that name.
Since 2026-11-23 the step also reads who speaks each line from the words
alone and looks again at every shot holding a line no two witnesses agree
on. Whether fewer looks would do was replayed from the stored looks on
2026-11-24 (playbook 4F to 4H): without the third look 122 of 1,264 speaker
corrections and all 237 added names are lost; a look shown the whole sheet
is no better a witness than the others; one frame for every shot under six
seconds is a third faster and misses names. The step is unchanged.

**The manga (`manga-import`, `manga-read`).** Pages are indexed from their
file names. The reading is the owner's ChapterCut method: the page whole,
then every panel enlarged without the first answer, merged in code with the
speaker left open where the two differ. A page whose panels the owner has
marked (`manga/owner_pages/<volume>/p<page>.json`) is read with his panels
and no others. The model gets the cast sheet and the chapter's names, and
not the wiki's synopsis, so the page stays a second witness.

Since 2026-12-06 (owner, Parasyte) the reading goes on past single pictures
(`scriptengine/manga_story.py`), in this order, each a `manga-read --stage`:

| stage | calls | what it adds |
|---|---|---|
| `read` | one a page | panels in reading order, who, what, balloons |
| `zoom` | one a panel | each panel enlarged, without the first answer |
| `identify` | one a page with an unsettled person | a name for everyone the two looks split on or only described, from the chapter's FACE SHEET (the wiki infobox's own manga pictures of the people the wiki lists for the chapter, anime ones only where no manga one exists), the people named for sure on the page and the pages around it, and the wiki chapter's summary; a name the model is not sure of is not stored |
| `digest` | one a chapter, text | the chapter retold from its own pages, so a later page has the story so far without the wiki |
| `flow` | one a page | the page with its panels numbered on it, the previous page's last panel, the chapter's earlier pages and the earlier chapters' digests: per panel what it continues from the panel before, what it adds, the outcome of something begun earlier, and why it happens, with the chapter a cause goes back to |
| `ground` | one a page, text | after the blind reads: each panel `agrees`, `contradicts` or `not_covered` against the wiki chapter's summary; balloons matched by wording to the anime's timed subtitles, with what the anime shows at that moment; a balloon's speaker is settled only where the anime's labelled speaker and a page read agree |

Panels come from the owner's Panel Marker
(`franchise_kit/tools/import_panel_marks.py --series <id> --marks <panel_marks folder>`):
his hand file where he saved one, else the detector's panels on a page he
marked as seen, in reading order. `--build` writes it all to `manga.db`
(`chapters`, `flow`, `page_story`, `ground`, `who_named`, `anime_lines`).
A release whose own subtitles are not English is given sidecar files
(`franchise_kit/tools/sidecar_subs.py`: karaoke dropped, synced to the audio,
read through `anime: subtitle_dir:`), and a fansub's speaker labels are named
through `anime: speaker_labels:`.

## Closing a series: what the cheap model cannot settle

`check` leaves a residue, and a blind audit of the rows it passed says where
the rest of the faults are. Both go to a stronger reader, in packets, one
reader a packet, through a workflow (`franchise_kit/tools/closing_packets.py`,
`franchise_kit/workflows/reader_fixes.js` and `blind_audit.js`). Measured on
Made in Abyss, with Opus 5.5 at medium effort as the reader:

| what the readers were given | rows | readers | wall time | what came back |
|---|---:|---:|---|---|
| claims with a pointing word on one side (`fix`) | 533 | 4 | 2.5 min | 386 named, 147 left (a whole situation, or no telling) |
| claims two model readings dispute (`fix`) | 223 | 2 | | 173 corrected, 16 removed, 34 kept |
| event lines with no claim (`fix`) | 83 | 1 | | 23 given claims; 60 were not events (57 of them quotes and lyrics) |
| abilities read off headings (`fix`) | 110 | 1 | | 60 corrected in kind or how acquired, 2 removed |
| blind audit of every layer (`audit`, `score`) | 1,367 | 14 | 1.7 min | the table below |
| every state change and flashback line (`audit --layers`, `rulings`) | 698 | 7 | 1 min | 29 taken out |
| claims whose names the model worked out (`worked-out`) | 4,012 | 30 | 2 min | 294 corrected, 39 removed |
| story lines not classed as events (`narrative`) | 582 | 5 | 2 min | 160 were events and got their claims |
| screened claims with a pointing word in an end (`screen`) | 394 | 3 | 1.5 min | 66 corrected, 2 removed |

About 1.2 thousand reader tokens a row. The order, as the pipeline now runs
it: a blind audit FIRST (`first-audit`), and what it finds is looked at for a
cause that a rule can remove (it found three: "finds" netted as gaining,
"Early Life" sections that run on into the present, quotes classed as
events); then the model's `check`; then the readers' packets (`readers`:
`fix`, `worked-out`, `narrative`, `screen`); then apply and the final audit
(`final-audit`). On Made in Abyss the audit came after the fixes and after a
day of checking, which is the order not to repeat.

**The blind audit of the final rows** (2026-11-23, before the worked-out
claims were read; `reports/mia/audits/final_blind_2026-11-23.md`):

| layer | read | right | share |
|---|---:|---:|---:|
| events | 300 | 297 | 99.3% |
| relationships | 167 (all) | 160, 6 unsure | 99.4% |
| claims, as the model wrote them | 180 | 169 | 93.9% |
| claims a reader had corrected or added | 120 | 113 | 94.2% |
| line classes | 300 | 281 | 94.0% |
| state changes | 200 | 189 | 95.5%, then every row read |
| lines told later than they happened | 100 | 92 | 92.9%, then every row read |

Two readings by the extraction model agreeing is not proof. Nine of the
eleven faulty model-written claims were rows where a name is stored that the
line does not write: the model had worked out a "he" or a "they", and it
reads the singular "they" of one character as a group or as someone else on
every pass. Rows that copy both ends from the line were wrong about once in
seventy. That is why the readers get the worked-out part of the claims
(three in ten) and not the layer.

**Before paying for more readers, screen and pilot** (`closing_packets.py
screen`, 2026-11-24). Asked to finish the 8,900 claims and 13,200 line
classes no reader had read, the tool picked the rows where a fault looked
likely with six tests that need no model (a pronoun at the predicate in a
line naming two characters; "not", a plan or an order near the predicate; a
predicate ending on a helper verb; a pointing word inside an end; a model
reading that wanted another class; an event outside the story sections):
2,309 claims and 1,558 lines. Two packets of those were read first. Of 139
claims 15 changed, 14 of them a pointing word inside an end; of 121 lines 25
changed, 23 of them gallery captions and opening quotes stored as events. So
the readers got 394 claims, not 2,309, two rules were declared in
overrides.yaml, and the last blind sample came out at claims 292 of 298
right and line classes 290 of 300, for 1.5M reader tokens where reading
everything was 16M. A reader on the rows left changes about one in a
hundred.

What a reader's verdict may do that the model's may not: put the line's own
words where an entity was wrongly stored, and remove a row. Everything still
goes through `ledger.jsonl`, so it is replayed on a re-extraction.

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

After `embed`, with the extraction server stopped and the API up on the card
with ONE worker. Local Qdrant gives its directory to a single process: with
four workers, three answered without the vector leg and nothing said so, and
every number measured that way was a mix.

    python -m scriptengine.cli chunk-containment --series <name> --make-panel <panel.json>
    python -m scriptengine.cli chunk-containment --series <name> --panel <panel.json> --door qa
    (and --door narrative, --door roster)

`--mode scoped` names the page, and passes it to the door as `subject`. The
sentence sweep is the test for the qa door only. The other doors, and what
the reading passes stored, have their own:

    python franchise_kit/tools/door_check.py --series <name>        # every roster whole, every chapter in order
    python franchise_kit/tools/understood_check.py --series <name>  # stored rows come back when asked about

A wiki that retells one arc on many pages needs two declarations for the qa
door to answer in the asked page's words (`near_duplicates_keep_asked_page`,
`asked_page_lexical_leg`), and `serve_understood` for the bundle to carry the
checked events and claims at all.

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
- `facts.db` also holds `readings` (every check reading, by row and task) and
  `states` (the state timeline).
- `manga.db`, once the pages are read: pages, panels and every line of
  dialogue with its volume, chapter and page.
- `anime.db`: every shot with its frames, framing, place, who is in it and
  what happens; every scene; every line with its speaker. `cli footage --series
  <name> "<what you want to see>"` returns shots with exact in and out times.
  The editing workflow that would use them is not built.
