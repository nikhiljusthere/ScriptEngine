# Rule files, one per kind of claim end

Each kind of claim end the line does not name has one file here. `scriptengine/ingest/line_kinds.py` and
`scriptengine/ingest/resolve.py` decide the kind from the words alone, with no model. A request then gets only the
files of the kinds it holds.

Every file has two parts:
- `## When extracting`: a few lines that `claims-extract --by-kind` adds to its system prompt for lines of that kind.
- `## When resolving`: the guide for `resolve`, which asks about one stored end at a time, with lookups over the
  wiki, and builds the stored end(s) from the answer form.

The owner's rulings these files follow are in the RUBRIC, under "Claim ends the line does not name" (2026-11-25).
There is no fixed form for any kind. Each row stores what the words mean in that sentence, decided from the scene
and the wiki's facts.

Names in the examples are invented, as in the claims prompt. Nothing here names a series.

Where this came from, and what each version scored on Made in Abyss: `reports/mia/resolve_lab/FINDINGS.md`.

## State (2026-11-25)

- `cli line-kinds --series <s> [--build]`: the line sort (no model).
- `cli resolve --series <s> --count`, then `cli resolve --series <s> --effort low`, then
  `cli resolve --series <s> --to-ledger <file>`: answers to `readings`, then proposals for a reader.
- v3: `scriptengine/ingest/scene.py` builds a scene card per line (chapter, cast, groups present, the chapter's
  telling). Answers must quote their evidence and pass code checks. Per-wiki words go under `resolve:` in
  `overrides.yaml` (`cast_section`, `absent_tags`, `member_section`).
- `pipeline` runs `resolve` inside `check`, after `pronouns`: proposals in `proposed/resolve.jsonl`, group ends
  apart in `proposed/resolve.groups.jsonl` (not applied until the crowd-word rule is tested).
- `cli claims-extract --by-kind`: opt-in only. On Made in Abyss it tripled the guard's predicate drops.

Measured in `reports/mia/resolve_lab/FINDINGS.md` ("Built, then measured").
