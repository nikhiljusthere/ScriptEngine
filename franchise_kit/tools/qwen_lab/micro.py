#!/usr/bin/env python3
"""Round 2, test 3b: a single-rule question on each row a finder fires on, folded into the review tool's ruling.

    python franchise_kit/tools/qwen_lab/micro.py run --series kn8 glt cotn tengoku zom100 vagabond --out <file>
    python franchise_kit/tools/qwen_lab/micro.py score --series glt cotn tengoku zom100 vagabond --out <file> --runs base base_r2

Each request holds one row, its passage, and only the ruling its finder names (not the 28,000-character guideline).
The answer is keep or remove. Folded in: a row the micro-question removes is removed; every other row keeps the
review tool's ruling. Scored against the stronger readers' final rulings, beside the review tool alone.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from score import sign_test  # noqa: E402
from score_review import final  # noqa: E402
from triggers import REPORTS, RUNS, finders, rows_of  # noqa: E402

from scriptengine.config import get_settings  # noqa: E402
from scriptengine.llm.client import LLMClient  # noqa: E402

RULES = {
    "purpose/hedge": "A row stores something that HAPPENED. Words of purpose or intent (\"to save\", \"in order to\", "
                     "\"took action to\", \"arrived to\", \"tried to\"), of seeming (\"apparent\", \"seemed\"), of "
                     "possibility (\"would\", \"could\", \"might\"), and threats or promises state that it was meant, "
                     "tried, threatened or possible, not that it was done. Remove the row unless the passage also "
                     "states the act as done. If the act IS stated as done elsewhere in the sentence, keep.",
    "presence as met": "`met` needs contact between the two: they meet, talk, come face to face, deal with each "
                       "other. Being present in the same place, attending, watching, seeing, being found by, or "
                       "rushing toward someone is not a meeting. Remove unless contact between these two is stated.",
    "arrived/departed, no place": "`arrived` and `departed` need the place: the object must be the place reached or "
                                  "left, named in the passage. With no place, or a person as the place, remove.",
    "arrived, only attended": "Attending an event at a place states being there, not arriving. Remove unless the "
                              "passage states the arrival itself.",
    "awakened, only a transformation": "`awakened` is a NEW power or form coming to someone for the first time, or "
                                       "coming back to life. Using a form or ability they already have (transforming "
                                       "into it again, reverting, manifesting it) is not an awakening. Remove "
                                       "unless the passage states it is new or a return to life.",
    "fought, no attack stated": "`fought` needs an attack between the two: hostile blows, a battle against each "
                                "other. Sparring or training, facing or confronting without an attack, defending a "
                                "place, fighting alongside someone, a caption \"A vs B\", or a game is not a fight. "
                                "Remove unless an attack between these two is stated.",
    "killed, no death in quote": "`killed` needs a death stated as happening and caused by the subject. Destroying, "
                                 "pulverizing, leaving someone to die, or a death with no doer named is not it. "
                                 "Remove unless the passage states the subject caused that death.",
    "standing relation, soft words only": "A relation row stores a STANDING relationship stated by the sentence. "
                                          "Respect, trust, admiration, concern, expectations, being asked or offered "
                                          "a role, comparing skills, or doing one thing together do not state "
                                          "command, mentorship, friendship, rivalry or romance. Remove unless the "
                                          "sentence states that relationship itself.",
}

SYSTEM = ("You check one stored row against its passage under ONE rule. Read the passage, then the row, then the "
          "rule. Answer with JSON only: {\"verdict\": \"keep\" or \"remove\", \"why\": \"<short reason>\"}. "
          "Apply only this rule; do not remove a row for any other reason.")


def describe(layer: str, row: dict) -> str:
    if layer == "events":
        return f"{row.get('subject')} | {row.get('verb')} | {row.get('object') or '(nothing)'} -- quote: \"{row.get('quote')}\""
    return f"{row.get('character')} is the {row.get('relation')} of {row.get('other')} -- quote: \"{row.get('quote')}\""


def ask(client: LLMClient, layer: str, row: dict, rule: str) -> dict:
    prompt = (f"Page: {row.get('page', row.get('character', ''))} | Section: {row.get('section', '')}\n"
              f"Passage:\n{row.get('passage', '')}\n\nRow: {describe(layer, row)}\n\nRule: {RULES[rule]}")
    for _ in range(3):
        try:
            text = client.complete(prompt, system=SYSTEM, temperature=0.0, max_tokens=4096,
                                   extra_body={"reasoning_effort": "low"})
        except Exception:  # noqa: BLE001 - a failed request is retried, then counted unread
            time.sleep(5)
            continue
        m = re.search(r"\{[^{}]*\"verdict\"[^{}]*\}", text, re.S)
        if m:
            try:
                ans = json.loads(m.group(0))
                if ans.get("verdict") in ("keep", "remove"):
                    return ans
            except json.JSONDecodeError:
                pass
    return {"verdict": "unread"}


def run(args) -> None:
    client = LLMClient(get_settings())
    jobs = []
    for s in args.series:
        for layer in ("events", "relations"):
            for n, row in rows_of(REPORTS / s / "review", layer).items():
                for rule in finders(layer, row):
                    jobs.append((s, layer, n, rule, row))
    done = {}
    if args.out.exists():
        for line in args.out.read_text().splitlines():
            r = json.loads(line)
            done[(r["series"], r["layer"], r["id"], r["rule"])] = r
    todo = [j for j in jobs if (j[0], j[1], j[2], j[3]) not in done]
    start = time.time()
    with ThreadPoolExecutor(8) as pool, args.out.open("a") as fh:
        futures = {pool.submit(ask, client, layer, row, rule): (s, layer, n, rule) for s, layer, n, rule, row in todo}
        for i, fut in enumerate(futures, 1):
            s, layer, n, rule = futures[fut]
            ans = fut.result()
            fh.write(json.dumps({"series": s, "layer": layer, "id": n, "rule": rule, **ans}) + "\n")
            fh.flush()
            if i % 25 == 0 or i == len(todo):
                el = time.time() - start
                print(f"[micro {i}/{len(todo)}, about {el / i * (len(todo) - i) / 60:.0f} min left]", flush=True)


def score(args) -> None:
    micro: dict[tuple, str] = {}
    for line in args.out.read_text().splitlines():
        r = json.loads(line)
        if r["verdict"] == "remove":
            micro[(r["series"], r["layer"], r["id"])] = "remove"
    out = []
    for layer in ("events", "relations"):
        out.append(f"### Single-rule questions folded into the review tool: {layer}, {' '.join(args.series)}\n")
        out.append("| run | rows | same verdict | removals found | kept rows removed | fixed / broken vs the run alone (p) |")
        out.append("|---|---:|---:|---:|---:|---:|")
        for run in args.runs:
            for fold in (False, True):
                n = agree = found = lost = fixed = broken = removes = 0
                for s in args.series:
                    gold = final(REPORTS / s / "review", layer)
                    got = final(RUNS / run / s, layer)
                    if not got:
                        continue
                    for k, g in gold.items():
                        base = got.get(k, {}).get("verdict", "unread")
                        q = "remove" if fold and (s, layer, k) in micro else base
                        n += 1
                        agree += q == g["verdict"]
                        removes += g["verdict"] == "remove"
                        found += g["verdict"] == "remove" and q == "remove"
                        lost += g["verdict"] == "keep" and q == "remove"
                        fixed += q == g["verdict"] != base
                        broken += base == g["verdict"] != q
                if n:
                    name = f"{run} + single-rule" if fold else run
                    out.append(f"| {name} | {n} | {agree / n:.1%} | {found} of {removes} | {lost} | "
                               f"{fixed} / {broken} ({sign_test(fixed, broken):.2f}) |")
        out.append("")
    text = "\n".join(out)
    print(text)
    if args.md:
        with args.md.open("a") as fh:
            fh.write(text + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "score"))
    ap.add_argument("--series", nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--runs", nargs="*", default=["base"])
    ap.add_argument("--md", type=Path)
    args = ap.parse_args()
    run(args) if args.cmd == "run" else score(args)


if __name__ == "__main__":
    main()
