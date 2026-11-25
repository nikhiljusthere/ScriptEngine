"""One-minute check that the Inkling server answers the way the engine reads it: usage: smoke_test.py [port] [model]
A JSON answer arrives in `content` (thinking stays in `reasoning_content`), `reasoning_effort` is accepted, and a
batch of 32 at once finishes with no failures."""
import json, sys, time, urllib.request, concurrent.futures as cf
port = sys.argv[1] if len(sys.argv) > 1 else "18081"; model = sys.argv[2] if len(sys.argv) > 2 else "inkling"
def ask(i):
    body = {"model": model, "temperature": 0, "max_tokens": 600, "reasoning_effort": "low",
            "messages": [{"role": "user", "content": f'Is {i + 2} a prime number? Answer only as JSON {{"prime": true|false}}.'}]}
    r = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    m = json.load(urllib.request.urlopen(r, timeout=300))["choices"][0]["message"]
    return json.loads(m["content"])["prime"], i + 2
t = time.time()
with cf.ThreadPoolExecutor(32) as ex: out = list(ex.map(ask, range(64)))
primes = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67}
wrong = [n for p, n in out if p != (n in primes)]
print(f"64 requests, 32 at once, {time.time() - t:.1f}s, {len(wrong)} wrong {wrong}")
sys.exit(1 if wrong else 0)
