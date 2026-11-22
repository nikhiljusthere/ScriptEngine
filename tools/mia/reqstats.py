"""Summarise a slice of the ninfer request log: effort, tokens, prefix reuse, timings, throughput."""
import json, sys, collections, statistics as st
start = int(sys.argv[1]); end = int(sys.argv[2]) if len(sys.argv) > 2 else None
rows = []
with open('/home/goblin/ninfer-work/logs/requests.jsonl') as f:
    for i, line in enumerate(f):
        if i < start: continue
        if end is not None and i >= end: break
        try: rows.append(json.loads(line))
        except Exception: pass
ev = collections.Counter(r.get('event') for r in rows)
done = [r for r in rows if r.get('event') == 'request_done']
starts = [r for r in rows if r.get('event') == 'request_start']
print('events:', dict(ev))
eff = collections.Counter(str(r['request'].get('requested_reasoning_effort')) + '/think=' + str(r['request'].get('enable_thinking')) + '/budget=' + str(r['request'].get('thinking_budget')) for r in starts)
print('effort seen on request_start:', dict(eff))
if not done: sys.exit()
def q(xs, p): xs = sorted(xs); return xs[min(len(xs)-1, int(len(xs)*p))]
pt = [r['result']['prompt_tokens'] for r in done]; ct = [r['result']['completion_tokens'] for r in done]
hit = [r['result'].get('prefix_cache_hit_tokens', 0) for r in done]; pre = [r['result'].get('computed_prefill_tokens', 0) for r in done]
tot = [r['timings_seconds']['total'] for r in done]; dec = [r['timings_seconds']['decode'] for r in done]
fin = collections.Counter(r['result']['finish_reason'] for r in done)
rt = [r['result'].get('reasoning_tokens') for r in done if r['result'].get('reasoning_tokens') is not None]
print(f'requests {len(done)}  finish {dict(fin)}')
print(f'prompt tokens  mean {st.mean(pt):.0f}  p50 {q(pt,.5)}  p95 {q(pt,.95)}  max {max(pt)}   sum {sum(pt)}')
print(f'completion     mean {st.mean(ct):.0f}  p50 {q(ct,.5)}  p95 {q(ct,.95)}  max {max(ct)}   sum {sum(ct)}')
if rt: print(f'reasoning tok  mean {st.mean(rt):.0f} p95 {q(rt,.95)}')
print(f'prefix cache hit tokens: sum {sum(hit)} ({100*sum(hit)/max(1,sum(pt)):.1f}% of prompt); computed prefill sum {sum(pre)}')
print('prefix paths', dict(collections.Counter(r['result'].get('prefix_reuse_path') for r in done)))
print(f'latency total  mean {st.mean(tot):.2f}s p50 {q(tot,.5):.2f} p95 {q(tot,.95):.2f} max {max(tot):.2f};  decode mean {st.mean(dec):.2f}s')
t0 = min(r['timestamp_unix_ms'] for r in starts); t1 = max(r['timestamp_unix_ms'] for r in done)
wall = (t1 - t0) / 1000
print(f'wall {wall:.1f}s  -> {len(done)/wall:.2f} req/s, {sum(ct)/wall:.0f} completion tok/s, {sum(pre)/wall:.0f} prefill tok/s')
thr = [r for r in rows if r.get('event') == 'throughput']
busy = [r for r in thr if r['scheduler']['running'] > 0]
if busy:
    print(f"throughput samples {len(busy)}: decode tok/s mean {st.mean(r['throughput_tokens_per_second']['decode'] for r in busy):.0f} max {max(r['throughput_tokens_per_second']['decode'] for r in busy):.0f}; running mean {st.mean(r['scheduler']['running'] for r in busy):.1f}; waiting mean {st.mean(r['scheduler']['waiting'] for r in busy):.1f}; batch mean {st.mean(r['decode_batch']['average_size'] for r in busy):.1f}")
sp = [r['speculative'] for r in done if r.get('speculative')]
if sp: print(f"MTP: accepted {sum(s['accepted_tokens'] for s in sp)}/{sum(s['drafted_tokens'] for s in sp)} drafted ({100*sum(s['accepted_tokens'] for s in sp)/max(1,sum(s['drafted_tokens'] for s in sp)):.0f}%), tokens/round {sum(ct)/max(1,sum(s['rounds'] for s in sp)):.2f}")
