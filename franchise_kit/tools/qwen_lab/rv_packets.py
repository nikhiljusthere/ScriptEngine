#!/usr/bin/env python3
"""Lay a wiki's review rows out as audit packets, so the audit's ways of asking can be tried on them.

    python franchise_kit/tools/qwen_lab/rv_packets.py --series kn8 cotn --out <folder>

The review hand-over's truth has far more removals than an audit has wrong rows (kn8: 63 of 516 events, 22 of 82
relations), so it is where finding a fault is measured best. For each wiki this writes <out>/<series>/
events_1.md and relations_1.md in the shape `closing_packets.py audit` writes, and beside each an .out.json
holding the stronger readers' final ruling as an audit verdict: `keep` is right, `remove` and `correct` are wrong.
Rows the readers left in dispute are left out. Add the folders to samples.json by their whole path.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import qwen_review  # noqa: E402
from score_review import final  # noqa: E402
from scriptengine.index.chunker import split_sentences  # noqa: E402
from scriptengine.ingest import reader  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
parser.add_argument("--series", nargs="+", required=True); parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()
for series in args.series:
    review = ROOT / "reports" / series / "review"
    folder = args.out / series
    folder.mkdir(parents=True, exist_ok=True)
    for layer, tag in (("events", "EV"), ("relations", "RL")):
        gold = final(review, layer)
        rows = [json.loads(line) for packet in sorted(review.glob(f"{layer}_[0-9][0-9][0-9].jsonl"))
                for line in packet.read_text(encoding="utf-8").splitlines() if line.strip()]
        rows = [row for row in rows if row["id"] in gold]
        if not rows:
            continue
        passages: dict[tuple, list[dict]] = {}
        for row in rows:
            passages.setdefault((row.get("page") or "", row.get("section") or "", row.get("passage") or ""), []).append(row)
        text, verdicts = [], []
        for (page, section, passage), group in passages.items():
            sentences = split_sentences(passage) or [passage]
            folded = [reader._fold(s) for s in sentences]
            text.append(f"### Page: {page} | Section: {section}\nPassage (lines 1 to {len(sentences)} of {len(sentences)}):\n"
                        + "\n".join(f"{i}. {s}" for i, s in enumerate(sentences, 1)) + "\n\nRows:")
            for row in group:
                quote = reader._fold(row.get("quote") or "")
                at = next((i for i, s in enumerate(folded, 1) if quote and quote in s), 1)
                shown = qwen_review.shown(layer, row).replace(' -- quote: "', ' -- quote: "')
                text.append(f"[{tag}{row['id']}] (line {at}): {shown}")
                verdicts.append({"id": f"{tag}{row['id']}", "verdict": "right" if gold[row["id"]]["verdict"] == "keep" else "wrong",
                                 "note": gold[row["id"]]["verdict"]})
            text.append("")
        (folder / f"{layer}_1.md").write_text("\n".join(text), encoding="utf-8")
        (folder / f"{layer}_1.out.json").write_text(json.dumps(
            {"reader": "the review's final rulings (two stronger readers and their adjudicator)", "rows": verdicts},
            ensure_ascii=False, indent=1), encoding="utf-8")
        print(series, layer, len(verdicts), "rows,", sum(v["verdict"] == "wrong" for v in verdicts), "not kept")
