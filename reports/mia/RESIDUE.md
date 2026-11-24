# Made in Abyss: what is not 100%, named

Written 2026-11-23 evening, brought up to date 2026-11-24 morning. Live counts are in `STATUS.md`; this file says what
each open number is and why it is open. Nothing here is a silent gap.

## The wiki's text

| what | count | why it stands |
|---|---:|---|
| pages not on disk | 108 of 767 | checked against the live wiki on 2026-11-23: 107 are image galleries with no caption in any tab (their images are downloaded), 1 is an empty page. No text is missing |
| rendered article sentences not held word for word | 30 of 12,134 | read one by one: the main page's welcome text, "Expand it by clicking Edit" stubs, a file name, three episode titles in a table that their own pages hold. No story sentence |
| lines not served through the question door with the page named | 37 of 11,645 | `recall/qa_scoped_residue.jsonl`; re-probed 2026-11-23 20:15 after the last store changes: the same 37 miss, 600 of 600 control sentences are served. Rosters 27 of 28 whole, chapters 80 of 80 in order, stored rows served 1,216 of 1,216 events and 400 of 400 sampled claims |
| roster members not returned | 1 of 606 | Seeker Camp is filed under Flora by the wiki |

## What was read from it

| layer | rows | how it was checked | blind audit by stronger readers |
|---|---:|---|---|
| events | 1,216 | every row ruled on by two readers (2026-11-22) | 297 of 299 right |
| relationships | 167 | the same | 160 of 161 right, 6 unsure |
| abilities | 108 | every row read by a reader: 60 corrected in kind or how acquired, 2 removed | (read in full) |
| state changes | 701 served | the 350 from events follow the reviewed events; the 351 from claims were each read by a reader (15 more taken out) | (read in full) |
| lines told later than they happened | 323 counted | every row read by a reader (25 taken out) | (read in full) |
| claims | 14,345 | about 2,100 corrected or added by a reader, 4,130 more read by a reader and kept, 326 given their clause by a rule, the rest read twice by the model only | final blind sample (2026-11-24): 292 of 298 right, 98.0% |
| line classes | 13,825 | read twice by the model, a third time on splits; 703 lines read by a reader; quote, lyric and gallery lines declared; names a line writes added by rule | final blind sample (2026-11-24): 290 of 300 right, 96.7%, before the last two rule fixes |

Open in these layers:

- **Claims and line classes are at about 98 and 97 in 100, not 100.** The
  rest was not read row by row, on purpose. A screen picked the unread rows
  where a fault looked likely (2,309 claims, 1,558 lines) and a two-packet
  pilot was read first: of 139 screened claims 15 needed a change, 14 of them
  a pointing word inside an end and one a wrong name; of 121 screened lines
  25 changed, 23 of them two patterns a rule now handles. So readers got only
  the 394 claims with a pointing word in an end (68 changed), the two class
  patterns were declared, and the other 1,900 screened claims and 1,400
  lines were left: a reader there changes about 1 row in 100. What the last
  blind sample still found: a "they" given to the wrong one (3), a clause or
  a thing mistaken for the object (2), a group word left (1); among classes,
  a lyric or a quote line outside the declared headings (3), a lead line
  that merges a quote and a sentence (1, since fixed), and names missing
  from a line's list (6, four of them game items with no page).
- **137 claims keep a pointing word** (`residue/claims_pointing_word.jsonl`):
  readers found it stands for a whole situation, or the passage does not say.
  They are true rows, not linked to anyone on that side.
- **128 ledger lines the guards refused** (`residue/ledger_refused.jsonl`):
  82 on claims (a predicate that is not the line's words, a list of names on
  one side, a line the store no longer holds), 46 older ones on events.
- **323 event lines have no place on the time axis**
  (`residue/event_lines_off_the_axis.json`): the wiki cites no chapter for
  them (non-canon anthology and spin-off pages, the continuity page, the
  interactive map, uncited History lines). Placing them would be a guess.
  The side-story lines (300) are now placed where the wiki says each side
  story was published.
- **A flashback told only on a page with no chronology** (an episode's
  synopsis, a place's page) keeps the chapter that tells it, unless the same
  change is dated on a character's History.

## The anime

13,497 shots, all described. 12,991 spoken lines, 12,081 with a speaker.

| how a line's speaker stands (2026-11-24) | lines |
|---|---:|
| the reading of the words alone and a look at the frames name the same one | 9,802 |
| the first pass and a later look agree and the words gave no name | 213 |
| two or more looks agree and the words name someone else (nothing changed on this; read by eye it was a coin flip) | 1,804 |
| the rest: every witness differs, one witness, none, or later looks only | 1,172 |

The looks are one kind of witness (the same model at the same frames), which
is why two of them agreeing against the words settles nothing. 3,649 shots
were looked at a second time and 1,078 a third; 1,274 speakers were set or
changed and 362 names added to shots.

Who is IN each shot (corrected 2026-11-24). The "three shots in four"
figure below is how often a second look AGREES with the first pass, and it
understated the first pass. Read by eye on three shots where the looks
disagreed, the first pass was right each time and the later look had misread
who was on screen (Nat read as Kiyui, Reg from behind as Shiggy, Nanachi as
Mitty): the first pass sees a shot in its sheet, among its neighbours, and
the later look sees it alone. So a later look now adds a name only when it
keeps every name the first pass gave (218 names added), never swaps one in,
and two later looks set no speaker on their own.

The owner's bound (a shot can only hold characters of the manga chapters its
episode adapts) was measured at the episode's range: 97 of 16,196 shot
names fall outside the adapted chapters' cast, and by episode they are
plausible, though not checked against the frames (anime-only scenes in
Season 1 Episode 9, a post-credits Prushka, the Abyss Tribe). The vision pass was already given the episode page's cast, so
the bound holds as built; narrowing it to each shot's own chapters would
not separate the pairs the model confuses, who share those chapters.

Who is IN each shot, the earlier measurement. On a sample of 300 unflagged shots a
second look gave the same characters for 231. Of the 3,649 shots looked at
again, the looks agree with the first pass on 2,352, changed 278, and
disagree among themselves on 1,019. 201 shots are still flagged, almost all
because a line's speaker is in no shot of its scene, which is the same
weakness seen from the other side.

## Found cutting shorts from the anime (2026-11-25)

A session cutting shorts from Made in Abyss read the store line by line and
reported eight faults. Four were the engine's and are fixed; four are not
fixable here and stay open by name.

Fixed: "Chapter 11" resolved to Volume 11 (instalment pages now also carry
their plain name, `alias-align`, from the declared `series_titles`); a full
card ended `query` in a traceback (it now says the card is full and which
doors need no vectors); six scene windows the model had not answered stood
as empty scenes (M3 45 shots, S1E02 14, S2E07 16, S2E09 24, S2E11 5, S2E12
3), now asked again in halves, 43 scenes added, 0 empty, scenes after each
gap renumbered; and the anime store gave every speaker tag the same weight
(`lines.standing` carries the table above for each line).

Open, not fixable by the engine:

- Speaker tags the checks cannot see wrong: Season 2 Episode 12 line 428
  ("I couldn't forgive myself.", tagged Faputa, standing "words and a look"),
  Movie 3 line 1392 ("M-my belly's hot", stored Nanachi, standing "looks
  against the words", the speaker is Reg), Season 2 Episode 6 about 848 s,
  and the untagged Movie 3 line 1172 and Season 1 Episode 12 line 268 (both
  "one witness"). No ruling layer exists for anime lines or scene summaries
  (the ledger refuses an unknown layer), and one was not built for four
  lines: a person fixes these in the shorts' own notes.
- Season 2 Episode 12 scene 20's summary is wrong (read by eye).
- Two chapter-64 beats are in the wiki's chapter page not at all, and the
  synopses of chapters 64, 67 to 69 and 71 are coarse because the anime never
  adapted them: the wiki's limit, not the pipeline's.
- Oogasumi was reported as unknown; it is already an alias of Fuzosheppu.

## Checks on the engine itself (2026-11-24)

The four standing gates, run on the free card after all the engine changes
of this campaign: `pytest` 1,695 passed with 16 known environment failures
(the API being down for three, a missing model cache for three, missing
dataset files for five, pinned Jujutsu Kaisen counts for five); `eval
--series jjk` 31 of 31; `span-recall --series jjk` 100% offline and 398 of
400 live; `canon-run --series opm` 236 of 236 canon items at 79.0%
precision. All at their baselines. The pipeline's `check` and `anime-check`
steps each ran end to end as one command.

## Not started, by the owner's word

The manga pass waits for his hand-marked panels.
