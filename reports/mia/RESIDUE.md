# Made in Abyss: what is not 100%, named

Written 2026-11-23 evening. Live counts are in `STATUS.md`; this file says what
each open number is and why it is open. Nothing here is a silent gap.

## The wiki's text

| what | count | why it stands |
|---|---:|---|
| pages not on disk | 108 of 767 | checked against the live wiki on 2026-11-23: 107 are image galleries with no caption in any tab (their images are downloaded), 1 is an empty page. No text is missing |
| rendered article sentences not held word for word | 30 of 12,134 | read one by one: the main page's welcome text, "Expand it by clicking Edit" stubs, a file name, three episode titles in a table that their own pages hold. No story sentence |
| lines not served through the question door with the page named | 37 of 11,645 | `recall/qa_scoped_residue.jsonl`; not re-probed since the last store changes (needs the card) |
| roster members not returned | 1 of 606 | Seeker Camp is filed under Flora by the wiki |

## What was read from it

| layer | rows | how it was checked | blind audit by stronger readers |
|---|---:|---|---|
| events | 1,216 | every row ruled on by two readers (2026-11-22) | 297 of 299 right |
| relationships | 167 | the same | 160 of 161 right, 6 unsure |
| abilities | 108 | every row read by a reader: 60 corrected in kind or how acquired, 2 removed | (read in full) |
| state changes | 701 served | the 350 from events follow the reviewed events; the 351 from claims were each read by a reader (15 more taken out) | (read in full) |
| lines told later than they happened | 323 counted | every row read by a reader (25 taken out) | (read in full) |
| claims | 14,350 | 1,771 corrected or added by a reader, 3,679 more read by a reader and kept, 326 given their clause by a rule, 8,574 read twice by the model only | reader-changed rows 118 of 120 right; rows no reader has read 116 of 127 right, 7 of those 11 faults a clause left off (since put back by rule) |
| line classes | 13,825 | read twice by the model, a third time on splits; 582 story-section lines read by a reader (160 were events); quote and lyric sections declared | 281 of 299 right before the reader pass and the declaration: 9 wrong classes, 9 wrong or missing names |

Open in these layers:

- **Claims no reader has read: about 8,570.** The measured fault rate there is
  about 3 in 100 once the clause rule is counted (wrong person where the name
  IS written in the line, a plan stored as done, a cut predicate). Reading
  them all is about 6.5M reader tokens.
- **Line classes no reader has read: about 13,240.** About 3 in 100 have a
  class another reader would clearly change; about 3 in 100 lack a name the
  line gives, most of them things with no page of their own (game items),
  which the store cannot hold as a participant. Reading them all is about
  9.5M reader tokens.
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

See `STATUS.md` (Anime). A line's speaker stands when two witnesses agree (the
first vision pass, a later look at the frames, the reading of the words
alone). Lines with one witness or with witnesses that differ are listed by
`anime-check --reconcile`. Who is IN each shot was checked mechanically and,
on a sample of 300 unflagged shots, a second look gave the same characters
for 231: character lists are right for about three shots in four and
incomplete or disputed for the rest. A full second and third look at all
13,497 shots is about 15 hours of the card.

**Saved for later (owner, 2026-11-23): who is in each shot, bounded by the manga.**
Instead of a second look at every shot: find the manga chapters a shot
adapts (shot x of episode 3 comes from chapters 13 to 15), take the cast of
those chapters from the wiki's chapter pages (where a page gives none, read
that chapter's manga pages closely), and a shot can only hold some of those
characters. A name outside that cast is wrong or needs a look, and the
vision prompt's cast list can be cut to it. Today the pass is given the cast
of the whole episode page. Not built.

## Not started, by the owner's word

The manga pass waits for his hand-marked panels.
