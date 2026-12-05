"""Does a faster way of asking still find the events? Measured, on the gold.

    tools/mia/se tools/gold_bench.py events:low unified:low events:none --out /tmp/gold_bench

Every speed-up of the extraction is a change to what the model is asked or how
hard it thinks, and each one can cost rows. This runs a variant over the JJK
blind test windows (`series/jjk/training/bakeoff/bakeoff_in.jsonl`, 269
windows, the hand-annotated passage gold behind them) and scores it with
`tools/eval_extraction.py`, the same scorer every earlier bake-off used. The
stored 27B run scores recall .757, precision .873, F1 .811 there -- and that
run was not the events pass's prompt read more carefully. It was the
annotation guideline as the system prompt (`tools/train/qwen_worker.py`), at
the server's own depth. The events pass's own prompt at that depth scores
.699 / .698, so what separated the two was the prompt, not the effort.

The 269 windows are a development set: the annotation guideline's rulings
were written while adjudicating them, so a prompt built from the guideline is
flattered there. `--set blind` runs the 100 windows of `gold_v6_blind`, which
no rule was written from; that is the number to quote for the guideline.

A variant is `<prompt>:<effort>`:

    events    the events pass's own request, exactly as stored in the gold set
    unified   `meaning.unified_system`: line classes, participants and events
              in one answer; an event's quote is the line it hangs on
    guide     `events.careful_system`: the annotation guideline the gold was
              adjudicated under, as the system prompt (the careful reading)

    effort    none | low | medium, sent as `reasoning_effort`; `default` sends none

Reported per variant: wall time, requests per second, completion tokens,
failures, and the scorer's recall / precision / F1. Predictions are kept, so a
row a variant lost can be read.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.index.chunker import split_sentences  # noqa: E402
from scriptengine.ingest import events as events_pass  # noqa: E402
from scriptengine.ingest import meaning as meaning_pass  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("variants", nargs="+")
    parser.add_argument("--series", default="jjk")
    parser.add_argument("--url", default="http://127.0.0.1:18081/v1/chat/completions")
    parser.add_argument("--in-flight", type=int, default=24)
    parser.add_argument("--out", default="/tmp/gold_bench")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--temperature", type=float, default=0.0)
    # Another model behind the same OpenAI route (the Qwen4-35B tests, 2026-12-05) answers to its own name.
    parser.add_argument("--model", default="qwen3.8-27b-ninfer")
    parser.add_argument("--set", default="dev", choices=("dev", "blind"),
                        help="dev: the 269 bake-off windows (the guideline's rulings were made on these);"
                             " blind: the 100 windows of gold_v6_blind, never used to write a rule")
    args = parser.parse_args()

    paths = series_paths(args.series)
    if args.set == "blind":
        source = paths.root / "training" / "gold_v6_blind" / "blind_in.jsonl"
        gold_arguments = ["--gold", str(paths.root / "training" / "gold_v6_blind" / "gold_blind_v6.jsonl")]
    else:
        source = paths.root / "training" / "bakeoff" / "bakeoff_in.jsonl"
        gold_arguments = ["--gold-dir", str(paths.root / "training" / "recall_gold_v3")]
    windows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
    if args.limit:
        windows = windows[: args.limit]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    client = httpx.Client(timeout=900, limits=httpx.Limits(max_connections=args.in_flight + 4))

    verbs = frozenset(re.findall(r"^- (\w+):", windows[0]["messages"][0]["content"], flags=re.M))
    with FactStore(paths.facts_db) as store:
        pool = meaning_pass.NamePool(store)
    unified = meaning_pass.unified_system(verbs)
    guide = events_pass.careful_system(verbs)

    def ask(body: dict) -> tuple[str, int, str]:
        for _ in range(3):
            try:
                response = client.post(args.url, json=body)
                response.raise_for_status()
                data = response.json()
                choice = data["choices"][0]
                return (choice["message"].get("content") or "", data.get("usage", {}).get("completion_tokens", 0), choice.get("finish_reason") or "")
            except Exception as error:  # noqa: BLE001 - retried, then counted
                last = str(error)
        return "", 0, f"error: {last[:120]}"

    for variant in args.variants:
        prompt, _, effort = variant.partition(":")
        effort = effort or "low"

        def one(window: dict) -> dict:
            passage = window["messages"][1]["content"].split("Passage:\n", 1)[-1]
            if prompt == "events":
                body = {"messages": window["messages"]}
            elif prompt == "guide":
                body = {"messages": [{"role": "system", "content": guide}, window["messages"][1]]}
            else:
                unit = meaning_pass.Unit(0, window["page"], window["section"], tuple(range(999)), tuple(split_sentences(passage)))
                unit = meaning_pass.Unit(0, window["page"], window["section"], tuple(range(len(unit.sentences))), unit.sentences)
                names = pool.offered(unit)
                body = {"messages": [
                    {"role": "system", "content": unified},
                    {"role": "user", "content": meaning_pass.prompt_for(args.series, unit, "", names)},
                ]}
            # `default` sends no effort at all: the server's own depth, which is
            # what the stored baseline ran at. It thinks for thousands of tokens
            # on a long window, so it gets the retry budget.
            body.update(model=args.model, temperature=args.temperature, stream=False,
                        max_tokens=20480 if effort == "default" else 8192)
            if effort != "default":
                body["reasoning_effort"] = effort
            answer, tokens, finish = ask(body)
            if prompt in ("events", "guide"):
                found = events_pass.parse_events_response(answer)
            else:
                found = []
                parsed = meaning_pass.parse_response(answer)
                for number, sentence in enumerate(unit.sentences, start=1):
                    for event in (parsed.get(number) or {}).get("events") or []:
                        found.append({"quote": sentence, "subject": event.get("subject"), "verb": event.get("verb"), "object": event.get("object")})
            return {"id": window["id"], "events": found, "raw": answer, "tokens": tokens, "finish": finish}

        started = time.time()
        with ThreadPoolExecutor(max_workers=args.in_flight) as executor:
            rows = list(executor.map(one, windows))
        wall = time.time() - started
        target = out / f"pred_{variant.replace(':', '_')}.jsonl"
        target.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
        scored = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "eval_extraction.py"), "--series", args.series, *gold_arguments, "--pred", str(target)],
            capture_output=True, text=True, check=False,
        )
        result = {}
        for line in scored.stdout.splitlines():
            if line.strip().startswith("{"):
                result = json.loads(line)
        report = {
            "set": args.set, "variant": variant, "windows": len(rows), "wall_s": round(wall, 1), "per_s": round(len(rows) / wall, 2),
            "completion_tokens": sum(row["tokens"] for row in rows),
            "failed": sum(1 for row in rows if row["finish"].startswith("error") or not row["raw"]),
            "length": sum(1 for row in rows if row["finish"] == "length"),
            "events": sum(len(row["events"]) for row in rows),
            "recall": round(result.get("core_recall") or 0, 3), "precision": round(result.get("precision") or 0, 3),
            "f1": round(result.get("f1") or 0, 3), "hit": result.get("hit"), "core": result.get("core"), "fp": result.get("fp"),
            "quote_verbatim": round(result.get("quote_verbatim") or 0, 3),
        }
        print(json.dumps(report), flush=True)
        with (out / "results.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(report) + "\n")


if __name__ == "__main__":
    main()
