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
import importlib
from scriptengine.ingest import resolve as R2
src = json.load(open(sys.argv[3]))
old = {(m["id"], m["side"]): m for m in src}
store = FactStore(paths.facts_db); store.__enter__()
ov = R2.load_overrides(paths) if hasattr(R2, "load_overrides") else {}
ctx = R2.Context(store, ov)
out = []
for cs in take:
    m = meta[cs.key]; o = old[(m["id"], m["side"])]
    if not o.get("answer"): out.append(o); continue
    kind = line_kinds.end_kind(cs.words); kind = R2.line_kinds.END_FILE.get(kind, kind) if False else o["kind"]
    card = ctx.card(cs)
    built = R2.members_of(R2.build(kind, o["answer"], cs.words), kind, o["answer"], cs.words, card, ctx)
    out.append({**o, "is": built, "was": o["is"]})
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False)
print("changed", sum(1 for x in out if x.get("was") is not None and x["was"] != x["is"]))
for x in out:
    if x.get("was") is not None and x["was"] != x["is"]: print(" ", x["kind"], x["stored"], x["was"], "->", x["is"])
