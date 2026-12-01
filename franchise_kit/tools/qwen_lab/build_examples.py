#!/usr/bin/env python3
"""Worked examples for the `examples` variant, drawn from one wiki's audit that a stronger reader ruled on.

    python franchise_kit/tools/qwen_lab/build_examples.py --series <name> --folder first-audit [--wrong 6 --right 4]

Writes examples_dev.json beside this file: for each layer, rows with the line they came from, the reader's verdict
and note. The draw is seeded and not picked by hand, so the examples are whatever that reader's rulings were. The
variant must then be scored on other wikis only.
"""
import argparse, json, random, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2])); sys.path.insert(0, str(HERE.parent))
import qwen_audit as tool
from scriptengine.config import get_settings

parser = argparse.ArgumentParser()
parser.add_argument("--series", required=True); parser.add_argument("--folder", default="first-audit")
parser.add_argument("--wrong", type=int, default=6); parser.add_argument("--right", type=int, default=4)
args = parser.parse_args()
folder = Path(get_settings().series_root) / args.series / "packets" / args.folder
out, rng = {}, random.Random(20261201)
for layer, packets in json.loads((folder / "manifest.json").read_text()).items():
    pool = {"wrong": [], "right": []}
    for packet in packets:
        md, verdict_file = folder / f"{packet}.md", folder / f"{packet}.out.json"
        if not verdict_file.exists():
            continue
        marks = {r["id"]: r for r in json.loads(verdict_file.read_text())["rows"]}
        for head, lines in tool.blocks(md.read_text()):
            numbered = dict(re.findall(r"^(\d+)\. (.*)$", head, re.M))
            for line in lines:
                found = re.match(r"^\[([A-Z]{2}\d+)\] \(line (\d+)\): (.*)$", line)
                if not found or found.group(1) not in marks or found.group(2) not in numbered:
                    continue
                mark = marks[found.group(1)]
                if mark["verdict"] in pool and len(numbered[found.group(2)]) <= 420:
                    pool[mark["verdict"]].append({"line": numbered[found.group(2)], "row": found.group(3),
                                                  "verdict": mark["verdict"], "note": mark.get("note", "")})
    chosen = rng.sample(pool["wrong"], min(args.wrong, len(pool["wrong"]))) + rng.sample(pool["right"], min(args.right, len(pool["right"])))
    rng.shuffle(chosen)
    if chosen:
        out[layer] = chosen
(HERE / "examples_dev.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print({layer: (sum(r["verdict"] == "wrong" for r in rows), sum(r["verdict"] == "right" for r in rows)) for layer, rows in out.items()})
