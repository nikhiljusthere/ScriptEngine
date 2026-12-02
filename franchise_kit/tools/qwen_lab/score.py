#!/usr/bin/env python3
"""Score the lab's verdict folders against the stronger reader's verdicts on the same packets.

    python franchise_kit/tools/qwen_lab/score.py --sample H1 --root <folder> --ref names2 \
        [--variants a b] [--combo vote=maj:voteA,voteB,voteC] [--layers] [--md results.md]

For each folder under --root that covers the sample: agreement with the truth, how many of the truth's wrong rows
it also marks wrong (faults found), how many of the truth's right rows it marks wrong (false wrongs), and against
--ref the rows it turned to agreement (fixed) and away from it (broken), with the exact two-sided sign test on the
two. Rows the stronger reader left unsure are not scored. A --combo is worked out here from stored verdicts:
`or` (wrong when any says wrong), `and` (when all do), `maj` (when more than half do), `geN` (when at least N do).
"""

from __future__ import annotations

import argparse
import json
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import get_settings  # noqa: E402

sys.path.insert(0, str(HERE))
from audit_lab import packets_of  # noqa: E402


def load(path: Path) -> dict[str, str] | None:
    if not path.exists():
        return None
    return {row["id"]: row["verdict"] for row in json.loads(path.read_text(encoding="utf-8"))["rows"]}


def truth(sample: str) -> dict[tuple, str]:
    series_root = Path(get_settings().series_root)
    out = {}
    for series, folder, layer, packet in packets_of(sample):
        path = series_root / series / "packets" / folder / f"{packet}.out.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        if str(data.get("reader", "")).startswith("qwen"):
            raise SystemExit(f"{path} was read by Qwen: it is not a truth file")
        for row in data["rows"]:
            out[(series, folder, layer, packet, row["id"])] = row["verdict"]
    return out


def verdicts(root: Path, name: str, sample: str) -> dict[tuple, str] | None:
    out = {}
    for series, folder, layer, packet in packets_of(sample):
        rows = load(root / name / series / Path(folder).name / f"{packet}.out.json")
        if rows is None:
            return None
        for row_id, verdict in rows.items():
            out[(series, folder, layer, packet, row_id)] = verdict
    return out


def combine(op: str, parts: list[dict[tuple, str]]) -> dict[tuple, str]:
    out = {}
    for key in parts[0]:
        marks = [part.get(key, "unsure") for part in parts]
        wrong = sum(mark == "wrong" for mark in marks)
        if all(mark == "unsure" for mark in marks):
            out[key] = "unsure"
        elif ((op == "or" and wrong) or (op == "and" and wrong == len(marks)) or (op == "maj" and wrong * 2 > len(marks))
              or (op.startswith("ge") and wrong >= int(op[2:]))):
            out[key] = "wrong"
        else:
            out[key] = "right"
    return out


def sign_test(fixed: int, broken: int) -> float:
    n = fixed + broken
    if not n:
        return 1.0
    tail = sum(comb(n, k) for k in range(min(fixed, broken) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def cost(root: Path, name: str, sample: str) -> tuple[float, int, int]:
    path = root / name / "meta.jsonl"
    if not path.exists():
        return 0.0, 0, 0
    wanted = {(s, f, p) for s, f, _, p in packets_of(sample)}
    last = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if (record["series"], record["folder"], record["packet"]) in wanted:
            last[(record["series"], record["folder"], record["packet"])] = record
    return (sum(r["seconds"] for r in last.values()), sum(r["requests"] for r in last.values()),
            sum(r["completion_tokens"] for r in last.values()))


def line(name: str, got: dict[tuple, str], gold: dict[tuple, str], ref: dict[tuple, str] | None, layer: str = "") -> dict:
    keys = [k for k, v in gold.items() if v in ("right", "wrong") and (not layer or k[2] == layer)]
    agree = sum(got.get(k) == gold[k] for k in keys)
    faults = [k for k in keys if gold[k] == "wrong"]
    found = sum(got.get(k) == "wrong" for k in faults)
    false = sum(got.get(k) == "wrong" for k in keys if gold[k] == "right")
    unsure = sum(got.get(k, "unsure") == "unsure" for k in keys)
    fixed = broken = 0
    if ref is not None:
        fixed = sum(got.get(k) == gold[k] != ref.get(k) for k in keys)
        broken = sum(ref.get(k) == gold[k] != got.get(k) for k in keys)
    return {"name": name, "rows": len(keys), "agree": agree, "faults": len(faults), "found": found, "false": false,
            "unsure": unsure, "fixed": fixed, "broken": broken, "p": sign_test(fixed, broken)}


def table(rows: list[dict], costs: dict[str, tuple]) -> str:
    out = ["| run | rows | agree | faults found | false wrongs | unsure | fixed / broken (p) | minutes | requests | answer tokens |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        seconds, requests, tokens = costs.get(r["name"], (0, 0, 0))
        spent = f"{seconds / 60:.1f} | {requests:,} | {tokens / 1000:,.0f}k" if requests else " | | "
        out.append(f"| {r['name']} | {r['rows']} | {r['agree'] / max(1, r['rows']):.1%} | {r['found']} of {r['faults']} | "
                   f"{r['false']} | {r['unsure']} | {r['fixed']} / {r['broken']} ({r['p']:.2f}) | {spent} |")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--sample", required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--ref", help="the run the fixed and broken counts are against")
    parser.add_argument("--variants", nargs="*")
    parser.add_argument("--combo", action="append", default=[], help="name=op:a,b,c with op or, and, maj")
    parser.add_argument("--layers", action="store_true", help="a table for each layer too")
    parser.add_argument("--layered", action="append", default=[],
                        help="name=layer:run,...,*:run: each layer's verdicts from the run named for it")
    parser.add_argument("--sweep", action="append", default=[],
                        help="name=a,b,c: a row for every count of those runs that must say wrong")
    parser.add_argument("--md", type=Path, help="append the tables to this file")
    parser.add_argument("--title", default="")
    args = parser.parse_args()
    gold = truth(args.sample)
    names = args.variants or sorted(p.name for p in args.root.iterdir() if p.is_dir())
    runs = {name: got for name in names if (got := verdicts(args.root, name, args.sample)) is not None}
    costs = {name: cost(args.root, name, args.sample) for name in runs}
    for spec in args.combo:
        name, rest = spec.split("=", 1)
        op, parts = rest.split(":", 1)
        members = parts.split(",")
        if any(member not in runs for member in members):
            print(f"(combo {name} skipped: a member does not cover {args.sample})")
            continue
        runs[name] = combine(op, [runs[member] for member in members])
        costs[name] = tuple(sum(costs.get(member, (0, 0, 0))[i] for member in members) for i in range(3))
    for spec in args.layered:
        # name=events:runA,relations:runA,*:runB  takes each layer's verdicts from the run named for it.
        name, parts = spec.split("=", 1)
        source = dict(part.split(":", 1) for part in parts.split(","))
        if any(run not in runs for run in source.values()):
            print(f"(layered {name} skipped: a member does not cover {args.sample})")
            continue
        runs[name] = {key: runs[source.get(key[2], source.get("*"))].get(key, "unsure") for key in gold}
    for spec in args.sweep:
        name, parts = spec.split("=", 1)
        members = [member for member in parts.split(",") if member in runs]
        for need in range(1, len(members) + 1):
            runs[f"{name}: {need} of {len(members)}"] = combine(f"ge{need}", [runs[member] for member in members])
    ref = runs.get(args.ref) if args.ref else None
    layers = [""] + (sorted({k[2] for k in gold}) if args.layers else [])
    text = []
    for layer in layers:
        rows = [line(name, got, gold, ref, layer) for name, got in runs.items()]
        head = f"### {args.title or args.sample}{': ' + layer if layer else ', every layer'}" + (f" (against {args.ref})" if ref else "")
        text.append(head + "\n\n" + table(rows, costs if not layer else {}) + "\n")
    print("\n".join(text))
    if args.md:
        with args.md.open("a", encoding="utf-8") as handle:
            handle.write("\n".join(text) + "\n")


if __name__ == "__main__":
    main()
