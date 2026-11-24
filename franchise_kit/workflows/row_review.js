export const meta = {
  name: 'row-review',
  description: 'Two readers rule on every row of a small layer (events, relationships), each without seeing the other',
  phases: [{ title: 'Rule', detail: 'two readers per packet, verdicts written to disk', model: 'opus' }],
}

// args: {dir, repo, series, notes, packets: [{layer, name}]}. `dir` is the folder
// `review_packets.py make` wrote (reports/<series>/review); `name` is a packet
// without its extension ("events_001"). Each packet is read twice, by reader A
// and reader B, who write `<layer>_A_<NNN>.verdicts.jsonl` and `..._B_...`.
// `review_packets.py collect` then keeps what both agree on and lists what
// they split on for a third ruling. Rows a reader found missing are in
// `*.added.jsonl`, which `collect` does not read: a person reads them and
// appends the ones that stand to the ledger as `add` lines.
//
// Written 2026-11-24 from how Made in Abyss's 1,216 events and 167
// relationships were ruled on 2026-11-22 (by hand-started readers). This
// script itself has not been run yet: pilot it on one packet first.
const NOTES = args.notes || ''
const DIR = args.dir
const REPO = args.repo

const COMMON = `You are a careful reader ruling on rows that a model took from the fan wiki of the series named in the packet. Before you start, read these two files, which define what a right row is: ${REPO}/scriptengine/ingest/event_guideline.md (sections A to G) and ${REPO}/series/${args.series}/RUBRIC.md.

The packet is a JSON-lines file: one row a line, with an "id", the row itself, the "quote" it was taken from and the "passage" around that quote. Evidence is the passage only: not another page, not the anime, not what you know of the story. (You may use what you know to notice something odd and then check the passage again.) You are not told what anyone else thought of a row, and most rows may well be right. ${NOTES}

How to work:
1. Read the whole packet with the Read tool, in parts if it is long. Do not skip a row.
2. Rule on EVERY row id, in order: "keep", "remove", or "correct".
3. Write your verdicts with the Write tool to the output file, one JSON object a line:
   {"id": 17, "verdict": "keep"}
   {"id": 18, "verdict": "remove", "why": "the sentence names no killer"}
   {"id": 19, "verdict": "correct", "to": {"quote": "..."}, "why": "the next sentence states it"}
   "why" is a few words and is required for remove and correct. In "to" give only what changes.
4. If the passage plainly states a row of this layer that is NOT in the packet, write it to a second file, the output file's name with ".verdicts.jsonl" replaced by ".added.jsonl", one JSON object a line with the row's fields and the quote copied word for word. (The verdict file holds verdicts only: one line for each id and nothing else.)
5. Do not edit any other file and do not run git.
6. Re-read your output file once to confirm every line parses and every id is there, then answer with the summary only.`

const RULES = {
  events: `LAYER: events. A row is \`subject | verb | object -- quote\`, with the verb from a fixed list (met, arrived, fought, awakened, saved, departed, killed, sealed). The row is right ("keep") when the sentence its quote is in, read in its passage, states it under the guideline and the rubric. "correct" when the row is true of the page but a field is wrong (the quote is from another sentence, an end is the wrong one of two named, the verb is a weaker or stronger one than the sentence states). "remove" when no sentence of the passage states it, or the case is still ambiguous after the rules.`,
  relations: `LAYER: relationships. A row reads "\`character\` is the \`relation\` of \`other\`", with the quote it was taken from. "keep" when the sentence the quote is in states that standing relationship between those two, in that direction. "correct" when the two are right and the relation or its direction is wrong. "remove" when the relationship is only implied by a single event, or an end is a group, a place or a thing.`,
  abilities: `LAYER: abilities. A row is an ability of a character. "keep" when the character's page states it as theirs under its ability section, by the rubric's rule for this wiki.`,
}

const SCHEMA = {
  type: 'object',
  properties: {
    output_file: { type: 'string' },
    rows_in_packet: { type: 'integer' },
    keep: { type: 'integer' },
    remove: { type: 'integer' },
    correct: { type: 'integer' },
    added: { type: 'integer' },
    notes: { type: 'string' },
  },
  required: ['output_file', 'rows_in_packet', 'keep', 'remove', 'correct'],
}

phase('Rule')
const jobs = args.packets.flatMap(p => ['A', 'B'].map(reader => ({ ...p, reader })))
const results = await parallel(jobs.map(p => () => {
  // "events_001" -> "events_A_001.verdicts.jsonl", the name `collect` reads the reader from.
  const number = p.name.split('_').pop()
  const out = `${DIR}/${p.layer}_${p.reader}_${number}.verdicts.jsonl`
  return agent(
    `${COMMON}\n\n${RULES[p.layer]}\n\nPacket file: ${DIR}/${p.name}.jsonl\nOutput file: ${out}\n\nSummary to answer with: output_file, rows_in_packet, keep, remove, correct, added, and notes (the kinds of fault you saw, and any case the rubric does not settle, in two or three sentences).`,
    { label: `rule:${p.name}:${p.reader}`, phase: 'Rule', schema: SCHEMA, model: 'opus', effort: 'medium' },
  ).then(r => ({ packet: p.name, reader: p.reader, ...(r || { failed: true }) }))
}))
return results
