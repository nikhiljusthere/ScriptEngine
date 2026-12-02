#!/usr/bin/env python3
"""The blind audit read by Qwen instead of stronger readers (owner, 2026-11-26: "everything we work on for now will
use qwen, don't queue any opus reviewers for later").

    scriptengine/.venv/bin/python franchise_kit/tools/qwen_audit.py --dir series/<name>/packets/final-audit \
        --series <name> [--notes "<how this wiki writes>"] [--out <folder>] [--effort low]
    # then: closing_packets.py score --dir <folder> --md reports/<name>/audits/<folder name>.md

It reads the packets `closing_packets.py audit` wrote (manifest.json, <packet>.md) and writes the same
`<packet>.out.json` files ({"rows": [{"id", "verdict": right|wrong|unsure, "note"}]}) that
`franchise_kit/workflows/blind_audit.js` has an Opus reader write, so `score` and `rulings` work unchanged. The task
text is that workflow's own (its COMMON and RULES), with the files it tells a reader to open put in the prompt: the
annotation guideline and the wiki's RUBRIC.md for events and relations.

A Qwen audit of rows Qwen wrote is a weaker measurement than a reader of another model: it shares the extractor's
blind spots. The audit file says which model read it, so a score is never mistaken for an Opus one.

`--two-readings events` reads a layer twice, under two opposed stances, and marks a row wrong only when both
readings say so. It is off unless asked for, because it is a trade (measured 2026-12-02 on rows Opus had ruled on,
five wikis the idea was not built on; franchise_kit/tools/qwen_lab/RESULTS.md):
- against Opus's verdicts, events lose nothing: one reading marks 26 and 22 of Opus's right event rows wrong on
  the two samples, the two readings together 13 and 9, and they find the same of Opus's faults (2 of 9, 1 of 7);
- but a blind adjudication of the first sample says 6 of those 26 were real faults Opus had missed, and the two
  readings keep 3 of the 6 while dropping 12 of the 20 that were not faults.
On relations it cuts 12 and 16 false wrongs to 3 and 4 and loses one of Opus's five faults on the first sample. On
claims, line classes and states it loses faults outright. A score from an audit read this way says so in its
`reader` line and is not comparable with a single-reading score: it runs about 3 points higher on events.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import get_settings  # noqa: E402
from scriptengine.llm.client import LLMClient, LLMRateLimited, LLMUnavailable  # noqa: E402

ROWS_A_REQUEST = 10
ANSWER_BUDGET = 12288
LAYERS = {"events": "events", "relations": "relations", "claims": "claims", "meaning": "meaning", "states": "states",
          "flashback": "flashback"}
# The two opposed readings of `--two-readings`: K looks for the words that state the row, R for a reason it is wrong.
STANCE = {
    "K": "YOUR STANCE: for each row, find the words in its line that state it. If you can point to them and they "
         "say it of the same ones, the row is right, even when it leaves out detail the line has. Mark it wrong "
         "only when the words are not there, or say it of someone or something else.",
    "R": "YOUR STANCE: for each row, try to show it is wrong by the rule above. Look for the strongest reason: an "
         "end that is someone or something else (check every pronoun and every name against the lines before "
         "it), the two ends turned around, words cut so the row says something the line does not, a plan or a "
         "purpose stored as done, a class or a value that is not what the line gives. If, after looking, no "
         "reason holds, the row is right. Do not mark a row wrong for a doubt you cannot point to in the "
         "passage, or because it leaves out detail.",
}


def both(first: dict | None, second: dict | None, row_id: str) -> dict:
    """One verdict from the two readings: wrong only when both say wrong, unsure only when neither could say."""
    marks = [mark for mark in (first, second) if mark]
    if marks and all(mark["verdict"] == "wrong" for mark in marks) and len(marks) == 2:
        return {"id": row_id, "verdict": "wrong", "note": " / ".join(dict.fromkeys(m["note"] for m in marks if m["note"]))}
    if not marks or all(mark["verdict"] == "unsure" for mark in marks):
        return {"id": row_id, "verdict": "unsure", "note": "qwen gave no reading"}
    return {"id": row_id, "verdict": "right", "note": ""}


def workflow_text() -> tuple[str, dict[str, str]]:
    """blind_audit.js's COMMON and RULES, read from the workflow so the two never drift apart."""
    source = (ROOT / "franchise_kit" / "workflows" / "blind_audit.js").read_text(encoding="utf-8")
    common = re.search(r"const COMMON = `(.*?)`\n", source, re.S).group(1)
    rules = dict(re.findall(r"^  (\w+): `(.*?)`,$", source, re.S | re.M))
    return common, rules


def task_text(layer: str, series: str, notes: str) -> str:
    common, rules = workflow_text()
    common = common.replace("${NOTES}", notes)
    # The how-to-work list tells a reader with tools to read the packet and write a file; here the passage is in the
    # prompt and the answer is the JSON itself.
    common = common.split("How to work:")[0] + (
        'Answer with one JSON object and nothing else: {"rows": [{"id": "XX1", "verdict": "right", "note": ""}]}, '
        'every row id given exactly once, verdict "right", "wrong" or "unsure" (only when the passage truly does '
        "not settle it). For wrong and unsure the note says in a few words what is wrong and what it should be.")
    rule = rules[layer].replace("${REPO}", str(ROOT)).replace("${args.series}", series)
    files = []
    if layer == "events":
        files.append(("the annotation guideline", ROOT / "scriptengine" / "ingest" / "event_guideline.md"))
    if layer in ("events", "relations"):
        files.append(("the wiki's RUBRIC.md", Path(get_settings().series_root) / series / "RUBRIC.md"))
    for label, path in files:
        if path.exists():
            rule += f"\n\n--- {label} ({path.name}) ---\n{path.read_text(encoding='utf-8')}"
    return f"{common}\n\n{rule}"


def blocks(md: str) -> list[tuple[str, list[str]]]:
    """Each passage of a packet with its row lines: (text up to 'Rows:', [row lines])."""
    out = []
    for part in re.split(r"(?=^### Page: )", md, flags=re.M):
        if not part.strip().startswith("### Page:"):
            continue
        head, _, rows = part.partition("\nRows:\n")
        lines = [line for line in rows.splitlines() if re.match(r"^\[[A-Z]{2}\d+\]", line)]
        if lines:
            out.append((head.strip(), lines))
    return out


def parse(answer: str, ids: list[str]) -> dict[str, dict]:
    text = re.sub(r"<think>.*?</think>", "", answer or "", flags=re.S)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        return {}
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return {}
    got = {}
    for row in data.get("rows", []) if isinstance(data, dict) else []:
        if isinstance(row, dict) and row.get("id") in ids and row.get("verdict") in ("right", "wrong", "unsure"):
            got[row["id"]] = {"id": row["id"], "verdict": row["verdict"], "note": str(row.get("note") or "")}
    return got


class Names:
    """The wiki's own other names for its pages (the store's alias table: redirects, declared names).

    Without them a Qwen audit marks right rows wrong for using the page name: on hnk's final audit (2026-11-28)
    "Kongo" where the passage says "Sensei", "Phosphophyllite" for "Phos", "Aechmea" for "Yama".
    """

    WORD = re.compile(r"[\w'’.-]+(?: [\w'’.-]+){0,3}")

    def __init__(self, series: str):
        from scriptengine.config import series_paths
        import sqlite3

        self.to_page: dict[str, str] = {}
        db = series_paths(series).facts_db
        if not Path(db).exists():
            return
        connection = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        for alias, name in connection.execute(
                "SELECT a.alias, n.name FROM aliases a JOIN nodes n ON n.id = a.node_id WHERE n.is_resolved = 1"):
            if alias and name and alias.strip().lower() != name.strip().lower() and len(alias) > 2:
                self.to_page.setdefault(alias.strip().lower(), name)

    def note(self, text: str) -> str:
        low = text.lower()
        found = {}
        for alias, page in self.to_page.items():
            if alias in low and re.search(r"(?<![\w])" + re.escape(alias) + r"(?![\w])", low):
                found.setdefault(alias, page)
        if not found:
            return ""
        pairs = "; ".join(f'"{alias}" is the page {page}' for alias, page in sorted(found.items())[:20])
        return ("\n\nNames on this wiki (a row may give the page name for any of them, and that is right): "
                + pairs + ".")


NAMES: Names | None = None


def read(client: LLMClient, system: str, head: str, lines: list[str], effort: str) -> dict[str, dict]:
    ids = [re.match(r"^\[([A-Z]{2}\d+)\]", line).group(1) for line in lines]
    prompt = f"{head}\n\nRows:\n" + "\n".join(lines) + (NAMES.note(head + " " + " ".join(lines)) if NAMES else "")
    got: dict[str, dict] = {}
    tries = waits = 0
    while tries < 3 and waits < 120:
        want = [i for i in ids if i not in got]
        if not want:
            break
        try:
            answer = client.complete(prompt, system=system, temperature=0.0, max_tokens=ANSWER_BUDGET,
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
        got.update({k: v for k, v in parse(answer, ids).items() if k in want})
    return got


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dir", type=Path, required=True, help="the folder closing_packets.py audit wrote")
    parser.add_argument("--series", required=True)
    parser.add_argument("--notes", default="", help="how this wiki writes: who 'they' is, the page name of a party")
    parser.add_argument("--out", type=Path, help="where the .out.json files go (default the packet folder)")
    parser.add_argument("--effort", default="low")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--redo", action="store_true", help="read again packets Qwen already read")
    parser.add_argument("--packets", nargs="*", help="only these packets (default every one in manifest.json)")
    parser.add_argument("--two-readings", nargs="*", default=[], choices=sorted(LAYERS),
                        help="layers read under two opposed stances, a row wrong only when both say so (off "
                             "unless given: it drops false wrongs and some real faults with them)")
    args = parser.parse_args()
    out = args.out or args.dir
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((args.dir / "manifest.json").read_text(encoding="utf-8"))
    client = LLMClient(get_settings())
    global NAMES
    NAMES = Names(args.series)
    for layer, names in manifest.items():
        if layer not in LAYERS:
            continue
        system = task_text(layer, args.series, args.notes)
        for name in names:
            if args.packets and name not in args.packets:
                continue
            md = args.dir / f"{name}.md"
            if not md.exists() or not md.stat().st_size:
                continue
            done = out / f"{name}.out.json"
            # A restart (the machine rebooted mid-audit on 2026-11-26) keeps what Qwen already read.
            if not args.redo and done.exists() and json.loads(done.read_text(encoding="utf-8")).get("reader", "").startswith("qwen"):
                print(f"{name}: read before, kept", flush=True)
                continue
            jobs = [(head, lines[i:i + ROWS_A_REQUEST]) for head, lines in blocks(md.read_text(encoding="utf-8"))
                    for i in range(0, len(lines), ROWS_A_REQUEST)]
            twice = layer in args.two_readings
            readings = []
            for stance in ("K", "R") if twice else ("",):
                asked = f"{system}\n\n{STANCE[stance]}" if stance else system
                with ThreadPoolExecutor(args.workers) as pool:
                    readings.append(list(pool.map(
                        lambda job, asked=asked: read(client, asked, job[0], job[1], args.effort), jobs)))
            rows = []
            for index, (_, lines) in enumerate(jobs):
                for line in lines:
                    row_id = re.match(r"^\[([A-Z]{2}\d+)\]", line).group(1)
                    if twice:
                        rows.append(both(readings[0][index].get(row_id), readings[1][index].get(row_id), row_id))
                    else:
                        rows.append(readings[0][index].get(row_id)
                                    or {"id": row_id, "verdict": "unsure", "note": "qwen gave no reading"})
            how = "; two opposed readings, wrong only when both say so" if twice else ""
            payload = {"reader": f"qwen ({client.settings.llm_model}, effort {args.effort}{how})", "rows": rows}
            (out / f"{name}.out.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
            counts = {v: sum(r["verdict"] == v for r in rows) for v in ("right", "wrong", "unsure")}
            print(f"{name}: {len(rows)} rows, {counts}", flush=True)


if __name__ == "__main__":
    main()
