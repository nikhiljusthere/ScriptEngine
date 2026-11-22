"""Write every events window of the series as a ready chat request, and a stratified 600-window sample."""
import json, random, sys
from scriptengine.config import series_paths
from scriptengine.stores.facts import FactStore
from scriptengine.ingest import events as ev
from scriptengine.ingest.windows import build_windows, CURRENT_GEN
S = sys.argv[1]
with FactStore(series_paths('mia').facts_db) as store:
    store.ensure_events()
    pages, by_page = ev.scope_plan(store, 'all')
    axis = ev._store_axis_ranks(store)
    system = ev.system_prompt(ev.eventive_verbs(store))
    rows = []
    for page in pages:
        for p in ev.build_passages(store, page, by_page[page], 'all', axis.get(page)):
            text = (p['text'] or '').strip()
            if not text: continue
            label = (p['title'] or p['passage'] or 'lead').strip()
            for w in build_windows(page, label, text, gen=CURRENT_GEN):
                rows.append({'id': w.id, 'page': page, 'section': (p['title'] or '').strip(), 'chars': len(w.text),
                             'user': ev._TEMPLATE.format(series='mia', page=page, section=(p['title'] or '').strip(), passage=w.text)})
json.dump({'system': system, 'rows': rows}, open(f'{S}/bench_all.json', 'w'))
random.seed(7)
rows_sorted = sorted(rows, key=lambda r: r['chars'])
step = len(rows_sorted) / 600
sample = [rows_sorted[int(i * step)] for i in range(600)]
random.shuffle(sample)
json.dump({'system': system, 'rows': sample}, open(f'{S}/bench_600.json', 'w'))
print(len(rows), 'windows;', 'sample chars mean', sum(r['chars'] for r in sample) / 600, 'all mean', sum(r['chars'] for r in rows) / len(rows))
