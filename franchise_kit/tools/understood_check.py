"""Are the stored rows served when a question is asked about them? No model.

    python franchise_kit/tools/understood_check.py --series mia [--claims 400]

The recall sweep asks for sentences. This asks for rows: for every event a
reader ruled on (asked for by its subject, verb, object and quote) and a seeded
sample of claims (asked for by the sentence they were read from), it looks for
the row in the `understood` part of the subject's bundle. A row not found is
listed.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scriptengine.api import context  # noqa: E402
from scriptengine.config import load_overrides, series_paths  # noqa: E402
from scriptengine.index.chunker import split_sentences  # noqa: E402
from scriptengine.retrieve import citations as cite  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--series", required=True)
    parser.add_argument("--claims", type=int, default=400, help="claims to sample")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--out", type=Path, default=None, help="write the rows not served here")
    args = parser.parse_args()
    paths = series_paths(args.series)
    missed: list[dict] = []
    counts = {"events": [0, 0], "claims": [0, 0]}
    with FactStore(paths.facts_db) as store:
        episodes = cite.EpisodeIndex.from_store(store, load_overrides(paths))
        for row in store.connection.execute(
            "SELECT subject_name, verb, object_name, quote FROM events"
            " WHERE reviewed IS NOT NULL AND subject_node IS NOT NULL"
        ).fetchall():
            question = f"{row['subject_name']} {row['verb']} {row['object_name'] or ''}: {row['quote']}"
            served = context.understood_for(store, row["subject_name"], question, episodes)
            found = any(
                event["verb"] == row["verb"] and event["quote"] == row["quote"]
                for event in served.get("events", [])
            )
            counts["events"][0] += found
            counts["events"][1] += 1
            if not found:
                missed.append({"layer": "events", **dict(row)})
        rows = store.connection.execute(
            "SELECT c.doc_title, c.content_hash, c.subject_name, c.predicate, c.object_name,"
            " m.section_id, m.sentence_ordinal, n.name AS entity FROM claims c JOIN meaning m"
            " ON m.doc_title = c.doc_title AND m.content_hash = c.content_hash"
            " JOIN nodes n ON n.id = c.subject_node"
            " WHERE c.predicate IS NOT NULL AND c.subject_node IS NOT NULL AND m.section_id > 0"
            " GROUP BY c.doc_title, c.content_hash, c.n"
        ).fetchall()
        random.Random(args.seed).shuffle(rows)
        texts: dict[int, list[str]] = {}
        for row in rows[: args.claims]:
            if row["section_id"] not in texts:
                found = store.connection.execute(
                    "SELECT text FROM sections WHERE id = ?", (row["section_id"],)).fetchone()
                texts[row["section_id"]] = list(split_sentences(found[0] or "")) if found else []
            held = texts[row["section_id"]]
            if row["sentence_ordinal"] >= len(held):
                continue
            # A claim is asked for by its sentence, as the recall sweep asks.
            question = held[row["sentence_ordinal"]]
            # By the entity the row is filed under: its `subject_name` may be
            # the line's own words for it ("Prushka's condition").
            served = context.understood_for(store, row["entity"], question, episodes)
            found = any(
                line["page"] == row["doc_title"] and any(
                    h["predicate"] == row["predicate"] and h["subject"] == row["subject_name"]
                    for h in line["happens"]
                )
                for line in served.get("claims", [])
            )
            counts["claims"][0] += found
            counts["claims"][1] += 1
            if not found:
                missed.append({"layer": "claims", **dict(row)})
    for layer, (have, of) in counts.items():
        print(f"{layer}: {have} of {of} rows served when asked about ({have / max(1, of):.1%})")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in missed), encoding="utf-8")
    return 0 if not missed else 2


if __name__ == "__main__":
    raise SystemExit(main())
