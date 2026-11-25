"""Who a worked-out or pointing-word end is, asked of Qwen with three depths of evidence:
A the passage; B + how other pages tell the same chapter; C + the anime scenes of the episode that adapts it.
Known answers: the reader verdicts on the 4,012 worked-out claims."""
import json, glob, collections, re, sys, time, random, sqlite3
from concurrent.futures import ThreadPoolExecutor
from scriptengine.config import series_paths, get_settings
from scriptengine.stores.facts import FactStore
from scriptengine.ingest import reader, meaning, pronouns
from scriptengine.index.chunker import sentence_content_hash
from scriptengine import ledger
from scriptengine.llm.client import LLMClient

OUT = sys.argv[1]; LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 0
R = "/mnt/PROJECTS/ScriptEngine-offload/mia_reader_receipts_2026-11-24/worked"
index = json.load(open(R + "/index.json")); verdict = {}
for f in glob.glob(R + "/*.out.json"):
    for r in json.load(open(f))["rows"]: verdict[r["id"]] = r
paths = series_paths("mia"); settings = get_settings(); client = LLMClient(settings)
store = FactStore(paths.facts_db); store.__enter__(); c = store.connection
pool = meaning.NamePool(store)
text, where = {}, {}
for sid, doc in c.execute("select s.id, d.title from sections s join documents d on d.id = s.document_id"):
    found = reader.section_text(store, sid); lines = reader._sentences(found[2]) if found else []
    for at, line in enumerate(lines):
        k = (doc, sentence_content_hash(line)); text[k] = line; where[k] = (sid, at, lines, found[1] if found else "")
chapter = {(r[0], r[1]): r[2] for r in c.execute("select doc_title, content_hash, chapter from meaning")}
by_chapter = collections.defaultdict(list)
for k, ch in chapter.items():
    if ch and k in text: by_chapter[ch].append(k)
types = {r[0]: r[1] for r in c.execute("select n.name, d.page_type from nodes n join documents d on d.id = n.document_id")}
# manga chapter -> the episodes that adapt it (the wiki's "Adapted From" lists)
adapts = collections.defaultdict(set)
for ep, chap in c.execute("select s.name, t.name from edges e join nodes s on s.id = e.source_id join nodes t on t.id = e.target_id where e.section = 'Adapted From' collate nocase"):
    m = re.search(r"Chapter 0*(\d+)$", chap)
    if m: adapts[m.group(1)].add(ep)
anime = sqlite3.connect(f"file:{paths.root}/anime.db?mode=ro", uri=True)
episode_of = {page: ep for ep, page in anime.execute("select episode, page from videos")}
scenes = collections.defaultdict(list)
for ep, title, summary, chars in anime.execute("select episode, title, summary, characters from scenes"):
    scenes[ep].append((title or "", summary or "", chars or ""))
STOP = set("the a an of to in on at and or by for with from as is are was were be been his her their its he she they it him them that this which who then also after before when while into onto out up down not".split())
words = lambda s: {w for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP and len(w) > 2}
def canon(name):
    name = str(name or "").strip()
    node = ledger._node(store, name) or (ledger._node(store, name[4:]) if name.lower().startswith("the ") else None)
    return node[1] if node else name
random.seed(2511)
cases = []
for rid, held in index.items():
    v = verdict.get(rid)
    if not v or v["verdict"] == "remove": continue
    page, h, subj, pred, obj = json.loads(held["key"]); key = (page, h)
    if key not in text: continue
    line = text[key]; inline = set(pool.mentioned(line)); to = v.get("to") or {}
    for side, name in (("subject", subj), ("object", obj)):
        if not name: continue
        node = pool.node_of(name)
        if node is None:
            if not (pronouns._is_anaphor(name) or re.match(r"^(the|a|an|his|her|their|its|this|that|these|those|one of|some of|both|all)\b", name.strip(), re.I)): continue
            kind = "pointing"
        elif node[1] in inline: continue
        else: kind = "worked"
        changed = v["verdict"] == "correct" and side in to
        group = (kind, "changed" if changed else "kept")
        truth = canon(to[side]) if changed else (node[1] if kind == "worked" else None)
        cases.append({"id": rid, "side": side, "group": group, "stored": name, "truth": truth, "key": key, "pred": pred, "subj": subj, "obj": obj})
by_group = collections.defaultdict(list)
for case in cases: by_group[case["group"]].append(case)
take = {("worked", "changed"): 10**6, ("pointing", "changed"): 10**6, ("worked", "kept"): 150, ("pointing", "kept"): 100}
sample = []
for group, rows in by_group.items():
    random.shuffle(rows); sample += rows[: take[group]]
if LIMIT: random.shuffle(sample); sample = sample[:LIMIT]
print({str(g): len(r) for g, r in by_group.items()}, "sampled", len(sample), flush=True)

SYSTEM = """You say who one side of a statement is. The statement was taken from one line of a fiction-wiki passage. Answer with JSON only: no prose, no code fences.

{"words": "...", "is": "...", "from": "...", "sure": true or false}

- `words`: the words of THE LINE that this side of the statement stands for (a name, "he", "they", "the group", "the creature").
- `is`: who or what those words mean at that point of the story: ONE name from the Names list, spelled as listed. When several are meant, the one the statement is most about. Write "cannot tell" when the evidence does not settle it, and "no one" when the words stand for a whole situation or for something that has no name.
- `from`: copy the few words of the evidence that settle it.
- `sure`: true only if the evidence you copied names that one outright.

Use only what you are shown. Do not use what you know of the story."""

def evidence(case, arm):
    key = case["key"]; sid, at, lines, crumb = where[key]
    lo = max(0, at - 8)
    out = [f"Page: {key[0]}\nSection: {crumb or '(lead)'}\n\nPassage (the line is number {at + 1}):\n" + "\n".join(f"{n + 1}. {lines[n]}" for n in range(lo, min(len(lines), at + 2)))]
    seen = set(pool.mentioned(" ".join(lines[lo:at + 2])))
    ch = chapter.get(key)
    if arm in "BC" and ch:
        mine = words(text[key])
        sib = sorted((k for k in by_chapter[ch] if k[0] != key[0]), key=lambda k: -len(mine & words(text[k])))[:8]
        sib = [k for k in sib if len(mine & words(text[k])) >= 2]
        if sib:
            out.append(f"How other pages of the wiki tell the same chapter (Chapter {ch}):\n" + "\n".join(f"- [{k[0]}] {text[k]}" for k in sib))
            for k in sib: seen |= set(pool.mentioned(text[k]))
    if arm == "C" and ch and re.fullmatch(r"\d+", ch):
        got = []
        for page in adapts.get(ch, ()):
            ep = episode_of.get(page)
            for title, summary, chars in scenes.get(ep, []): got.append((len(words(text[key]) & words(summary)), page, title, summary))
        got = [g for g in sorted(got, reverse=True)[:5] if g[0] >= 2]
        if got:
            out.append("Scenes of the anime episode that adapts this chapter (described from the picture, so less sure than the wiki):\n" + "\n".join(f"- [{p}: {t}] {s}" for _, p, t, s in got))
            for _, p, t, s in got: seen |= set(pool.mentioned(s))
    names = [n for n in seen if types.get(n) in ("character", "creature", "location", "layer", "item") or True]
    subject_page = meaning.subject_of(key[0])
    if pool.node_of(subject_page) and pool.node_of(subject_page)[1] not in names: names.append(pool.node_of(subject_page)[1])
    return "\n\n".join(out), sorted(names)

def one(job):
    case, arm = job
    ev, names = evidence(case, arm)
    other = case["obj"] if case["side"] == "subject" else case["subj"]
    shown = f"(who?) | {case['pred']} | {case['obj'] or '(nothing)'}" if case["side"] == "subject" else f"{case['subj']} | {case['pred']} | (who or what?)"
    prompt = f"{ev}\n\nNames: {'; '.join(names) or '(none)'}\n\nStatement taken from the line: {shown}\nSay who the {case['side'].upper()} of this statement is."
    for _ in range(2):
        try:
            answer, usage = client.complete_with_usage(prompt, system=SYSTEM, temperature=0.0, max_tokens=3072, extra_body={"reasoning_effort": "low"})
            m = re.search(r"\{.*\}", answer, re.S); a = json.loads(m.group(0)) if m else None
            if isinstance(a, dict): return {"id": case["id"], "side": case["side"], "group": case["group"], "stored": case["stored"], "truth": case["truth"], "arm": arm, "is": a.get("is"), "sure": a.get("sure"), "from": a.get("from"), "had_tellings": "How other pages" in ev, "had_anime": "Scenes of the anime" in ev, "tokens": usage.get("completion_tokens", 0)}
        except Exception:  # noqa: BLE001
            pass
    return {"id": case["id"], "side": case["side"], "group": case["group"], "stored": case["stored"], "truth": case["truth"], "arm": arm, "is": None, "sure": None, "tokens": 0}

# ---- e6: the same cases, list answers, three depths of context, at effort none and low ----
import os
from readerset import build
_, _, readersets = build(canon, str(paths.root) + "/ledger.jsonl")
EFFORTS = os.environ.get("EFFORTS", "none,low").split(","); ARMS = os.environ.get("ARMS", "PKF")
P = {"he/him": r"\b(he|him|his|himself)\b", "she/her": r"\b(she|her|hers|herself)\b", "they/them": r"\b(they|them|their|theirs|themself)\b"}
def card_of(name):
    """What the wiki itself says first about a character, and the pronoun its description uses for them."""
    row = c.execute("select page_type, lead from documents where title = ?", (name,)).fetchone()
    if not row or row[0] not in ("character", "creature"): return None
    lead = row[1] or ""
    txt = re.sub(r"“.*?”\s*—[^\n]*?(?=\s{2}|\n|$)", " ", lead, flags=re.S)
    for (t,) in c.execute("select s.text from sections s join documents d on d.id = s.document_id where d.title = ? and (s.breadcrumb like 'Appearance%' or s.breadcrumb like 'Personality%')", (name,)): txt += " " + t
    n = {k: len(re.findall(v, txt, re.I)) for k, v in P.items()}; best = max(n, key=n.get)
    pron = best if n[best] >= 3 and n[best] / (sum(n.values()) or 1) >= 0.6 else None
    ms = list(re.finditer(re.escape(name) + r"[^.\n]{0,40}?\b(is|was|are|were)\b[^.\n]*\.", lead))
    first = ""
    if ms:
        s = ms[0].group(0)
        verb = re.search(r"\b(is|was|are|were)\b", s)
        first = re.sub(r"\s+", " ", name + " " + s[verb.start():]).strip()[:240]
    bits = [f"{name} ({row[0]})"]
    if pron: bits.append(f"the wiki's pronoun for {name}: {pron}")
    if first: bits.append(first)
    return "; ".join(bits)
cards = {t: card_of(t) for (t,) in c.execute("select title from documents where page_type in ('character', 'creature')").fetchall()}
def card(name):
    return cards.get(name)

SYSTEM6 = """You say who one side of a statement is. The statement was taken from one line of a fiction-wiki passage. Answer with JSON only: no prose, no code fences.

{"words": "...", "is": ["..."], "from": "...", "sure": true or false}

- `words`: the words of THE LINE that this side of the statement stands for (a name, "he", "they", "the three of them", "the creature").
- `is`: who those words mean at that point of the story, as a list of names from the Names list, spelled as listed: one name when one is meant, every one of them when the words stand for several ("the three of them"). Write ["cannot tell"] when the evidence does not settle it, and ["no one"] when the words stand for a whole situation or something with no name.
- `from`: copy the few words of the evidence that settle it.
- `sure`: true only if the evidence you copied settles it.

Use only what you are shown."""

def evidence6(case, arm):
    key = case["key"]; sid, at, lines, crumb = where[key]
    base, names = evidence(case, "C" if arm == "F" else "A")
    if arm == "F":
        ch = chapter.get(key)
        if ch and re.fullmatch(r"\d+", ch):
            got = []
            for page in adapts.get(ch, ()):
                ep = episode_of.get(page)
                for title, summary, chars in scenes.get(ep, []): got.append((len(words(text[key]) & words(summary)), page, title, summary, chars))
            got = [g for g in sorted(got, reverse=True)[:5] if g[0] >= 2]
            if got:
                base = base.split("\n\nScenes of the anime")[0]
                base += "\n\nScenes of the anime episode that adapts this chapter (described from the picture, so less sure than the wiki):\n" + "\n".join(f"- [{p}: {t}] {s} (on screen: {ch_ or 'not listed'})" for _, p, t, s, ch_ in got)
                for g in got: names = sorted(set(names) | set(pool.mentioned(g[4] or "")))
        # who the section has named so far, beyond the eight lines shown
        names = sorted(set(names) | set(pool.mentioned(" ".join(lines[:at + 1]))))
    if arm in "KF":
        cs = [card(n) for n in names]; cs = [x for x in cs if x]
        if cs: base += "\n\nWho the named characters are (from their own wiki pages):\n" + "\n".join(f"- {x}" for x in cs)
    return base, names

def ask6(job):
    case, arm, effort = job
    ev, names = evidence6(case, "F" if arm == "S" else arm)
    system = SYSTEM if arm == "S" else SYSTEM6  # S: the full context with the one-name answer of the first test
    shown = f"(who?) | {case['pred']} | {case['obj'] or '(nothing)'}" if case["side"] == "subject" else f"{case['subj']} | {case['pred']} | (who or what?)"
    prompt = f"{ev}\n\nNames: {'; '.join(names) or '(none)'}\n\nStatement taken from the line: {shown}\nSay who the {case['side'].upper()} of this statement is."
    for _ in range(2):
        try:
            answer, usage = client.complete_with_usage(prompt, system=system, temperature=0.0, max_tokens=3072, extra_body={"reasoning_effort": effort})
            m = re.search(r"\{.*\}", answer, re.S); a = json.loads(m.group(0)) if m else None
            if isinstance(a, dict):
                said = a.get("is"); said = [said] if isinstance(said, str) else [str(x) for x in (said or [])]
                return {**{k: case[k] for k in ("id", "side", "group", "stored", "truth")}, "arm": arm, "effort": effort, "is": said, "sure": a.get("sure"), "from": a.get("from"), "tokens": usage.get("completion_tokens", 0), "failed": False}
        except Exception:  # noqa: BLE001
            pass
    return {**{k: case[k] for k in ("id", "side", "group", "stored", "truth")}, "arm": arm, "effort": effort, "is": None, "tokens": 0, "failed": True}

t0 = time.time()
jobs = [(case, arm, eff) for eff in EFFORTS for arm in ARMS for case in sample]
with ThreadPoolExecutor(max_workers=8) as pool_: out = list(pool_.map(ask6, jobs))
json.dump(out, open(OUT, "w"), ensure_ascii=False)
print(f"wall {time.time() - t0:.0f} s; requests {len(out)}; failed {sum(o['failed'] for o in out)}; decoded tokens {sum(o['tokens'] for o in out)}", flush=True)
