#!/usr/bin/env python3
"""Round 2, offline: Opus with the Qwen vote beside it (is a differently-wrong second reader worth having?), and
where the 3-of-5 vote's remaining errors sit, by layer and by vote, against the adjudicated H1 truth.

    python franchise_kit/tools/qwen_lab/ensemble.py
"""
from pathlib import Path
from collections import Counter
from router import adjudicated, counts, truth, votes, HEAD, fmt

ROOT = Path.home() / ".cache/se-campaign/exp/review100/held"
g1 = truth("H1"); a1 = adjudicated(g1); v1, base1 = votes(ROOT, "H1")
keys = [k for k in a1 if a1[k] in ("right", "wrong")]
opus = {k: g1[k] for k in g1}
q3 = {k: "wrong" if v1[k] >= 3 else "right" for k in v1}
print("### Opus with Qwen beside it, H1 vs adjudicated (Opus's own errors are visible only where adjudicated)\n")
print(HEAD)
print(fmt("Opus alone", counts(opus, a1)))
print(fmt("Qwen 3 of 5 alone", counts(q3, a1)))
for n in (5, 4, 3):
    union = {k: "wrong" if opus.get(k) == "wrong" or v1.get(k, 0) >= n else "right" for k in keys}
    print(fmt(f"Opus OR Qwen {n} of 5", counts(union, a1)))
both = {k: "wrong" if opus.get(k) == "wrong" and v1.get(k, 0) >= 1 else "right" for k in keys}
print(fmt("Opus AND at least 1 Qwen prompt", counts(both, a1)))
# Opus + router: rows where Opus and the 3-of-5 vote disagree go to a third read (simulated by the adjudicated truth)
dis = {k for k in keys if opus.get(k) != q3.get(k)}
print(fmt("Opus, disagreements with 3-of-5 read a third time", counts(opus, a1, dis)))
print("\n### Where the 3-of-5 vote's errors sit, H1 vs adjudicated\n")
print("| layer | rows | missed faults | false wrongs | error rate |\n|---|---:|---:|---:|---:|")
for layer in sorted({k[2] for k in keys}):
    ks = [k for k in keys if k[2] == layer]
    miss = sum(a1[k] == "wrong" and q3[k] != "wrong" for k in ks)
    fw = sum(a1[k] == "right" and q3[k] == "wrong" for k in ks)
    print(f"| {layer} | {len(ks)} | {miss} | {fw} | {(miss + fw) / len(ks):.1%} |")
print("\n| votes | rows | missed faults | false wrongs |\n|---:|---:|---:|---:|")
for n in range(6):
    ks = [k for k in keys if v1[k] == n]
    print(f"| {n} | {len(ks)} | {sum(a1[k] == 'wrong' and n < 3 for k in ks)} | {sum(a1[k] == 'right' and n >= 3 for k in ks)} |")
