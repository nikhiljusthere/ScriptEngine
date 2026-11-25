"""v3 (and v2) against the blind read: same / close (members overlap) / differ / reader unsure; by kind."""
import json, sys, collections, glob, re
S = sys.argv[1]
items = {x["n"]: x for x in json.load(open(f"{S}/blind/items.json"))}
key = {int(k): v for k, v in json.load(open(f"{S}/blind/key_final.json")).items()}
v2 = {(r["id"], r["side"]): r["is"] for r in json.load(open(sys.argv[2]))}
blind = {}
for f in glob.glob(f"{S}/blind/out_*.json"):
    for r in json.load(open(f)): blind[r["n"]] = r
fold = lambda s: re.sub(r"^(the|a|an)\s+", "", re.sub(r"\s+", " ", str(s).lower().strip()))
def verdict(got, b, words):
    m = b["means"]
    if m == "unsure": return "reader unsure"
    want = {fold(words)} if m == "keep" else {fold(x) for x in m}
    have = {fold(x) for x in (got or [])}
    if not have: return "no answer"
    if have == want: return "same"
    if have & want: return "close"
    return "differ"
by = collections.defaultdict(collections.Counter); lines = []
for n, b in sorted(blind.items()):
    k = key[n]; g = "group" if k["kind"] in ("group", "two_groups", "subset") else "other"
    a3, a2 = verdict(k["v3"], b, items[n]["words"]), verdict(v2.get((k["id"], k["side"])), b, items[n]["words"])
    by[("v3", g)][a3] += 1; by[("v2", g)][a2] += 1
    if a3 != "same": lines.append(f"{n:3} {a3:7} v2={a2:7} {k['kind']:10} {items[n]['words']!r} v3={k['v3']} blind={b['means']} | {b.get('quote','')[:90]}")
for k, c in sorted(by.items()): print(k, dict(c))
print("\n".join(lines))
