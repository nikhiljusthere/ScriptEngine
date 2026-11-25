"""e7: the same who-is-this questions, but Qwen may look anything up in the wiki store before it answers.
Starts from arm F's evidence (passage + cards + other pages' tellings + anime cast + section names), then a loop:
each turn Qwen writes either one lookup or its answer. Lookups read the crawled wiki (facts.db) and the anime store.
Usage: e7_agent.py OUT CASES.json   (CASES: list of {"id","side"} to ask; EFFORT env, default low; MAXLOOK env, default 8)"""
import json, os, re, sys, time, sqlite3, httpx
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], sys.argv[1], "0", *sys.argv[2:]]
src = open(HERE + "/e6_context.py").read().split("t0 = time.time()")[0]
exec(compile(src, "e6_context.py", "exec"))
OUT = sys.argv[1]; want = {(w["id"], w["side"]) for w in json.load(open(sys.argv[3]))}
todo = [case for case in cases if (case["id"], case["side"]) in want]
EFFORT = os.environ.get("EFFORT", "low"); MAXLOOK = int(os.environ.get("MAXLOOK", "8"))
BASE = settings.llm_base_url.rstrip("/")

con = sqlite3.connect(f"file:{paths.facts_db}?mode=ro", uri=True, check_same_thread=False)
titles = {t.lower(): t for (t,) in con.execute("select title from documents")}
chapter_doc, episode_doc = {}, {}
for t, pt in con.execute("select title, page_type from documents where page_type in ('chapter', 'episode')"):
    m = re.search(r"(\d+)\s*$", t)
    if not m: continue
    if pt == "chapter": chapter_doc[("side story" in t.lower(), int(m.group(1)))] = t  # a side story restarts the numbers
    else:
        sm = re.search(r"Season (\d+)", t); episode_doc[(int(sm.group(1)) if sm else 1, int(m.group(1)))] = t
import threading
_lock = threading.Lock()
def node_of(name):
    """ledger._node on the lookups' own connection: the store's connection belongs to the main thread."""
    with _lock:
        row = con.execute("SELECT id, name FROM nodes WHERE name = ? COLLATE NOCASE AND is_resolved = 1", (name,)).fetchone() or con.execute(
            "SELECT n.id, n.name FROM aliases a JOIN nodes n ON n.id = a.node_id WHERE a.alias = ? COLLATE NOCASE AND n.is_resolved = 1", (name,)).fetchone()
    return (int(row[0]), row[1]) if row else None
def _title(name):
    name = str(name or "").strip()
    if name.lower() in titles: return titles[name.lower()]
    node = node_of(name)
    if node and node[1].lower() in titles: return titles[node[1].lower()]
    return None
def cut(s, n): s = re.sub(r"[ \t]+", " ", s or "").strip(); return s if len(s) <= n else s[:n] + " [...cut]"

def look_page(a):
    t = _title(a.get("title"))
    if not t: return f"No page titled {a.get('title')!r}. Try search."
    pt, lead = con.execute("select page_type, lead from documents where title = ?", (t,)).fetchone()
    secs = [b for (b,) in con.execute("select s.breadcrumb from sections s join documents d on d.id = s.document_id where d.title = ? and length(s.text) > 0 order by s.ordinal", (t,))]
    return f"Page {t} ({pt})\nLead: {cut(lead, 3000)}\nSections: " + "; ".join(secs)
def look_section(a):
    t = _title(a.get("title"))
    if not t: return f"No page titled {a.get('title')!r}. Try search."
    want_ = str(a.get("section") or "").lower()
    rows = con.execute("select s.breadcrumb, s.text from sections s join documents d on d.id = s.document_id where d.title = ? order by s.ordinal", (t,)).fetchall()
    hit = [r for r in rows if r[1] and (r[0].lower() == want_ or r[0].lower().startswith(want_ + " /"))] or [r for r in rows if r[1] and want_ and want_ in r[0].lower()]
    if not hit: return f"Page {t} has no section {a.get('section')!r}. Its sections: " + "; ".join(r[0] for r in rows if r[1])
    return cut("\n\n".join(f"[{t} / {b}]\n{x}" for b, x in hit), 12000)
def look_chapter(a):
    try: n = int(re.search(r"\d+", str(a.get("n"))).group(0))
    except Exception: return "Give the chapter number."  # noqa: BLE001
    side = str(a.get("side_story", "")).lower() in ("true", "1", "yes")
    t = chapter_doc.get((side, n))
    if not t: return f"No page for {'side story ' if side else ''}chapter {n}."
    other = chapter_doc.get((not side, n))
    rows = con.execute("select s.breadcrumb, s.text from sections s join documents d on d.id = s.document_id where d.title = ? and s.breadcrumb in ('Synopsis', 'Character Appearances') order by s.ordinal", (t,)).fetchall()
    note = f"\n(Not the same as {other}: ask with side_story {str(not side).lower()} for that one.)" if other else ""
    return f"[{t}]\n" + "\n".join(f"{b}: {cut(x, 12000 if b == 'Synopsis' else 1500)}" for b, x in rows) + note
def look_episode(a):
    try: n = int(re.search(r"\d+", str(a.get("n"))).group(0))
    except Exception: return "Give the episode number."  # noqa: BLE001
    try: season = int(re.search(r"\d+", str(a.get("season") or 1)).group(0))
    except Exception: season = 1  # noqa: BLE001
    t = episode_doc.get((season, n))
    if not t: return f"No page for season {season} episode {n}."
    rows = con.execute("select s.breadcrumb, s.text from sections s join documents d on d.id = s.document_id where d.title = ? and s.breadcrumb in ('Synopsis', 'Plot', 'Summary', 'Character Appearances', 'Characters') order by s.ordinal", (t,)).fetchall()
    return f"[{t}]\n" + "\n".join(f"{b}: {cut(x, 12000)}" for b, x in rows)
def look_anime(a):
    try: n = int(re.search(r"\d+", str(a.get("chapter"))).group(0))
    except Exception: return "Give the manga chapter number."  # noqa: BLE001
    out = []
    for page in sorted(adapts.get(str(n), ())):
        ep = episode_of.get(page)
        for title, summary, chars in scenes.get(ep, []):
            out.append(f"- [{page}: {title}] {cut(summary, 200)} (on screen: {chars or 'not listed'})")
    return cut("Anime scenes of the episodes that adapt chapter %d (described from the picture):\n" % n + "\n".join(out), 9000) if out else f"No anime scenes for chapter {n}."
def look_search(a):
    q = " ".join(re.findall(r"[A-Za-z0-9']+", str(a.get("words") or "")))
    if not q: return "Give some words."
    try:
        rows = con.execute("select c.doc_title, c.breadcrumb, c.text from chunks_fts f join chunks c on c.id = f.rowid where chunks_fts match ? order by rank limit 6", (" OR ".join(q.split()),)).fetchall()
    except Exception as e: return f"search failed: {e}"  # noqa: BLE001
    ws = [w.lower() for w in q.split()]
    out = []
    for doc, crumb, txt in rows:
        sents = re.split(r"(?<=[.!?])\s+", txt or "")
        best = sorted(sents, key=lambda s: -sum(w in s.lower() for w in ws))[:2]
        out.append(f"- [{doc} / {crumb}] " + cut(" ... ".join(best), 500))
    return "\n".join(out) or "Nothing found."
def look_links(a):
    t = _title(a.get("title")); node = node_of(t or str(a.get("title") or ""))
    if not node: return f"No page or node {a.get('title')!r}."
    rows = con.execute("select e.section, t.name from edges e join nodes t on t.id = e.target_id where e.source_id = ? and e.section not in ('Site Navigation', 'Gallery') limit 400", (node[0],)).fetchall()
    by = collections.defaultdict(list)
    for sec, name in rows:
        if name not in by[sec]: by[sec].append(name)
    return f"Pages {node[1]} links to, by section:\n" + "\n".join(f"- {s}: {', '.join(v[:25])}" for s, v in list(by.items())[:20])
TOOLS = {"page": look_page, "section": look_section, "chapter": look_chapter, "episode": look_episode, "anime": look_anime, "search": look_search, "links": look_links}

SYSTEM7 = """You say who one side of a statement is. The statement was taken from one line of a fiction-wiki passage. You can look things up in the wiki before you answer. Every reply is ONE JSON object, nothing else: no prose, no code fences.

To look something up, reply with one of:
{"look": "page", "title": "<page>"}                 the page's opening text and its section names
{"look": "section", "title": "<page>", "section": "<section name>"}   one section's full text
{"look": "chapter", "n": <manga chapter number>, "side_story": false}   that chapter's synopsis and who appears in it (side_story true for a side-story chapter)
{"look": "episode", "season": <1 or 2>, "n": <episode number>}   that anime episode's synopsis
{"look": "anime", "chapter": <manga chapter number>}   the scenes of the anime that adapts the chapter, with who is on screen
{"look": "search", "words": "<a few words>"}       lines anywhere in the wiki with those words
{"look": "links", "title": "<page>"}               the pages that page links to, by section

When you know, answer:
{"words": "...", "is": ["..."], "from": "...", "sure": true or false}
- `words`: the words of THE LINE that this side of the statement stands for (a name, "he", "they", "the three of them", "the creature").
- `is`: who those words mean at that point of the story, as a list of names, spelled as the wiki spells them: one name when one is meant, every one of them when the words stand for several. When the words stand for a named group (a team, a crew, a village) that has its own page, you may give the group's name instead. ["no one"] when the words stand for a whole situation or something with no name. ["cannot tell"] only if the wiki, after you looked, still does not settle it.
- `from`: copy the few words of what you read that settle it, and say where (page / section, chapter).
- `sure`: true only if what you copied settles it.

Look things up whenever the passage does not name the one meant outright: the page's own other sections, the chapter it happens in, how other pages tell the same moment, the anime scene. Use only what you are shown or look up."""

def chat(messages):
    body = {"model": settings.llm_model, "messages": messages, "temperature": 0.0, "max_tokens": 12288, "stream": False}
    if EFFORT != "default": body["reasoning_effort"] = EFFORT  # default: the model's own thinking, no cap asked
    r = httpx.post(f"{BASE}/chat/completions", json=body, timeout=900)
    r.raise_for_status(); d = r.json(); ch = d["choices"][0]
    return (ch["message"].get("content") or "").strip(), d.get("usage", {}).get("completion_tokens", 0), ch.get("finish_reason")

def ask7(case):
    ev, names = evidence6(case, "F")
    shown = f"(who?) | {case['pred']} | {case['obj'] or '(nothing)'}" if case["side"] == "subject" else f"{case['subj']} | {case['pred']} | (who or what?)"
    ch = chapter.get(case["key"])
    prompt = f"{ev}\n\nNames met so far: {'; '.join(names) or '(none)'}\n" + (f"This line tells {'side story ' if 'side story' in case['key'][0].lower() else ''}chapter {ch}.\n" if ch else "") + f"\nStatement taken from the line: {shown}\nSay who the {case['side'].upper()} of this statement is."
    msgs = [{"role": "system", "content": SYSTEM7}, {"role": "user", "content": prompt}]
    looks, tokens = [], 0
    base = {k: case[k] for k in ("id", "side", "group", "stored", "truth")}
    for turn in range(MAXLOOK + 2):
        try: answer, n, fin = chat(msgs)
        except Exception as e: return {**base, "is": None, "failed": True, "error": str(e)[:200], "looks": looks, "tokens": tokens}  # noqa: BLE001
        tokens += n
        m = re.search(r"\{.*\}", answer, re.S)
        try: a = json.loads(m.group(0)) if m else None
        except Exception: a = None  # noqa: BLE001
        if not isinstance(a, dict):
            msgs += [{"role": "assistant", "content": answer}, {"role": "user", "content": "Reply with ONE JSON object only."}]; continue
        if "look" in a and "is" not in a:
            if len(looks) >= MAXLOOK:
                msgs += [{"role": "assistant", "content": json.dumps(a)}, {"role": "user", "content": "No more lookups. Answer now."}]; continue
            fn = TOOLS.get(str(a.get("look")))
            try: result = fn(a) if fn else "Unknown lookup. Use one of: " + ", ".join(TOOLS)
            except Exception as e: result = f"Lookup failed ({type(e).__name__}). Try another."  # noqa: BLE001
            looks.append({**a, "chars": len(result), "cut": "[...cut]" in result})
            msgs += [{"role": "assistant", "content": json.dumps(a, ensure_ascii=False)}, {"role": "user", "content": f"Lookup result:\n{result}"}]
            continue
        said = a.get("is"); said = [said] if isinstance(said, str) else [str(x) for x in (said or [])]
        return {**base, "arm": "T", "effort": EFFORT, "is": said, "sure": a.get("sure"), "from": a.get("from"), "looks": looks, "tokens": tokens, "failed": False}
    return {**base, "arm": "T", "effort": EFFORT, "is": None, "failed": True, "error": "no answer", "looks": looks, "tokens": tokens}

t0 = time.time(); done = [0]
def run(case):
    o = ask7(case); done[0] += 1
    if done[0] % 20 == 0: print(f"{done[0]}/{len(todo)} {time.time() - t0:.0f} s", flush=True)
    return o
with ThreadPoolExecutor(max_workers=8) as ex: out = list(ex.map(run, todo))
for o in out: o.setdefault("arm", "T"); o.setdefault("effort", EFFORT)
json.dump(out, open(OUT, "w"), ensure_ascii=False)
print(f"wall {time.time() - t0:.0f} s; asked {len(out)}; failed {sum(o['failed'] for o in out)}; lookups {sum(len(o['looks']) for o in out)}; decoded tokens {sum(o['tokens'] for o in out)}", flush=True)
