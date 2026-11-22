"""Packets for the lines the passes may have under-read.

    python franchise_kit/tools/recall_packets.py --series mia

Two lists, both found by setting one pass against another, no model:

* `missed_NNN.jsonl`: lines where the what-happened pass stored a claim whose
  predicate is one of the store's event verbs in other words ("reaches",
  "attacks", "wakes up") and the events table has no row on that line. A
  reader decides whether the line states an event and writes it.
* `empty_NNN.jsonl`: event lines with no claim at all, either because the
  model said nothing happens or because a guard emptied the line. A reader
  writes the claims, or confirms there are none.

A reader's answers become `add` lines of the ledger, and go through the same
guards as anything extracted.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.index.chunker import sentence_content_hash, split_sentences  # noqa: E402
from scriptengine.ingest.claims import _stem  # noqa: E402
from scriptengine.ingest.wikitext import strip_markup  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402

# Other words for each event verb, as stems are compared. Deliberately wide:
# a line listed here is only a candidate, and a reader rules on it.
LEXICON = {
    "fought": "fight fought attack strike struck battle clash shoot shot punch kick stab slash blast ambush hit",
    "killed": "kill slay slain murder destroy",
    "met": "meet met encounter greet introduce reunite visit",
    "arrived": "arrive reach enter descend return land",
    "departed": "leave left depart flee fled",
    "saved": "save rescue protect shield heal treat free",
    "sealed": "seal imprison trap",
    "awakened": "wake woke awaken regain revive transform",
    "betrayed": "betray",
}


def collect(series: str) -> None:
    """Readers' answers as `add` lines of the series' ledger (replacing the
    `add` lines an earlier collect wrote)."""
    out_dir = ROOT / "reports" / series / "review"
    packets: dict[str, dict[int, dict]] = {"missed": {}, "empty": {}}
    for name in packets:
        for path in sorted(out_dir.glob(f"{name}_[0-9][0-9][0-9].jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    packets[name][row["id"]] = row
    adds: list[dict] = []
    tally = collections.Counter()
    for name in packets:
        for path in sorted(out_dir.glob(f"{name}_*_[0-9][0-9][0-9].verdicts.jsonl")):
            reader = path.name.split("_")[1]
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                answer = json.loads(line)
                row = packets[name].get(int(answer["id"]))
                if row is None:
                    continue
                tally[f"{name} lines read"] += 1
                if name == "missed":
                    for event in answer.get("events") or []:
                        adds.append({"layer": "events", "page": row["page"], "subject": event.get("subject"),
                                     "verb": event.get("verb"), "object": event.get("object"),
                                     "quote": event.get("quote"), "verdict": "add",
                                     "why": "a line with a claim and no event row", "readers": [reader]})
                        tally["events proposed"] += 1
                else:
                    for claim in answer.get("claims") or []:
                        adds.append({"layer": "claims", "page": row["page"], "line": row["line"],
                                     "subject": claim.get("subject"), "predicate": claim.get("predicate"),
                                     "object": claim.get("object"), "verdict": "add", "readers": [reader]})
                        tally["claims proposed"] += 1
    ledger = series_paths(series).root / "ledger.jsonl"
    kept = []
    if ledger.exists():
        for line in ledger.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#") and json.loads(line).get("verdict") != "add":
                kept.append(json.loads(line))
    ledger.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in kept + adds), encoding="utf-8")
    print(dict(tally), "->", ledger)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--series", required=True)
    parser.add_argument("--batch", type=int, default=60)
    parser.add_argument("--collect", action="store_true", help="gather the readers' answers into the ledger")
    args = parser.parse_args()
    if args.collect:
        collect(args.series)
        return
    out_dir = ROOT / "reports" / args.series / "review"
    out_dir.mkdir(parents=True, exist_ok=True)
    with FactStore(series_paths(args.series).facts_db) as store:
        c = store.connection
        from scriptengine.ingest.events import eventive_verbs

        verbs = set(eventive_verbs(store))
        stems = {_stem(word): verb for verb, words in LEXICON.items() if verb in verbs for word in words.split()}
        text_of: dict[int, tuple[str, str, str]] = {}
        for row in c.execute("SELECT s.id, s.title, s.text, d.title AS page FROM sections s JOIN documents d ON d.id = s.document_id"):
            text_of[int(row["id"])] = (row["page"], row["title"] or "", (row["text"] or "").strip())
        for row in c.execute("SELECT id, title, lead FROM documents"):
            text_of[-int(row["id"])] = (row["title"], "(lead)", strip_markup(row["lead"] or "").strip())
        where: dict[tuple[str, str], tuple[int, int]] = {}
        for row in c.execute("SELECT doc_title, content_hash, section_id, sentence_ordinal FROM meaning"):
            where[(row["doc_title"], row["content_hash"])] = (int(row["section_id"]), int(row["sentence_ordinal"]))
        sentences = {key: split_sentences(value[2]) for key, value in text_of.items()}

        def context(page: str, digest: str) -> dict | None:
            at = where.get((page, digest))
            if at is None or at[1] >= len(sentences.get(at[0], [])):
                return None
            lines = sentences[at[0]]
            return {"page": page, "section": text_of[at[0]][1], "line": lines[at[1]],
                    "before": " ".join(lines[max(0, at[1] - 4): at[1]]), "after": " ".join(lines[at[1] + 1: at[1] + 2])}

        with_event: set[tuple[str, str]] = set()
        for row in c.execute("SELECT doc_title, section_id, quote FROM events"):
            section = row["section_id"]
            keys = [section] if section is not None else [k for k, v in text_of.items() if k < 0 and v[0] == row["doc_title"]]
            for key in keys:
                for sentence in sentences.get(key, []):
                    if (row["quote"] or "")[:50] and (row["quote"] or "")[:50] in sentence:
                        with_event.add((row["doc_title"], sentence_content_hash(sentence)))
        by_line: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
        empty: list[tuple[str, str, str]] = []
        for row in c.execute("SELECT * FROM claims"):
            key = (row["doc_title"], row["content_hash"])
            if row["predicate"] is None:
                empty.append((*key, row["none_reason"] or ""))
            else:
                by_line[key].append({"subject": row["subject_name"], "predicate": row["predicate"], "object": row["object_name"]})
        missed = []
        for key, claims in by_line.items():
            if key in with_event:
                continue
            hits = sorted({stems[w] for claim in claims for w in map(_stem, re.findall(r"[\w']+", claim["predicate"].lower())) if w in stems})
            if hits:
                found = context(*key)
                if found:
                    missed.append({**found, "claims": claims, "verbs_suggested": hits})
        blank = []
        for page, digest, reason in empty:
            found = context(page, digest)
            if found:
                blank.append({**found, "stored": reason})

    def write(name: str, rows: list[dict]) -> None:
        rows.sort(key=lambda r: (r["page"], r["section"], r["line"]))
        for number, row in enumerate(rows, start=1):
            row["id"] = number
        for index in range(0, len(rows), args.batch):
            target = out_dir / f"{name}_{index // args.batch + 1:03d}.jsonl"
            target.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[index: index + args.batch]), encoding="utf-8")
        print(f"{name}: {len(rows)} lines in {-(-len(rows) // args.batch)} packets")

    write("missed", missed)
    write("empty", blank)


if __name__ == "__main__":
    main()
