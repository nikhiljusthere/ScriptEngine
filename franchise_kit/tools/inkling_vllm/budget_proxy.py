#!/usr/bin/env python3
"""Pass-through proxy in front of the Inkling vLLM server: caps how long the model may think, on every request.

Why: Inkling 2 Mini has no thinking-off switch (`reasoning_effort` only writes a number into the prompt) and on
"who is this statement's subject" it spent 1,140 tokens a request at effort low, 1,317 at "none" (Qwen 3.8: 424),
and 99 of 470 ran out of answer budget. vLLM's per-request `thinking_token_budget` closes the thinking after N
tokens and lets the model answer. Measured 2026-11-25 on 470 worked-out-name questions with known answers:
no cap 445 s, budget 300 57 s (accuracy up), budget 150 36 s (more wrong guesses). On the playbook's passes
(RESULTS.md) 1000 beat 300 on events (recall .64 -> .75), claims and relationships, so 1000 is the default.

Listens on :18080 (where every pass already points: reasoning_low_proxy.py's port) and forwards to :18081.
  POST /v1/chat/completions -> body["thinking_token_budget"] = BUDGET unless the request names its own;
                               body["reasoning_effort"] = "low" unless the request names its own.
                               `reasoning_effort: "none"` means NO thinking, as it does on Qwen: the prompt is
                               ended on the opening of an answer turn (an empty assistant message that vLLM
                               continues), because Inkling's own "none" only writes a 0 into the prompt and it
                               thinks anyway. events-verify answers in four tokens: without this every one of
                               600 rows came back unanswered.
Everything else is forwarded untouched, streaming included.
Run: python3 budget_proxy.py [listen_port=18080] [upstream_port=18081] ; BUDGET=1000 (env) sets the cap.
"""
import http.client, json, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LISTEN = int(sys.argv[1]) if len(sys.argv) > 1 else 18080
UP = int(sys.argv[2]) if len(sys.argv) > 2 else 18081
BUDGET = int(os.environ.get("BUDGET", "1000"))
END_MESSAGE = 200010  # <|end_message|> in the Inkling 2 Mini tokenizer (eos is 200006)
HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers", "transfer-encoding", "upgrade", "content-length", "host"}


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"  # close-delimited bodies: simplest way to stream SSE through unchanged

    def log_message(self, *a): pass

    def _forward(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        if self.command == "POST" and body and self.path.split("?")[0] == "/v1/chat/completions":
            try:
                d = json.loads(body)
                d.setdefault("reasoning_effort", "low")
                msgs = d.get("messages") or []
                if d["reasoning_effort"] == "none" and msgs and msgs[-1].get("role") != "assistant":
                    d["messages"] = msgs + [{"role": "assistant", "content": ""}]
                    d["add_generation_prompt"] = False
                    d["continue_final_message"] = True
                    d["chat_template_kwargs"] = {**(d.get("chat_template_kwargs") or {}), "reasoning_effort": "none", "continue_final_message": True}
                    # The answer turn ends at <|end_message|> (200010), which this checkpoint does not count as
                    # end of sequence: after "yes" it opens a new model turn and thinks into it until max_tokens.
                    # The engine's client drops a reply that ends on max_tokens as truncated, so 519 of 1,388
                    # verify rows came back unanswered (2026-11-25), all of them "yes"/"no" plus that new turn.
                    d["stop_token_ids"] = sorted({*(d.get("stop_token_ids") or []), END_MESSAGE})
                    # And a one-word answer ends at its line: 7 of 200 wrote "no\nThe quote ..." (Qwen stops at
                    # "No"). Short budgets only: a JSON answer holds newlines.
                    if int(d.get("max_tokens") or 0) <= 16 and not d.get("stop"):
                        d["stop"] = ["\n"]
                else:
                    d.setdefault("thinking_token_budget", BUDGET)
                body = json.dumps(d).encode()
            except Exception:
                pass  # not JSON: forward as is
        hdrs = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        hdrs["Content-Length"] = str(len(body))
        try:
            c = http.client.HTTPConnection("127.0.0.1", UP, timeout=900)
            c.request(self.command, self.path, body, hdrs)
            r = c.getresponse()
        except Exception as e:
            self.send_response(502); self.end_headers(); self.wfile.write(f"upstream error: {e}".encode()); return
        self.send_response(r.status)
        for k, v in r.getheaders():
            if k.lower() not in HOP: self.send_header(k, v)
        self.end_headers()
        try:
            while True:
                chunk = r.read1(65536) if hasattr(r, "read1") else r.read(65536)
                if not chunk: break
                self.wfile.write(chunk); self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            c.close()

    do_GET = do_POST = do_PUT = do_DELETE = do_OPTIONS = do_PATCH = do_HEAD = _forward


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", LISTEN), H).serve_forever()
