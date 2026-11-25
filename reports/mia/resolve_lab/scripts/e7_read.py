import json, sys
src = open(sys.argv[1] + "/e7_score.py").read().split("old = json.load")[0]
sys.argv = [sys.argv[0], sys.argv[1], "", *sys.argv[2:]]
exec(src)
from scriptengine.ingest import reader as _r
from scriptengine.index.chunker import sentence_content_hash as _h
text = {}
for sid, doc in con.execute("select s.id, d.title from sections s join documents d on d.id = s.document_id"):
    f = _r.section_text(store, sid)
    for line in (_r._sentences(f[2]) if f else []): text[(doc, _h(line))] = line
want = set(sys.argv[4].split(","))
for o in json.load(open(sys.argv[3])):
    v, said = judge7(o)
    if v not in want: continue
    page, h, subj, pred, obj = json.loads(index[o["id"]]["key"])
    print(f"[{v} | {o['group'][0]}/{o['group'][1]}] {page}\n   line: {text.get((page, h), '')[:260]}\n   statement: {subj} | {pred} | {obj}   (asked: {o['side']})\n   reader: {o['truth']}   qwen: {o['is']} sure={o.get('sure')}\n   looks: {[(l.get('look'), l.get('title') or l.get('n') or l.get('chapter') or l.get('words'), l.get('section')) for l in o.get('looks') or []]}\n   from: {str(o.get('from'))[:220]}\n")
