import json, glob, sqlite3, collections, sys, re
S = sys.argv[1]
R = "/mnt/PROJECTS/ScriptEngine-offload/mia_reader_receipts_2026-11-24/worked"
index = json.load(open(R + "/index.json")); verdict = {}
for f in glob.glob(R + "/*.out.json"):
    for r in json.load(open(f))["rows"]: verdict[r["id"]] = r
ref = sqlite3.connect(f"file:{S}/rs/series/mia/facts.db?mode=ro", uri=True)
alias = {}
for n, in ref.execute("select name from nodes where is_resolved=1"): alias[n.lower()] = n
for a, n in ref.execute("select a.alias, n.name from aliases a join nodes n on n.id=a.node_id where n.is_resolved=1"): alias.setdefault(a.lower(), n)
canon = lambda x: alias.get(re.sub(r"^(the|a|an)\s+", "", str(x or "").strip().lower()), str(x or "").strip()).lower()
asked = {(d, h) for d, hs in json.load(open(f"{S}/bk_plain/asked.json")) for h in hs}
arms = {}
for arm in ("plain", "kinds"):
    c = sqlite3.connect(f"file:{S}/bk_{arm}/series/mia/facts.db?mode=ro", uri=True)
    rows = collections.defaultdict(list)
    for d, h, s, p, o, nr, m in c.execute("select doc_title, content_hash, subject_name, predicate, object_name, none_reason, model from claims"):
        if (d, h) in asked: rows[(d, h)].append((s, p, o, nr, m))
    arms[arm] = rows
for arm, rows in arms.items():
    allr = [r for v in rows.values() for r in v]
    print(arm, "lines", len(rows), "rows", len(allr), "claims", sum(1 for r in allr if r[1]), "emptied", sum(1 for r in allr if (r[3] or "").startswith("dropped")), "models", collections.Counter(r[4] for r in allr).most_common(3))
hit = collections.Counter(); n = 0
for rid, held in index.items():
    v = verdict.get(rid)
    if not v or v["verdict"] != "correct": continue
    page, h, subj, pred, obj = json.loads(held["key"])
    if (page, h) not in asked: continue
    for side, name in (("subject", subj), ("object", obj)):
        if side not in (v.get("to") or {}): continue
        truth = canon(v["to"][side]); n += 1
        for arm, rows in arms.items():
            ends = {canon(r[0 if side == "subject" else 2]) for r in rows[(page, h)]}
            hit[arm] += truth in ends
            hit[arm + " still unnamed word"] += canon(name) in ends
print("reader-named ends on asked lines", n, dict(hit))
same = diff = 0
for key in arms["plain"]:
    a = sorted(str((r[0], r[1], r[2])) for r in arms["plain"][key]); b = sorted(str((r[0], r[1], r[2])) for r in arms["kinds"].get(key, []))
    same += a == b; diff += a != b
print("lines with identical rows", same, "differ", diff)
