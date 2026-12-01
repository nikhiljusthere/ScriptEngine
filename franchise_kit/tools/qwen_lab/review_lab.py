#!/usr/bin/env python3
"""`qwen_review.py` run on a copy of a wiki's review packets, as it is or with one thing changed.

    python franchise_kit/tools/qwen_lab/review_lab.py --run base --series cotn tengoku --root <folder>
    python franchise_kit/tools/qwen_lab/review_lab.py --run names1 --names v1 --series cotn --root <folder>
    python franchise_kit/tools/qwen_lab/score_review.py --root <folder> --series cotn tengoku --ref base

The packets (`<layer>_NNN.jsonl`) are copied to <root>/<run>/<series>/ and read there, so the stronger readers'
verdict files in reports/<series>/review are never written over. `--names` adds a names note of `audit_lab.py` (v1 is `qwen_audit.py`'s own) to
every request; `--effort` is passed through.
"""
import argparse, shutil, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import qwen_review  # noqa: E402
from audit_lab import names_for  # noqa: E402
from scriptengine.ingest import reader  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
parser.add_argument("--run", required=True); parser.add_argument("--series", nargs="+", required=True)
parser.add_argument("--root", type=Path, required=True); parser.add_argument("--names", choices=("v1", "v2", "v3"))
parser.add_argument("--effort", default="low"); parser.add_argument("--workers", type=int, default=8)
args = parser.parse_args()
plain = reader.prompt_for
for series in args.series:
    folder = args.root / args.run / series
    folder.mkdir(parents=True, exist_ok=True)
    for layer in ("events", "relations"):
        for packet in sorted((ROOT / "reports" / series / "review").glob(f"{layer}_[0-9][0-9][0-9].jsonl")):
            if not (folder / packet.name).exists():
                shutil.copy(packet, folder / packet.name)
    if args.names:
        names = names_for(args.names, series)

        def with_names(*a, _names=names, **k):
            prompt = plain(*a, **k)
            return prompt + _names.note(prompt)

        reader.prompt_for = with_names
    for layer in ("events", "relations"):
        if not list(folder.glob(f"{layer}_[0-9][0-9][0-9].jsonl")):
            continue
        begun = time.time()
        print(f"== {args.run} {series} {layer}", flush=True)
        qwen_review.run(series, layer, folder, args.effort, args.workers)
        print(f"== {args.run} {series} {layer}: {time.time() - begun:.0f}s", flush=True)
    reader.prompt_for = plain
