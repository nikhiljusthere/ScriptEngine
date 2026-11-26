export const meta = {
  name: 'blind-audit',
  description: 'Opus readers blind-audit samples of the final rows of a series, layer by layer',
  phases: [{ title: 'Audit', detail: 'one reader per packet, verdicts written to disk', model: 'opus' }],
}

// args: {dir, repo, series, notes, packets: [{task|layer, name}]}. `notes` is what a reader must know
// about how this wiki writes (which characters are "they", the page name of a party), in a sentence or two.
const NOTES = args.notes || ''
const DIR = args.dir   // the folder closing_packets.py wrote
// Where the verdict files go; the packet folder unless given. A reader in a worktree session may be refused a path
// outside it (tengoku and vagabond final audits, 2026-11-26): give a scratch folder and copy the files after checking ids.
const OUT = args.out || DIR
const REPO = args.repo // the checkout, for the rubric files

const COMMON = `You are auditing rows stored about the fan wiki of the series named in the packet. Each row was taken from one line of a wiki passage. Your job is to say, row by row, whether the row is RIGHT by the rule below, reading it against the passage in the packet. This is a blind audit: you are not told what anyone else thought of the row, and most rows may well be right. Do not be lenient and do not hunt for faults that are not there.

Evidence is the passage in the packet only: not another page, not the anime, not what you know of the story. (You may use what you know to notice something odd and then check the passage again.) ${NOTES}

How to work:
1. Read the whole packet file with the Read tool, in parts (offset/limit) until you have seen every row. Do not skip any.
2. Give every row id a verdict: "right", "wrong", or "unsure" (only when the passage truly does not settle it).
3. Write the verdicts with the Write tool to the output file as one JSON object: {"rows": [{"id": "XX1", "verdict": "right", "note": ""}]}. For "wrong" and "unsure" the note says in a few words what is wrong and what it should be. Every id exactly once, valid JSON.
4. Do not edit any other file and do not run git.
5. Re-read your output file once to confirm it parses and covers every id, then answer with the summary only.`

const RULES = {
  events: `LAYER: events. A row is \`subject | verb | object -- quote\`, with the verb from a fixed list (met, arrived, fought, awakened, saved, departed, killed, sealed). Before you start, read these two files, which define what a right row is: ${REPO}/scriptengine/ingest/event_guideline.md (sections A to G) and ${REPO}/series/${args.series}/RUBRIC.md. The test: the row is right when the sentence its quote is in, read in its passage, states it under those rules. A row whose object is shown as "(none: this verb takes no object)" is right when the subject did that (arrived, awakened) and the place or other party is simply not stored.`,
  relations: `LAYER: relationships. A row is "\`character\` is the \`relation\` of \`other\`" with the quote it was taken from. Before you start, read ${REPO}/series/${args.series}/RUBRIC.md (it has a section on relationships if any; the one test at the top applies). The row is right when the sentence the quote is in, read in its passage, states that relationship between those two, in that direction. A relation that is only implied by a single event (they once fought, they once met) is not a standing relationship and is wrong.`,
  claims: `LAYER: claims. A row is \`subject | predicate | object\`: one thing its numbered line says happened. The store keeps one row for each person when the line is about several, so a row naming one member of a group is right.
A row is RIGHT unless it has one of these faults:
1. WRONG ONE: the subject or object names someone or something that is not who the line means there.
2. TURNED AROUND: who did it is stored as who it was done to.
3. NOT SAID: the line says it did not happen, only plans/wishes/orders it, or the predicate was cut so it says something the line does not.
4. MISSING OBJECT: the object is (nothing) though the line plainly names who or what it is done to.
5. A side is only a pointing word ("they", "it", "the group", "this") where the passage plainly lets you name who is meant. (If the passage does not let you tell, or the word stands for a whole situation, the row is right as it stands.)
These are all RIGHT: a name standing for one of its kind, or for its part or possession; the person spoken to as the object of asks/tells/informs, or a clause as the object; another tense or a word left out of the predicate; the wiki's page name for something the line calls otherwise (see the notes above); a row that leaves out detail; an end written in the passage's words with a pronoun worked out ("Faputa's injuries" for "her injuries").`,
  meaning: `LAYER: line classes. A row gives the class of one numbered line, and the names the line is about.
\`class\` is one of:
- event: the line says something happened in the story at some point (someone did something, went somewhere, met, fought, died, changed, found out). A line that recounts what took place is an event even when it also describes.
- standing state: how things are over a stretch of the story: who or what someone is, a role, rank, relationship, ownership, where a place or creature is found, how a thing works, a rule of the world.
- trait: a quality of its subject: appearance, personality, habit, skill, strength, behaviour.
- trivia: about the work rather than the story: names and translations, production, release, adaptation differences, references, where something appears, a caption, a list of headings or links, a quoted line of dialogue or a lyric given as a quote.
The class is RIGHT when it is what the line mainly is; where two classes are both fair readings, it is right. It is WRONG only when another class is clearly the right one.
\`about\`: the row is also wrong if a listed name is plainly not in or meant by the line, or if the line's plain main subject (named in the line itself) is missing from the list. A missing name that the line only refers to by a pronoun is not a fault. Say in the note which of the two (class or about) is wrong.`,
  states: `LAYER: state changes. A row says a lasting change happened to WHO, taken from the numbered line:
- \`life: dies\` / \`life: lives again\`: that person or creature dies, or comes back to life.
- \`form: becomes X\`: they turn into X or come to be X for good (a creature, a rank, a kind of being, a role).
- \`holds: gains X\` / \`holds: loses X\`: they come to have X, or no longer have it (a thing, a body part, an ability).
- \`belongs: joins X\` / \`belongs: leaves X\`: they join or part from a group or a person's company.
- \`place: enters X\` / \`place: leaves X\`: they come to be at that place, or no longer are.
A row is RIGHT when the line states that this change happened, to that one, in the story. It is WRONG when the line only plans, wishes, fears, tries, asks for or imagines it; when it is a figure of speech or a passing feeling; when it happened to someone else; when WHO is not who the line means; or when the value (X) is not what they became, gained, lost, joined, entered or left.`,
  flashback: `LAYER: lines told later than they happened. Each row says its numbered line is backstory or a flashback: the story TELLS it in the chapter given, but it HAPPENED earlier than the main events around where it is told, and (where a bound is stored) before the events of the chapter named as the bound. "Found by" says how the row was derived: "order" (its History subsection cites later chapters than the subsections after it), "heading" (the subsection is named as early life or a flashback), "words" (the line itself says flashback, years ago, in the past).
A row is RIGHT when the line, read in its section, tells of something that took place before the present of the story at the point where it is told: a character's early life, a past event recalled, a flashback sequence, history from before the main story. It is WRONG when the line's own event belongs to the present of the story where it is told (for example a line in an "Early Life" section that has moved on to the present, or a line that merely mentions the past while its event is present). If the stored bound is plainly impossible from the passage (the line clearly happens after that chapter's events), that is also wrong; if you cannot judge the bound from the passage, judge only whether the line is backstory.`,
}

const SCHEMA = {
  type: 'object',
  properties: {
    output_file: { type: 'string' },
    rows_in_packet: { type: 'integer' },
    right: { type: 'integer' },
    wrong: { type: 'integer' },
    unsure: { type: 'integer' },
    notes: { type: 'string' },
  },
  required: ['output_file', 'rows_in_packet', 'right', 'wrong', 'unsure'],
}

phase('Audit')
const results = await parallel(args.packets.map(p => () =>
  agent(
    `${COMMON}\n\n${RULES[p.layer]}\n\nPacket file: ${DIR}/${p.name}.md\nOutput file: ${OUT}/${p.name}.out.json\n\nSummary to answer with: output_file, rows_in_packet, right, wrong, unsure, and notes (the kinds of fault you saw, in two or three sentences).`,
    { label: `audit:${p.name}`, phase: 'Audit', schema: SCHEMA, model: 'opus', effort: 'medium' },
  ).then(r => ({ packet: p.name, ...(r || { failed: true }) }))
))
return results
