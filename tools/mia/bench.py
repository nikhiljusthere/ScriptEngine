"""Replay a set of extraction requests against the server at a fixed in-flight count."""
import hashlib, json, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
import httpx
path, inflight, tag = sys.argv[1], int(sys.argv[2]), sys.argv[3]
extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {"reasoning_effort": "low"}
url = 'http://127.0.0.1:18081/v1/chat/completions'
data = json.load(open(path)); system = data['system']; rows = data['rows']
client = httpx.Client(timeout=900, limits=httpx.Limits(max_connections=inflight + 4))
def call(row):
    body = {"model": "qwen3.8-27b-ninfer", "temperature": 0.0, "max_tokens": 8192, "stream": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": row['user']}]}
    body.update(extra)
    t = time.time()
    try:
        r = client.post(url, json=body); r.raise_for_status(); j = r.json()
        c = j['choices'][0]
        return {'id': row['id'], 'ok': True, 'dt': time.time() - t, 'content': c['message'].get('content') or '', 'finish': c.get('finish_reason'),
                'ct': j.get('usage', {}).get('completion_tokens', 0), 'pt': j.get('usage', {}).get('prompt_tokens', 0)}
    except Exception as e:
        return {'id': row['id'], 'ok': False, 'dt': time.time() - t, 'err': str(e)[:160]}
t0 = time.time()
with ThreadPoolExecutor(max_workers=inflight) as pool:
    out = list(pool.map(call, rows))
wall = time.time() - t0
ok = [o for o in out if o['ok']]
def events(o):
    try: return len(json.loads(o['content'][o['content'].index('{'):o['content'].rindex('}') + 1]).get('events', []))
    except Exception: return -1
ev = [events(o) for o in ok]
print(json.dumps({'tag': tag, 'inflight': inflight, 'n': len(rows), 'ok': len(ok), 'errors': len(out) - len(ok), 'wall_s': round(wall, 1),
                  'windows_per_s': round(len(ok) / wall, 2), 'completion_tok_per_s': round(sum(o['ct'] for o in ok) / wall),
                  'completion_tokens': sum(o['ct'] for o in ok), 'p95_latency_s': round(sorted(o['dt'] for o in ok)[int(len(ok) * .95)], 1) if ok else None,
                  'length_finish': sum(1 for o in ok if o['finish'] == 'length'), 'empty_content': sum(1 for o in ok if not o['content'].strip()),
                  'unparseable': sum(1 for e in ev if e < 0), 'events': sum(e for e in ev if e > 0), 'windows_with_events': sum(1 for e in ev if e > 0),
                  'err_sample': [o['err'] for o in out if not o['ok']][:2]}))
json.dump(out, open(f"{path.rsplit('/', 1)[0]}/bench_out_{tag}.json", 'w'))
