#!/usr/bin/env python3
"""Round 2, tests 1 and 2: the vote band, a Qwen-first router, and a learned arbiter, from stored runs only.

    python franchise_kit/tools/qwen_lab/router.py --root ~/.cache/se-campaign/exp/review100/held [--md out.md]

Five 27B prompts were run on both held-back samples. For each row the number of them that say "wrong" (0-5) is
the vote. The script reports, for each vote, how many rows land there and how often the truth says wrong; then
simulates a router that accepts the vote's verdict outside a band and sends the band to a stronger reader (the
stored truth verdict stands in for that read, so a routed row is counted right by construction: the number is the
share of rows that would need a human or stronger read). The band is chosen on H1 and reported on H2.

On H1 every number is also given against the adjudicated truth (Opus's verdict, replaced on the 132 rows two
blind adjudicators ruled).

The arbiter is a logistic regression on the five votes and the layer, fitted on H1 and tested on H2, with its
threshold chosen on H1 to find no fewer faults than the committed tool there.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from score import truth, verdicts

PROMPTS = ["names1", "names3", "stanceK", "stanceR", "examples"]
ADJ = Path.home() / ".cache/se-campaign/exp/review100/adjudicate"


def adjudicated(gold: dict) -> dict:
    key = json.loads((ADJ / "key.json").read_text())
    ruled = {}
    for f in ("rulings_1.jsonl", "rulings_2.jsonl"):
        for line in (ADJ / f).read_text().splitlines():
            r = json.loads(line)
            ruled[str(r["n"])] = r["verdict"]
    out = dict(gold)
    hit = 0
    for n, k in key.items():
        tk = (k["series"], k["folder"], k["layer"], k["packet"], k["id"])
        if tk in out and ruled.get(n) in ("right", "wrong"):
            out[tk] = ruled[n]
            hit += 1
    assert hit == len(key), (hit, len(key))
    # Round 2's second adjudication: rows the votes or the arbiter disagree with Opus on that the first never saw.
    if (ADJ / "key_3.json").exists() and (ADJ / "rulings_3.jsonl").exists():
        key3 = json.loads((ADJ / "key_3.json").read_text())
        ruled3 = {str(json.loads(l)["n"]): json.loads(l)["verdict"]
                  for l in (ADJ / "rulings_3.jsonl").read_text().splitlines() if l.strip()}
        assert set(ruled3) == set(key3), "rulings_3 does not cover key_3"
        for n, k in key3.items():
            out[(k["series"], k["folder"], k["layer"], k["packet"], k["id"])] = ruled3[n]
    return out


def votes(root: Path, sample: str):
    runs = [verdicts(root, p, sample) for p in PROMPTS]
    if any(r is None for r in runs):
        raise SystemExit(f"a prompt run is missing for {sample}")
    return {k: sum(r.get(k) == "wrong" for r in runs) for k in runs[0]}, runs[0]


def counts(pred: dict, gold: dict, routed: set = frozenset()) -> dict:
    keys = [k for k, v in gold.items() if v in ("right", "wrong")]
    faults = [k for k in keys if gold[k] == "wrong"]
    found = sum(k in routed or pred.get(k) == "wrong" for k in faults)
    false = sum(k not in routed and pred.get(k) == "wrong" for k in keys if gold[k] == "right")
    missed = len(faults) - found
    return {"rows": len(keys), "faults": len(faults), "found": found, "false": false,
            "errors": false + missed, "routed": len(routed & set(keys))}


def fmt(name: str, c: dict) -> str:
    acc = 1 - c["errors"] / c["rows"]
    return (f"| {name} | {c['routed']} ({c['routed'] / c['rows']:.1%}) | {c['found']} of {c['faults']} | "
            f"{c['false']} | {c['errors']} | {acc:.1%} |")


HEAD = ("| reader | routed to a stronger read | faults found | right rows marked wrong | errors | accuracy |\n"
        "|---|---:|---:|---:|---:|---:|")


def band_table(v: dict, gold: dict) -> list[str]:
    out = ["| votes for wrong (of 5) | rows | truth says wrong | share wrong |", "|---:|---:|---:|---:|"]
    for n in range(6):
        ks = [k for k, x in v.items() if x == n and gold.get(k) in ("right", "wrong")]
        w = sum(gold[k] == "wrong" for k in ks)
        out.append(f"| {n} | {len(ks)} | {w} | {w / max(1, len(ks)):.1%} |")
    return out


def route(v: dict, lo: int, hi: int, cut: int) -> tuple[dict, set]:
    """Votes in [lo, hi] go to a stronger read; elsewhere wrong when votes >= cut."""
    pred = {k: ("wrong" if x >= cut else "right") for k, x in v.items()}
    return pred, {k for k, x in v.items() if lo <= x <= hi}


# --- a small logistic regression, no new dependency -------------------------------------------------------------

def features(k: tuple, x: int, layers: list[str]) -> list[float]:
    return [1.0, x / 5] + [float(k[2] == layer) for layer in layers] + [float(x == n) for n in range(6)]


def fit(rows: list[tuple[list[float], int]], steps: int = 3000, lr: float = 0.5, l2: float = 1e-3) -> list[float]:
    w = [0.0] * len(rows[0][0])
    for _ in range(steps):
        g = [0.0] * len(w)
        for f, y in rows:
            p = 1 / (1 + math.exp(-sum(a * b for a, b in zip(w, f))))
            for i, a in enumerate(f):
                g[i] += (p - y) * a
        w = [wi - lr * (gi / len(rows) + l2 * wi) for wi, gi in zip(w, g)]
    return w


def prob(w: list[float], f: list[float]) -> float:
    return 1 / (1 + math.exp(-sum(a * b for a, b in zip(w, f))))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--md", type=Path)
    args = ap.parse_args()

    g1, g2 = truth("H1"), truth("H2")
    a1 = adjudicated(g1)
    v1, base1 = votes(args.root, "H1")
    v2, base2 = votes(args.root, "H2")
    out = []

    out += ["### Vote bands (five 27B prompts)", "", "**H1, against Opus**", ""] + band_table(v1, g1)
    out += ["", "**H1, against the adjudicated truth**", ""] + band_table(v1, a1)
    out += ["", "**H2, against Opus**", ""] + band_table(v2, g2)

    # Bands to try, chosen on H1. The cut decides the rows outside the band.
    bands = [(lo, hi, cut) for lo in range(6) for hi in range(lo, 6) for cut in (lo, hi + 1)
             if not (lo == 0 and hi == 5)]
    out += ["", "### Router: band chosen on H1, reported on H2", ""]
    for budget in (0.05, 0.10, 0.20):
        best = None
        for lo, hi, cut in bands:
            pred, routed = route(v1, lo, hi, cut)
            c = counts(pred, g1, routed)
            if c["routed"] / c["rows"] <= budget and (best is None or c["errors"] < best[0]["errors"]):
                best = (c, (lo, hi, cut))
        c1, (lo, hi, cut) = best
        pred2, routed2 = route(v2, lo, hi, cut)
        c2 = counts(pred2, g2, routed2)
        pa, ra = route(v1, lo, hi, cut)
        ca = counts(pa, a1, ra)
        out += [f"**Budget {budget:.0%} of rows: band {lo}-{hi} votes routed, wrong outside it at >= {cut}**", "",
                HEAD, fmt("H1 vs Opus (chosen here)", c1), fmt("H1 vs adjudicated", ca), fmt("H2 vs Opus", c2), ""]

    out += ["**References (no routing)**", "", HEAD,
            fmt("committed tool, H1 vs Opus", counts(base1, g1)),
            fmt("committed tool, H1 vs adjudicated", counts(base1, a1)),
            fmt("committed tool, H2 vs Opus", counts(base2, g2))]
    for cut in (3, 4, 5):
        p1 = {k: "wrong" if x >= cut else "right" for k, x in v1.items()}
        p2 = {k: "wrong" if x >= cut else "right" for k, x in v2.items()}
        out += [fmt(f">= {cut} of 5, H1 vs Opus", counts(p1, g1)),
                fmt(f">= {cut} of 5, H1 vs adjudicated", counts(p1, a1)),
                fmt(f">= {cut} of 5, H2 vs Opus", counts(p2, g2))]

    # Arbiter: fit on H1 (Opus truth), threshold so H1 faults found >= the committed tool's; test on H2.
    layers = sorted({k[2] for k in list(g1) + list(g2)})
    train = [(features(k, v1[k], layers), int(g1[k] == "wrong")) for k in g1 if g1[k] in ("right", "wrong") and k in v1]
    w = fit(train)
    base_found = counts(base1, g1)["found"]
    p1 = {k: prob(w, features(k, v1[k], layers)) for k in v1}
    thr = max(t / 100 for t in range(1, 100)
              if counts({k: "wrong" if p >= t / 100 else "right" for k, p in p1.items()}, g1)["found"] >= base_found)
    lab1 = {k: "wrong" if p >= thr else "right" for k, p in p1.items()}
    lab2 = {k: "wrong" if prob(w, features(k, v2[k], layers)) >= thr else "right" for k in v2}
    out += ["", f"### Learned arbiter (votes + layer; fitted on H1, threshold {thr:.2f} set to match the committed "
            "tool's H1 faults found)", "", HEAD,
            fmt("arbiter, H1 vs Opus (fitted here)", counts(lab1, g1)),
            fmt("arbiter, H1 vs adjudicated", counts(lab1, a1)),
            fmt("arbiter, H2 vs Opus", counts(lab2, g2))]

    text = "\n".join(out)
    print(text)
    if args.md:
        args.md.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
