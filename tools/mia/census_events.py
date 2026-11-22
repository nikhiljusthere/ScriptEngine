"""Count what `events-extract --scope all` would send to the model, and what it would not."""
import collections, json, sys
from scriptengine.config import series_paths
from scriptengine.stores.facts import FactStore
from scriptengine.ingest import events as ev
from scriptengine.ingest.windows import build_windows, CURRENT_GEN

series = sys.argv[1]
paths = series_paths(series)
with FactStore(paths.facts_db) as store:
    store.ensure_events()
    pages, by_page = ev.scope_plan(store, "all")
    axis = ev._store_axis_ranks(store)
    n_pass = collections.Counter(); n_win = 0; chars = 0; sizes = []
    read_sent = 0
    read_ids = set(); lead_pages = set()
    per_page_windows = {}
    for page in pages:
        passages = ev.build_passages(store, page, by_page[page], "all", axis.get(page))
        w_here = 0
        for p in passages:
            text = (p["text"] or "").strip()
            if not text:
                n_pass["empty"] += 1; continue
            n_pass[p["kind"]] += 1
            if p["kind"] == "section": read_ids.add(int(p["id"]))
            if p["kind"] == "lead": lead_pages.add(page)
            read_sent += len(ev.panel_sentences(text))
            label = (p["title"] or p["passage"] or "lead").strip()
            for w in build_windows(page, label, text, gen=CURRENT_GEN):
                n_win += 1; w_here += 1; chars += len(w.text); sizes.append(len(w.text))
        per_page_windows[page] = w_here
    # denominator: every panel sentence in every section and lead of every document
    all_sent = 0; unread = collections.Counter(); unread_sent = collections.Counter()
    for row in store.connection.execute("SELECT s.id, s.title, s.text FROM sections s"):
        n = len(ev.panel_sentences(row["text"]))
        all_sent += n
        if int(row["id"]) not in read_ids and n:
            unread[(row["title"] or "").strip()] += 1; unread_sent[(row["title"] or "").strip()] += n
    lead_all = 0; lead_unread = 0
    for row in store.connection.execute("SELECT title, lead FROM documents"):
        n = len(ev.panel_sentences(row["lead"]))
        lead_all += n
        if row["title"] not in lead_pages: lead_unread += n
    sizes.sort()
    out = {
        "pages_in_queue": len(pages), "documents": store.connection.execute("select count(*) from documents").fetchone()[0],
        "passages": dict(n_pass), "windows": n_win, "window_chars": chars,
        "window_chars_p50": sizes[len(sizes)//2] if sizes else 0, "window_chars_p95": sizes[int(len(sizes)*.95)] if sizes else 0, "window_chars_max": sizes[-1] if sizes else 0,
        "panel_sentences_sections": all_sent, "panel_sentences_leads": lead_all,
        "panel_sentences_in_read_passages": read_sent,
        "unread_section_sentences": sum(unread_sent.values()), "unread_lead_sentences": lead_unread,
        "unread_by_heading_top": unread_sent.most_common(25),
        "max_windows_page": sorted(per_page_windows.items(), key=lambda x: -x[1])[:8],
    }
    print(json.dumps(out, indent=1, ensure_ascii=False))
