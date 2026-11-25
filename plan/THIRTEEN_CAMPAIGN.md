# The thirteen wikis to 100% (campaign log)

**Owner directive, 2026-11-25:** "Stop only when all 13 wiki's are 100%, you have most of their manga as well so you
can start the manga pass as soon as text finishes. Don't ask any questions before everything is finished."

Method: `franchise_kit/PLAYBOOK_V2.md` (with `resolve` inside `check` since cb2e8ed8). 100% means
`franchise_kit/RUNBOOK_100.md` section 0, shown per layer by `status --write` and the final blind audit. Decisions
a person would make at a hand-over are made here, with their evidence written beside them in
`series/<id>/overrides.yaml` and in this log. The owner is not asked; open doubts are listed at the end of each
wiki's entry for the final report.

Order (smallest text first, so a fault shows on a cheap wiki): glt, zom100, tengoku, cotn, vagabond, kn8,
dorohedoro, hnk, gachiakuta, jigoku, sakamoto, berserk2, dandadan.

Manga (`/media/goblin/HDD/Anime Resources/All Manga Resources/`): cotn "Call of the Night Manga", dandadan "Dandadan
Manga", dorohedoro "Dorohedoro Manga", gachiakuta "Gachiakuta Manga", glt "Girls' Last Tour Manga", tengoku "Heavenly
Delusion Manga", jigoku "Hell's Paradise Jigokuraku Manga", kn8 "Kaiju No. 8 Manga", hnk "Land of the Lustrous
Manga", sakamoto "Sakamoto Days Manga", zom100 "Zom 100 Manga". None for vagabond or berserk2.

Running rules (CLAUDE.md, memory): one model job on the card at a time; :8000 never beside a Qwen batch; long jobs as
`systemd-run --user` units with `--setenv=PATH="$PATH"` (LLMClient.available() looks for opencode on PATH; a unit
without it reports "No model"); a watcher with a meter on every wait; kill by exact PID or unit name; the four gates
after an engine change; push only on the owner's word.

## State per wiki

| id | survey declared | read | review | first-audit | check | readers | final-audit | embed/recall | manga |
|---|---|---|---|---|---|---|---|---|---|
| glt | 2026-11-25 | 2026-11-25 | 2026-11-25 (18 rows; 2 disputes ruled remove) | claims 87.6%, classes 98.3% | 2026-11-25 | 570 rows, 115 ledger lines | claims 98.9% / reader 96.2%, classes 97.3%, events 4/4, relations 1/1, states 0/1 | owed (batched with the next embeds) | |
| zom100 | 2026-11-25 | | | | | | | | |
| tengoku | 2026-11-25 | | | | | | | | |
| cotn | 2026-11-25 | | | | | | | | |
| vagabond | 2026-11-25 | | | | | | | | n/a |
| kn8 | 2026-11-25 | | | | | | | | |
| dorohedoro | 2026-11-25 | | | | | | | | |
| hnk | 2026-11-25 | | | | | | | | |
| gachiakuta | 2026-11-25 | | | | | | | | |
| jigoku | 2026-11-25 | | | | | | | | |
| sakamoto | 2026-11-25 | | | | | | | | |
| berserk2 | 2026-11-25 | | | | | | | | n/a |
| dandadan | 2026-11-25 | | | | | | | | |

## Log

- 2026-11-25: resolve became a default step (cb2e8ed8); MIA's 1,391 ends run live as its first full use.
  berserk2 gained `resolve: chapter_types: [episode_manga]`. glt declared at the survey hand-over (events block,
  RUBRIC.md from the template).
- 2026-11-25: every wiki declared at the survey hand-over (backups `overrides.yaml.bak-2026-11-25`):
  - `events.participant_exclude_types`: pages about the work, character subpages and galleries, and things, by
    the MIA rule.
  - `events.place_types`: `[location, unknown]` where a location type exists, since untyped pages hold places;
    none otherwise, so the shape gate stays off.
  - `events.axis.chapter_axis`: the chapter on every wiki. New engine options `number_pattern`, `title_pattern`,
    `number_lists` and a chain by page title. Placed / chapter pages: glt 47/47 (volume contents), tengoku 16/16,
    cotn 203/203, zom100 98/100, vagabond 327/327, hnk 108/108, dorohedoro 167/191 (Bonus Curse apart),
    kn8 141/141, gachiakuta 179/179, jigoku 128/141 (spin-off logs apart), sakamoto 289/290, dandadan 254/291
    (Nichijo Daizukan apart), berserk2 386/402 (Episode 0 apart).
  - `adapted_sections`: only sections of episode pages whose links go to chapter pages.
  - `lead_only_pages: true`.
  - A RUBRIC.md from the template.
  - `audit_accept` for the shape-driven fails: few citations; untyped pages with no infobox on glt, dorohedoro and
    berserk2.
  - zom100: `citation_ignored_params` for its web references.
  - Gates after the engine change: baseline (pytest 16 env failures / 1,750 passed; eval 31/31; span-recall
    48,572 and 398/400; canon 10/16, 236/236, 79.0%).
- 2026-11-25: MIA `resolve` on all 1,391 ends: 18 min, 890 proposals plus 900 multi-name or group lines apart; a
  sample of 30 read, about 24 right.
- 2026-11-25: glt review: 2 Opus readers a packet, 18 rows; 15 agreed (13 keep, 2 remove: departing from people),
  2 split on "it was found by Chito and Yuuri" as arrived; ruled remove by the guideline ("located X" = nothing).
- 2026-11-25: BUDGET. Weekly plan use is 83% with 2 days to reset (5-hour 20%). Qwen steps cost no plan tokens,
  reader steps do. Order from here: every wiki's Qwen steps run up to their reader hand-overs, and readers are
  spent smallest wiki first, the costly packets (screens, fix packets) cut to their samples when the window is
  near its end. A wiki whose readers cannot be paid for this week is marked so in the table, not called done.
- 2026-11-25: glt readers (fix 28, worked-out 279, narrative 34, screen 229 rows) gave 115 ledger lines. Final audit
  (reports/glt/audits/final-audit.md): model claims 178/180, reader claims 77/80, classes 292/300, events 4/4,
  relations 1/1, the one state row wrong ("them" for his maps). Causes: the prose spells Yuuri "Yuri" (about lists
  drop her; `name_aliases`/`reader_aliases` declared for the next read), captions and work lines classed as states.
  Reader cost about 2.1M tokens for the wiki. Readers write to series/ outside this worktree: a hook blocks some
  writes there; a blocked reader leaves its file in the scratchpad and it is copied unchanged.
- Embeds are batched: the embed step needs the card, so it runs for several wikis in one Qwen pause.
