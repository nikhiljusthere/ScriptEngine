export const meta = {
  name: 'reader-fixes',
  description: 'Opus readers rule on the rows the extraction model could not settle: pronoun ends, disputed claims, empty event lines, abilities',
  phases: [{ title: 'Read', detail: 'one reader per packet, verdicts written to disk', model: 'opus' }],
}

// args: {dir, repo, series, notes, packets: [{task|layer, name}]}. `notes` is what a reader must know
// about how this wiki writes (which characters are "they", the page name of a party), in a sentence or two.
const NOTES = args.notes || ''
const DIR = args.dir   // the folder closing_packets.py wrote

const COMMON = `You are a careful human-style reader checking rows that a model took from the fan wiki of the series named in the packet. Work ONLY from the packet file: the passages in it are the wiki's own text. Do not use what you know of the story to add facts, though you may use it to notice that a reading is implausible and then check the passage again.

How to work:
1. Read the whole packet file with the Read tool (it is long: read it in parts with offset/limit until you have seen every row; do not skip any).
2. Rule on EVERY row id in the packet, in order. Each row names the passage line it came from; read that line and the lines before it.
3. Write your verdicts with the Write tool to the output file as one JSON object (shape below). Valid JSON, UTF-8, every id exactly once.
4. Do not edit any other file, do not run git, do not touch the repository.
5. Your final answer is the structured summary only.

${NOTES}`

const TASKS = {
  pron: `TASK: who a pointing word is.
Each row is \`subject | predicate | object\` and asks who or what one pointing word in it ("they", "it", "him", "the group", "this", "herself"...) stands for IN THAT LINE.
For each row give \`is\`: the name or names.
- Write a name exactly as the passage writes it, preferring the fullest form the passage uses ("Mira Voss", "the Star Compass").
- One person, creature, place or thing: one name.
- Several that the passage names: every one of them, and ONLY the ones you can show from the passage are meant at that point of the story. A party whose members change scene by scene must be read from the nearby lines, not assumed.
- If the passage gives the group its own name (a crew, a squad, a named party), give that name alone.
- A reflexive ("herself", "himself", "themselves") is the row's own subject: give that name.
- \`is\` is [] when the passage does not let you tell, or the word stands for no person, creature, place or thing (a whole situation, an empty "it").
- If the thing meant has no proper name but the LINE ITSELF has words for it, you may give those words (copied from the line).
Output file shape: {"rows": [{"id": "P1", "is": ["Name"], "note": "few words, only when not obvious"}]}`,

  disp: `TASK: rule on disputed rows.
Each row is \`subject | predicate | object\`, one thing its numbered line is said to state. Under each row is what automated readers proposed. Those proposals were right about half the time: treat them as a hint of where to look, never as the answer. Their commonest mistakes: reading the singular "they" of one character as a group or as someone else; wanting to swap a name for a longer phrase; wanting to remove a true row because it leaves out detail.

A row is \`keep\` unless it has one of these four faults:
1. WRONG ONE: the subject or object names someone or something that is not who the line means there. \`correct\` with the right name.
2. TURNED AROUND: who did it is stored as who it was done to. \`correct\` both sides.
3. NOT SAID: the line says it did not happen, or the predicate was cut so it says something the line does not. \`remove\`.
4. MISSING OBJECT: the object is (nothing) or None though the line plainly names who or what it is done to. \`correct\` with the object.
These are all fine and are \`keep\`: a row naming one member of a group; a name standing for one of its kind or its part; the person spoken to as the object of asks/tells/informs; a clause kept as the object; another tense; the wiki's page name for something the line calls otherwise (see the notes above); a row that leaves out detail.
\`remove\` only when the row is false of the line and no correction makes it true.
In \`to\` give only what changes: "subject" and/or "object". Each is ONE name as the passage writes it (never a list, never a pronoun), or for a thing with no name the LINE'S OWN words copied exactly. If the fix would put a plain phrase where a named character or place stands and the named one is not actually wrong, that is \`keep\`.
If the line is about several people and a person is missing a row, you may add rows in "add": [{"subject": "...", "predicate": "...", "object": "..."}] with the predicate in the line's own words.
Output file shape: {"rows": [{"id": "D1", "verdict": "keep", "to": {}, "add": [], "note": "few words"}]}`,

  claim: `TASK: check rows whose names had to be worked out.
Each row is \`subject | predicate | object\`, one thing its numbered line is said to state. These rows were chosen because a name in them is not written in the line itself (an earlier reader worked out a "he", "she" or "they"), or a side is still a pointing word or a description ("it", "the group", "the boy"). Most are right. Your job is to catch the ones where the wrong person was named, and to name the one meant where a pointing word or description was left.

A row is \`keep\` unless it has one of these faults:
1. WRONG ONE: the subject or object names someone or something that is not who the line means there (check every pronoun against the lines before it). \`correct\` with the right name.
2. TURNED AROUND: who did it is stored as who it was done to. \`correct\` both sides.
3. NOT SAID: the line says it did not happen, only plans, wishes or orders it, or the predicate was cut so it says something the line does not. \`remove\`.
4. MISSING OBJECT: the object is (nothing) or None though the line plainly names who or what it is done to. \`correct\` with the object.
5. A POINTING WORD OR DESCRIPTION LEFT: a side is "they", "it", "him", "the group", "the boy", "the two" and the passage plainly lets you name who or what is meant. \`correct\` with the name; when several are meant, put the first in \`to\` and give each of the others its own row in "add" (same predicate, same other side). If the passage does not let you tell, or the word stands for a whole situation, \`keep\`.
These are all fine and are \`keep\`: a row naming one member of a group; a name standing for one of its kind or its part; the person spoken to as the object of asks/tells/informs; a clause kept as the object; another tense; the wiki's page name for something the line calls otherwise (see the notes above); a thing with no name described in the line's own words ("the stew", "a trap"); a row that leaves out detail.
In \`to\` give only what changes: "subject" and/or "object". Each is ONE name as the passage writes it (never a list, never a pronoun), or for a thing with no name the LINE'S OWN words.
Output file shape: {"rows": [{"id": "D1", "verdict": "keep", "to": {}, "add": [], "note": "few words, only for correct and remove"}]}`,

  reclass: `TASK: is this line an event?
Each row points at one numbered line that sits in a section that tells the story (a synopsis, a character's history) but is classed as something other than an event. Say what the line mainly is.
\`class\` is one of:
- event: the line says something happened in the story at some point: someone did something, said something to someone, went somewhere, met, fought, died, changed, found out, decided, felt something at that moment. A line that recounts what took place is an event even when it also describes.
- standing state: how things are over a stretch of the story: who or what someone is, a role, rank, relationship, ownership, how a thing works, a rule of the world, a lasting situation.
- trait: a quality of its subject: appearance, personality, habit, skill.
- trivia: about the work rather than the story: a caption, a note on the adaptation or release, a list.
Give \`class\` as "" when the class the row already has is right or a fair reading; give another class only when it is clearly the right one.
When you give "event", also write what the line states as rows in "claims": \`subject\` is who or what does it or undergoes it (ONE name as the passage writes it; work out a pronoun from the lines before; one row for each person when the line is about several); \`predicate\` is the LINE'S OWN WORDS in the line's order (you may leave words out, not add, replace or reorder); \`object\` is who or what it is done to (one name, or the line's own words, or "").
Output file shape: {"rows": [{"id": "N1", "class": "", "claims": [], "note": ""}]}`,

  class: `TASK: check the class of each line.
Each row points at one numbered line and gives the class it is stored under. These lines were picked because the class is in doubt; many are right as they are.
\`class\` is one of:
- event: the line says something happened in the story at some point: someone did something, said something to someone, went somewhere, met, fought, died, changed, found out, decided, felt something at that moment. A line that recounts what took place is an event even when it also describes.
- standing state: how things are over a stretch of the story: who or what someone is, a role, rank, relationship, ownership, where a place or creature is found, how a thing works, a rule of the world, a lasting situation.
- trait: a quality of its subject: appearance, personality, habit, skill, strength, behaviour.
- trivia: about the work rather than the story: names and translations, production, release, adaptation differences, references, where something appears in a chapter or episode, a caption, a list, a quoted line of dialogue or a lyric given as a quote.
Give \`class\` as "" when the stored class is right or a fair reading. Give another class only when it is clearly the right one.
Only when you change a line TO "event", also write what it states as rows in "claims": \`subject\` is who or what does it or undergoes it (ONE name as the passage writes it; work out a pronoun from the lines before; one row for each person when the line is about several); \`predicate\` is the LINE'S OWN WORDS in the line's order (you may leave words out, not add, replace or reorder); \`object\` is who or what it is done to (one name, or the line's own words, or "").
Output file shape: {"rows": [{"id": "N1", "class": "", "claims": [], "note": ""}]}`,

  empty: `TASK: say what each event line states.
Each row points at one numbered line that was classed as an event (something happens in the story) but has no \`subject | predicate | object\` row. Write the rows the line states.
- \`subject\`: who or what does it or undergoes it: ONE name as the passage writes it (work out a pronoun from the lines before). One row for each person when the line is about several.
- \`predicate\`: the LINE'S OWN WORDS, in the line's order; you may leave words out but not add, replace or reorder any ("is attacked by", "tells", "returns to"). The verb's ending may differ.
- \`object\`: who or what it is done to: one name, or the line's own words, or "" when there is none.
- Give every distinct thing the line says happened (often 1 to 3 rows).
- If the line is not really an event (a caption, a heading, a description, a remark about the work), give no claims and set "class" to the right one of: "standing state" (how things are over a stretch of the story), "trait" (a quality of someone), "trivia" (about the work, a caption, a list).
Output file shape: {"rows": [{"id": "E1", "claims": [{"subject": "...", "predicate": "...", "object": "..."}], "class": "", "note": ""}]}`,

  abil: `TASK: check ability rows.
Each row is an ability of a character, read mechanically from a heading on the character's page: the heading became the ability's name, kind was defaulted to "technique" and acquired to "innate". Under it is the text the wiki has under that heading.
Rule on each: 
- \`keep\`: it is an ability, power, skill, weapon or item of that character, and name, kind and acquired are right.
- \`correct\`: it is one, but a field is wrong. \`to\` holds only what changes:
  - "name": a cleaner name when the heading is not the ability's name.
  - "kind": one of technique (something they do or can do), transformation (a form they take), trait (a standing property of their body or mind: immunity, strength, senses, knowledge), item (an object they use or carry: an Artifact, weapon, tool).
  - "acquired": one of innate (theirs by nature or training), copied, inherited, granted (given to them, built into them, or obtained: most Artifacts and items a character came to own).
- \`remove\`: the heading is not an ability of that character at all (a heading about something else).
Decide from the text under the heading.
Output file shape: {"rows": [{"id": "A1", "verdict": "keep", "to": {}, "note": "few words"}]}`,
}

const SCHEMA = {
  type: 'object',
  properties: {
    output_file: { type: 'string' },
    rows_in_packet: { type: 'integer' },
    rows_ruled: { type: 'integer' },
    counts: { type: 'object', additionalProperties: { type: 'integer' } },
    notes: { type: 'string' },
  },
  required: ['output_file', 'rows_in_packet', 'rows_ruled'],
}

const PACKETS = args.packets

phase('Read')
const results = await parallel(PACKETS.map(p => () =>
  agent(
    `${COMMON}\n\n${TASKS[p.task]}\n\nPacket file: ${DIR}/${p.name}.md\nOutput file: ${DIR}/${p.name}.out.json\n\nWhen you have written the output file, re-read it once to confirm it is valid JSON and has one entry for every row id in the packet. Then answer with the summary: output_file, rows_in_packet, rows_ruled, counts (how many of each verdict, or for the pronoun task how many named / left empty), and notes (anything systematic you saw, in two or three sentences).`,
    { label: `read:${p.name}`, phase: 'Read', schema: SCHEMA, model: 'opus', effort: 'medium' },
  ).then(r => ({ packet: p.name, ...(r || { failed: true }) }))
))
return results
