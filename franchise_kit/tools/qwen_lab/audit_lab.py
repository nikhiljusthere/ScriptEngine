#!/usr/bin/env python3
"""Ways of asking Qwen for a blind audit, each run on packets a stronger reader already ruled on.

    python franchise_kit/tools/qwen_lab/audit_lab.py run --variant names2 --sample H1 --root <folder>
    python franchise_kit/tools/qwen_lab/audit_lab.py hear --name hear_base --from names2 --sample H1 --root <folder>
    python franchise_kit/tools/qwen_lab/score.py --sample H1 --root <folder> --ref names2

A variant changes one thing about `qwen_audit.py`'s request (the names note, rows a request, effort, the answer's
shape, a stance, sampling, worked examples); `hear` is a second reading of every row an earlier run marked wrong.
Verdict files go to <root>/<variant>/<series>/<folder>/<packet>.out.json in the shape `closing_packets.py score`
reads, and never into a packet folder: those hold the stronger reader's verdicts, which are the truth measured
against (`qwen_audit.py` without `--out` overwrites them).

`samples.json` names the packets of each sample. A folder given as a whole path is read from there and not from
the wiki's own packets (the review rows `rv_packets.py` lays out as audit packets); its verdicts still go under
<root>, in a folder of its last name. kn8 is the wiki the ideas were worked out on; the other five are
held back, and no idea is scored on the rows it was built from.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))

import qwen_audit as tool  # noqa: E402
from scriptengine.config import get_settings, series_paths  # noqa: E402
from scriptengine.llm.client import LLMClient, LLMRateLimited, LLMUnavailable  # noqa: E402

VARIANTS: dict[str, dict] = {
    "nonames": {"names": "off"},
    "names1": {"names": "v1"},  # qwen_audit.py as committed in 1fd43d8f
    "names2": {"names": "v2"},
    "names3": {"names": "v3"},
    "rows1": {"rows": 1},
    "medium": {"effort": "medium"},
    "evidence": {"shape": "evidence"},
    "stanceK": {"stance": "K"},
    "stanceR": {"stance": "R"},
    "checklist": {"shape": "checklist"},
    "voteA": {"temperature": 0.7, "shuffle": 1},
    "voteB": {"temperature": 0.7, "shuffle": 2},
    "voteC": {"temperature": 0.7, "shuffle": 3},
    "examples": {"examples": True},
    "knn": {"knn": True},  # round 2: the closest kn8 rulings in each request (precedents.py)
}

ANSWER = re.compile(r"Answer with one JSON object and nothing else:.*?what it should be\.", re.S)

# The two stances are the tool's own since 2026-12-02 (`qwen_audit.py --two-readings`).
STANCE = tool.STANCE

EVIDENCE = (
    'Answer with one JSON object and nothing else: {"rows": [{"id": "XX1", "line_says": "...", "ends": "...", '
    '"verdict": "right", "note": ""}]}, every row id given exactly once. Fill the fields in this order. '
    "`line_says`: copy from the row's numbered line the words the row rests on, word for word: the whole clause, "
    "not only the words the row kept. `ends`: who or what each side of the row is in those words, worked out "
    "from the lines before it where the line has a pronoun or a description (for a class row: what the line "
    'mainly does, and which names it writes). Only then `verdict`: "right", "wrong" or "unsure" (only when the '
    "passage truly does not settle it), from comparing the row with what you wrote. For wrong and unsure the "
    "note says in a few words what is wrong and what it should be.")

# Each question is asked on its own; the verdict is worked out here from the answers, never by the model.
# (field, what true means, the answer that is a fault)
CHECKS: dict[str, list[tuple[str, str, bool]]] = {
    "claims": [
        ("wrong_one", "the subject or the object names someone or something that is not who the line means there", True),
        ("turned_around", "who did it is stored as who it was done to", True),
        ("not_said", "the line says it did not happen, or only plans, wishes or orders it, or the predicate was cut "
                     "so that it says something the line does not", True),
        ("missing_object", "the object is (nothing) though the line plainly names who or what it is done to", True),
        ("pointing_word", "a side is only a pointing word (they, it, the group, this) where the passage plainly "
                          "lets you name who is meant", True),
    ],
    "events": [
        ("happened", "the sentence the quote is in states that this took place: false when it is only planned, "
                     "meant, a purpose, feared, hedged, imagined or denied", False),
        ("subject_ok", "the subject is the one the sentence says did it", False),
        ("object_ok", "the object is the one, or the place, the sentence gives for it (true when the object is "
                      "shown as none)", False),
        ("verb_ok", "the verb is the right one for what the sentence states, under the guideline and the RUBRIC "
                    "rulings", False),
    ],
    "relations": [
        ("stated", "the sentence the quote is in states a relationship between these two", False),
        ("direction_ok", "it runs in the direction the row gives", False),
        ("relation_ok", "the relation word is the one the sentence states", False),
        ("standing", "it is a standing relationship, not something implied by a single event", False),
    ],
    "meaning": [
        ("class_ok", "the class is what the line mainly is, or a fair reading of it", False),
        ("extra_name", "a listed name is plainly not in or meant by the line", True),
        ("missing_subject", "the line's plain main subject, named in the line itself, is missing from the list", True),
    ],
    "states": [
        ("happened", "the line states that this change happened in the story: false when it is planned, wished, "
                     "feared, tried, asked for, imagined, a figure of speech or a passing feeling", False),
        ("who_ok", "WHO is the one the line says it happened to", False),
        ("value_ok", "the kind of change and its value are what the line gives: what they became, gained, lost, "
                     "joined, entered or left", False),
    ],
    "flashback": [
        ("backstory", "the line, read in its section, tells of something that took place before the present of "
                      "the story where it is told", False),
        ("bound_ok", "the stored bound is possible from the passage (true when you cannot judge it)", False),
    ],
}

HEARING = (
    "\n\nSECOND READING. A first reader marked the row below WRONG and gave the reason shown under it. Check that "
    "reason against the passage and the rule above. It holds only when both are so: (1) what it says about the "
    "passage is true when you read the line, and the lines before it, yourself; (2) what it complains of is a "
    "fault under the rule, and not something the rule calls right (the wiki's page name where the line uses "
    "another of its names, a row that leaves out detail, one member of a group, another tense, a second fair "
    "reading). If the reason fails but the row has another fault under the rule, the row is still wrong: say "
    'which. Answer with one JSON object and nothing else: {"id": "XX1", "reason_true": true, "is_fault": true, '
    '"verdict": "wrong", "why": "..."}, with verdict "wrong" or "right".')


def checklist_text(layer: str) -> str:
    fields = ", ".join(f'"{name}": false' for name, _, _ in CHECKS[layer])
    asks = "\n".join(f"- `{name}`: true when {meaning}." for name, meaning, _ in CHECKS[layer])
    return ('Answer with one JSON object and nothing else: {"rows": [{"id": "XX1", ' + fields + ', "note": ""}]}, '
            "every row id given exactly once. Each field is true or false. Answer each one on its own from the "
            "passage, in this order, before going on to the next:\n" + asks +
            "\nThe note says in a few words what is wrong and what it should be, and is empty when nothing is.")


class Names2:
    """The names note without the two faults the kn8 audit showed in the first one (2026-12-01).

    The first note gave every other name to the first page that has it. kn8's "kaiju" belongs to four pages, so
    rows about the page Kaiju were told the word is the page Kaiju No. 9 (13 right rows marked wrong), and
    "kaiju no. 8" was given to the anime's page where the line means Kafka. Here a name that is itself a page
    title is left out, a name several pages share is given with all of them, and the note no longer says the page
    name "is right": only that the other name alone is no fault.
    """

    def __init__(self, series: str, plain: bool = False):
        import sqlite3

        # plain (the run names3): this note's choice of names under the first note's wording. On the held-back
        # wikis the wording above cost right rows on line classes (44 false wrongs against the first note's 31).
        self.plain = plain
        self.to_pages: dict[str, list[str]] = {}
        db = series_paths(series).facts_db
        if not Path(db).exists():
            return
        connection = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        titles = {name.strip().lower() for (name,) in connection.execute("SELECT name FROM nodes WHERE is_resolved = 1")}
        for alias, name in connection.execute(
                "SELECT a.alias, n.name FROM aliases a JOIN nodes n ON n.id = a.node_id WHERE n.is_resolved = 1 "
                "ORDER BY n.name"):
            low = (alias or "").strip().lower()
            if len(low) > 2 and low != name.strip().lower() and low not in titles:
                pages = self.to_pages.setdefault(low, [])
                if name not in pages:
                    pages.append(name)

    def note(self, text: str) -> str:
        low = text.lower()
        found = {}
        for alias, pages in self.to_pages.items():
            if alias in low and re.search(r"(?<![\w])" + re.escape(alias) + r"(?![\w])", low):
                found[alias] = pages
        if not found:
            return ""
        # Longest first: a full name says more than a word inside it, and the list is cut at 24.
        parts = []
        for alias, pages in sorted(found.items(), key=lambda item: (-len(item[0]), item[0]))[:24]:
            if len(pages) == 1:
                parts.append(f'"{alias}" is another name of the page {pages[0]}')
            else:
                parts.append(f'"{alias}" is a name shared by the pages ' + ", ".join(pages[:4])
                             + " (which one a line means is for you to tell from the passage)")
        if self.plain:
            return ("\n\nNames on this wiki (a row may give the page name for any of them, and that is right): "
                    + "; ".join(parts) + ".")
        return ("\n\nOther names this wiki uses for its pages: " + "; ".join(parts) + ". A row that gives the "
                "page name where the passage uses its other name is not wrong for that. Whether the line means "
                "that page at all is still yours to judge.")


def examples_text(layer: str) -> str:
    path = HERE / "examples_dev.json"
    rows = json.loads(path.read_text(encoding="utf-8")).get(layer, []) if path.exists() else []
    if not rows:
        return ""
    lines = [f'- line: "{r["line"]}"\n  row: {r["row"]}\n  ruling: {r["verdict"]}' + (f' ({r["note"]})' if r["note"] else "")
             for r in rows]
    return ("\n\nRulings a careful reader gave on rows of another wiki, to show how the rule is applied (each was "
            "read in its whole passage):\n" + "\n".join(lines))


def system_for(layer: str, series: str, notes: str, variant: dict) -> str:
    text = tool.task_text(layer, series, notes)
    shape = variant.get("shape")
    if shape:
        new = EVIDENCE if shape == "evidence" else checklist_text(layer)
        text, count = ANSWER.subn(lambda _: new, text)
        if count != 1:
            raise SystemExit("qwen_audit.py's answer sentence moved: the lab can no longer swap it")
    if variant.get("stance"):
        text += "\n\n" + STANCE[variant["stance"]]
    if variant.get("examples"):
        text += examples_text(layer)
    return text


def parse(answer: str, ids: list[str], layer: str, shape: str | None) -> dict[str, dict]:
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
        if not isinstance(row, dict) or row.get("id") not in ids:
            continue
        if shape == "checklist":
            answers = {name: row.get(name) for name, _, _ in CHECKS[layer]}
            if any(not isinstance(value, bool) for value in answers.values()):
                continue
            faults = [name for name, _, fault in CHECKS[layer] if answers[name] is fault]
            verdict = "wrong" if faults else "right"
            note = (", ".join(faults) + ": " if faults else "") + str(row.get("note") or "")
            got[row["id"]] = {"id": row["id"], "verdict": verdict, "note": note, "checks": answers}
        elif row.get("verdict") in ("right", "wrong", "unsure"):
            got[row["id"]] = {"id": row["id"], "verdict": row["verdict"], "note": str(row.get("note") or "")}
            if shape == "evidence":
                got[row["id"]]["line_says"] = str(row.get("line_says") or "")
                got[row["id"]]["ends"] = str(row.get("ends") or "")
    return got


class Meter:
    def __init__(self) -> None:
        self.requests = self.prompt = self.completion = 0

    def add(self, usage: dict) -> None:
        self.requests += 1
        self.prompt += usage.get("prompt_tokens") or 0
        self.completion += usage.get("completion_tokens") or 0


# Request fields a second model's server needs to be asked the way the 27B is (`--extra`): the 35B-A3B's build ignores
# `reasoning_effort` and samples with a presence penalty of 1.5 unless told otherwise (measured 2026-12-02).
EXTRA: dict = {}


def ask(client: LLMClient, system: str, prompt: str, effort: str, temperature: float, meter: Meter) -> str | None:
    """One answer, or None when the server would not give one. A full queue is waited out, as in qwen_audit.py."""
    tries = waits = 0
    while tries < 3 and waits < 120:
        try:
            answer, usage = client.complete_with_usage(
                prompt, system=system, temperature=temperature, max_tokens=tool.ANSWER_BUDGET,
                extra_body={**({"reasoning_effort": effort} if effort else {}), **EXTRA} or None)
        except LLMRateLimited:
            waits += 1
            time.sleep(15)
            continue
        except LLMUnavailable:
            tries += 1
            continue
        meter.add(usage)
        return answer
    return None


def read(client, system, head, lines, layer, variant, names, effort, meter) -> dict[str, dict]:
    ids = [re.match(r"^\[([A-Z]{2}\d+)\]", line).group(1) for line in lines]
    prompt = f"{head}\n\nRows:\n" + "\n".join(lines) + (names.note(head + " " + " ".join(lines)) if names else "")
    if variant.get("knn"):
        import precedents
        prompt += precedents.text_for(str(get_settings().series_root), layer, head, lines)
    got: dict[str, dict] = {}
    for _ in range(3):
        if all(i in got for i in ids):
            break
        answer = ask(client, system, prompt, effort, variant.get("temperature", 0.0), meter)
        if answer is None:
            break
        got.update({k: v for k, v in parse(answer, ids, layer, variant.get("shape")).items() if k not in got})
    return got


def packets_of(sample: str) -> list[tuple[str, str, str, str]]:
    """(series, folder, layer, packet) for every packet of a named sample."""
    spec = json.loads((HERE / "samples.json").read_text(encoding="utf-8"))[sample]
    return [(series, folder, packet.rsplit("_", 1)[0], packet)
            for series, folders in spec.items() for folder, packets in folders.items() for packet in packets]


def notes_for(series: str) -> str:
    path = Path.home() / ".cache" / "se-campaign" / "notes" / f"{series}.txt"
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def names_for(kind: str, series: str):
    if kind == "off":
        return None
    return tool.Names(series) if kind == "v1" else Names2(series, plain=kind == "v3")


def meta(out: Path, record: dict) -> None:
    with (out / "meta.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def run(args: argparse.Namespace) -> None:
    variant = dict(VARIANTS[args.variant])
    settings = get_settings()
    client = LLMClient(settings)
    out = args.root / (args.name or args.variant)
    out.mkdir(parents=True, exist_ok=True)
    packets = packets_of(args.sample)
    todo = sum(1 for s, f, _, p in packets if not (out / s / Path(f).name / f"{p}.out.json").exists())
    started, done = time.time(), 0
    names_cache: dict[str, object] = {}
    for series, folder, layer, packet in packets:
        target = out / series / Path(folder).name / f"{packet}.out.json"
        if target.exists():
            continue
        source = Path(settings.series_root) / series / "packets" / folder / f"{packet}.md"
        kind = variant.get("names", args.names)
        if series not in names_cache:
            names_cache[series] = names_for(kind, series)
        system = system_for(layer, series, notes_for(series), variant)
        per = variant.get("rows", tool.ROWS_A_REQUEST)
        jobs = []
        for head, lines in tool.blocks(source.read_text(encoding="utf-8")):
            if variant.get("shuffle"):
                lines = list(lines)
                random.Random(f"{variant['shuffle']}|{head[:80]}").shuffle(lines)
            jobs += [(head, lines[i:i + per]) for i in range(0, len(lines), per)]
        meter, begun = Meter(), time.time()
        effort = variant.get("effort", args.effort)
        with ThreadPoolExecutor(args.workers) as pool:
            results = list(pool.map(
                lambda job: read(client, system, job[0], job[1], layer, variant, names_cache[series], effort, meter), jobs))
        rows = []
        for (_, lines), got in zip(jobs, results):
            for line in lines:
                row_id = re.match(r"^\[([A-Z]{2}\d+)\]", line).group(1)
                rows.append(got.get(row_id) or {"id": row_id, "verdict": "unsure", "note": "qwen gave no reading"})
        rows.sort(key=lambda row: (row["id"][:2], int(row["id"][2:])))
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {"reader": f"qwen lab {args.variant} ({settings.llm_model}, effort {effort}, names {kind})", "rows": rows}
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        seconds = time.time() - begun
        meta(out, {"series": series, "folder": folder, "packet": packet, "rows": len(rows), "seconds": round(seconds, 1),
                   "requests": meter.requests, "prompt_tokens": meter.prompt, "completion_tokens": meter.completion})
        done += 1
        left = (time.time() - started) / done * (todo - done)
        counts = {v: sum(r["verdict"] == v for r in rows) for v in ("right", "wrong", "unsure")}
        print(f"[{args.name or args.variant} {done}/{todo}, about {left / 60:.0f} min left] {series}/{folder}/{packet}: "
              f"{len(rows)} rows {counts} in {seconds:.0f}s", flush=True)


def hear(args: argparse.Namespace) -> None:
    """A second reading of every row the runs named in --from marked wrong; every other row stands as right."""
    settings = get_settings()
    client = LLMClient(settings)
    out = args.root / args.name
    out.mkdir(parents=True, exist_ok=True)
    packets = packets_of(args.sample)
    todo = sum(1 for s, f, _, p in packets if not (out / s / Path(f).name / f"{p}.out.json").exists())
    started, done = time.time(), 0
    names_cache: dict[str, object] = {}
    for series, folder, layer, packet in packets:
        target = out / series / Path(folder).name / f"{packet}.out.json"
        if target.exists():
            continue
        firsts = [{row["id"]: row for row in json.loads(
            (args.root / name / series / Path(folder).name / f"{packet}.out.json").read_text(encoding="utf-8"))["rows"]}
            for name in args.sources]
        source = Path(settings.series_root) / series / "packets" / folder / f"{packet}.md"
        if series not in names_cache:
            names_cache[series] = names_for(args.names, series)
        names = names_cache[series]
        system = ANSWER.sub("", tool.task_text(layer, series, notes_for(series))).rstrip() + HEARING
        jobs, final = [], {}
        for head, lines in tool.blocks(source.read_text(encoding="utf-8")):
            for line in lines:
                row_id = re.match(r"^\[([A-Z]{2}\d+)\]", line).group(1)
                marks = [first[row_id] for first in firsts if row_id in first]
                wrong = [m for m in marks if m["verdict"] == "wrong"]
                if not wrong:
                    # No first reading objected. A row no run could read stays unsure.
                    verdict = "unsure" if marks and all(m["verdict"] == "unsure" for m in marks) else "right"
                    final[row_id] = {"id": row_id, "verdict": verdict, "note": ""}
                elif args.agreed_stand and len(wrong) == len(firsts) > 1:
                    final[row_id] = {"id": row_id, "verdict": "wrong", "note": "every first reading: " + wrong[0]["note"]}
                else:
                    reasons = "\n".join(f"- {m['note'] or '(no reason given)'}" for m in wrong)
                    jobs.append((row_id, f"{head}\n\nRow:\n{line}\n\nMarked wrong because:\n{reasons}"
                                 + (names.note(head + " " + line) if names else "")))
        meter, begun = Meter(), time.time()

        def one(job: tuple[str, str]) -> dict:
            row_id, prompt = job
            for _ in range(2):
                answer = ask(client, system, prompt, args.effort, 0.0, meter)
                if answer is None:
                    break
                text = re.sub(r"<think>.*?</think>", "", answer, flags=re.S)
                try:
                    data = json.loads(text[text.find("{"):text.rfind("}") + 1])
                except json.JSONDecodeError:
                    continue
                if isinstance(data, dict) and data.get("verdict") in ("right", "wrong"):
                    return {"id": row_id, "verdict": data["verdict"], "note": str(data.get("why") or ""),
                            "reason_true": data.get("reason_true"), "is_fault": data.get("is_fault"), "heard": True}
            # No second reading: the first reading stands.
            return {"id": row_id, "verdict": "wrong", "note": "no second reading", "heard": False}

        with ThreadPoolExecutor(args.workers) as pool:
            for row in pool.map(one, jobs):
                final[row["id"]] = row
        rows = sorted(final.values(), key=lambda row: (row["id"][:2], int(row["id"][2:])))
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {"reader": f"qwen lab hearing of {'+'.join(args.sources)} ({settings.llm_model}, effort {args.effort})",
                   "rows": rows}
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        seconds = time.time() - begun
        meta(out, {"series": series, "folder": folder, "packet": packet, "rows": len(rows), "seconds": round(seconds, 1),
                   "requests": meter.requests, "prompt_tokens": meter.prompt, "completion_tokens": meter.completion})
        done += 1
        left = (time.time() - started) / done * (todo - done)
        print(f"[{args.name} {done}/{todo}, about {left / 60:.0f} min left] {series}/{folder}/{packet}: heard "
              f"{len(jobs)}, wrong after {sum(r['verdict'] == 'wrong' for r in rows)} in {seconds:.0f}s", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "hear"):
        part = sub.add_parser(name)
        part.add_argument("--sample", required=True, help="a key of samples.json")
        part.add_argument("--root", type=Path, required=True, help="where the verdict folders go")
        part.add_argument("--names", default="v1", choices=("off", "v1", "v2", "v3"), help="the names note")
        part.add_argument("--effort", default="low")
        part.add_argument("--workers", type=int, default=8)
        part.add_argument("--name", help="the output folder's name (default the variant)")
        part.add_argument("--extra", type=json.loads, default={},
                          help='JSON merged into every request, e.g. \'{"presence_penalty": 0}\'')
    sub.choices["run"].add_argument("--variant", required=True, choices=sorted(VARIANTS))
    sub.choices["hear"].add_argument("--from", dest="sources", nargs="+", required=True)
    sub.choices["hear"].add_argument("--agreed-stand", action="store_true",
                                     help="a row every source marked wrong stays wrong unheard")
    args = parser.parse_args()
    EXTRA.update(args.extra)
    if args.command == "hear" and not args.name:
        parser.error("hear needs --name")
    (run if args.command == "run" else hear)(args)


if __name__ == "__main__":
    main()
