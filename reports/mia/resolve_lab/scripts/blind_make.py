"""Pilot of scriptengine/ingest/resolve.py on the reader-ruled pointing-word ends of Made in Abyss (the e8 cases:
184 the readers named, 100 they left). Writes e8-shaped JSON for e8_score.py. Usage: rs_pilot.py OUT [effort]"""
import json, glob, sys, random, collections
from scriptengine.config import series_paths
from scriptengine.stores.facts import FactStore
from scriptengine.ingest import resolve, reader, pronouns, line_kinds
from scriptengine.index.chunker import sentence_content_hash
from scriptengine import ledger
R = "/mnt/PROJECTS/ScriptEngine-offload/mia_reader_receipts_2026-11-24/worked"
index = json.load(open(R + "/index.json")); verdict = {}
for f in glob.glob(R + "/*.out.json"):
    for r in json.load(open(f))["rows"]: verdict[r["id"]] = r
paths = series_paths("mia")
store = FactStore(paths.facts_db); store.__enter__(); c = store.connection
from scriptengine.ingest import meaning
pool = meaning.NamePool(store)
where = {}
for sid, doc in c.execute("select s.id, d.title from sections s join documents d on d.id = s.document_id"):
    found = reader.section_text(store, sid); lines = reader._sentences(found[2]) if found else []
    for at, line in enumerate(lines): where.setdefault((doc, sentence_content_hash(line)), (sid, at))
def canon(name):
    name = str(name or "").strip()
    node = ledger._node(store, name) or (ledger._node(store, name[4:]) if name.lower().startswith("the ") else None)
    return node[1] if node else name
cases, meta = [], {}
for rid, held in index.items():
    v = verdict.get(rid)
    if not v or v["verdict"] == "remove": continue
    page, h, subj, pred, obj = json.loads(held["key"]); key = (page, h)
    if key not in where: continue
    to = v.get("to") or {}
    for side, name in (("subject", subj), ("object", obj)):
        if not name or pool.node_of(name) is not None: continue
        import re
        if not (pronouns._is_anaphor(name) or re.match(r"^(the|a|an|his|her|their|its|this|that|these|those|one of|some of|both|all)\b", name.strip(), re.I)): continue
        changed = v["verdict"] == "correct" and side in to
        group = ("pointing", "changed" if changed else "kept")
        rk = json.dumps([page, h, subj, pred, obj, side], ensure_ascii=False)
        cases.append(resolve.Case(rk, page, h, where[key][0], where[key][1], side, name, subj or "", pred or "", obj or ""))
        meta[rk] = {"id": rid, "side": side, "group": group, "stored": name, "truth": canon(to[side]) if changed else None}
random.seed(2511)
by = collections.defaultdict(list)
for cs in cases: by[meta[cs.key]["group"]].append(cs)
take = []
for g, rows in by.items():
    random.shuffle(rows); take += rows[: (10**6 if g[1] == "changed" else 100)]
print({str(g): len(r) for g, r in by.items()}, "taking", len(take), collections.Counter(line_kinds.end_kind(x.words) for x in take), flush=True)
store.__exit__(None, None, None)
effort = sys.argv[2] if len(sys.argv) > 2 else "low"
import os
if os.environ.get("ONLY_GROUP"): take = [x for x in take if line_kinds.end_kind(x.words) in ("group","two_groups","subset")]
if os.environ.get("LIMIT"): random.seed(7); take = random.sample(take, int(os.environ["LIMIT"]))
if os.environ.get("DRY"):
    raise SystemExit(0)

import random as rnd
v3 = {(r["id"], r["side"]): r for r in json.load(open("/tmp/claude-1000/-home-goblin-ScriptEngine--claude-worktrees-flawless-dataset-step-3-91beac/395e8de1-319a-4e6d-8982-2352f0342ab8/scratchpad/rs3b_all.json"))}
store = FactStore(paths.facts_db); store.__enter__()
ctx = resolve.Context(store, resolve.load_overrides(paths))
GK = ("group", "two_groups", "subset")
groups = [cs for cs in take if line_kinds.end_kind(cs.words) in GK]
rest = [cs for cs in take if line_kinds.end_kind(cs.words) not in GK]
rnd.seed(25); pick = groups + rnd.sample(rest, 60)
items, chapters, key = [], {}, {}
for n, cs in enumerate(pick, 1):
    sid = cs.section_id if hasattr(cs, "section_id") else None
    found = reader.section_text(store, cs.section_id)
    title, crumb, text = found[0], found[1], found[2]
    line = ctx.line(cs)
    at = text.find(line[:60]); passage = text[max(0, at-2500): at+1500] if at >= 0 else text[:4000]
    card = ctx.card(cs)
    for ch in card.chapters:
        if ch not in chapters:
            chapters[ch] = "\n\n".join(f"## {c}\n{x}" for c, x in ((r[0], r[1]) for r in store.connection.execute(
                "select s.breadcrumb, s.text from sections s join documents d on d.id=s.document_id where d.title=? order by s.ordinal", (ch,))))[:12000]
    other = cs.obj if cs.side == "subject" else cs.subject
    items.append({"n": n, "page": cs.page, "section": crumb, "line": line, "statement": f"{cs.subject or '___'} | {cs.predicate} | {cs.obj or '___'}",
                  "blank_is": cs.side, "words": cs.words, "chapter_pages": card.chapters, "passage": passage})
    m = meta[cs.key]; key[n] = {"id": m["id"], "side": m["side"], "kind": line_kinds.end_kind(cs.words), "v3": v3[(m["id"], m["side"])]["is"], "truth": m["truth"]}
json.dump(items, open("/tmp/claude-1000/-home-goblin-ScriptEngine--claude-worktrees-flawless-dataset-step-3-91beac/395e8de1-319a-4e6d-8982-2352f0342ab8/scratchpad/blind/items.json", "w"), ensure_ascii=False, indent=1)
json.dump(chapters, open("/tmp/claude-1000/-home-goblin-ScriptEngine--claude-worktrees-flawless-dataset-step-3-91beac/395e8de1-319a-4e6d-8982-2352f0342ab8/scratchpad/blind/chapters.json", "w"), ensure_ascii=False, indent=1)
json.dump(key, open("/tmp/claude-1000/-home-goblin-ScriptEngine--claude-worktrees-flawless-dataset-step-3-91beac/395e8de1-319a-4e6d-8982-2352f0342ab8/scratchpad/blind/key.json", "w"), ensure_ascii=False)
print(len(items), "items", len(groups), "group ends", len(chapters), "chapter pages", sum(len(json.dumps(x)) for x in items), "chars")
