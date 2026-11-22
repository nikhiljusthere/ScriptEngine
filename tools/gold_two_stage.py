"""What would two readings score, given runs already on disk?

    tools/mia/se tools/gold_two_stage.py --deep <pred_default.jsonl> \
        --screen none=<pred_events_none.jsonl> --screen low=<pred_events_low.jsonl>

The events pass can read a window twice: a cheap screen that only decides
whether the window states any event, and a careful read of the windows the
screen flagged (`SCRIPTENGINE_EVENTS_READ_EFFORT`). This scores that design
without running it: the careful run's rows are kept for the windows a screen
flagged and dropped for the rest, and the result goes through
`tools/eval_extraction.py`, the scorer behind every other number on this gold.

Screens are also tried in pairs (a window either one flags is re-read), since
two cheap screens can cost less than one dear one and miss fewer windows.

Reported per screen: windows re-read, windows the careful run found events in
that the screen let go, and recall / precision / F1. The last row, `all`, is
the careful run alone: what the screen has to match.

It is a simulation of the second reading, not of the first: the screens are
real runs. Whether today's server still gives the careful run its stored score
is a separate question, answered by running `gold_bench.py events:default`.
"""

from __future__ import annotations

import argparse
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402


def load(path: str) -> dict[str, dict]:
    rows = (json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip())
    return {row["id"]: row for row in rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--series", default="jjk")
    parser.add_argument("--deep", required=True, help="predictions of the careful reading, every window")
    parser.add_argument("--screen", action="append", default=[], metavar="NAME=PATH")
    parser.add_argument("--set", default="dev", choices=("dev", "blind"))
    args = parser.parse_args()

    training = series_paths(args.series).root / "training"
    gold_arguments = (
        ["--gold", str(training / "gold_v6_blind" / "gold_blind_v6.jsonl")] if args.set == "blind"
        else ["--gold-dir", str(training / "recall_gold_v3")]
    )
    deep = load(args.deep)
    deep_flagged = {key for key, row in deep.items() if row.get("events")}
    flagged: dict[str, set[str]] = {}
    for item in args.screen:
        name, _, path = item.partition("=")
        flagged[name] = {key for key, row in load(path).items() if row.get("events")}
    screens = dict(flagged)
    for one, two in itertools.combinations(flagged, 2):
        screens[f"{one}|{two}"] = flagged[one] | flagged[two]
    screens["all"] = set(deep)

    print(f"{len(deep)} windows; the careful run finds events in {len(deep_flagged)}")
    with tempfile.TemporaryDirectory() as scratch:
        for name, keep in screens.items():
            target = Path(scratch) / "pred.jsonl"
            target.write_text("".join(
                json.dumps({"id": key, "events": row.get("events", []) if key in keep else []}) + "\n"
                for key, row in deep.items()
            ), encoding="utf-8")
            scored = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "eval_extraction.py"), "--series", args.series,
                 *gold_arguments, "--pred", str(target)],
                capture_output=True, text=True, check=False,
            )
            result: dict = {}
            for line in scored.stdout.splitlines():
                if line.strip().startswith("{"):
                    result = json.loads(line)
            print(
                f"screen {name:22} re-read {len(keep & set(deep)):3d}  let go {len(deep_flagged - keep):3d}"
                f"  R {result.get('core_recall', 0):.3f}  P {result.get('precision', 0):.3f}  F1 {result.get('f1', 0):.3f}"
            )


if __name__ == "__main__":
    main()
