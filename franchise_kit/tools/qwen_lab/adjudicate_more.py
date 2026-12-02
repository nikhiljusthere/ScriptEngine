#!/usr/bin/env python3
"""Round 2: the H1 rows a vote or the arbiter disagrees with Opus on that the first adjudication never saw.

    python franchise_kit/tools/qwen_lab/adjudicate_more.py make   # writes adjudicate/rows_3.md + key_3.json
    (a blind reader writes adjudicate/rulings_3.jsonl: {"n": .., "verdict": "right|wrong", "why": ..})

The first adjudication ruled only on rows where `names1` and Opus disagree, so it leans toward `names1`: a row
where `names1` agreed with Opus and both were wrong never reached it. Same header and row format as rows_1.md;
the readers are shown in a random order.
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

from router import ADJ, PROMPTS, adjudicated, features, fit, prob, truth, votes
from score import get_settings

ROOT = Path.home() / ".cache/se-campaign/exp/review100/held"


def passages(md: str) -> dict[str, str]:
    """Row id -> the block (page heading, passage, rows) it sits in."""
    out = {}
    for block in re.split(r"\n(?=### Page: )", md):
        for rid in re.findall(r"^\[([A-Z]+\d+)\]", block, flags=re.M):
            out[rid] = block.split("\nRows:")[0].strip()
    return out


def row_line(block_md: str, rid: str) -> str:
    m = re.search(rf"^\[{rid}\].*$", block_md, flags=re.M)
    return m.group(0) if m else f"[{rid}]"


def main() -> None:
    g1 = truth("H1")
    a1 = adjudicated(g1)
    v1, base = votes(ROOT, "H1")
    layers = sorted({k[2] for k in g1})
    w = fit([(features(k, v1[k], layers), int(g1[k] == "wrong")) for k in g1 if g1[k] in ("right", "wrong") and k in v1])
    preds = {f"ge{c}": {k: "wrong" if x >= c else "right" for k, x in v1.items()} for c in (3, 4)}
    preds["arbiter"] = {k: "wrong" if prob(w, features(k, v1[k], layers)) >= 0.28 else "right" for k in v1}
    todo = sorted({k for p in preds.values() for k in g1
                   if g1[k] in ("right", "wrong") and p.get(k) != g1[k] and base.get(k) == g1[k] and a1[k] == g1[k]})
    series_root = Path(get_settings().series_root)
    header = (ADJ / "rows_1.md").read_text().split("## The rows")[0].replace("(file 1 of 2)", "(file 3)")
    out, key = [header + "## The rows\n"], {}
    rng = random.Random(3)
    for n, k in enumerate(todo, start=1):
        series, folder, layer, packet, rid = k
        pdir = series_root / series / "packets" / folder
        md = (pdir / f"{packet}.md").read_text()
        opus = {r["id"]: r for r in json.loads((pdir / f"{packet}.out.json").read_text())["rows"]}[rid]
        other = "wrong" if opus["verdict"] == "right" else "right"
        note = ""
        for p in PROMPTS:
            rows = json.loads((ROOT / p / series / folder / f"{packet}.out.json").read_text())["rows"]
            r = next((r for r in rows if r["id"] == rid), None)
            if r and r["verdict"] == other:
                note = r.get("note", "")
                break
        readers = [("opus", opus["verdict"], opus.get("note", "")), ("qwen", other, note)]
        rng.shuffle(readers)
        lines = [f"---\n#### Row {n} (layer: {layer}, wiki: {series})\n", passages(md).get(rid, ""), "",
                 f"Row: {row_line(md, rid)}", ""]
        for i, (_, verdict, why) in enumerate(readers, start=1):
            lines.append(f"- reader {i}: {verdict}" + (f" ({why})" if verdict == "wrong" and why else ""))
        out.append("\n".join(lines) + "\n")
        key[str(n)] = {"series": series, "folder": folder, "packet": packet, "id": rid, "layer": layer,
                       "reader1": readers[0][0], "opus": opus["verdict"], "qwen": other}
    (ADJ / "rows_3.md").write_text("\n".join(out))
    (ADJ / "key_3.json").write_text(json.dumps(key, indent=1))
    print(f"{len(todo)} rows -> {ADJ / 'rows_3.md'}")


if __name__ == "__main__":
    if sys.argv[1:] != ["make"]:
        raise SystemExit(__doc__)
    main()
