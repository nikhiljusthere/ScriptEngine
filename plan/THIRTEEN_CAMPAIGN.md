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
| zom100 | 2026-11-25 | 2026-11-26 | 291 rows; 15 disputes ruled; 61 added | claims 87.1%, classes 89.0%, events 99.6%, relations 95.3% | 2026-11-26 | Qwen proposals only (ledger 352 -> 1,632 lines) | claims 94.4% / reader 95.0%, classes 93.7%, events 99.6%, relations 95.3%, states 94.7% (39) | owed (batched) | |
| tengoku | 2026-11-25 | 2026-11-26 | 442 rows; 31 disputes ruled; 85 added | claims 90.5%, classes 93.7%, events 95.0%, relations 96.1% | 2026-11-26 | Qwen proposals only (ledger 527 -> 1,332 lines) | claims 91.7% / reader 90.0%, classes 94.3%, events 97.0%, relations 97.4%, states 93.2% (59) | owed (batched) | |
| cotn | 2026-11-25 | 2026-11-26 | 389 rows; 21 disputes ruled; 65 added | claims 83.3%, classes 85.6%, events 98.8%, relations 100% | 2026-11-26 | Qwen proposals (claims 320, classes 663, pronouns 9, resolve 337) + paid reader folders | claims 96.1% / reader 92.3%, classes 93.3%, events 98.7%, relations 99.4%, states 78.3% (23) | owed (batched) | |
| vagabond | 2026-11-25 | 2026-11-26 | done; 19 more rows after the diacritic fold | claims 86.7%, classes 87.7%, events 98.0% | 2026-11-26 | Qwen proposals only (ledger 434 -> 2,046 lines) | claims 95.6% / reader 93.3%, classes 92.7%, events 97.3%, states 96.6% (58) | owed (batched) | n/a |
| kn8 | 2026-11-25 | 2026-11-26 | done | claims 87.8%, classes 86.7%, events 98.7%, relations 94.7%, flashback 3/3 | 2026-11-26 | Qwen proposals only (ledger 759 -> 2,617 lines); 29 short names | claims 90.6% / reader 90.8%, classes 89.0% (about 92% after the re-read, offline), events 100%, relations 93.2%, states 97.1%, flashback 3/3 | owed (batched) | |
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
- 2026-11-26: zom100's wiki moved (zom-100 -> zombie-100.fandom.com): every image POST got a 301 and the fetch sat
  13 minutes retrying. manifest.json now names the new address; fetch_images.py stops on a redirect with the fix.
  The other twelve addresses answer 200.
- 2026-11-26: reviews of zom100, cotn, tengoku. Disputes ruled by the stricter reading unless a correction makes the
  row right (A5 in each RUBRIC.md, with the kinds of split as numbered rulings); added rows appended as `add` lines
  (scratch append_added.py; the apply step's guards refuse what does not hold). Names the store joins to one page
  (tengoku: Anjulas = Anzu, Teruhiko Sawatari = Teruhiko Sakota, Nanoha Yasaka = Sakuya; cotn: Anko Uguisu =
  Kyouko Mejiro) declared under `reader_aliases`.
- 2026-11-26: first audits. The commonest fault on all three is the line-class `about` list dropping a name the line
  writes (cotn: Anko, Kabura, Kiku; zom100: first names such as Gonzou, Teruo). The check step's meaning pass
  proposes adds and drops; the final audit says whether it was enough. tengoku: 5 to 8 "wrong" event subjects follow
  the store's own joins (Yuko Aoshima = Mitsuki Imanaga, Sachio Hori = Mako, Dr. Usami = Shiro, from the wiki's
  infoboxes); the readers were not told, so those count as wrong in the first audit and the final audit's notes
  name the joins.
- 2026-11-26: vagabond review: 7 disputes ruled; arc pages (typed `unknown` beside real places) declared under
  `events.participant_excludes`. Of 157 added rows the apply step refused 103 at first: one reader wrote `near_id`
  for `page` (24 rows; the page is taken from that packet row, in the ledger and in append_added.py), and names in
  the prose keep their macrons (Jōtarō) or are a given name alone (Kojiro). Engine: `ledger._node` folds diacritics
  when the exact name misses and only one entity answers (tests/test_ledger_fold.py). Given names declared under
  `name_aliases`. After both: 65 of 157 added; the 70 still refused are places with no page and quotes not on the
  page word for word. GATES OWED for the ledger change: run with the batched embeds.
- 2026-11-26 06:00: BUDGET, measured. Weekly use 84% -> 90% over the reviews and first audits of five wikis
  (about 12M reader tokens, so about 2M a point). About 20M tokens are left before the reset (2026-11-27 21:00);
  what is owed is several times that. Rule from here: Qwen steps run on every wiki regardless; readers are spent in
  campaign order, cheapest folders first (fix, narrative), the screen folder piloted on two packets as the playbook
  says; reader work holds at about 96% weekly and resumes after the reset. A wiki is not called done before its
  final audit.
- 2026-11-26 06:20, OWNER: use the Qwen category workflow for the fixing instead of Claude readers. From here the
  readers hand-over is done by applying what the check step's Qwen passes proposed (series/<id>/proposed/:
  claims.jsonl and meaning.jsonl from read-check K/R/J, pronouns.jsonl, and resolve.jsonl, the per-kind
  category pass with its rule files and scene card); resolve.groups.jsonl stays apart until the crowd-word rule is
  tested. No Opus reader packets are started (worked-out, screen, fix). The blind audits stay (they measure;
  the final audit says whether the Qwen fixes hold). Already-paid reader folders (glt all; cotn fix, narrative,
  2 screen packets) are appended after the proposals, so a reader's verdict wins where both touch a row.
- 2026-11-26: cotn final audit, the first wiki through the Qwen readers hand-over: model claims 173/180 (first
  audit 83.3%), classes 280/300 (85.6%), events 156/161, relations 158/159, states 18/23. What fails: `about` lists
  that leave out the line's main subject (Kabura Honda on her own pages, five rows), quoted epigraphs and work lines
  classed as states or events, a negation dropped, state rows for personality changes.
- 2026-11-26: tengoku final audit after the Qwen proposals alone (no paid reader folders): model claims 165/180
  (first audit 90.5%), classes 283/300, events 290/299, relations 74/76, states 55/59. What fails: a pronoun worked
  out to the last-named person when the passage means another (Naoko Yoshino's page, "she" read as Mina), plans
  stored as done, the ship's Hiruko joined to Sakuya by name, `about` lists missing the line's subject, and "ally"
  rows from a shared group alone. The relations reader was refused the packet folder; it was re-run on a scratch copy
  and its file copied unchanged after its 76 ids were checked.
- 2026-11-26: zom100 final audit after the Qwen proposals alone: model claims 169/179 settled (first audit 87.1%),
  classes 281/300, events 238/239, relations 41/43, states 36/38. Classes stay near 94% on every wiki: most wrong rows
  are `about` lists missing a name the line spells (Beatrix, Kabura, Yuri, Takemina) and the store has no alias for
  it. Two offline backstops were measured on the 54 audited `about` faults of four wikis and rejected: adding every
  name the pool finds in the line fixes 3 and touches 105 right rows; a unique part-name rule fixes 2 and adds chapter
  titles ("The Sound of Rain") to 51 right rows. Next: find where each missing name is lost (never offered, given
  short, or dropped by the window guard) before any change to the meaning pass; the chain keeps the code as it is.
- 2026-11-26 07:00: where the 54 `about` faults were lost (offline, the requests rebuilt): about 40% the line's
  word for the page is no alias, so the page was never offered (Beatrix, Takamine, Toru, Yuri); about 30% offered by
  the page's links but the line spells only the short word, so the model left it or the window guard dropped it
  (Higurashi, Kosugi, Teruo); about 15% the page's own subject left out by the model (Kabura on her own pages); the
  rest are class faults. A short-word alias fixes the first two without touching the guard. `suggest_declarations`
  now proposes `name_aliases` (a word of exactly one two-word page name, alone in the prose 3+ times, capitalised;
  needs a person). Picked by hand for hnk 4, gachiakuta 8, jigoku 5, sakamoto 14, berserk2 3, dandadan 28 pages
  (given and family names; "Knights", "Holy", "Club", "Granny" (also Seiko), "Yamada" (a clan) left out) and
  re-indexed before their read. dorohedoro: none of its four is a name. Finished wikis keep their rows; whether a
  re-read of the units these words touch is worth it waits on the chain wikis' class audits beside these (~94%).
  glt's `Yuri`/`Yuu` were declared after its last index and never landed; they land on its next index.
- 2026-11-26: vagabond final audit after the Qwen proposals: model claims 172/180 (first audit 86.7%), classes 278/300,
  events 291/299, states 56/58. Its given-name aliases (Kojiro, Toji, ...) were declared after its read, so the meaning
  pass never had them and `about` lists still miss Jisai, Tenma, Ittosai, Toji Gion. Events faults: "the 3" / "them"
  expanded to members not named in that sentence or the one before (A12). One events reader was refused the packet
  folder again; `blind_audit.js` now takes `out` (a scratch folder), files copied unchanged after their ids check.
- 2026-11-26 07:40 to 08:48 (owner: "fix it, with qwen, not your readers"): short names declared on vagabond (18
  pages), zom100 (22), cotn (10), tengoku (18) and glt's Yuri/Yuu landed; `meaning-extract --declared-names` re-read the
  lines that spell one (vagabond 470, zom100 410, cotn 223, tengoku 225, glt 9 units) with Qwen; the meaning name pool
  now folds macrons (vagabond's Tōji, Ittōsai had matched nothing); ledger, states and flashbacks re-applied, no new
  packets. Checked offline against the final audits' verdicts (no readers): of 66 `about` faults 26 fixed (vagabond
  7/12, zom100 10/17, cotn 4/18, tengoku 3/13, glt 2/6); of 1,414 rows called right 73 changed, about 10 for the worse
  (a re-read dropped Musashi from three "Takezo" lines and Chito from five glt quote lines; Anzu and "Vampires" added
  where the line names neither). Net about +16 rows on the 1,490 audited, near +1 point on classes. What is left is
  mostly the model leaving out a page it was offered (Kabura on her own pages, cotn 14 of 18 still): that is the prompt,
  not the names, and would need a new prompt version and a whole re-read.
- 2026-11-26 09:00: weekly use 94% (reset 2026-11-27 21:00). dorohedoro stopped at review: 26 packets, 52 Opus readers,
  about 2.5 points, past the 96% hold. Held until the reset; the chain goes on reading (hnk from 08:57) and every Qwen
  step keeps running. kn8's final audit (about half a point) still fits.
- 2026-11-26 09:20: prompt pilot (nothing stored), 66 still-wrong and 66 right audited rows of the five wikis asked with
  today's `participants` rule and with a stricter one ("every listed name the line names, full, part or nickname,
  including the page's subject; not a name only an earlier line mentions"): the stricter rule fixes 2 more and changes
  3 right rows. Not adopted. Asked fresh, today's prompt fixes about 28, the stored rows 26 (9 apparent extra fixes were
  the scorer matching a name the note says is NOT meant), so the ledger is not undoing the re-read. The `about` misses
  left (about 40 of 66) are the model's reading with the right names offered; no further Qwen fix is open for them.
- 2026-11-26 11:35 to 12:07: kn8 final audit (12 packets, verdicts written to the scratchpad and copied after their ids
  checked): classes 266/299, claims 163/180, events 298/298, relations 55/59, states 102/105, flashbacks 3/3. Half its
  class faults were "Kaiju No. 8 (anime)" standing for Kafka: four pages share the alias "kaiju no. 8" and the first row
  took it. The name pool now lets a page titled "<alias> (qualifier)" yield (6fa248d0, test); "Leno" (Reno) and
  "Kaiju No. 8" / "No. 8" (Kafka) declared; 1,334 units re-read with Qwen. Offline against the audit: 15 of 27 `about`
  faults fixed (8 the anime dropped, 7 a name added), 17 of 266 right rows changed, about 5 worse (Kaiju No. 10 lost to
  the generic Kaiju page twice). Claims keep the anime on 4 audited rows (no claims re-read: it would orphan the
  ledger's claim corrections); wikis read from now get the fix in claims too.

- 2026-11-26 12:10: owner: "Everything we work on for now will use qwen, don't queue any opus reviewers for later."
  Every hand-over is now read by Qwen: review by `franchise_kit/tools/qwen_review.py` (each packet row read under K
  and R; a split read by J, kept where it sides with one, else the stricter reading; written as the two readers and
  adjudicator `collect` expects; no added rows), audits by `franchise_kit/tools/qwen_audit.py` (blind_audit.js's own
  task text and files, same `.out.json`, so `score` is unchanged). Pilots against kn8's Opus files: review packet 1,
  50 of 60 final rulings agree (Qwen misses purpose and hedge rules, and "corrects" Leno to Reno); audit events_1-2,
  185 of 200 agree, Qwen 12 wrong where Opus had none (some real: two training spars stored as `fought`, two
  purposes as `saved`; some not: Leno/Reno, the direction of a `met`). A Qwen audit shares the extractor's blind
  spots, so every score from here says it was Qwen-read. dorohedoro and hnk review queued (se-qreview).
- 2026-11-26 13:20: the pilots in full against kn8's Opus files. Review: events 432 of 516 final rulings agree,
  relations 59 of 82; Qwen keeps 46 of 85 rows Opus removed. Audit (1,067 rows): 90.4% agree; Opus 68 wrong (6.4%),
  Qwen 87 (8.2%), both 29. So a Qwen-read score lands near an Opus one in level but finds different faults (43% of
  Opus's). From now every wiki runs to the end on scratchpad qwen_finish.sh: pipeline, and at each stop the Qwen
  hand-over (review, first-audit, readers, final-audit), until it runs through. dorohedoro and hnk after their
  review; gachiakuta, jigoku, sakamoto, berserk2, dandadan as the chain hands each over.
- 2026-11-27 11:40: the machine rebooted at about 20:40 on 11-26, which stopped every unit and wiped the scratchpad
  (its run scripts with it). State on disk then: dorohedoro reviewed by Qwen (not yet collected), hnk 8 of 15 packets,
  gachiakuta reviewed and 8 first-audit packets read, jigoku reading, sakamoto/berserk2/dandadan past their survey.
  Both Qwen tools now keep what they already read. The run scripts now live in ~/.cache/se-campaign (they survive a
  reboot): qwen_finish.sh per wiki in three streams (dorohedoro, sakamoto, dandadan | hnk, berserk2 | gachiakuta,
  jigoku), se-qwen restarted (LANES=8, KV=131072, CTX=65536, VISION=0).
- 2026-11-28 15:22: a second restart. The check steps of dorohedoro, hnk and gachiakuta had stopped on 11-27 at about
  16:00 (dorohedoro and gachiakuta after their pronoun readings, hnk in the meaning J reading); `read-check` keeps what
  it already read, so they start again from there. First audits so far (all Qwen-read): dorohedoro claims 87.2,
  events 90.2, classes 86.6, relations 90.7; hnk 82.1 / 90.4 / 85.7 / 90.3; gachiakuta 83.9 / 93.3 / 89.3 / 93.8.
- 2026-11-28 16:00 to 17:00, why the wikis cost so much more than PLAYBOOK_V2 said (owner asked; measured):
  - The per-wiki times in PLAYBOOK_V2 section 8 were scaled from Made in Abyss's check log, and that run had 12,477
    of 14,343 claims and all 13,825 line classes already read (9 minutes for the rest). "Under 1 h from scratch"
    was never measured. Measured here: kn8 read 3.0 h and check 5.3 h, sharing the server.
  - The server is saturated (8 lanes, 9 waiting, about 1,160 tokens/s). 105,950 thinking requests since 11-25,
    86M tokens, median 470. Runaway thinking is small: 0.7% of requests pass 6,144 tokens (2% of tokens); a
    2,048-token cap would save 15%. Every pass sends low effort except `claims-extract --fill-empty` (server
    default depth by design: median 12,288 = the cap, 12 to 14 failed requests a wiki, about 1% of tokens).
  - Line-class screen with thinking off, on 600 known MIA lines: 137/150 classes, 53/100 dropped names, 35/349
    right lines changed (112 tokens a request); at low 141/150, 83/100, 18/350 (545). Kept at low.
  - Line-class readings carry 3 to 4 lines a request (one section each); packing sections would save a few
    percent of a wiki at most. `resolve` is 450 to 1,800 ends a wiki at about a second each, as designed.
  - `resolve` proposals were appended to six ledgers unread: of 14 kn8 "their/they" ends given one name, 2 or 3
    are wrong (for example "their relationship" given to one brother); most name one member, which the claims
    rule counts right. Left as applied; the final audits measured the result.
  - Client usage log added (SCRIPTENGINE_LLM_USAGE_LOG, also from `resolve`); the run scripts set it.
  - pytest 1,754 passed, 22 failed (11-25: 1,750 / 16): the 6 more are the embedder not loading in this shell
    (no HF cache path, card held by Qwen); the four gates are owed at the GPU pause with this change added.
- 2026-11-28 16:54: gachiakuta's text pass done, final audit Qwen-read: claims 87.2% (model) / 88.3% (reader),
  events 91.6%, line classes 94.0%, relations 90.0% (first audit: 83.9 / 93.3 / 89.3 / 93.8; the events and
  relations samples differ in size and seed). jigoku reading next on that stream; dorohedoro and hnk in their final audits.
- 2026-11-28 17:19: hnk's text pass done, final audit Qwen-read: claims 89.4% (model) / 92.5% (reader), events
  88.5%, line classes 87.8%, relations 85.9% (first audit 82.1 / 90.4 / 85.7 / 90.3). Events and relations came out
  lower than the first audit on a fresh sample; their faults are to be read before the wiki is called done. berserk2
  reading next on that stream.
- 2026-12-01 23:00 to 2026-12-02 09:30, how to make Qwen's review verdicts correct (plan/QWEN_REVIEW_100_PROMPT.md;
  everything measured is in franchise_kit/tools/qwen_lab/RESULTS.md, verdict files in
  ~/.cache/se-campaign/exp/review100/). kn8 was the working set; glt, cotn, tengoku, zom100 and vagabond were
  held back in two samples (1,745 first-audit rows, 1,571 final-audit rows).
  - A ceiling first: two Opus readers on the same 1,801 unchanged rows agree on 97.7%, and one finds about 70% of
    the faults the other marks. 100% against Opus is not reachable by Opus.
  - The audit tool as committed, on the held-back rows: 92.3% and 92.6% agreement, 85 of 126 and 36 of 63 faults
    found, 91 and 88 right rows marked wrong. Blind adjudication of the 132 first-sample disagreements: 95 to
    Opus, 37 to Qwen, so its real level is near 94.5%.
  - Ten ways of asking, votes and second readings measured. One met the rule against Opus's verdicts: events read
    twice under two opposed stances, wrong only when both say so (events 91.8% to 95.0% and 92.6% to 96.2%, the
    same Opus faults found; on the 231 second-sample rows not shared with the first, false wrongs 9 to 1). The
    adjudication shows it is still a trade: of 6 real event faults only Qwen had caught, it keeps 3. So it is an
    option, `qwen_audit.py --two-readings events` (also `relations`), OFF by default; the tool asks what it asked
    before and earlier Qwen-read scores stay comparable. Owner's call whether to turn it on (about 45% more audit
    time, events scores about 3 points higher).
  - The names note of 1fd43d8f stays (without it 116 false wrongs against 91). A rewritten note that won on kn8
    lost on the held-back wikis and is not used.
  - Pairings: Inkling alone 88.7% and 88.4%, the 35B-A3B alone 89.9% and 90.6%. Required to agree with the 27B, each drops
    false wrongs on events and relations about as a second 27B reading does. One lead: the 35B alone finds 5 of 9
    and 6 of 7 of Opus's wrong event rows where the 27B's reading finds 2 and 1 (with twice the false wrongs); picked after
    the fact and on 16 faults, so not adopted.
  - Review hand-over on the held-back wikis: events 87.7% same verdict, 41 of 103 removals found; relations 78.1%,
    28 of 54. With the audit's names note in the request events fall to 85.5%; relations scored 82.4% and 80.9% in
    two runs against 78.1% and 79.0% without it. The review tool is not stable run to run (unchanged, 23 of 329
    relation rulings moved to or from Opus's verdict on a rerun; the audit repeated 174 of 174), so the note is an option
    (`qwen_review.py --names-note relations`), OFF by default. Both tools ask by default what they asked before.
  - Two leads, not adopted: the 35B as a third vote on audit events (the vote was planned, events alone chosen
    after; 5 of 9 and 2 of 7 faults where a third 27B reading finds 2 and 1), and
    a keep-or-not vote of the review tool, the 27B with the audit's request and the 35B on review relations (more
    removals found and fewer kept rows lost on the held-back wikis and on kn8).
  - The server: nothing was loaded when this started (the 200k profile and the :18080 proxy named in the prompt
    were not running), and the card is left free again. The campaign profile starts with
    `systemd-run --user --unit se-qwen --setenv=PATH="$PATH" --setenv=LANES=8 --setenv=KV=131072 --setenv=CTX=65536
    --setenv=VISION=0 /usr/bin/bash <worktree>/franchise_kit/tools/serve_extract_27b.sh` (the whole path: a unit
    has no working folder).
  - No engine file changed (tools and the lab only), so no gates are owed for this.
- 2026-12-02 11:40 to 13:05, owner: "35B and inkling should be faster than qwen with low thinking, did you use the
  ninfer 35b or not??" and "add the learnings you found from this test in our workflow".
  - It was the ninfer 35B (`build35/apps/ninfer-serve` on `qwen3_6_35b_a3b.ninfer`), and the entry above compared it
    at the wrong settings. Its server log: all 3,446 requests asked for low effort and none had it applied
    (`thinking_control_applied: false`), all sampled with a presence penalty of 1.5 (the model's default; the 27B's
    is 0), on 4 lanes against the 27B's 8. It wrote 1,734 answer tokens a request against 715. One request sent
    eight ways: `low` and no effort field give the same 1,575 tokens, 1,550 of them thinking.
  - Settings fixed on kn8 before any held-back row was rerun (RESULTS.md, "Changes to the plan", 12:21): thinking
    capped at 512 by the server (`--default-thinking-budget 512`), presence penalty 0, 8 lanes. Run as `q35m`; the
    first run stays in the tables, marked. The server log confirms the rerun: penalty 0 and the budget on all
    3,487 requests, 99% of them cut at the cap, so "matched" is a hard cut where the 27B at low chooses to think
    briefly; this build has nothing nearer. Inkling's sampler was right as run (no penalty in its config).
  - At those settings the 35B reads both held-back samples in 16.2 minutes against the 27B's 26.4 (Inkling 6.8):
    the owner is right on speed. It is weaker than the first run and than the 27B: 87.9% and 89.7% agreement, 48
    of 126 and 25 of 63 faults, 127 and 124 false wrongs (first run 89.9% and 90.6%, 63 and 34; the 27B 92.3% and
    92.6%, 85 and 36, 91 and 88).
  - Pairings worked out again from `q35m`: wrong when both say so 93.2% and 95.3% with 38 and 19 faults (two 27B
    readings keep 70 and 35, so over every layer this pairing loses more; on events and relations it is level); the
    planned third vote 92.9% and 94.1%, 81 and 37 faults, 79 and 67 false wrongs (passes on the second sample, a
    trade on the first, as before, and about what a third 27B reading gives, in 16 minutes where that takes 24
    to 29). No pairing meets the rule on both samples; no model swap.
  - The events lead is weaker: in the matched run the 35B alone finds 5 of 9 and 3 of 7 (first run 5 and 6), and
    as the third vote 5 of 9 and 1 of 7, so it holds on one sample. The first run differed in thinking and in the
    penalty together; which one matters was not separated. The second lead (3-way keep-or-not vote on review
    relations) still gains on both counts, by less: 42 against 39 found and 34 against 40 lost held back.
  - Into the workflow: PLAYBOOK_V2.md gains who reads the hand-overs (section 1), five rules (section 3), the
    second-model bullet of section 8 marked tested, and section 9 (how to read a Qwen-read score, what was tried,
    the two options, the review hand-over, second models and how to serve them fairly). LESSONS.md gains ten
    traps. `audit_lab.py --extra` sends request fields; `franchise_kit/tools/qwen_lab/serve_35b_lab.sh` is the
    35B profile (THINK, LANES).
  - The card is free again (se-qwen35 stopped). No engine file changed, so no gates are owed.

