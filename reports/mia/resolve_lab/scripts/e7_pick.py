"""Pick the e7 rows: every row arm F at low effort did not get right (changed groups, and kept worked-out names),
plus right rows as controls. Usage: e7_pick.py SCRATCH e6_full.json OUT_ALL.json OUT_PILOT.json"""
import json, sys, random, collections
exec(open(sys.argv[1] + "/e6_score.py").read().split("groups = [")[0])
out = json.load(open(sys.argv[2]))
rows = [o for o in out if o["effort"] == "low" and o["arm"] == "F" and tuple(o["group"]) != ("pointing", "kept")]
miss, right = [], []
for o in rows:
    v = judge(o)[0]
    (right if v == "right" else miss).append({"id": o["id"], "side": o["side"], "group": o["group"], "f_low": v})
random.seed(7)
by = collections.defaultdict(list)
for r in right: by[tuple(r["group"])].append(r)
ctl = []
for g, rs in by.items(): random.shuffle(rs); ctl += rs[:20]
print("missed", collections.Counter((tuple(m["group"]), m["f_low"]) for m in miss))
print("controls", collections.Counter(tuple(c["group"]) for c in ctl))
json.dump(miss + ctl, open(sys.argv[3], "w"))
random.shuffle(miss); pilot = miss[:30] + ctl[:4] + ctl[20:24] + ctl[40:44]
json.dump(pilot, open(sys.argv[4], "w")); print("pilot", len(pilot), "all", len(miss) + len(ctl))
