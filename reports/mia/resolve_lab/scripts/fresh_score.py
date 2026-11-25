"""v3 on the fresh group sample against two blind readers; also how often the readers agree with each other."""
import json, re, sys
D = sys.argv[1]
items = {x["n"]: x for x in json.load(open(f"{D}/items.json"))}
v3 = {int(k): v for k, v in json.load(open(f"{D}/v3.json")).items()}
A = {r["n"]: r for r in json.load(open(f"{D}/out_A.json"))}; B = {r["n"]: r for r in json.load(open(f"{D}/out_B.json"))}
f = lambda s: re.sub(r"\s*\(.*?\)$", "", re.sub(r"^(the|a|an)\s+", "", str(s).lower().strip()))
def S(n, m): return {f(items[n]["words"])} if m == "keep" else {f(x) for x in m}
def score(name, got):
    for r in (A, B):
        tp = fp = fn = ex = k = 0
        for n, b in r.items():
            if b["means"] == "unsure": continue
            want, have = S(n, b["means"]), {f(x) for x in (got(n) or [])}
            k += 1; ex += have == want; tp += len(have & want); fp += len(have - want); fn += len(want - have)
        print(f"{name:12} vs {'A' if r is A else 'B'}: n={k} exact {ex} ({ex/k:.0%}) precision {tp/max(1,tp+fp):.2f} recall {tp/max(1,tp+fn):.2f}")
score("v3", lambda n: v3.get(n))
score("reader A", lambda n: None if A[n]["means"] == "unsure" else list(S(n, A[n]["means"])))
both = [n for n in A if A[n]["means"] != "unsure" and B[n]["means"] != "unsure"]
agree = [n for n in both if S(n, A[n]["means"]) == S(n, B[n]["means"])]
print(f"readers agree exactly on {len(agree)} of {len(both)} both settled")
for n in sorted(items):
    a, b = A[n]["means"], B[n]["means"]
    mark = "v3=A=B" if a != "unsure" and S(n, a) == S(n, b) == {f(x) for x in (v3.get(n) or [])} else ""
    if not mark: print(f"{n:2} {items[n]['words']!r}: v3={v3.get(n)} A={a} B={b}")
