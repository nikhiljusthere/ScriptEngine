"""Vision benchmark: the anime first-pass "describe shots" request, replayed
against any OpenAI-compatible vision server and scored against the mia store.

Requests are rebuilt with the engine's own functions (anime_scenes.cast_for,
synopsis_for, adapted_for, portraits, cast_sheet, sheet_images, prompt_for,
credit_kind, SYSTEM, parse_answer, settle). Read-only on the series: the cast
reference sheet is read from anime/cast/<ep>.jpg if present, else rebuilt into
the scratch dir.

Truth:
- final cast  = anime_scenes.described_shots(paths, ep, corrected=True) characters
  (first pass + reconcile corrections) -- itself Qwen-27B-built.
- settled speaker = anime_check.speaker_standing(votes) in
  {"words and a look", "looks, words silent"}.

Usage:
  python vision_bench.py --dry-run
  python vision_bench.py --url http://127.0.0.1:18080/v1 --model qwen --out run.jsonl [--limit 3]
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path("/home/goblin/ScriptEngine/.claude/worktrees/flawless-dataset-step-3-91beac")
sys.path.insert(0, str(REPO))

from scriptengine import anime_check, anime_scenes as A  # noqa: E402
from scriptengine.config import series_paths  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402

SCRATCH = Path(__file__).resolve().parent
SETTLED_KINDS = {"words and a look", "looks, words silent"}


def build(series: str, episode: str):
    paths = series_paths(series)
    doc = next(d for d in A._documents(paths, episode))
    key = doc["episode"]
    shots_all = json.loads(A.anime_dir(paths, "shots", f"{key}.json").read_text())["shots"]
    by_number = {s["shot"]: s for s in shots_all}
    sheets = json.loads(A.anime_dir(paths, "sheets", key, "index.json").read_text())
    page = doc.get("page") or ""
    with FactStore(paths.facts_db) as store:
        cast = A.cast_for(store, page)
        synopsis, adapted = A.synopsis_for(store, page), A.adapted_for(store, page)
    reference = A.anime_dir(paths, "cast", f"{key}.jpg")
    if not reference.exists():  # never write into series/
        reference = A.cast_sheet(cast, A.portraits(paths), SCRATCH / "cast" / f"{key}.jpg")
    chapters = doc.get("chapters") or []
    jobs = []
    for sheet in sheets:
        shots = [by_number[n] for n in sheet["shots"]]
        if all(A.credit_kind(chapters, s["t0"], s["t1"]) for s in shots):
            continue  # the engine never sends all-credit sheets
        text, line_indexes = A.prompt_for(paths.name, doc, shots, cast, synopsis, adapted)
        content = ([{"type": "text", "text": "Reference portraits of the cast:"},
                    {"type": "image_url", "image_url": {"url": A.image_data_uri(reference)}}]
                   if reference else []) + A.sheet_images(paths, key, sheet) + [{"type": "text", "text": text}]
        jobs.append({"sheet": sheet["sheet"], "shots": shots, "line_indexes": line_indexes,
                     "messages": [{"role": "system", "content": A.SYSTEM}, {"role": "user", "content": content}]})
    final = {s["shot"]: s for s in A.described_shots(paths, key, corrected=True)}
    votes = anime_check.speaker_votes(paths, doc)
    settled = {}
    for idx, v in votes.items():
        kind, name = anime_check.speaker_standing(v)
        if kind in SETTLED_KINDS and name:
            settled[idx] = name
    return paths, doc, cast, jobs, final, settled


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", default="mia")
    ap.add_argument("--episode", default="S1E02")
    ap.add_argument("--url", default="http://127.0.0.1:18080/v1")
    ap.add_argument("--model", default="")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0, help="sheets (requests)")
    ap.add_argument("--timeout", type=float, default=900)
    ap.add_argument("--out", default=str(SCRATCH / "vision_bench_out.jsonl"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    paths, doc, cast, jobs, final, settled = build(a.series, a.episode)
    if a.limit:
        jobs = jobs[: a.limit]
    n_shots = sum(len(j["shots"]) for j in jobs)
    if a.dry_run:
        imgs = [sum(1 for p in j["messages"][1]["content"] if p["type"] == "image_url") for j in jobs]
        sizes = [len(base64.b64decode(p["image_url"]["url"].split(",", 1)[1]))
                 for j in jobs for p in j["messages"][1]["content"] if p["type"] == "image_url"]
        lines = sum(len(j["line_indexes"]) for j in jobs)
        shot_ids = {s["shot"] for j in jobs for s in j["shots"]}
        print(f"episode {doc['episode']} page={doc.get('page')} cast={len(cast)}")
        print(f"requests={len(jobs)} shots={n_shots} with_final_cast_record={len(shot_ids & set(final))}")
        print(f"images/request min={min(imgs)} max={max(imgs)} total={sum(imgs)}; "
              f"bytes/image min={min(sizes)} max={max(sizes)} mean={sum(sizes)//len(sizes)}")
        in_win = {str(i) for j in jobs for i in j["line_indexes"]}
        print(f"spoken lines in prompts={lines}; settled speakers among them={len(in_win & set(settled))}")
        print(f"prompt_version={A.PROMPT_VERSION}")
        print("--- first prompt text head ---")
        print(jobs[0]["messages"][1]["content"][-1]["text"][:1200])
        return

    import httpx
    client = httpx.Client(timeout=a.timeout)
    base = a.url.rstrip("/")
    lock = threading.Lock()
    out = open(a.out, "w", encoding="utf-8")

    def one(job):
        body = {"model": a.model, "temperature": 0.0, "max_tokens": 4096, "stream": False,
                "reasoning_effort": a.effort, "messages": job["messages"]}
        rec = {"sheet": job["sheet"], "tries": 0, "error": "", "completion_tokens": 0}
        t = time.time()
        for budget in (4096, 8192, 8192):  # engine's retry ladder
            body["max_tokens"] = budget
            rec["tries"] += 1
            try:
                r = client.post(f"{base}/chat/completions", json=body)
                r.raise_for_status()
                js = r.json()
                answer = js["choices"][0]["message"].get("content") or ""
                rec["completion_tokens"] += (js.get("usage") or {}).get("completion_tokens", 0) or 0
            except Exception as e:  # noqa: BLE001
                rec["error"] = str(e)[:300]
                continue
            s = A.settle(A.parse_answer(answer), job["shots"], cast, job["line_indexes"])
            rec.update(raw=answer, settled=s)
            if s["shots"]:
                rec["error"] = ""
                break
            rec["error"] = "no shots in the answer"
        rec["seconds"] = round(time.time() - t, 1)
        with lock:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out.flush()
        print(f"sheet {job['sheet']} {rec['seconds']}s tok={rec['completion_tokens']} {rec['error'] or 'ok'}", flush=True)
        return job, rec

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as pool:
        results = list(pool.map(one, jobs))
    wall = time.time() - t0
    out.close()

    exact = scored = tp = fp = fn = 0
    missing = failed = tokens = 0
    sp_total = sp_named = sp_right = 0
    said_n = said_in_cast = 0
    for job, rec in results:
        tokens += rec["completion_tokens"]
        s = rec.get("settled")
        if not s or not s["shots"]:
            failed += 1
            missing += len(job["shots"])
            continue
        got = {d["shot"]: set(d["characters"]) for d in s["shots"]}
        missing += len(s["missing"])
        for shot in job["shots"]:
            n = shot["shot"]
            if n not in final:
                continue
            truth = set(final[n].get("characters") or [])
            pred = got.get(n, set())
            scored += 1
            exact += pred == truth
            tp += len(pred & truth); fp += len(pred - truth); fn += len(truth - pred)
        for idx in job["line_indexes"]:
            said = s["speakers"].get(str(idx))
            if said and said != "Narrator":
                n = A.shot_at(job["shots"], doc["lines"][idx]["t0"])
                said_n += 1
                said_in_cast += said in set((final.get(n) or {}).get("characters") or [])
            want = settled.get(str(idx))
            if not want:
                continue
            sp_total += 1
            said = s["speakers"].get(str(idx))
            sp_named += bool(said)
            sp_right += said == want
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    print(json.dumps({
        "model": a.model, "url": a.url, "effort": a.effort, "episode": doc["episode"],
        "requests": len(jobs), "shots": n_shots, "shots_scored": scored,
        "cast_exact": round(exact / scored, 4) if scored else None,
        "name_precision": round(p, 4), "name_recall": round(r, 4),
        "name_f1": round(2 * p * r / (p + r), 4) if p + r else 0.0,
        "speaker_in_final_cast": round(said_in_cast / said_n, 4) if said_n else None,
        "settled_lines": sp_total, "speaker_named": sp_named,
        "speaker_agree_settled": round(sp_right / sp_total, 4) if sp_total else None,
        "parse_failed_requests": failed, "shots_missing": missing,
        "wall_seconds": round(wall, 1), "completion_tokens": tokens,
        "out": a.out,
    }, indent=1))


if __name__ == "__main__":
    main()
