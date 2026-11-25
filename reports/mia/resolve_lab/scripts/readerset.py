"""Each line's full set of reader names, per (page, line hash, predicate, side): the worked-out receipts' final names
(the reader's `to` where it corrected, the stored name where it kept) plus the ledger's `add` rows on the same line."""
import json, glob, re, collections
from scriptengine.index.chunker import sentence_content_hash
R = "/mnt/PROJECTS/ScriptEngine-offload/mia_reader_receipts_2026-11-24/worked"
def build(canon, ledger_path):
    index = json.load(open(R + "/index.json")); verdict = {}
    for f in glob.glob(R + "/*.out.json"):
        for r in json.load(open(f))["rows"]: verdict[r["id"]] = r
    sets = collections.defaultdict(set)
    for rid, held in index.items():
        v = verdict.get(rid)
        if not v or v["verdict"] == "remove": continue
        page, h, subj, pred, obj = json.loads(held["key"]); to = v.get("to") or {}
        for side, name in (("subject", subj), ("object", obj)):
            final = to.get(side, name) if v["verdict"] == "correct" else name
            if final: sets[(page, h, pred, side)].add(canon(final).lower())
    for l in open(ledger_path):
        r = json.loads(l)
        if r.get("layer") != "claims" or r.get("verdict") != "add" or not r.get("line"): continue
        line = r["line"]
        for t in {line, re.sub(r"\(Chapter[^)]*\)", "", line).strip()}:
            h = sentence_content_hash(t)
            for side in ("subject", "object"):
                if r.get(side): sets[(r["page"], h, r.get("predicate"), side)].add(canon(r[side]).lower())
    # the names already on the line: every stored claim on that line with that predicate (the known-answer store
    # holds the readers' corrected rows), so a name copied from the line counts as the reader's too
    import sqlite3, os
    db = os.environ.get("READERSET_DB")
    if db:
        for page, h, pred, s, o in sqlite3.connect(db).execute("select doc_title, content_hash, predicate, subject_name, object_name from claims"):
            if s: sets[(page, h, pred, "subject")].add(canon(s).lower())
            if o: sets[(page, h, pred, "object")].add(canon(o).lower())
    return index, verdict, sets
