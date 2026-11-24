"""Packets for the readers who rule on stored rows, and their verdicts gathered.

    python franchise_kit/tools/review_packets.py make    --series mia --layer events
    # readers write reports/mia/review/events_A_001.verdicts.jsonl (reader A),
    # events_B_001.verdicts.jsonl (reader B), one line per row they were given:
    #   {"id": 17, "verdict": "remove", "why": "the sentence names no killer"}
    #   {"id": 18, "verdict": "correct", "to": {"quote": "..."}, "why": "..."}
    python franchise_kit/tools/review_packets.py collect --series mia --layer events
    python franchise_kit/tools/review_packets.py brief   --series mia   # what to start for the packets written, and its cost

`make` writes every row of a layer in batches, each row with the sentence it
cites and the passage around it, and nothing that says what a model thought of
it: no `verified` flag, no earlier verdict. A reader rules by the series'
`RUBRIC.md` and the annotation guideline.

`collect` reads the verdict files. Where every reader who saw a row gave the
same ruling, it becomes a line of the series' `ledger.jsonl`. Where two
disagree, the row goes to `<layer>_disputes.jsonl` with both rulings, for a
third person to settle; nothing is written to the ledger for it until they do.
The third person writes `<layer>_adjudicator_NNN.verdicts.jsonl` in the same
shape, and their ruling is the one that stands.
A row only one reader saw is written with that one reader named, so the
ledger says how many people stand behind each line.

Model-free; read-only on the store.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402

# layer -> the columns that identify a row in the ledger
KEYS = {
    "events": ("page", "subject", "verb", "object", "quote"),
    "relations": ("character", "other", "relation", "quote"),
    "abilities": ("character", "name"),
}


def _around(text: str, needle: str, width: int = 600) -> str:
    at = text.find(needle[:60]) if needle else -1
    if at < 0:
        return text[: 2 * width]
    return text[max(0, at - width): at + len(needle) + width]


def rows_of(store: FactStore, layer: str) -> list[dict]:
    connection = store.connection
    out: list[dict] = []
    if layer == "events":
        for row in connection.execute("SELECT * FROM events ORDER BY doc_title, section_ordinal, quote"):
            if row["section_id"] is not None:
                found = connection.execute("SELECT title, text FROM sections WHERE id = ?", (row["section_id"],)).fetchone()
                section, text = (found["title"], found["text"] or "") if found else ("?", "")
            else:
                lead = connection.execute("SELECT lead FROM documents WHERE title = ?", (row["doc_title"],)).fetchone()
                section, text = "(lead)", (lead["lead"] if lead else "") or ""
            out.append({
                "page": row["doc_title"], "subject": row["subject_name"], "verb": row["verb"],
                "object": row["object_name"] if row["verb"] != "awakened" else None, "quote": row["quote"],
                "section": section, "passage": _around(text, row["quote"] or ""),
            })
    elif layer == "relations":
        for row in connection.execute("SELECT * FROM relations ORDER BY character, other, relation"):
            text = ""
            for found in connection.execute(
                "SELECT s.text AS text FROM sections s JOIN documents d ON d.id = s.document_id"
                " WHERE d.title = ? COLLATE NOCASE OR d.title LIKE ?", (row["character"], row["character"] + "/%"),
            ):
                if (row["quote"] or "")[:60] in (found["text"] or ""):
                    text = found["text"] or ""
                    break
            out.append({
                "character": row["character"], "other": row["other"], "relation": row["relation"],
                "quote": row["quote"], "section": row["section"], "passage": _around(text, row["quote"] or "") or row["quote"],
                "reads": f"{row['character']} is the {row['relation']} of {row['other']}",
            })
    else:
        for row in connection.execute("SELECT * FROM abilities ORDER BY character, name"):
            out.append({"character": row["character"], "name": row["name"], "section": row["section"]})
    return out


def make(args: argparse.Namespace) -> None:
    out_dir = ROOT / "reports" / args.series / "review"
    out_dir.mkdir(parents=True, exist_ok=True)
    answered = sorted(out_dir.glob(f"{args.layer}_*_[0-9][0-9][0-9].verdicts.jsonl"))
    if answered:
        # Rows are numbered by their position in the table, and `collect`
        # joins a verdict to a row by that number and then REWRITES the
        # layer's ledger lines from the verdict files. Packets made again
        # after the table changed would hand reader A's verdict on row 17 to
        # another row, and the next `collect` would put that in the ledger.
        # The rulings already made are in the ledger and are replayed by
        # content (`ledger-apply`), so nothing is lost by leaving them be.
        print(f"{args.layer}: {len(answered)} verdict files are on disk in {out_dir}; packets left as they are."
              " The rulings are in the ledger and `ledger-apply` replays them. To have rows added since ruled on,"
              " move that folder aside by hand and run this again.")
        return
    with FactStore(series_paths(args.series).facts_db) as store:
        rows = rows_of(store, args.layer)
    for number, row in enumerate(rows, start=1):
        row["id"] = number
    batches = [rows[i: i + args.batch] for i in range(0, len(rows), args.batch)]
    for index, batch in enumerate(batches, start=1):
        target = out_dir / f"{args.layer}_{index:03d}.jsonl"
        target.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in batch), encoding="utf-8")
    print(f"{len(rows)} {args.layer} rows in {len(batches)} packets of up to {args.batch} -> {out_dir}")


def collect(args: argparse.Namespace) -> None:
    out_dir = ROOT / "reports" / args.series / "review"
    rows: dict[int, dict] = {}
    for path in sorted(out_dir.glob(f"{args.layer}_[0-9][0-9][0-9].jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                rows[row["id"]] = row
    rulings: dict[int, dict[str, dict]] = collections.defaultdict(dict)
    for path in sorted(out_dir.glob(f"{args.layer}_*_[0-9][0-9][0-9].verdicts.jsonl")):
        reader = path.name.split("_")[1]
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                verdict = json.loads(line)
                rulings[int(verdict["id"])][reader] = verdict
    # A reader may correct a row to a verb the guideline has and this wiki's
    # store does not use ("knocked out" is `defeated`, and Made in Abyss has
    # no `defeated`). That is not a change the store can take: the field is
    # dropped, and a correction left with nothing to change is a `keep`.
    verbs: set[str] = set()
    if args.layer == "events":
        from scriptengine.ingest.events import eventive_verbs

        with FactStore(series_paths(args.series).facts_db) as store:
            verbs = set(eventive_verbs(store))
    for given in rulings.values():
        for verdict in given.values():
            to = dict(verdict.get("to") or {})
            if verbs and to.get("verb") and to["verb"] not in verbs:
                to.pop("verb")
            for key in list(to):
                if to[key] in (None, ""):
                    to.pop(key)
            verdict["to"] = to
            if verdict.get("verdict") == "correct" and not to:
                verdict["verdict"] = "keep"
    agreed, disputed, unread = [], [], 0
    for number, row in rows.items():
        given = rulings.get(number)
        if not given:
            unread += 1
            continue
        if "adjudicator" in given:
            # The third reader's ruling settles a row the first two split on.
            first = given["adjudicator"]
        else:
            shapes = {json.dumps({"v": v.get("verdict"), "to": v.get("to") or {}}, sort_keys=True) for v in given.values()}
            if len(shapes) > 1:
                disputed.append({"id": number, **{key: row.get(key) for key in KEYS[args.layer]},
                                 "passage": row.get("passage"), "rulings": given})
                continue
            first = next(iter(given.values()))
        entry = {"layer": args.layer, **{key: row.get(key) for key in KEYS[args.layer]}, "verdict": first["verdict"]}
        if first.get("to"):
            entry["to"] = first["to"]
        entry["why"] = first.get("why", "")
        entry["readers"] = sorted(given)
        entry["date"] = date.today().isoformat()
        agreed.append(entry)
    ledger = series_paths(args.series).root / "ledger.jsonl"
    kept = []
    if ledger.exists():
        # Lines of this layer are rewritten from the verdict files, which are
        # the record; lines of other layers and hand-added ones (`add`, an
        # adjudicator's ruling) are kept as they are.
        for line in ledger.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                old = json.loads(line)
                if old.get("layer") != args.layer or old.get("verdict") == "add":
                    kept.append(old)
    settled = {json.dumps({key: e.get(key) for key in KEYS[args.layer]}, sort_keys=True) for e in kept if e.get("layer") == args.layer}
    agreed = [e for e in agreed if json.dumps({key: e.get(key) for key in KEYS[args.layer]}, sort_keys=True) not in settled]
    ledger.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in kept + agreed), encoding="utf-8")
    (out_dir / f"{args.layer}_disputes.jsonl").write_text(
        "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in disputed), encoding="utf-8")
    tally = collections.Counter(e["verdict"] for e in agreed)
    print(f"{args.layer}: {len(rows)} rows; ruled and agreed {len(agreed)} ({dict(tally)});"
          f" in dispute {len(disputed)}; not yet read {unread}")
    print(f"ledger: {ledger}  disputes: {out_dir / (args.layer + '_disputes.jsonl')}")


def brief(args: argparse.Namespace) -> None:
    """What a person starts for the packets `make` wrote, and what it costs.
    Two readers a packet, neither seeing the other; the pipeline cannot start
    them, so this prints the workflow script and its arguments."""
    out_dir = ROOT / "reports" / args.series / "review"
    script = ROOT / "franchise_kit" / "workflows" / "row_review.js"
    rubric = ROOT / "series" / args.series / "RUBRIC.md"
    packets, rows = [], 0
    ruled = 0
    for layer in sorted(KEYS):
        for path in sorted(out_dir.glob(f"{layer}_[0-9][0-9][0-9].jsonl")):
            count = sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
            number = path.stem.split("_")[-1]
            if len(list(out_dir.glob(f"{layer}_*_{number}.verdicts.jsonl"))) >= 2:
                ruled += 1          # two readers have answered this packet
            elif count:
                packets.append({"layer": layer, "name": path.stem})
                rows += count
    print(f"READERS NEEDED (every row of the small layers, two readers each; series {args.series}). Nothing below is started for you.")
    if ruled:
        print(f"\n  {ruled} packets already have two readers' verdicts and are left out below.")
    if not packets:
        print(f"\n  {out_dir}: no rows waiting for a reader")
        return
    if not rubric.exists():
        print(f"\n  FIRST: there is no {rubric}. Copy franchise_kit/RUBRIC.template.md there and fit it to this wiki;"
              " the readers are told to read it.")
    per_layer = collections.Counter(packet["layer"] for packet in packets)
    # Each row is read twice. 0.7 to 1.2 thousand reader tokens a row a reader,
    # the range of the later Made in Abyss runs (this pass was not metered).
    print(f"\n  {out_dir}: {rows} rows in {len(packets)} packets ({dict(per_layer)}), {2 * len(packets)} readers,"
          f" about {2 * rows * 700 / 1e6:.1f} to {2 * rows * 1200 / 1e6:.1f}M reader tokens")
    arguments = {"dir": str(out_dir), "repo": str(ROOT), "series": args.series,
                 "notes": "<one or two sentences on how this wiki writes: who 'they' is, the page name of the party>",
                 "packets": packets}
    print(f"    workflow script: {script}  (pilot it on one packet first)")
    print(f"    args: {json.dumps(arguments, ensure_ascii=False)}")
    for layer in per_layer:
        print(f"    then: python franchise_kit/tools/review_packets.py collect --series {args.series} --layer {layer}")
    print("  `collect` writes what both readers agree on to the ledger and what they split on to"
          " <layer>_disputes.jsonl: rule on those yourself (a new numbered ruling in RUBRIC.md for each kind of"
          " split), as <layer>_adjudicator_001.verdicts.jsonl, and collect again. Rows a reader found missing are in"
          " *.added.jsonl: read them and append the ones that stand to the ledger as `add` lines. Then run the"
          " pipeline again; its next step applies the ledger.")


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function in (("make", make), ("collect", collect)):
        sub = commands.add_parser(name)
        sub.add_argument("--series", required=True)
        sub.add_argument("--layer", required=True, choices=sorted(KEYS))
        sub.add_argument("--batch", type=int, default=60)
        sub.set_defaults(function=function)
    sub = commands.add_parser("brief")
    sub.add_argument("--series", required=True)
    sub.set_defaults(function=brief)
    args = parser.parse_args()
    args.function(args)


if __name__ == "__main__":
    main()
