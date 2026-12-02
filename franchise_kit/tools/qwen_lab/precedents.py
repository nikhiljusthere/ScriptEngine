"""Round 2, test 4: the stronger reader's rulings closest to a request's rows, as worked cases in that request.

The pool is the working wiki's Opus-read audits only (POOL below), never a held-back wiki. Closeness is TF-IDF
cosine over the row and its line, within the same layer. A request gets, for its rows together, the K closest
rulings, half of them rows the reader marked wrong and half right, so the cases do not lean the reader toward
"wrong". Used by `audit_lab.py --variant knn`.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

POOL = [("kn8", "first-audit"), ("kn8", "final-audit")]
K = 6
WORD = re.compile(r"[a-z0-9']+")


def _tokens(text: str) -> list[str]:
    return WORD.findall(text.lower())


@lru_cache(maxsize=None)
def _pool(series_root: str, layer: str) -> tuple[list[dict], list[Counter], dict[str, float]]:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import qwen_audit as tool

    cases, seen = [], set()
    for series, folder in POOL:
        base = Path(series_root) / series / "packets" / folder
        manifest = json.loads((base / "manifest.json").read_text())
        for packet in manifest.get(layer, []):
            verdicts = {r["id"]: r for r in json.loads((base / f"{packet}.out.json").read_text())["rows"]}
            for head, lines in tool.blocks((base / f"{packet}.md").read_text()):
                passage = {int(m.group(1)): m.group(2) for m in re.finditer(r"^(\d+)\. (.*)$", head, flags=re.M)}
                for line in lines:
                    m = re.match(r"^\[([A-Z]{2}\d+)\] \(line (\d+)\): (.*)$", line)
                    if not m or m.group(1) not in verdicts:
                        continue
                    v = verdicts[m.group(1)]
                    if v["verdict"] not in ("right", "wrong"):
                        continue
                    text = passage.get(int(m.group(2)), "")
                    if (text, m.group(3)) in seen:
                        continue
                    seen.add((text, m.group(3)))
                    cases.append({"line": text, "row": m.group(3), "verdict": v["verdict"], "note": v.get("note", "")})
    bags = [Counter(_tokens(c["line"] + " " + c["row"])) for c in cases]
    df = Counter(t for b in bags for t in b)
    idf = {t: math.log((1 + len(bags)) / (1 + n)) + 1 for t, n in df.items()}
    return cases, bags, idf


def _cos(a: Counter, b: Counter, idf: dict[str, float]) -> float:
    dot = sum(a[t] * b[t] * idf.get(t, 1.0) ** 2 for t in a if t in b)
    na = math.sqrt(sum((v * idf.get(t, 1.0)) ** 2 for t, v in a.items()))
    nb = math.sqrt(sum((v * idf.get(t, 1.0)) ** 2 for t, v in b.items()))
    return dot / (na * nb) if na and nb else 0.0


def text_for(series_root: str, layer: str, head: str, lines: list[str], k: int = K) -> str:
    cases, bags, idf = _pool(series_root, layer)
    if not cases:
        return ""
    query = Counter(_tokens(head + " " + " ".join(lines)))
    ranked = sorted(range(len(cases)), key=lambda i: -_cos(query, bags[i], idf))
    pick = ([i for i in ranked if cases[i]["verdict"] == "wrong"][: k // 2]
            + [i for i in ranked if cases[i]["verdict"] == "right"][: k - k // 2])
    shown = "\n".join(f'- line: "{cases[i]["line"]}"\n  row: {cases[i]["row"]}\n  ruling: {cases[i]["verdict"]}'
                      + (f' ({cases[i]["note"]})' if cases[i]["note"] else "") for i in pick)
    return ("\n\nRulings a careful reader gave on similar rows of another wiki, to show how the rule is applied "
            "(each was read in its whole passage; they are examples, not facts about this wiki):\n" + shown)
