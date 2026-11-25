# Can Qwen do the readers' work on worked-out names and pointing words? (2026-11-25, paused)

The question was whether Qwen 3.8 27B, given proper context, can do what the Claude readers did on Made in Abyss
claims whose ends the line does not name: worked-out names ("Reg" for "he") and pointing words ("they", "her arm",
"both groups", "it"). It was asked at effort none or low.

The cases are 470 rows the readers ruled on, from the worked-out reader receipts
(`/mnt/PROJECTS/ScriptEngine-offload/mia_reader_receipts_2026-11-24/worked`):

| group | rows |
|---|---|
| names the readers corrected | 36 |
| names the readers kept | 150 |
| pointing words the readers named | 184 |
| pointing words the readers left | 100 |

All runs used ninfer on :18081, 8 lanes, 64k context.

**Paused by the owner on 2026-11-25.** Next time, look at all thirteen wikis first, then decide how many
categories to make (see "Next time" below).

## What was tried, in order

| test | what Qwen gets | script |
|---|---|---|
| e6 | fixed context, four arms: P the passage; K + character cards; F + other pages' tellings of the same chapter + anime scenes with on-screen cast + the section's earlier names; S = F with a one-name answer | `scripts/e6_context.py` |
| e7 | F, plus up to 8 lookups of its own: a page, a section, a chapter's synopsis and appearances, an episode, the anime scenes for a chapter with cast, a full-text search, a page's links | `scripts/e7_agent.py` |
| e8 | e7, plus code that sorts each end into a kind from its words alone, one rule file per kind (`resolve/*.md`, loaded alone), the asked side restated as a blank, and code that builds the stored end in the readers' form | `scripts/e8_agent.py` |

## Results: pointing words the readers named (184)

Strict scoring (`scripts/e8_score.py`): each end Qwen's answer builds must be a row the readers hold for that line,
after names are resolved and a leading article is dropped.

| run | right | wrong | no answer | tokens |
|---|---|---|---|---|
| e7, lookups, default effort | 132 | 41 | 11 | 806k |
| e8, rule files v1, low | 132 | 52 | 0 | 264k |
| e8, rule files v2, low | **154** | 29 | 1 | 289k |

e8 v2 by kind (`results/e8b_score.txt`):

| kind | right |
|---|---|
| two groups | 42 / 42 |
| description | 59 / 63 |
| one member | 2 / 2 |
| possessive | 28 / 37 |
| one group | 13 / 20 |
| pointer | 8 / 15 |
| subset | 2 / 5 |

The other groups:
- **Names the readers kept (150):** 141 right, much as without lookups.
- **Names the readers corrected (36):** no gain from any context or lookup, about 17 to 22 right. List answers
  still hold the name the reader rejected.
- **Pointing words the readers left alone:** e8 leaves most as written, but names 42 of 75 descriptions, mostly a
  creature or item by its page. These are unchecked.

## Why answers were "wrong" (what the categories came from)

1. **Scorer artifacts in the early tests.** The reader set lacked names copied from the line (fixed with
   `READERSET_DB`). "no one", meaning the words stand for a thing, was counted as "cannot tell". Group pages and
   possessives had no rule.
2. **The form of the answer, not who it is.** This is most of the gap. The readers store:
   - "both groups" as two rows (Hello Abyss, Hail Hex);
   - "the rest of the group" as one row per member present;
   - "her arm" as "Riko's arm", but "crushes his body" as the person;
   - "the creature" as the page Fuzosheppu;
   - "it" as the shortest phrase with "it" resolved ("the end of the tunnel").

   Each of these is a rule in `resolve/*.md` and a builder in `e8_agent.py`.
3. **Real misreads.** About 12 are left after e8:
   - Two are fixable by declaring aliases in overrides: "Robot-kun" for Reg and "Leader" for Jiruo, which the wiki
     uses ("addressed as Leader by his students"; Chapter 3 "Riko, calling the boy 'Robot-kun'").
   - "they explain" and "they can't" answered with Reg where the line names Nanachi.
   - "barring Faputa" listed Faputa.
   - Wrong side of the statement: "lead them" answered with Nat, the leader, without a lookup.
4. **The readers' own forms conflict (about 15).** No rule can match both forms. The owner must rule on each:
   - "her mother" became "Faputa's mother", but "their mother" became Irumyuui.
   - "her body can't keep up" became "Riko's body", but "crushes his body" became Bondrewd.
   - "the team" became the members in Movie 3 and Hello Abyss elsewhere.
   - Where "them" means two people only one is stored ("crushes them" is Gaburoon only, where the owner expected
     both), plus 4 more like it.
   - For give, tell and lead, the readers stored the thing ("a hug", "Abyssal time dilation"). The claims prompt says
     the person ("Hoke gives Sela the compass").

## The design the owner chose (not built)

1. **Sort lines first, in the first extraction.** Tag each saved line with what it holds that needs special
   handling:
   - group words;
   - possessives;
   - pointing words;
   - family words;
   - verbs with two objects.

   Code sorts where the words decide it. Qwen sorts only where it takes meaning: is "it" a person or a thing?
2. **Then extract by category.** `claims-extract` runs one category at a time, with that category's rule file in the
   system prompt. A line with several kinds gets several files. Each file holds:
   - the rules;
   - the answer form;
   - which lookups and data it may use (anime cast, chapter appearances, group Members);
   - examples the readers ruled on;
   - how code builds the stored end.

   A category may send a row back to another category.
3. **One gate per category, on known rows.** A category that is 100% on known rows applies on its own; the rest go
   to readers.

## Next time

- Survey all thirteen wikis' claim ends (the stored ends a line does not name) and their reader rulings where they
  exist. Decide the category set from that, not from Made in Abyss alone.
- Get the owner's rulings on the conflicts in point 4. Record them in the RUBRIC, then make the readers' rows
  consistent.
- Declare the two aliases in `series/mia/overrides.yaml`.
- Then build the sort and the per-category extraction into `claims-extract`, and score it per category.

## Files

- `scripts/`: the harnesses. They run against a known-answer store (`SCRIPTENGINE_SERIES_ROOT` pointing at a copy
  with the readers' rows, `READERSET_DB` at its `facts.db`). The `*_run.sh` files hold the scratch paths of
  2026-11-25.
- `resolve/`: the per-category rule files (v2).
- `results/`: every answer (JSON) and the score tables.
- `../qwen_misreads.html`: the four examples shown to the owner first (sections, reader changes, chapters).

## Built, then measured on Made in Abyss (2026-11-25, resumed the same day)

The owner resumed the work the same day. A code-only survey of the fourteen stores (`line_kinds.count`) found the
same kinds everywhere:
- pointing words and possessives are in 40 to 60% of every wiki's lines;
- groups, subsets, one member and family words are each 0.5 to 8%;
- no wiki has a kind of its own.

The owner then ruled that no kind has a fixed form: an end stores what its words mean in that sentence (RUBRIC,
"Claim ends the line does not name"). Built from that:

| piece | what it does |
|---|---|
| `scriptengine/ingest/line_kinds.py`, `cli line-kinds` | sorts every in-scope line by the kinds of hard end it holds (code, no model); `end_kind` sorts one stored end |
| `franchise_kit/resolve/*.md` | one rule file per kind, with a "When extracting" and a "When resolving" part, examples with invented names |
| `claims-extract --by-kind` | adds the "When extracting" notes of the kinds a request's lines carry; rows marked on `model` (`+kinds-...`) |
| `scriptengine/ingest/resolve.py`, `cli resolve` | the e8 loop made generic: one stored end at a time, the kind's "When resolving" file, lookups (page, section, chapter and episode pages by page type, the anime scenes of the episodes whose pages link the chapter, search, links); answers to `readings`, `--to-ledger` writes proposals |
| `index` `name_aliases` override | names the wiki uses for a character that are not redirects (Robot-kun for Reg, Leader for Jiruo) |

### `resolve` on the 284 reader-ruled pointing words (`scripts/rs_pilot.py`, effort low)

The run took about 4 minutes, with 229 requests (the same words on one line are asked once) and 186k decoded tokens.
Strict scoring against the readers' rows (`results/resolve_v2_score.txt`):

| kind | right of the readers' named | note |
|---|---|---|
| description | 61 / 61 | |
| possessive | 24 / 33 | 4 of the 9 are right under the rulings ("her body can't keep up" is Riko; "her friends" are the members) |
| pointer | 10 / 15 | |
| one member | 2 / 4 | |
| family | 1 / 2 | the other is "her mother" = Irumyuui, right under the family ruling |
| group, two groups, subset | 10 / 69 | the readers stored group pages; the ruling now asks for the members present |

Without the group kinds, 98 of 115 are right strictly. By my own reading of the rulings (not a blind audit) about
103 are right. The real misreads left number about 8:
- "his friends" answered with Riko;
- "searches for it" answered with Cravagli;
- "they find themselves" answered with Narehate;
- "his former human body" given to Irumyuui;
- "one of their bodies" written badly;
- "it" answered with Joint Delving Site;
- "its spines" kept as a thing.

**Group ends, read by eye** (one answer per line, `results/resolve_v2_low.json`):
- The core members are right on every line: Riko, Reg, Nanachi and Faputa for the team; Srajo, Nishagora,
  Yataramar, Sherumi and Menae, and Frapam for Hail Hex.
- The edges vary between pages that tell the same scene (Meinya, Frapam, Tepaste).
- A few are wrong: "Faputa joined the group" lists Faputa and Doni, and one answer gave the two group pages.

This matches the pronouns pass, where about one member list in six was wrong. So group answers are proposals for a
reader, never applied by themselves.

**Not measured: the ends the readers left alone.** Of 100 such ends the pass names about 60, and nobody has checked
them. Most of the production candidates are of this kind, so the precision of the proposals is unknown. The next
step is a blind read of a sample.

After the run, the production filter (`line_kinds.is_unnamed`, which `resolve` asks through) was checked on these
cases. It first skipped 20 of the 184 named ends ("that kid", "the orphans", "the wound to his bellybutton"). After
it was widened it asks 178; the 6 it leaves are things ("the box", "The gold"). It asks 41 of the 100 kept ends. On
the whole MIA store it asks 1,391 ends.

`resolve --to-ledger` on these answers wrote 29 lines and `ledger-apply` took them on a scratch copy:
- 24 were applied ("his left arm" became "Gyottsi's left arm"; "the others" became three rows);
- 5 were refused by its guards (a possessive with several owners, a name that is no entity).

The live MIA store gets the Robot-kun and Leader aliases only at its next `index`; the pilot copy had them added by
hand.

Two fixes came from the first run (v1):
- **Ask once per line and words.** Asked row by row, "both groups move forward" got three member lists on one line.
- **A whole body is the person.** `possessive.md` still had "her body can't keep up" as a thing, against the ruling.

### `claims-extract --by-kind` against plain, on the same 160 requests (`scripts/bk_pilot.py`, `bk_compare.py`)

| | plain | by kind |
|---|---|---|
| predicates dropped by the guard | 113 | 346 |
| lines emptied before the second reading | 18 | 52 |
| ends dropped (not in the passage) | 59 | 88 |
| reader-named ends held (of 71) | 14 | 17 |
| those ends still the pointing word | 67 | 30 |

Requests batch lines, so most requests got four or five rule files: 147 of 160 got three or more. The notes moved
ends out of pointing words, but often into wrong member lists (Mitty for "both groups") or mangled predicates
("leads to jeweler | Nanachi"). So `--by-kind` stays opt-in.

**The place for this work is `resolve`, after extraction, one end at a time.**

## v3: the scene card, quoted answers, code checks (2026-11-25)

Diagnosis of v2: every remaining miss had its answer in the store, but Qwen was left to find it with optional
lookups and in most misses made none. So v3 puts what the wiki already says in front of it, and checks the answer.

What changed (`scriptengine/ingest/scene.py`, `resolve.py`, the rule files):
- **A scene card per line, from code.** The line's chapter (the page itself, its `meaning.chapter` label, or an
  episode's adapted chapters). Who appears in it, from the chapter page's appearance list. Names tagged
  (Mentioned), (Flashback) and the like are kept apart as not there in person. Each group page's members who
  appear. The chapter page's own sentences around the moment. Wiki vocabulary goes under `resolve:` in
  `overrides.yaml` (`cast_section`, `absent_tags`, `member_section`).
- **Group ends start from a code proposal:** the members of the group(s) present. Qwen keeps it unless a quote shows
  otherwise.
- **Every answer quotes its evidence word for word, and code checks it.** The check fails an answer when:
  - the quote is not in what Qwen was shown;
  - a name is in none of the passage, the telling, a lookup or the cast;
  - a name is the row's other end;
  - a group member is not in the chapter.
  A failing answer gets one retry with the reason; a second failure is marked unsure.
- **One answer per scene:** lines that tell the same moment of the same chapter in the same words are asked once.
- **Two rulings held in code,** because Qwen broke them in the first full run:
  - "her body" or "his own self" is the owner whatever `means` says;
  - a group page named for people becomes its members in the chapter. "they" had come back as the page
    "The Three Sages".
- **MIA override, kept by the owner's ruling (2026-11-25: captives count as members):** `member_section: "^(members|captives)\b"`. Hail Hex lists Tepaste
  under Captives, and she travels with the party from Chapter 66. It goes in `series/mia/overrides.yaml`, which is
  gitignored, so it is not in the commit. On MIA it changes one group: Hail Hex gains Tepaste.

### Measured on the same 284 ends (`results/resolve_v3_low.json`)

Cost: 197 asks for 234 ends, plus 54 for the 78 group ends rerun after the override, about 5 minutes in all. Two
retries and no failures in the full run.

The strict scorer (the readers' rows) is flat: 103 right of 184, v2 103. It cannot judge either v3 gain:
- **groups:** the readers wrote a group name ("Hello Abyss"), and the rulings want the members;
- **rulings:** "his body" → Reg, "her mother" → Irumyuui and "its spines" → "Orb Piercer's spines" follow the
  owner's rulings where the readers wrote the other form.

So v3 was scored against a **blind read**: fresh readers read the source text under the rulings, without seeing
any answer. Three readers split the items, one reader per item. They covered all 78 group ends and 60 others drawn
at random, and marked 7 unsure. Files are in
`results/v3_blind/`. Names were compared with parenthetical suffixes and articles folded:

| | group ends (72) exact | member precision | member recall | other ends (59) exact |
|---|---|---|---|---|
| v2 | 22% | 0.94 | 0.84 | 66% |
| v3 before the fixes in code and override | 21% | 0.92 | 0.89 | 75% |
| v3 (fixes in code and the captives override, made after reading this blind read) | 44% | 0.91 | 0.96 | 75% |

**The last row is tuned on its own test set.**
- The captives override was added because this blind read counted Tepaste, and then this blind read rescored it.
- The untuned group row is the middle one: no better than v2.
- The 75% against 66% on the other ends is the clean gain.
- The readers also disagree with each other on the same moment (Meinya in or out for one quote), which caps
  "exact".

### A fresh group sample (`results/v3_fresh_groups/`, `scripts/fresh.py`)

40 group ends from outside the 284, one per page over 40 pages, run through v3 as it stands. Two blind readers read
the same 40 independently:

| | exact | precision | recall |
|---|---|---|---|
| v3 against reader A | 44% | 0.60 | 0.73 |
| v3 against reader B | 41% | 0.64 | 0.76 |
| reader A against reader B | 67% (26 of 38 both settled) | 0.88 | 0.84 |

So on group ends v3 is at about two thirds of what two careful readers agree on. The misses:
- **Crowd words.** For "the villagers" and "the shocked villagers" (5 of 40) both readers keep the words, and v3
  lists the villagers it can find. "All villagers" in the 284 is the same failure: v2 kept it, and v3 lists Narehate
  from a lookup, Nanachi among them. The check passes it because it only asks whether a name is in the chapter.
- **Ad hoc parties.** When Riko's team travels with villagers ("the group", "the rest of the group"), v3 gives the
  team and drops the villagers. Or for "the rest of the group" it keeps people the moment has left behind (Prushka,
  Doni).
- **Moment, not chapter,** as above.

Where v3 still differs from the blind read (`results/v3_blind/compare.txt`):
- **Groups at the moment.**
  - The cast is per chapter, not per moment. Neyozel is in Chapter 67, but he is observing elsewhere when "both
    groups move forward".
  - Meinya and Vueko come and go within a chapter.
  - "All villagers" was expanded where the readers keep it as written.
- **Form, not meaning:** "the end of the tunnel" against "the end of a tunnel", name order in a joint possessive.
- **Real misses:**
  - "them" became Nat and Ozen, who are only in Riko's memories;
  - "they" became Juroimoh and Wazukyan, where the reader says the Ganja;
  - "the trail" was kept, where the reader says Prushka's scent.

v3 against v2 case by case (`results/v3_vs_v2_diff.txt`): 172 of 284 the same; v3 fixed 5 and broke 10 on the
strict scorer. Of the 10 it broke, 5 are the rulings above, 2 are "a beacon" vs "the beacon", 1 is the Three Sages,
and 2 are the group edges.

What is left is not the data being missing. It is:
- **Moment, not chapter:** who is there at one moment within a chapter. The telling has it in prose and code does
  not read it.
- **Memories:** fixed after the run. A name the cast lists only as remembered or in a flashback no longer passes the
  check unless the passage, the telling or a lookup names it. On the stored answers this touches 3: Nat and Ozen
  twice, and Bondrewd once. Not rerun.
- **Crowds and ad hoc parties** (the fresh sample above). A crowd word with no group page and no named members in
  the passage should probably be kept. That is a rule to test on a new sample, not to fit to these 40.

Not flawless:
- The strict scorer is flat (103 of 184).
- Other ends are 75% exact against a blind read.
- Group ends are about 42% exact on a fresh sample, where two readers agree on 67%.

Still proposals: `resolve --to-ledger` writes lines for a reader.
