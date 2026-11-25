"""Score e8 strictly, in the readers' stored form: every end Qwen's answer builds must be one the readers hold for that
line (receipt names, ledger adds, and the corrected rows of the known-answer store), after names are resolved and a
leading the/a/an is dropped. Per kind of end. Usage: e8_score.py SCRATCH e8.json [show_kind,...]"""
import json, sys, collections, re
exec(open(sys.argv[1] + "/e6_score.py").read().split("groups = [")[0].replace("out = json.load(open(sys.argv[2]))", ""))
def norm(x):
    x = re.sub(r"\s*\((unnamed|debut)\)$", "", str(x or "").strip(), flags=re.I)
    x = canon(x); x = {"robot-kun": "reg", "leader": "jiruo"}.get(x, x)  # names the wiki uses that the store lacks (checked)
    return re.sub(r"^(the|a|an|this|that)\s+", "", x.lower()).strip()
def judge8(o):
    page, h, subj, pred, obj = json.loads(index[o["id"]]["key"])
    rs = {norm(x) for x in sets.get((page, h, pred, o["side"]), set())}
    truth = norm(o["truth"]) if o["truth"] else None
    if truth: rs.add(truth)
    got = [norm(x) for x in (o["is"] or []) if norm(x) not in ("", "cannot tell", "no one")]
    if o["failed"]: return "failed"
    if not got: return "no answer"
    if tuple(o["group"]) == ("pointing", "kept"): return "kept as written" if got == [norm(o["stored"])] else "names something (no truth)"
    if set(got) <= rs: return "right" if truth in got else "right (another reader row)"
    if truth in got: return "right + extra"
    return "wrong"
rows = json.load(open(sys.argv[2]))
show = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else set()
tab = collections.defaultdict(collections.Counter)
for o in rows: tab[(o["kind"], "/".join(o["group"]))][judge8(o)] += 1
for k in sorted(tab): print(f"{k[0]:12} {k[1]:17} {sum(tab[k].values()):4}: " + ", ".join(f"{a} {b}" for a, b in tab[k].most_common()))
tot = collections.Counter()
for k, c in tab.items():
    if k[1] == "pointing/changed": tot.update(c)
print("pointing/changed all kinds:", dict(tot))
print("tokens", sum(o.get("tokens", 0) for o in rows), "lookups", sum(len(o.get("looks") or []) for o in rows))
if show:
    from scriptengine.ingest import reader as _r
    from scriptengine.index.chunker import sentence_content_hash as _h
    text = {}
    for sid, doc in store.connection.execute("select s.id, d.title from sections s join documents d on d.id = s.document_id"):
        f = _r.section_text(store, sid)
        for line in (_r._sentences(f[2]) if f else []): text[(doc, _h(line))] = line
    for o in rows:
        v = judge8(o)
        if v not in show or tuple(o["group"]) == ("pointing", "kept"): continue
        page, h, subj, pred, obj = json.loads(index[o["id"]]["key"])
        print(f"\n[{v} | {o['kind']} | {'/'.join(o['group'])}] {page}\n  line: {text.get((page, h), '')[:300]}\n  {subj} | {pred} | {obj}  (asked {o['side']})\n  readers: {sorted(sets.get((page, h, pred, o['side']), set()))} truth {o['truth']}\n  built: {o['is']}  answer: {json.dumps(o.get('answer'), ensure_ascii=False)[:260]}\n  looks: {[(l.get('look'), l.get('title') or l.get('n') or l.get('chapter') or l.get('words')) for l in o.get('looks') or []]}")
