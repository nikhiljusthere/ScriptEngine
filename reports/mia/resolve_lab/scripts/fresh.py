"""A fresh group sample for resolve v3: group ends outside the 284 reader-ruled ends, spread over pages; then
blind-read packets for them. Usage: fresh.py OUTDIR [N]"""
import json, sys, random, collections
from scriptengine.config import series_paths, load_overrides
from scriptengine.stores.facts import FactStore
from scriptengine.ingest import resolve, reader, line_kinds
out, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 40
used = {(r["stored"]) for r in json.load(open(sys.argv[3]))} if len(sys.argv) > 3 else set()
paths = series_paths("mia")
with FactStore(paths.facts_db) as store:
    ctx = resolve.Context(store, load_overrides(paths))
    pilot = {json.loads(r[0])[0] + "|" + json.loads(r[0])[1] for r in store.connection.execute(
        "select row_key from readings where layer = 'resolve_pilot'")}
    cands = [c for c in resolve.candidates(store)
             if line_kinds.end_kind(c.words) in ("group", "two_groups", "subset") and f"{c.page}|{c.content_hash}" not in pilot]
    by_page = collections.defaultdict(list)
    for c in cands: by_page[c.page].append(c)
    random.seed(1125); pages = list(by_page); random.shuffle(pages)
    take = []
    for p in pages:                      # one end per page, so no single chapter fills the sample
        if len(take) >= n: break
        take.append(random.choice(by_page[p]))
    print(len(cands), "group candidates outside the pilot;", len(take), "taken over", len(take), "pages", flush=True)
    items, chapters = [], {}
    for k, cs in enumerate(take, 1):
        title, crumb, text = reader.section_text(store, cs.section_id)
        line = ctx.line(cs); at = text.find(line[:60])
        card = ctx.card(cs)
        for ch in card.chapters:
            chapters.setdefault(ch, "\n\n".join(f"## {r[0]}\n{r[1]}" for r in store.connection.execute(
                "select s.breadcrumb, s.text from sections s join documents d on d.id=s.document_id where d.title=? order by s.ordinal", (ch,)))[:12000])
        items.append({"n": k, "key": cs.key, "page": cs.page, "section": crumb, "line": line,
                      "statement": f"{cs.subject or '___'} | {cs.predicate} | {cs.obj or '___'}", "blank_is": cs.side,
                      "words": cs.words, "chapter_pages": card.chapters,
                      "passage": text[max(0, at - 2500): at + 1500] if at >= 0 else text[:4000]})
    json.dump(items, open(f"{out}/items.json", "w"), ensure_ascii=False, indent=1)
    json.dump(chapters, open(f"{out}/chapters.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(resolve.ask(paths, cases=take, effort="low", layer="resolve_fresh")), flush=True)
with FactStore(paths.facts_db) as st:
    got = {r[0]: json.loads(r[1]) for r in st.connection.execute(
        "select row_key, to_json from readings where layer = 'resolve_fresh' and prompt_version = ?", (resolve.PROMPT_VERSION,))}
json.dump({it["n"]: (got.get(it["key"]) or {}).get("is") for it in items}, open(f"{out}/v3.json", "w"), ensure_ascii=False)
print("wrote", len(items))
