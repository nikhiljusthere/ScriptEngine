"""Score e6 answers. A list answer is right only when the reader's name is in it and no name falls outside the
reader's set for that line. Policy for the projection: Qwen's answer replaces the stored end only when it names
someone and says sure; on population counts (2,599 kept worked-out names, 36 changed; 184 pointing words named, 1,629 left)."""
import json, sys, collections
sys.path.insert(0, sys.argv[1])
from readerset import build
from scriptengine.config import series_paths
from scriptengine.stores.facts import FactStore
from scriptengine import ledger
paths = series_paths("mia"); store = FactStore(paths.facts_db); store.__enter__()
def canon(n):
    n = str(n or "").strip(); node = ledger._node(store, n) or (ledger._node(store, n[4:]) if n.lower().startswith("the ") else None)
    return (node[1] if node else n).lower()
types = {r[0].lower(): r[1] for r in store.connection.execute("select n.name, d.page_type from nodes n join documents d on d.id = n.document_id")}
index, verdict, sets = build(canon, str(paths.root) + "/ledger.jsonl")
out = json.load(open(sys.argv[2]))
POP = {("worked", "kept"): 2599, ("worked", "changed"): 36, ("pointing", "changed"): 184, ("pointing", "kept"): 1629}
GROUPS = {"hello abyss", "hail hex", "umbra hands", "ganja", "the three sages", "the village of iruburu"}  # group pages the readers used as an end
THEY = {"nanachi", "gaburoon", "moogie", "majikaja", "mepopohon", "wakuna", "enbelietz", "frapam", "shurekaka", "doni"}
def judge(o):
    page, h, subj, pred, obj = json.loads(index[o["id"]]["key"])
    rs = sets.get((page, h, pred, o["side"]), set())
    said = [canon(x) for x in (o["is"] or [])]; said = [x for x in said if x not in ("", "cannot tell", "no one")]
    truth = canon(o["truth"]) if o["truth"] else None
    if o["failed"]: return "failed", rs, said
    if not said: return "cannot tell", rs, said
    if tuple(o["group"]) == ("pointing", "kept"): return "names someone", rs, said
    if truth in said and set(said) <= rs: return "right", rs, said
    if truth and (types.get(truth) not in ("character", "creature") or truth in GROUPS) and all(types.get(x) in ("character", "creature") for x in said): return "convention: reader named a group or thing", rs, said
    if truth in said: return "right + extra names", rs, said
    if set(said) <= rs: return "another reader name", rs, said
    return "wrong name", rs, said
groups = [("worked", "kept"), ("worked", "changed"), ("pointing", "changed"), ("pointing", "kept")]
combos = sorted({(o["effort"], o["arm"]) for o in out})
for eff, arm in combos:
    rows = [o for o in out if o["effort"] == eff and o["arm"] == arm]
    print(f"\n== effort {eff}, arm {arm} ({ {'P':'passage','K':'passage + cards','F':'passage + cards + tellings + anime cast + section names','S':'F, one name'}[arm] }): {len(rows)} requests, {sum(o['tokens'] for o in rows)} tokens")
    proj = collections.Counter()
    for g in groups:
        rs_ = [o for o in rows if tuple(o["group"]) == g]
        if not rs_: continue
        t = collections.Counter(judge(o)[0] for o in rs_)
        they = [o for o in rs_ if (canon(o["truth"]) if o["truth"] else "") in THEY or canon(o["stored"]) in THEY]
        tt = collections.Counter(judge(o)[0] for o in they)
        print(f"   {g}: {len(rs_)} {dict(t)}" + (f"   | they-character rows {len(they)}: {dict(tt)}" if they else ""))
        # policy: replace / name only when sure and naming someone
        acted = [o for o in rs_ if o.get("sure") is True and judge(o)[2]]
        good = sum(judge(o)[0] in ("right", "another reader name") for o in acted if g[1] == "changed")
        bad = sum(judge(o)[0] in ("wrong name", "right + extra names") for o in acted if g[1] == "changed") if g[1] == "changed" else 0
        if g == ("worked", "kept"): bad = sum(judge(o)[0] not in ("right",) for o in acted)
        if g == ("pointing", "kept"): proj["pointing words named where the reader left them (unverified)"] += round(len(acted) / len(rs_) * POP[g])
        else:
            proj["fixes"] += round(good / len(rs_) * POP[g]); proj["breaks"] += round(bad / len(rs_) * POP[g])
    print("   projected on the whole layer, policy 'replace only when sure':", dict(proj))
    p2 = collections.Counter()
    for g in groups:
        rs_ = [o for o in rows if tuple(o["group"]) == g]
        if not rs_: continue
        for o in rs_:
            verdict_, rs, said = judge(o)
            if g[0] == "worked":
                if not said or canon(o["stored"]) in said: continue      # stored name kept
                if g[1] == "changed": p2["fixes" if verdict_ in ("right", "another reader name") else "breaks"] += POP[g] / len(rs_)
                else: p2["breaks"] += POP[g] / len(rs_)
            elif g[1] == "changed" and said: p2["fixes" if verdict_ in ("right", "another reader name") else "convention" if verdict_.startswith("convention") else "breaks"] += POP[g] / len(rs_)
            elif said: p2["pointing words named where the reader left them (unverified)"] += POP[g] / len(rs_)
    print("   projected, policy 'keep the stored name when Qwen lists it':", {k: round(v) for k, v in p2.items()})
