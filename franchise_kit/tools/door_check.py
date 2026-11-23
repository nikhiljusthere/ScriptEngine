"""The roster and narrative doors, each tested for what it is for.

    python franchise_kit/tools/door_check.py --series mia

A sentence sweep is the wrong test for these two doors: the roster door
answers "who are all the X", the narrative door "what happens, in order".
So, against a running API:

- **roster:** every roster the series declares (`rosters:` in
  overrides.yaml) is asked for by name; every page the wiki files in the
  roster's category has to come back as a member.
- **narrative:** every chapter page is asked for ("What happens in <title>?",
  the page given as the subject); the beats that come from that page have to
  follow the page's own order.

Exit 2 when a roster comes back short or a chapter comes back out of order.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scriptengine.config import load_overrides, series_paths  # noqa: E402
from scriptengine.eval.span_recall import decite, norm  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402


def ask(base: str, body: dict) -> dict:
    request = urllib.request.Request(
        f"{base}/context", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.loads(response.read())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--series", required=True)
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    paths = series_paths(args.series)
    report: dict = {"rosters": [], "chapters": []}
    with FactStore(paths.facts_db) as store:
        for roster in load_overrides(paths).get("rosters") or []:
            if not roster.get("category"):
                continue
            # The category's own page ("Delvers" in Delvers) is the roster's
            # subject, not one of its members.
            own = {roster["name"].lower(), roster["category"].lower()}
            filed = {
                row["title"] for row in store.documents_in_category(roster["category"], limit=2000)
                if row["title"].lower() not in own
            }
            bundle = ask(args.base, {
                "series": args.series, "query": f"List every {roster['name']}", "mode": "roster",
                "token_budget": 100000})
            got = {member.get("name") for member in bundle.get("members") or []}
            report["rosters"].append({
                "roster": roster["name"], "filed": len(filed), "returned": len(got & filed),
                "missing": sorted(filed - got)[:40], "available": bundle.get("members_available"),
            })
        chapters = store.connection.execute(
            "SELECT id, title FROM documents WHERE page_type = 'chapter' ORDER BY title").fetchall()
        for chapter in chapters:
            text = decite(norm(" ".join(
                row["text"] or "" for row in store.connection.execute(
                    "SELECT text FROM sections WHERE document_id = ? ORDER BY ordinal", (chapter["id"],)))))
            bundle = ask(args.base, {
                "series": args.series, "query": f"What happens in {chapter['title']}?", "mode": "narrative",
                "subject": chapter["title"], "token_budget": 20000})
            places = []
            for beat in bundle.get("beats") or []:
                if beat.get("doc_title") != chapter["title"]:
                    continue
                opening = decite(norm(beat.get("text") or ""))[:80]
                where = text.find(opening) if opening else -1
                if where >= 0:
                    places.append(where)
            report["chapters"].append({
                "chapter": chapter["title"], "beats": len(bundle.get("beats") or []), "own_beats": len(places),
                "in_order": places == sorted(places),
            })
    short = [r for r in report["rosters"] if r["returned"] < r["filed"]]
    none = [c for c in report["chapters"] if not c["own_beats"]]
    disorder = [c for c in report["chapters"] if c["own_beats"] and not c["in_order"]]
    members = sum(r["filed"] for r in report["rosters"])
    print(f"roster door: {len(report['rosters']) - len(short)} of {len(report['rosters'])} rosters whole; "
          f"{sum(r['returned'] for r in report['rosters'])} of {members} filed members returned")
    for r in short:
        print(f"  short: {r['roster']}: {r['returned']} of {r['filed']}; missing {r['missing'][:8]}")
    print(f"narrative door: {len(report['chapters']) - len(disorder) - len(none)} of {len(report['chapters'])} "
          f"chapters come back in the page's order; {len(none)} with no beat from their own page")
    for c in disorder[:10]:
        print(f"  out of order: {c['chapter']}")
    for c in none[:10]:
        print(f"  no own beat: {c['chapter']}")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 2 if short or disorder or none else 0


if __name__ == "__main__":
    raise SystemExit(main())
