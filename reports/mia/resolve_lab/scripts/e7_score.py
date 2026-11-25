"""Score e7 (lookup) answers like e6, with two splits the e6 scorer could not make:
- a reader end that is a group page (its own page with a Members section): Qwen's list is right when every name is a
  listed member or a reader name for the line, and still has to hold the reader's group in spirit;
- "right + extra names": the extras are names stored on the same line under any predicate (the line's own cast) or not.
Usage: e7_score.py SCRATCH OLD(e6_full.json) NEW.json [NEW2.json ...]"""
import json, sys, collections, re
exec(open(sys.argv[1] + "/e6_score.py").read().split("groups = [")[0].replace("out = json.load(open(sys.argv[2]))", ""))
from scriptengine.ingest import meaning
pool = meaning.NamePool(store); con = store.connection
members = {}
for title, txt in con.execute("select d.title, s.text from sections s join documents d on d.id = s.document_id where s.breadcrumb like 'Members%'"):
    members.setdefault(title.lower(), set()).update(canon(n) for n in pool.mentioned(txt or ""))
line_cast = collections.defaultdict(set)
for page, h, s, o in con.execute("select doc_title, content_hash, subject_name, object_name from claims"):
    for n in (s, o):
        if n: line_cast[(page, h)].add(canon(n))
def judge7(o):
    o = {**o, "is": [re.sub(r"\s*\((unnamed|debut)\)$", "", str(x), flags=re.I) for x in (o["is"] or [])] if o["is"] else o["is"]}
    v, rs, said = judge(o)
    if v == "cannot tell" and o["is"] and all(str(x).strip().lower() == "no one" for x in o["is"]): return "no one (a thing, not a person)", said
    truth_ = canon(o["truth"]) if o["truth"] else None
    if v not in ("right", "failed", "cannot tell", "names someone") and any(x in members for x in said):
        # a group's page named for its members: right when the group holds the reader's name (or the reader named the group)
        flat = set().union(*[members.get(x, {x}) for x in said])
        if truth_ in flat and flat - set(said) <= members.keys() | flat: return "right: named as the group", said
    page, h, *_ = json.loads(index[o["id"]]["key"])
    truth = canon(o["truth"]) if o["truth"] else None
    # names the wiki uses for a character that the store has no alias for (checked in the wiki's text, 2026-11-25):
    # Jiruo's lead "addressed as Leader by his students"; Chapter 003 Synopsis "Riko, calling the boy 'Robot-kun'"
    truth = {"robot-kun": "reg", "leader": "jiruo"}.get(truth, truth)
    if v not in ("right", "failed", "cannot tell", "names someone") and said and truth in said and set(said) <= rs | {truth}: return "right: a name the store lacks", said
    # "her arm" -> the reader wrote "Riko's arm", Qwen wrote whose it is
    if truth and len(said) == 1 and re.match(r"^(his|her|their|its|one of (his|her|their))\b", str(o["stored"]), re.I) and truth.startswith(said[0] + "'s ") or (truth and truth.startswith("one of " + said[0] + "'s ") if said else False):
        return "right: whose (stored a possessive)", said
    if v.startswith("convention") and truth in members:
        return ("right: the group's members" if set(said) <= members[truth] | rs else "group: names outside its members"), said
    if v == "right + extra names":
        return ("right + others the line names" if set(said) <= line_cast[(page, h)] | rs else "right + names not on the line"), said
    return v, said
old = json.load(open(sys.argv[2]))
G = [("worked", "kept"), ("worked", "changed"), ("pointing", "changed"), ("pointing", "kept")]
def table(rows, label):
    print(f"\n== {label}: {len(rows)} answers, {sum(o.get('tokens', 0) for o in rows)} decoded tokens" + (f", {sum(len(o.get('looks') or []) for o in rows)} lookups ({sum(any(l.get('cut') for l in o.get('looks') or []) for o in rows)} rows hit a cut)" if rows and "looks" in rows[0] else ""))
    for g in G:
        rs_ = [o for o in rows if tuple(o["group"]) == g]
        if rs_: print(f"   {g[0]}/{g[1]} {len(rs_)}: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(judge7(o)[0] for o in rs_).most_common()))
for eff, arm in (("low", "F"), ("none", "S")):
    table([o for o in old if o["effort"] == eff and o["arm"] == arm], f"before: arm {arm}, effort {eff}, no lookups")
for f in sys.argv[3:]:
    table(json.load(open(f)), f"lookups: {f.rsplit('/', 1)[-1]}")
