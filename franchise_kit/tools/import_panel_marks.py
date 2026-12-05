"""The owner's Panel Marker marks as the engine's owner panels (`manga/owner_pages/<volume>/p<page>.json`).

Usage: import_panel_marks.py --series ID --marks DIR [--upto N] [--dry]

DIR is a Panel Marker marks folder (Shorts Mania `analysis/panel_marks_<series>`): `_pages.json`, `_config.json`,
`_seen.json`, a hand file `<page key>.json` for every page the owner edited, and `_auto_v2/<page key>.json`, the
detector's panels he looked at and left as they were. A page counts as marked when he has seen it (it is in
`_seen.json`) or saved a hand file for it; its panels are the hand file's when there is one, else the detector's.

Order. A hand file's panels are numbered by the owner (the marker's 1-9, [ ], O keys) and kept in that order. The
detector's are already in reading order (`qwen_snap.order`: right to left, top to bottom). The engine reads panel n
as the n-th in reading order, and the flow pass reads panel n+1 as what follows panel n, so this order matters.

Each page is matched to the engine's page index by its image file, never by its name. Written for Parasyte
(2026-12-06, pages 0-206 marked); nothing here names a series.
"""
import argparse
import json
import os
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--series", required=True)
ap.add_argument("--marks", required=True)
ap.add_argument("--main", default=os.environ.get("SCRIPTENGINE_MAIN", "/home/goblin/ScriptEngine"),
                help="the checkout whose series/ holds the stores")
ap.add_argument("--upto", type=int, default=0, help="only marker pages up to this position in its list (0 = all seen)")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

M = Path(a.marks)
store = Path(a.main) / "series" / a.series / "manga"
index = json.loads((store / "pages.json").read_text(encoding="utf-8"))
root = Path(index["root"]).resolve()
by_file = {(root / p["file"]).resolve(): p for p in index["pages"]}
marker_root = Path(json.loads((M / "_config.json").read_text())["manga"]).resolve()
marker_pages = json.loads((M / "_pages.json").read_text())
seen = set(json.loads((M / "_seen.json").read_text())) if (M / "_seen.json").exists() else set()


def fractions(points, width, height):
    return [[round(min(1.0, max(0.0, x / width)), 5), round(min(1.0, max(0.0, y / height)), 5)] for x, y in points]


report = {"pages": 0, "hand": 0, "detector": 0, "panels": 0, "polygons": 0, "unmatched": [], "empty": []}
for position, mp in enumerate(marker_pages):
    if a.upto and position > a.upto:
        break
    key = mp["page"][:-4]
    hand_file = M / f"{key}.json"
    if mp["page"] not in seen and not hand_file.exists():
        continue
    image = (marker_root / mp["img"][len("_src/"):]).resolve() if mp["img"].startswith("_src/") else None
    page = by_file.get(image)
    if page is None:
        report["unmatched"].append(key)
        continue
    width, height = mp["size"]
    if hand_file.exists():
        shapes = sorted(json.loads(hand_file.read_text()).get("shapes") or [], key=lambda s: s.get("id", 0))
        outlines = [s["points"] for s in shapes]
        source = "hand"
    else:
        auto = M / "_auto_v2" / f"{key}.json"
        outlines = json.loads(auto.read_text()).get("polys") or [] if auto.exists() else []
        source = "detector"
    panels = []
    for outline in outlines:
        if len(outline) < 3:
            continue
        poly = fractions(outline, width, height)
        xs, ys = [x for x, _ in poly], [y for _, y in poly]
        rect = len(outline) == 4 and len({x for x, _ in outline}) == 2 and len({y for _, y in outline}) == 2
        panels.append({"n": len(panels) + 1, "box": [min(xs), min(ys), max(xs), max(ys)],
                       **({} if rect else {"poly": poly})})
        report["polygons"] += not rect
    if not panels:
        report["empty"].append(key)
        continue
    report["pages"] += 1
    report[source] += 1
    report["panels"] += len(panels)
    target = store / "owner_pages" / page["volume"] / f"p{page['page']:03d}.json"
    if not a.dry:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"from": f"panel marker {source}: {key}", "panels": panels}, indent=0),
                          encoding="utf-8")
print(json.dumps(report))
sys.exit(0 if not report["unmatched"] else 1)
