"""Are the stored rows right? Draw a sample, read it, write down what was found.

    python franchise_kit/tools/row_audit.py draw   --series mia --table events --n 60
    # read reports/mia/audits/events_s1_sample.jsonl against the source shown in it,
    # write one verdict per row to reports/mia/audits/events_s1_verdicts.jsonl:
    #   {"id": 12, "ok": false, "note": "the quote says Reg carried Riko, not met her"}
    python franchise_kit/tools/row_audit.py report --series mia --table events

Every count the pipeline prints is coverage: rows read and stored. None of
them says a stored row is true. That takes someone reading the row beside the
text it came from, and this is the paperwork for doing it: a seeded sample
(the same seed draws the same rows, so an audit can be repeated or extended),
each row with the sentence it was read from and the sentences around it, and a
report that states the share found right with its interval and lists every row
found wrong, in full.

The sample is drawn evenly across the classes of the table (an event verb, a
line class, a relation), because a random draw of events is mostly the common
verb and says nothing about the rare ones.

Tables: events, meaning, relations, abilities, claims. Model-free; read-only on the
store. The reading is done by a person or an assistant, never by the model
that wrote the rows.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import random
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.index.chunker import split_sentences  # noqa: E402
from scriptengine.ingest.meaning import sentence_content_hash  # noqa: E402
from scriptengine.ingest.wikitext import strip_markup  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402

# table -> (the column a sample is spread across, columns shown to the reader)
TABLES = {
    "events": ("verb", ("doc_title", "subject_name", "verb", "object_name", "quote", "temporal", "arc_index", "verified", "prompt_version")),
    "meaning": ("class", ("doc_title", "class", "participants", "chapter", "arc_index")),
    "relations": ("relation", ("character", "relation", "other", "era", "section", "quote")),
    "abilities": ("kind", ("character", "name", "kind", "acquired", "section", "reason")),
    # Spread over how the line was settled, so the "nothing happens" rows and
    # the rows a guard emptied are read too, not only the claims.
    "claims": ("_outcome", ("doc_title", "subject_name", "predicate", "object_name", "none_reason")),
}


def _around(text: str, needle: str, width: int = 420) -> str:
    """The stretch of `text` around `needle`, or its start when not found."""
    at = text.find(needle) if needle else -1
    if at < 0:
        return text[: 2 * width]
    return text[max(0, at - width): at + len(needle) + width]


def _context(store: FactStore, table: str, row: dict) -> dict:
    connection = store.connection
    if table == "meaning":
        section_id = int(row["section_id"])
        if section_id < 0:   # a page's lead
            lead = connection.execute("SELECT lead FROM documents WHERE id = ?", (-section_id,)).fetchone()
            text, heading = strip_markup((lead["lead"] if lead else "") or ""), "(lead)"
        else:
            section = connection.execute("SELECT title, text FROM sections WHERE id = ?", (section_id,)).fetchone()
            text, heading = (section["text"] if section else "") or "", (section["title"] if section else "?")
        # Split exactly as the pass split it (stripped), and prove it: a row
        # shown beside the wrong sentence would be judged wrong for nothing.
        sentences = split_sentences(text.strip())
        ordinal = int(row["sentence_ordinal"])
        current = ordinal < len(sentences) and sentence_content_hash(sentences[ordinal]) == row["content_hash"]
        return {
            "section": heading,
            "line": sentences[ordinal] if current else "(the sentence this row was read from is no longer there)",
            "before": " ".join(sentences[max(0, ordinal - 2): ordinal]),
            "after": " ".join(sentences[ordinal + 1: ordinal + 2]),
        }
    if table == "events":
        section = connection.execute("SELECT title, text FROM sections WHERE id = ?", (row["section_id"],)).fetchone() if row["section_id"] else None
        if section is None:
            lead = connection.execute("SELECT lead FROM documents WHERE title = ?", (row["doc_title"],)).fetchone()
            return {"section": row["passage"] or "(lead)", "source": _around(strip_markup((lead["lead"] if lead else "") or ""), row["quote"] or "")}
        return {"section": section["title"], "source": _around(section["text"] or "", row["quote"] or "")}
    if table == "claims":
        found = connection.execute(
            "SELECT section_id, sentence_ordinal FROM meaning WHERE doc_title = ? AND content_hash = ?",
            (row["doc_title"], row["content_hash"]),
        ).fetchone()
        if found is None:
            return {"section": "?", "line": "(the line this row was read from is no longer there)", "before": "", "after": ""}
        return _context(store, "meaning", {**row, "section_id": found["section_id"], "sentence_ordinal": found["sentence_ordinal"]})
    page = row["character"]
    found = connection.execute(
        "SELECT s.title AS title, s.text AS text FROM sections s JOIN documents d ON d.id = s.document_id"
        " WHERE d.title = ? AND s.title = ?", (page, row.get("section") or ""),
    ).fetchone()
    needle = row.get("quote") or row.get("name") or ""
    return {"section": row.get("section"), "source": _around((found["text"] if found else "") or "", needle)}


def draw(args: argparse.Namespace) -> None:
    column, shown = TABLES[args.table]
    paths = series_paths(args.series)
    out_dir = ROOT / "reports" / args.series / "audits"
    out_dir.mkdir(parents=True, exist_ok=True)
    with FactStore(paths.facts_db) as store:
        rows = [dict(row) for row in store.connection.execute(f"SELECT rowid AS _rowid, * FROM {args.table}")]
        if args.table == "claims":
            for row in rows:
                row["_outcome"] = (
                    "nothing happens" if (row["none_reason"] or "").startswith("the model found") else
                    "emptied by a guard" if row["none_reason"] else
                    "both ends a page" if row["subject_node"] and row["object_node"] else
                    "one end a page" if row["subject_node"] or row["object_node"] else "no end a page"
                )
        by_class: dict[str, list[dict]] = collections.defaultdict(list)
        for row in rows:
            by_class[str(row.get(column))].append(row)
        generator = random.Random(args.seed)
        for group in by_class.values():
            generator.shuffle(group)
        # Round-robin over the classes, so every class is in the sample and a
        # small class is exhausted before a large one takes its share.
        picked: list[dict] = []
        order = sorted(by_class)
        while len(picked) < min(args.n, len(rows)):
            for name in order:
                if by_class[name] and len(picked) < args.n:
                    picked.append(by_class[name].pop())
        target = out_dir / f"{args.table}_s{args.seed}_sample.jsonl"
        with target.open("w", encoding="utf-8") as handle:
            for number, row in enumerate(picked, start=1):
                record = {"id": number, "rowid": row["_rowid"], column: row.get(column),
                          **{key: row.get(key) for key in shown}, **_context(store, args.table, row)}
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    meta = {"table": args.table, "rows_in_table": len(rows), "sampled": len(picked), "seed": args.seed,
            "classes": {name: sum(1 for row in rows if str(row.get(column)) == name) for name in order}}
    (out_dir / f"{args.table}_s{args.seed}_sample.meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"{len(picked)} of {len(rows)} {args.table} rows -> {target}")


def wilson(right: int, total: int, z: float = 1.96) -> tuple[float, float]:
    if not total:
        return 0.0, 0.0
    share = right / total
    centre = (share + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(share * (1 - share) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return max(0.0, centre - half), min(1.0, centre + half)


def report(args: argparse.Namespace) -> None:
    column, shown = TABLES[args.table]
    out_dir = ROOT / "reports" / args.series / "audits"
    sample = {r["id"]: r for r in map(json.loads, (out_dir / f"{args.table}_s{args.seed}_sample.jsonl").read_text(encoding="utf-8").splitlines())}
    verdicts = {r["id"]: r for r in map(json.loads, filter(str.strip, (out_dir / f"{args.table}_s{args.seed}_verdicts.jsonl").read_text(encoding="utf-8").splitlines()))}
    meta = json.loads((out_dir / f"{args.table}_s{args.seed}_sample.meta.json").read_text(encoding="utf-8"))
    read = [number for number in sample if number in verdicts]
    right = [number for number in read if verdicts[number].get("ok")]
    low, high = wilson(len(right), len(read))
    per_class: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for number in read:
        name = str(sample[number].get(column))
        per_class[name][1] += 1
        per_class[name][0] += bool(verdicts[number].get("ok"))
    lines = [
        f"# Row audit: `{args.series}` {args.table}, {date.today().isoformat()}" + (f" ({args.note})" if args.note else ""),
        "",
        f"{len(read)} rows read against their source, of {meta['rows_in_table']:,} in the table"
        f" (seed {meta['seed']}, drawn evenly across `{column}`). Read by: {args.reader}.",
        "",
        f"**{len(right)} of {len(read)} right ({100 * len(right) / max(1, len(read)):.1f}%; 95% interval {100 * low:.0f} to {100 * high:.0f}%).**",
        "",
        "The sample is spread evenly across classes, so this is not the share of the whole table that is right:"
        " a class that is rare in the table weighs as much here as a common one. The per-class rows are the ones to read.",
        "",
        f"| {column} | in table | read | right |", "|---|---:|---:|---:|",
    ]
    for name in sorted(per_class):
        lines.append(f"| {name} | {meta['classes'].get(name, 0):,} | {per_class[name][1]} | {per_class[name][0]} |")
    wrong = [number for number in read if not verdicts[number].get("ok")]
    lines += ["", f"## Rows found wrong ({len(wrong)})", ""]
    for number in wrong:
        row = sample[number]
        stored = "; ".join(f"{key}: {row.get(key)}" for key in shown if row.get(key) not in (None, ""))
        lines += [f"- **{number}.** {stored}", f"  - source: {(row.get('line') or row.get('source') or '')[:300]}", f"  - why: {verdicts[number].get('note', '')}"]
    if not wrong:
        lines.append("None.")
    target = out_dir / f"{args.table}_{date.today().isoformat()}_s{args.seed}.md"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(right)}/{len(read)} right -> {target}")


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function in (("draw", draw), ("report", report)):
        sub = commands.add_parser(name)
        sub.add_argument("--series", required=True)
        sub.add_argument("--table", required=True, choices=sorted(TABLES))
        sub.add_argument("--n", type=int, default=60)
        sub.add_argument("--seed", type=int, default=1)
        sub.add_argument("--reader", default="Claude")
        sub.add_argument("--note", default="", help="report: a few words for the title, e.g. which run the rows are from")
        sub.set_defaults(function=function)
    args = parser.parse_args()
    args.function(args)


if __name__ == "__main__":
    main()
