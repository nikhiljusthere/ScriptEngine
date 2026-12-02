#!/usr/bin/env python3
"""Score Qwen's review rulings against the rulings two stronger readers and their adjudicator gave.

    python franchise_kit/tools/qwen_lab/score_review.py --root <folder> --series cotn tengoku [--ref base] [--md file]
        [--runs base base:strict base:K base:R]   (run:rule rules on the two readings without the third)

<root>/<run>/<series>/ is a copy of reports/<series>/review holding only the packets (`<layer>_NNN.jsonl`) and what
`qwen_review.py --dir` wrote beside them. Never run `qwen_review.py` on reports/<series>/review itself where it
holds the stronger readers' files: it writes, and may delete, `<layer>_adjudicator_NNN.verdicts.jsonl`.

A row's final ruling is the adjudicator's where there is one, else the ruling both readers gave, as
`review_packets.py collect` takes it. Rows the truth leaves in dispute are not scored.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from score import sign_test  # noqa: E402


STRICT = {"remove": 2, "correct": 1, "keep": 0}


def final(folder: Path, layer: str, rule: str = "tool") -> dict[int, dict]:
    """rule: `tool` (the adjudicator's file where there is one, else the agreed ruling), or worked out here from
    the two readings alone: `K`, `R`, `strict` (the stricter of the two), `lenient` (the milder)."""
    given: dict[int, dict[str, dict]] = {}
    for path in sorted(folder.glob(f"{layer}_*_[0-9][0-9][0-9].verdicts.jsonl")):
        reader = path.name.split("_")[1]
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                ruling = json.loads(line)
                to = {k: v for k, v in (ruling.get("to") or {}).items() if v not in (None, "")}
                verdict = ruling.get("verdict")
                # collect's own rule: a correction that changes nothing is a keep.
                if verdict == "correct" and not to:
                    verdict = "keep"
                given.setdefault(int(ruling["id"]), {})[reader] = {"verdict": verdict, "to": to}
    out = {}
    for number, readers in given.items():
        if rule != "tool":
            two = [readers[name] for name in ("qwenK", "qwenR") if name in readers]
            if rule in ("K", "R"):
                if f"qwen{rule}" in readers:
                    out[number] = readers[f"qwen{rule}"]
            elif two:
                pick = max if rule == "strict" else min
                out[number] = pick(two, key=lambda r: STRICT.get(r["verdict"], 0))
            continue
        if "adjudicator" in readers:
            out[number] = readers["adjudicator"]
        elif len({json.dumps(r, sort_keys=True) for r in readers.values()}) == 1:
            out[number] = next(iter(readers.values()))
    return out


def measure(root: Path, run: str, series: list[str], layer: str) -> dict[tuple, tuple[dict, dict]]:
    pairs = {}
    run, _, rule = run.partition(":")
    for name in series:
        gold = final(ROOT / "reports" / name / "review", layer)
        got = final(root / run / name, layer, rule or "tool")
        for number, ruling in gold.items():
            pairs[(name, number)] = (ruling, got.get(number) or {"verdict": "unread", "to": {}})
    return pairs


def line(run: str, pairs: dict, ref: dict | None) -> str:
    n = len(pairs)
    agree = sum(g["verdict"] == q["verdict"] for g, q in pairs.values())
    same = sum(g == q for g, q in pairs.values())
    removes = [k for k, (g, _) in pairs.items() if g["verdict"] == "remove"]
    found = sum(pairs[k][1]["verdict"] == "remove" for k in removes)
    keeps = [k for k, (g, _) in pairs.items() if g["verdict"] == "keep"]
    lost = sum(pairs[k][1]["verdict"] == "remove" for k in keeps)
    changed = sum(pairs[k][1]["verdict"] == "correct" for k in keeps)
    unread = sum(q["verdict"] == "unread" for _, q in pairs.values())
    fixed = broken = 0
    if ref:
        for k, (g, q) in pairs.items():
            r = ref.get(k, (g, {"verdict": "unread"}))[1]
            fixed += q["verdict"] == g["verdict"] != r["verdict"]
            broken += r["verdict"] == g["verdict"] != q["verdict"]
    return (f"| {run} | {n} | {agree / max(1, n):.1%} | {same / max(1, n):.1%} | {found} of {len(removes)} | {lost} | "
            f"{changed} | {unread} | {fixed} / {broken} ({sign_test(fixed, broken):.2f}) |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--series", nargs="+", required=True)
    parser.add_argument("--runs", nargs="*")
    parser.add_argument("--ref")
    parser.add_argument("--md", type=Path)
    parser.add_argument("--title", default="review")
    args = parser.parse_args()
    runs = args.runs or sorted(p.name for p in args.root.iterdir() if p.is_dir())
    text = []
    for layer in ("events", "relations"):
        measured = {run: measure(args.root, run, args.series, layer) for run in runs}
        ref = measured.get(args.ref) if args.ref else None
        text.append(f"### {args.title}: {layer}, {' '.join(args.series)}" + (f" (against {args.ref})" if ref else "") + "\n\n"
                    "| run | rows ruled | same verdict | same verdict and change | removals found | kept rows removed | "
                    "kept rows changed | unread | fixed / broken (p) |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|\n"
                    + "\n".join(line(run, pairs, ref) for run, pairs in measured.items()) + "\n")
    print("\n".join(text))
    if args.md:
        with args.md.open("a", encoding="utf-8") as handle:
            handle.write("\n".join(text) + "\n")


if __name__ == "__main__":
    main()
