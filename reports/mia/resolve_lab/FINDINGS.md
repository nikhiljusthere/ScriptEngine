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
