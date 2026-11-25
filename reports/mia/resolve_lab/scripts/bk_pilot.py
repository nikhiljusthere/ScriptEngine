"""Plain vs --by-kind claims extraction on the same requests: the asks whose lines hold the reader-ruled
pointing-word cases. Each arm runs on its own copy of the store. Usage: bk_pilot.py ROOT plain|kinds"""
import json, glob, sys, collections, os
from scriptengine.config import series_paths
from scriptengine.stores.facts import FactStore
from scriptengine.ingest import claims, line_kinds
from scriptengine.index.chunker import sentence_content_hash
R = "/mnt/PROJECTS/ScriptEngine-offload/mia_reader_receipts_2026-11-24/worked"
index = json.load(open(R + "/index.json"))
want = {tuple(json.loads(h["key"])[:2]) for h in index.values()}
paths = series_paths("mia")
real_plan = claims.plan
with FactStore(paths.facts_db) as st:
    asks, scope = real_plan(st)
chosen = [a for a in asks if any((a.unit.doc_title, sentence_content_hash(a.unit.sentences[p - 1])) in want for p in a.wanted)]
chosen = chosen[:int(os.environ.get("ASKS", "160"))]
notes = collections.Counter()
for a in chosen:
    ks = set()
    for p in a.wanted: ks.update(line_kinds.kinds_of(a.unit.sentences[p - 1]))
    files = [line_kinds.RULE_FILE[k] for k in ks if k in line_kinds.RULE_FILE]
    notes[len(set(files))] += 1
print("asks", len(chosen), "of", len(asks), "rule files per request", dict(sorted(notes.items())), flush=True)
claims.plan = lambda store: (chosen, scope)
rep = claims.extract_series(paths, refresh=True, workers=8, by_kind=(sys.argv[2] == "kinds"))
print(json.dumps(rep), flush=True)
json.dump([[a.unit.doc_title, [sentence_content_hash(a.unit.sentences[p - 1]) for p in a.wanted]] for a in chosen], open(sys.argv[1] + "/asked.json", "w"))
