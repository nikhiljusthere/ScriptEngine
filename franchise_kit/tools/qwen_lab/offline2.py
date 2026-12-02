#!/usr/bin/env python3
"""Round 2, offline tests from stored runs only.

    python franchise_kit/tools/qwen_lab/offline2.py

A. Recall at a fixed false-wrong budget: for every stored 27B audit run and every vote over the five prompts,
   the faults found, read at the budgets of Opus-level false wrongs. Compares readers at equal false alarms.
B. Flag-only triage on the review hand-over: a row is flagged when any Qwen reading (K and R stances of the
   review tool, in up to four runs) says remove or correct. Nothing is deleted; flagged rows go to a person.
   Reports the flagged share and how many of the readers' removals and corrections fall inside it.
C. A learned arbiter over all eight H1 prompts, trained on four wikis and tested on the fifth, each in turn.
"""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from router import adjudicated, features, fit, prob, truth  # noqa: E402
from score import verdicts  # noqa: E402
from score_review import final  # noqa: E402

HELD = Path.home() / ".cache/se-campaign/exp/review100/held"
REVIEW = Path.home() / ".cache/se-campaign/exp/review100/review"
REPORTS = Path("/home/goblin/ScriptEngine/reports")
FIVE = ["names1", "names3", "stanceK", "stanceR", "examples"]
EIGHT = FIVE + ["evidence", "medium", "rows1"]


def tally(pred, gold):
    keys = [k for k, v in gold.items() if v in ("right", "wrong")]
    return (sum(gold[k] == "wrong" and pred.get(k) == "wrong" for k in keys),
            sum(gold[k] == "right" and pred.get(k) == "wrong" for k in keys))


def part_a() -> list[str]:
    out = ["### A. Faults found at a fixed false-wrong budget", ""]
    for sample, gold_name in (("H1", "Opus"), ("H1", "adjudicated"), ("H2", "Opus")):
        g = truth(sample)
        if gold_name == "adjudicated":
            g = adjudicated(g)
        runs = {n: verdicts(HELD, n, sample) for n in FIVE + ["knn", "inkling", "q35m"]}
        runs = {n: r for n, r in runs.items() if r}
        points = {n: tally(r, g) for n, r in runs.items()}
        five = [runs[n] for n in FIVE]
        keys = list(five[0])
        for c in range(1, 6):
            pred = {k: "wrong" if sum(r.get(k) == "wrong" for r in five) >= c else "right" for k in keys}
            points[f"{c} of 5"] = tally(pred, g)
        for a, b in combinations(FIVE, 2):
            pred = {k: "wrong" if runs[a].get(k) == "wrong" and runs[b].get(k) == "wrong" else "right" for k in keys}
            points[f"{a} AND {b}"] = tally(pred, g)
        faults = sum(v == "wrong" for v in g.values())
        out += [f"**{sample} vs {gold_name}** ({faults} faults). Best faults found with false wrongs at most:", "",
                "| false-wrong budget | best reader | faults found |", "|---:|---|---:|"]
        for budget in (20, 40, 60, 80, 100):
            ok = [(f, -fw, n) for n, (f, fw) in points.items() if fw <= budget]
            if ok:
                f, fw, n = max(ok)
                out.append(f"| {budget} | {n} ({-fw} false) | {f} |")
        base = points["names1"]
        out += ["", f"Committed tool: {base[0]} found at {base[1]} false. Readers that dominate it (no fewer found, no "
                "more false): " + (", ".join(f"{n} ({f}/{fw})" for n, (f, fw) in sorted(points.items())
                                          if n != "names1" and f >= base[0] and fw <= base[1]) or "none"), ""]
    return out


def part_b() -> list[str]:
    out = ["### B. Flag-only triage on the review hand-over (held-back wikis)", "",
           "| layer | readings | rows | flagged | readers' removals inside | readers' corrections inside | kept rows flagged |",
           "|---|---|---:|---:|---:|---:|---:|"]
    series = ["glt", "cotn", "tengoku", "zom100", "vagabond"]
    for layer in ("events", "relations"):
        for runs in (["base"], ["base", "base_r2"], ["base", "base_r2", "names1", "names1_r2"]):
            n = flagged = rem = rem_in = cor = cor_in = keep_f = 0
            for s in series:
                gold = final(REPORTS / s / "review", layer)
                readings = []
                for run in runs:
                    for rule in ("K", "R", "tool"):
                        got = final(REVIEW / run / s, layer, rule)
                        if got:
                            readings.append(got)
                if not readings:
                    continue
                for k, g in gold.items():
                    n += 1
                    flag = any(r.get(k, {}).get("verdict") in ("remove", "correct") for r in readings)
                    flagged += flag
                    if g["verdict"] == "remove":
                        rem += 1
                        rem_in += flag
                    elif g["verdict"] == "correct":
                        cor += 1
                        cor_in += flag
                    else:
                        keep_f += flag
            out.append(f"| {layer} | {'+'.join(runs)} (K, R, final) | {n} | {flagged} ({flagged / n:.0%}) | "
                       f"{rem_in} of {rem} | {cor_in} of {cor} | {keep_f} |")
    return out + [""]


def part_c() -> list[str]:
    g = truth("H1")
    a = adjudicated(g)
    runs = [verdicts(HELD, n, "H1") for n in EIGHT]
    keys = [k for k in g if g[k] in ("right", "wrong")]
    layers = sorted({k[2] for k in keys})

    def feats(k):
        return [1.0] + [float(r.get(k) == "wrong") for r in runs] + [float(k[2] == ly) for ly in layers]

    wikis = sorted({k[0] for k in keys})
    pred = {}
    for w in wikis:
        train = [(feats(k), int(g[k] == "wrong")) for k in keys if k[0] != w]
        wt = fit(train)
        # threshold: on the training wikis, the highest that finds as many faults as names1 does there
        base_found = sum(runs[0].get(k) == "wrong" and g[k] == "wrong" for k in keys if k[0] != w)
        ps = {k: prob(wt, feats(k)) for k in keys if k[0] != w}
        thr = max([t / 100 for t in range(1, 100)
                   if sum(p >= t / 100 and g[k] == "wrong" for k, p in ps.items()) >= base_found] or [0.5])
        for k in keys:
            if k[0] == w:
                pred[k] = "wrong" if prob(wt, feats(k)) >= thr else "right"
    rows = []
    for name, p in (("names1", runs[0]), ("eight-prompt arbiter, leave one wiki out", pred)):
        for gname, gg in (("Opus", g), ("adjudicated", a)):
            f, fw = tally(p, gg)
            rows.append(f"| {name} | {gname} | {f} | {fw} |")
    return ["### C. Learned arbiter over eight prompts, H1, each wiki held out in turn", "",
            "| reader | truth | faults found | false wrongs |", "|---|---|---:|---:|"] + rows + [""]


if __name__ == "__main__":
    text = "\n".join(part_a() + part_b() + part_c())
    print(text)
    (Path.home() / ".cache/se-campaign/exp/review100/tables_offline2.md").write_text(text + "\n")
