#!/usr/bin/env python3
"""The review hand-over read by Qwen instead of stronger readers (owner, 2026-11-26: "everything we work on for now
will use qwen, don't queue any opus reviewers for later").

    scriptengine/.venv/bin/python franchise_kit/tools/qwen_review.py --series <name> [--layer events] [--effort low]
    # then: review_packets.py collect --series <name> --layer events (and relations), and the pipeline

Every row of the packets `review_packets.py make` wrote (reports/<name>/review/<layer>_NNN.jsonl) is read twice by
the same model under the two opposed tasks of `scriptengine/ingest/reader.py`: K finds the words that state the row,
R looks for the strongest reason it is wrong. Their verdicts are written as the two readers `collect` expects
(`<layer>_qwenK_NNN.verdicts.jsonl`, `<layer>_qwenR_NNN...`). Where the two split, a third reading J sees both and
rules; it is written as the adjudicator only where it sides with one of them, as `reader.ledger_entries` counts a
third reading of the same model. Where it sides with neither, the stricter of the two stands (a removal over a
correction over a keep): the rule the person adjudicating the Opus reviews used (RUBRIC rulings A5 on every wiki).

The prompts are reader.py's own (shape, stance, layer rules, the wiki's RUBRIC.md cut to the layer, and for events
the annotation guideline), so a row is judged here by the text the check step uses on claims and line classes. Rows
missing from the packets (what an Opus reader wrote to `*.added.jsonl`) are not looked for: that half of the old
review has no Qwen counterpart yet.

Relations requests carry the wiki's other names for its pages (`qwen_audit.Names`, `--names-note`). Measured
2026-12-02 against the Opus readers' final rulings on five wikis the note was not built on
(franchise_kit/tools/qwen_lab/RESULTS.md): relations 78.1% to 82.4% the same verdict, 28 to 31 of 54 removals
found, 27 to 20 kept rows removed, 13 to 9 kept rows changed. On events the same note removed 21 more kept rows
(87.7% to 85.5%), so events go without it. This tool's rulings are not stable from run to run (unchanged, 3 of
55 and 8 of 82 final relation rulings differed on a rerun), so read a small difference between two runs as noise.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from qwen_audit import Names  # noqa: E402

from scriptengine.config import get_settings, series_paths  # noqa: E402
from scriptengine.index.chunker import split_sentences  # noqa: E402
from scriptengine.ingest import reader  # noqa: E402
from scriptengine.llm.client import LLMClient, LLMRateLimited, LLMUnavailable  # noqa: E402

STRICT = {"remove": 2, "correct": 1, "keep": 0}


def shown(layer: str, row: dict) -> str:
    """The row as reader.load_rows shows a stored one."""
    if layer == "events":
        same = row.get("object") in (None, "", row.get("subject"))
        end = "(none: this verb takes no object)" if same else row.get("object")
        return f"{row.get('subject')} | {row.get('verb')} | {end} -- quote: \"{row.get('quote')}\""
    return f"{row.get('character')} is the {row.get('relation')} of {row.get('other')} -- quote: \"{row.get('quote')}\""


def units_of(layer: str, rows: list[dict]) -> list[reader.Unit]:
    """Rows that share a passage go in one request, at most reader.MAX_ROWS of them."""
    by_passage: dict[tuple, list[dict]] = {}
    for row in rows:
        by_passage.setdefault((row.get("page"), row.get("section"), row.get("passage") or ""), []).append(row)
    units = []
    for (page, section, passage), group in by_passage.items():
        sentences = tuple(split_sentences(passage)) or (passage,)
        folded = [reader._fold(s) for s in sentences]
        for start in range(0, len(group), reader.MAX_ROWS[layer]):
            part = []
            for row in group[start:start + reader.MAX_ROWS[layer]]:
                quote = reader._fold(row.get("quote") or "")
                line = next((i for i, s in enumerate(folded) if quote and quote in s), None)
                part.append(reader.Row(layer, str(row["id"]), 0, line, shown(layer, row)))
            units.append(reader.Unit(0, page or "", section or "", 0, sentences, len(sentences), tuple(part)))
    return units


def ask(client: LLMClient, system: str, prompt: str, count: int, effort: str) -> dict[int, dict]:
    tries = waits = 0
    while tries < 3 and waits < 120:
        try:
            answer = client.complete(prompt, system=system, temperature=0.0, max_tokens=reader.ANSWER_BUDGET,
                                     extra_body={"reasoning_effort": effort} if effort else None)
        except LLMRateLimited:
            # The server's pending queue is full (another batch shares it): wait and ask again, not a failed row.
            waits += 1
            time.sleep(15)
            continue
        except LLMUnavailable:
            tries += 1
            continue
        tries += 1
        parsed = reader.parse_response(answer, count)
        if parsed:
            return parsed
    return {}


def shape(reading: dict) -> str:
    return json.dumps({"v": reading["verdict"], "to": reading.get("to") or {}}, sort_keys=True)


def run(series: str, layer: str, review: Path, effort: str, workers: int, names_note: bool = False) -> None:
    paths = series_paths(series)
    names = Names(series) if names_note else None

    def prompt_for(unit: reader.Unit, readings: dict | None = None) -> str:
        prompt = (reader.prompt_for(series, unit, "", "", readings) if readings is not None
                  else reader.prompt_for(series, unit, "", ""))
        return prompt + (names.note(prompt) if names else "")

    guideline = ""
    if layer == "events":
        from scriptengine.ingest.events import _read_body

        guideline = _read_body()
    rubric = reader.rubric_for(paths, layer)
    client = LLMClient(get_settings())
    if not client.available():
        raise SystemExit(f"No model at {client.settings.llm_base_url}.")
    tally: Counter = Counter()
    for packet in sorted(review.glob(f"{layer}_[0-9][0-9][0-9].jsonl")):
        number = packet.stem.split("_")[-1]
        # A restart keeps the packets both readings already cover (the 2026-11-26 reboot stopped hnk half-way).
        if all((review / f"{layer}_{name}_{number}.verdicts.jsonl").exists() for name in ("qwenK", "qwenR")):
            print(f"{packet.name}: read before, kept", flush=True)
            continue
        rows = [json.loads(line) for line in packet.read_text(encoding="utf-8").splitlines() if line.strip()]
        units = units_of(layer, rows)
        readings: dict[str, dict[str, dict]] = {}
        for stance in ("K", "R"):
            system = reader.system_for(layer, stance, rubric, guideline)

            def one(unit: reader.Unit, system: str = system) -> tuple[reader.Unit, dict]:
                return unit, ask(client, system, prompt_for(unit), len(unit.rows), effort)

            with ThreadPoolExecutor(workers) as pool:
                for unit, parsed in pool.map(one, units):
                    for index, row in enumerate(unit.rows, start=1):
                        if index in parsed:
                            readings.setdefault(row.key, {})[stance] = parsed[index]
        split = [u for u in units if any(
            len({shape(r) for r in readings.get(row.key, {}).values()}) > 1 for row in u.rows)]
        judged: dict[str, dict] = {}
        if split:
            system = reader.system_for(layer, "J", rubric, guideline)
            jobs = []
            for unit in split:
                part = tuple(row for row in unit.rows if len({shape(r) for r in readings.get(row.key, {}).values()}) > 1)
                jobs.append(reader.Unit(0, unit.doc_title, unit.breadcrumb, 0, unit.sentences, unit.total, part))

            def judge(unit: reader.Unit) -> tuple[reader.Unit, dict]:
                return unit, ask(client, system, prompt_for(unit, readings), len(unit.rows), effort)

            with ThreadPoolExecutor(workers) as pool:
                for unit, parsed in pool.map(judge, jobs):
                    for index, row in enumerate(unit.rows, start=1):
                        if index in parsed:
                            judged[row.key] = parsed[index]
        files = {name: [] for name in ("qwenK", "qwenR", "adjudicator")}
        for row in rows:
            got = readings.get(str(row["id"]), {})
            for stance, name in (("K", "qwenK"), ("R", "qwenR")):
                if stance in got:
                    files[name].append({"id": row["id"], "verdict": got[stance]["verdict"], "to": got[stance]["to"],
                                        "why": f"qwen {stance}: {got[stance]['why']}"})
            if len(got) == 2 and shape(got["K"]) != shape(got["R"]):
                third = judged.get(str(row["id"]))
                sides = [got["K"], got["R"]]
                if third is not None and shape(third) in {shape(s) for s in sides}:
                    final, how = third, "qwen J sides with one reading"
                    tally["split: J sided"] += 1
                else:
                    final = max(sides, key=lambda s: STRICT[s["verdict"]])
                    how = "qwen J sided with neither: the stricter reading stands"
                    tally["split: stricter"] += 1
                files["adjudicator"].append({"id": row["id"], "verdict": final["verdict"], "to": final.get("to") or {},
                                             "why": f"{how}: {final.get('why') or ''}"})
            tally["rows"] += 1
            tally["read twice"] += len(got) == 2
        for name, lines in files.items():
            path = review / f"{layer}_{name}_{number}.verdicts.jsonl"
            if lines:
                path.write_text("".join(json.dumps(line, ensure_ascii=False) + "\n" for line in lines), encoding="utf-8")
            elif path.exists():
                path.unlink()
        print(f"{packet.name}: {len(rows)} rows, {len(units)} requests, {len(split)} with a split", flush=True)
    print(json.dumps(dict(tally)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--series", required=True)
    parser.add_argument("--layer", choices=("events", "relations"), action="append")
    parser.add_argument("--dir", type=Path, help="the review folder (default reports/<series>/review)")
    parser.add_argument("--effort", default="low", help="none | low | medium; empty for the server's own depth")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--names-note", nargs="*", default=["relations"], choices=("events", "relations"),
                        help="layers whose requests carry the wiki's other names for its pages (default relations; "
                             "give none to leave it out)")
    args = parser.parse_args()
    review = args.dir or ROOT / "reports" / args.series / "review"
    for layer in args.layer or ["events", "relations"]:
        run(args.series, layer, review, args.effort, args.workers, layer in args.names_note)


if __name__ == "__main__":
    main()
