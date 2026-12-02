#!/usr/bin/env python3
"""Round 2, test 3: code that finds the review hand-over's commonest misses, and how precise each finder is alone.

    python franchise_kit/tools/qwen_lab/triggers.py --series kn8            # where the finders were built
    python franchise_kit/tools/qwen_lab/triggers.py --series glt cotn tengoku zom100 vagabond --runs base base_r2

Each finder reads one stored row (its verb or relation, ends and quote) and names the one ruling that settles it.
Built from kn8's review rulings only. For each finder: rows it fires on, how many of those the stronger readers
removed or corrected (its precision), and with --runs, how many of those removals each review-tool run already
found. A finder is worth a model question only where it is precise and the tool misses what it finds.
Nothing here names a series: the words are English, the verb and relation names are the layer's own.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from score_review import final  # noqa: E402

REPORTS = Path("/home/goblin/ScriptEngine/reports")
RUNS = Path.home() / ".cache/se-campaign/exp/review100/review"

PURPOSE = re.compile(r"\b(to (save|rescue|kill|stop|destroy|defeat|protect|help|fight|attack|meet|find|escape)|"
                     r"in order to|so (as|that) to|tr(y|ies|ied|ying) to|attempt\w*|apparent(ly)?|seem(s|ed)?|"
                     r"would|could|might|may|plan(s|ned)? to|want(s|ed)? to|intend\w*|took action|about to|"
                     r"threaten\w*|vow\w*|promis\w*|offer\w* to)\b", re.I)
PRESENCE = re.compile(r"\b(present|attend\w*|witness\w*|watch\w*|found by|rush\w* (to|toward)|head\w* (to|toward)|"
                      r"comes|came|was there|in the room|alongside)\b", re.I)
TRANSFORM = re.compile(r"\b(transform\w*|revert\w*|manifest\w*|turns? (back )?into|form)\b", re.I)
WEAK_FIGHT = re.compile(r"\b(spar\w*|fac(e|ed|es|ing)|defend\w*|stall\w*|aid\w*|alongside|vs\.?|train\w*|"
                        r"confront\w*|wrestl\w*|shield)\b", re.I)
DEATH = re.compile(r"\b(kill\w*|death|died|dies|dead|slain|slay\w*|murder\w*|execut\w*|lost (his|her|their) life)\b",
                   re.I)
STANDING_SOFT = re.compile(r"\b(respect\w*|trust\w*|ask\w*|request\w*|offer\w*|expect\w*|impl(y|ied|ies)|concern\w*|"
                           r"admir\w*|compar\w*|feel\w*|feelings|seem\w*|together)\b", re.I)


def finders(layer: str, row: dict) -> list[str]:
    q = row.get("quote") or ""
    hits = []
    if layer == "events":
        verb, obj = row.get("verb"), row.get("object")
        if PURPOSE.search(q):
            hits.append("purpose/hedge")
        if verb == "met" and PRESENCE.search(q):
            hits.append("presence as met")
        if verb in ("arrived", "departed") and not obj:
            hits.append("arrived/departed, no place")
        if verb == "arrived" and re.search(r"\battend\w*", q, re.I):
            hits.append("arrived, only attended")
        if verb == "awakened" and TRANSFORM.search(q):
            hits.append("awakened, only a transformation")
        if verb == "fought" and WEAK_FIGHT.search(q):
            hits.append("fought, no attack stated")
        if verb == "killed" and not DEATH.search(q):
            hits.append("killed, no death in quote")
    else:
        rel = row.get("relation") or row.get("verb")
        if rel in ("subordinate", "superior", "mentor", "student", "friend", "rival", "romantic") and STANDING_SOFT.search(q):
            hits.append("standing relation, soft words only")
        if PURPOSE.search(q):
            hits.append("purpose/hedge")
    return hits


def rows_of(folder: Path, layer: str) -> dict[int, dict]:
    out = {}
    for p in sorted(folder.glob(f"{layer}_[0-9][0-9][0-9].jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", nargs="+", required=True)
    ap.add_argument("--runs", nargs="*", default=[])
    ap.add_argument("--md", type=Path)
    args = ap.parse_args()
    out = []
    for layer in ("events", "relations"):
        stats: dict[str, dict] = {}
        total = {"rows": 0, "notkept": 0}
        for s in args.series:
            gold = final(REPORTS / s / "review", layer)
            rows = rows_of(REPORTS / s / "review", layer)
            got = {run: final(RUNS / run / s, layer) for run in args.runs}
            for n, g in gold.items():
                total["rows"] += 1
                notkept = g["verdict"] != "keep"
                total["notkept"] += notkept
                hits = finders(layer, rows.get(n, {})) or []
                for h in set(hits) | ({"any finder"} if hits else set()):
                    st = stats.setdefault(h, {"fires": 0, "notkept": 0, **{r: 0 for r in args.runs},
                                              **{r + ":lost": 0 for r in args.runs}})
                    st["fires"] += 1
                    st["notkept"] += notkept
                    for run in args.runs:
                        q = got[run].get(n, {}).get("verdict", "unread")
                        if notkept and q in ("remove", "correct"):
                            st[run] += 1
                        if not notkept and q in ("remove", "correct"):
                            st[run + ":lost"] += 1
        out.append(f"### Finders, {layer}, {' '.join(args.series)}: {total['rows']} rows, "
                   f"{total['notkept']} not kept by the readers\n")
        head = "| finder | fires | not kept by readers (precision) |" + "".join(
            f" {r}: of those, not kept | {r}: kept rows it rules against |" for r in args.runs)
        out.append(head)
        out.append("|---|---:|---:|" + "---:|---:|" * len(args.runs))
        for h, st in sorted(stats.items(), key=lambda kv: -kv[1]["fires"]):
            cells = "".join(f" {st[r]} | {st[r + ':lost']} |" for r in args.runs)
            out.append(f"| {h} | {st['fires']} | {st['notkept']} ({st['notkept'] / st['fires']:.0%}) |{cells}")
        out.append("")
    text = "\n".join(out)
    print(text)
    if args.md:
        with args.md.open("a", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
