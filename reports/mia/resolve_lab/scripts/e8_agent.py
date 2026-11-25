"""e8: one method per kind of end. The kind is read from the stored words alone (no model); each kind gets its own
question, with the asked side restated as a blank, its own answer form, and code that builds the stored end(s) from
that answer in the form the readers store. Lookups as in e7.
Usage: e8_agent.py OUT CASES.json   (EFFORT env, default low)"""
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
src7 = open(HERE + "/e7_agent.py").read().split("t0 = time.time(); done")[0]
exec(compile(src7, "e7_agent.py", "exec"))

GROUP_PAGES = sorted({t for (t,) in con.execute("select d.title from sections s join documents d on d.id = s.document_id where s.breadcrumb like 'Members%' and length(s.text) > 0")})
GROUPW = r"(group|groups|team|teams|party|parties|crew|crews|troupe|troupes|squad|band|expedition)"
def kind_of(case):
    w = str(case["stored"] or "").strip(); lw = w.lower()
    if case["group"][0] == "worked": return "named"
    if re.match(r"^one of (the|their)\b", lw): return "one_member"
    if re.match(r"^(the rest of|all of the|all the|the other|the others\b)", lw): return "subset"
    if re.match(rf"^(both|the two|the)\s+{GROUPW}$", lw) and re.search(r"(groups|teams|parties|crews|troupes)$", lw) or re.match(r"^both\b", lw): return "two_groups"
    if re.search(rf"\b{GROUPW}$", lw): return "one_group"
    if re.search(r"\b(his|her|their|its)\s+\w", lw) or re.search(r"\bthe \w+'s\s+\w", lw): return "possessive"
    if re.fullmatch(r"(it|this|that|these|those|them|they|he|she|him|her|itself|themselves)", lw): return "pointer"
    return "description"

COMMON = """You settle one end of a statement taken from one line of a fiction-wiki passage. You can look things up in the wiki before you answer. Every reply is ONE JSON object, nothing else: no prose, no code fences.

To look something up, reply with one of:
{"look": "page", "title": "<page>"}                 the page's opening text and its section names
{"look": "section", "title": "<page>", "section": "<section name>"}   one section's full text (e.g. a group page's "Members")
{"look": "chapter", "n": <manga chapter number>, "side_story": false}   that chapter's synopsis and who appears in it
{"look": "episode", "season": <1 or 2>, "n": <episode number>}   that anime episode's synopsis
{"look": "anime", "chapter": <manga chapter number>}   the anime scenes that adapt the chapter, with who is on screen
{"look": "search", "words": "<a few words>"}       lines anywhere in the wiki with those words
{"look": "links", "title": "<page>"}               the pages that page links to, by section

Read the statement as a sentence with a blank, and fill ONLY the blank: not the other end, not the thing done, not a third person the line mentions. Look things up whenever the passage does not settle it outright. Use only what you are shown or look up.

When you know, reply in the answer form below."""

FILE = {"named": "named", "pointer": "thing_or_person", "description": "thing_or_person", "possessive": "possessive", "one_group": "one_group",
        "two_groups": "two_groups", "subset": "subset", "one_member": "one_member"}
FORMS = {k: open(f"{HERE}/resolve/{v}.md").read().strip() for k, v in FILE.items()}  # one rule file per category, read alone

def blank(case):
    if case["side"] == "subject": return f"___ | {case['pred']} | {case['obj'] or '(nothing)'}", f"Who or what is the blank, the one who \"{case['pred']}\"?"
    return f"{case['subj']} | {case['pred']} | ___", f"Who or what is the blank, the one {case['subj']} \"{case['pred']}\"? It is not {case['subj']}."

stored_of = [""]
def build(kind, a, stored=None):
    """The stored end(s), in the readers' form, from one answer."""
    s = lambda x: str(x or "").strip()
    names = lambda key: [s(x) for x in a.get(key) or [] if s(x)]
    if kind == "named": return names("is")
    if kind == "subset": return [s(a.get("group"))] if s(a.get("group")) else names("is")
    if kind in ("pointer", "description"):
        if s(a.get("kind")) == "thing": return [s(a.get("phrase"))] if s(a.get("phrase")) else []
        return names("is")
    if kind == "possessive":
        own, owned = s(a.get("owner")), s(a.get("owned"))
        if owned == "people": return names("people")
        if not own: return []
        if owned in ("body", "doer"): return [own]
        words = re.sub(r"^(the|a|an)\s+(?=\w+'s\s)", "", stored_of[0])  # "the boy's embarrassment" -> "boy's embarrassment"
        return [re.sub(r"\b(his|her|their|its|\w+'s)\b(?=\s+\w)", own + "'s", words, count=1, flags=re.I)]
    if kind == "one_group":
        if s(a.get("page")): return [s(a.get("page"))]
        if names("people"): return names("people")
        if s(a.get("owner")) and s(a.get("noun")): return [f"{s(a['owner'])}'s {s(a['noun'])}"]
        return [s(a.get("noun"))] if s(a.get("noun")) else []
    if kind == "two_groups": return [s(g.get("page")) or s(g.get("phrase")) for g in a.get("groups") or [] if isinstance(g, dict) and (s(g.get("page")) or s(g.get("phrase")))]
    if kind == "one_member": return [s(a.get("one"))] if s(a.get("one")) else []
    return []

import threading
_bl = threading.Lock()
def build_for(kind, a, stored):
    with _bl:
        stored_of[0] = str(stored or ""); return build(kind, a)
def ask8(case):
    kind = kind_of(case)
    ev, names = evidence6(case, "F")
    st, q = blank(case); ch = chapter.get(case["key"])
    prompt = (f"{ev}\n\nNames met so far: {'; '.join(names) or '(none)'}\n" + (f"This line tells {'side story ' if 'side story' in case['key'][0].lower() else ''}chapter {ch}.\n" if ch else "")
              + f"\nThe statement, from the line: {st}\nThe line's words for the blank: \"{case['stored']}\"\n{q}")
    system = COMMON + "\n\n" + FORMS[kind].replace("{groups}", "; ".join(GROUP_PAGES))
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    looks, tokens = [], 0
    base = {k: case[k] for k in ("id", "side", "group", "stored", "truth")} | {"kind": kind, "arm": "C", "effort": EFFORT}
    for turn in range(MAXLOOK + 2):
        try: answer, n, fin = chat(msgs)
        except Exception as e: return {**base, "is": None, "failed": True, "error": str(e)[:200], "looks": looks, "tokens": tokens}  # noqa: BLE001
        tokens += n
        m = re.search(r"\{.*\}", answer, re.S)
        try: a = json.loads(m.group(0)) if m else None
        except Exception: a = None  # noqa: BLE001
        if not isinstance(a, dict):
            msgs += [{"role": "assistant", "content": answer}, {"role": "user", "content": "Reply with ONE JSON object only."}]; continue
        if "look" in a:
            if len(looks) >= MAXLOOK:
                msgs += [{"role": "assistant", "content": json.dumps(a)}, {"role": "user", "content": "No more lookups. Answer now."}]; continue
            fn = TOOLS.get(str(a.get("look")))
            try: result = fn(a) if fn else "Unknown lookup. Use one of: " + ", ".join(TOOLS)
            except Exception as e: result = f"Lookup failed ({type(e).__name__}). Try another."  # noqa: BLE001
            looks.append({**a, "chars": len(result), "cut": "[...cut]" in result})
            msgs += [{"role": "assistant", "content": json.dumps(a, ensure_ascii=False)}, {"role": "user", "content": f"Lookup result:\n{result}"}]
            continue
        return {**base, "is": build_for(kind, a, case["stored"]), "answer": a, "sure": a.get("sure"), "from": a.get("from"), "looks": looks, "tokens": tokens, "failed": False}
    return {**base, "is": None, "failed": True, "error": "no answer", "looks": looks, "tokens": tokens}

t0 = time.time(); done = [0]
from collections import Counter
print("kinds", Counter(kind_of(c) for c in todo), flush=True)
def run(case):
    o = ask8(case); done[0] += 1
    if done[0] % 20 == 0: print(f"{done[0]}/{len(todo)} {time.time() - t0:.0f} s", flush=True)
    return o
with ThreadPoolExecutor(max_workers=8) as ex: out = list(ex.map(run, todo))
json.dump(out, open(OUT, "w"), ensure_ascii=False)
print(f"wall {time.time() - t0:.0f} s; asked {len(out)}; failed {sum(o['failed'] for o in out)}; lookups {sum(len(o['looks']) for o in out)}; decoded tokens {sum(o['tokens'] for o in out)}", flush=True)
