#!/usr/bin/env python3
"""Suggest the declarations a new wiki needs, from the store and the wiki's own API.

    scriptengine/.venv/bin/python franchise_kit/tools/suggest_declarations.py --series <name>
    # -> reports/<name>/SUGGESTED_DECLARATIONS.md

Two things were found by hand on every one of the thirteen wikis set up on
2026-11-23, and each is mechanical:

  1. HOW THE WIKI CITES. A citation is either a template (`{{Ref|m|216|3}}`)
     whose grammar the wiki documents in `Template:<name>` and its `/doc`, or
     prose inside `<ref>` ("''Series'' Manga: Chapter 12 (Page 3)"). This reads
     every `<ref>` body and citation call, folds the digits, counts the shapes,
     fetches the citation template's own source, and proposes rules.

  2. WHICH TEMPLATES HOLD TEXT THE PARSER DROPPED. `render_diff` lists rendered
     sentences the engine lacks. This asks the wiki to expand each template call
     on a page with a miss and credits the template whose expansion contains the
     sentence. `{{HD}}` (the series title), `{{Volume}}` boxes, `{{Translation}}`
     in headings, Dandadan's 147 `{{<Character>/Abilities}}` sub-templates were
     all found that way, by hand.

It only SUGGESTS. Whether a number is a chapter or an omake, a volume's extra
page, is the wiki's statement to read, never a guess: check each rule against
the template source printed beside it before copying it into overrides.yaml.
Model-free; one request per distinct template call, politely paced.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.ingest.wikitext import find_templates, parse_template  # noqa: E402

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
_REF = re.compile(r"<ref(?:\s[^>/]*)?>(.*?)</ref>", re.S)
_INSTALMENT = re.compile(r"(chapter|episode|volume)\s+(\d+)", re.I)
_WORDS = re.compile(r"\w+", re.UNICODE)


def fold_shape(body: str) -> str:
    """A reference body with its digits folded: the wiki's shape of citation."""
    return re.sub(r"\d+", "N", body.strip())[:110]


def ref_shapes(texts: list[str]) -> collections.Counter:
    shapes: collections.Counter = collections.Counter()
    for text in texts:
        for body in _REF.findall(text):
            if body.strip():
                shapes[fold_shape(body)] += 1
    return shapes


def propose_ref_rule(shape: str) -> str | None:
    """A candidate `citation_ref_tags` rule for a shape that names an instalment
    as `<word> N`, or None. The pattern anchors on the shape's own words, so a
    spin-off's title in front keeps its chapters out of the main series."""
    match = re.search(r"(chapter|episode)\s+N", shape, re.I)
    if not match:
        return None
    role = match.group(1).lower()
    before = re.sub(r"[^\w' ]", " ", shape[: match.start()]).strip()
    stem = re.escape(before.split("N")[0].strip()[-40:]).replace("\\ ", " ") if before else ""
    word = "Chapter" if role == "chapter" else "Episode"
    pattern = (stem + r"[^\n]{0,12}?" if stem else "") + r"\[?\[?" + word + r"\s+([\d.\-]+)"
    # Single-quoted YAML: a backslash stays a backslash.
    return "  - match: '" + pattern.replace("'", "''") + f"'\n    as: {role}"


def tokens(text: str) -> list[str]:
    return [w.lower() for w in _WORDS.findall(text)]


def credit_template(expansion: str, missed: list[list[str]], floor: float = 0.8) -> int:
    """How many missed sentences (as token lists) this expansion contains.

    A sentence counts when `floor` of its words occur, in order, as one run of
    the expansion's words; a template that merely mentions a character's name
    does not get credit for a paragraph.
    """
    words = tokens(re.sub(r"<[^>]+>|\[\[|\]\]|\{\{|\}\}|'{2,}", " ", expansion))
    joined = " " + " ".join(words) + " "
    hits = 0
    for sentence in missed:
        if len(sentence) < 4:
            continue
        need = max(4, int(len(sentence) * floor))
        probe = " " + " ".join(sentence[:need]) + " "
        if probe in joined:
            hits += 1
    return hits


def api_get(client: httpx.Client, api: str, params: dict) -> dict:
    for attempt in range(4):
        try:
            response = client.get(api, params={**params, "format": "json"}, timeout=60)
            response.raise_for_status()
            return response.json()
        except Exception:  # noqa: BLE001
            time.sleep(2 + 3 * attempt)
    return {}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--series", required=True)
    parser.add_argument("--max-calls", type=int, default=400, help="template calls to expand")
    parser.add_argument("--pause", type=float, default=0.3)
    parser.add_argument("--samples", type=int, default=6, help="calls expanded per template name")
    parser.add_argument("--no-network", action="store_true")
    args = parser.parse_args()

    paths = series_paths(args.series)
    manifest = json.loads(paths.manifest.read_text(encoding="utf-8"))
    out = ROOT / "reports" / args.series
    out.mkdir(parents=True, exist_ok=True)
    pages = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(paths.wikitext.glob("*.json"))]
    lines = [f"# Suggested declarations: `{args.series}`", "",
             "Suggestions only. Read each rule against the template source printed with it.", ""]

    # 1. citations -------------------------------------------------------------
    shapes = ref_shapes([p.get("wikitext", "") for p in pages])
    calls: collections.Counter = collections.Counter()
    param_sets: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for page in pages:
        for citation in page.get("citations", []):
            name = citation.get("template", "")
            calls[name] += 1
            param_sets[name][tuple(sorted(k for k in citation.get("params", {}) if not k.startswith("_")))] += 1
    lines += ["## How the wiki cites", "", f"`<ref>` bodies: {sum(shapes.values())}, {len(shapes)} distinct shapes (digits folded).", "", "| count | shape |", "|---:|---|"]
    lines += [f"| {n} | `{shape}` |" for shape, n in shapes.most_common(15)]
    rules = list(dict.fromkeys(r for r in (propose_ref_rule(s) for s, _ in shapes.most_common(15)) if r))
    if rules:
        lines += ["", "Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):", "", "```yaml", "citation_ref_tags:", *rules, "```"]
    lines += ["", "Citation templates called (name: calls; parameter sets seen):", ""]
    for name, n in calls.most_common(6):
        lines.append(f"- `{name}`: {n}; " + ", ".join(f"{list(k) or '(positional)'} x{c}" for k, c in param_sets[name].most_common(4)))
    client = httpx.Client(headers={"User-Agent": UA}, follow_redirects=True)
    if not args.no_network:
        for name, n in calls.most_common(3):
            if n < 10 or name.lower() in {"references", "reflist"}:
                continue
            data = api_get(client, manifest["api"], {"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "titles": f"Template:{name}|Template:{name}/doc|Template:{name}/Content|Template:{name}/contents"})
            for page in (data.get("query") or {}).get("pages", {}).values():
                text = ((page.get("revisions") or [{}])[0].get("slots", {}).get("main", {}) or {}).get("*", "")
                if text:
                    lines += ["", f"### `{page['title']}` (the wiki's own grammar)", "", "```", text[:1500], "```"]
            time.sleep(args.pause)

    # 2. templates that hold dropped text ---------------------------------------
    misses_path = ROOT / "reports" / args.series / "render_diff_misses.jsonl"
    if misses_path.exists() and not args.no_network:
        rows = [json.loads(l) for l in misses_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        rows = [r for r in rows if r["context"] in ("", None, "article") and r["verdict"] in ("missing", "altered")]
        by_page: dict[str, list[list[str]]] = collections.defaultdict(list)
        for r in rows:
            by_page[r["page"]].append(tokens(r["sentence"]))
        titles = {p["title"]: p for p in pages}
        credit: collections.Counter = collections.Counter()
        pages_hit: dict[str, set[str]] = collections.defaultdict(set)
        done: dict[str, str] = {}
        tried: collections.Counter = collections.Counter()
        spent = 0
        for title, missed in sorted(by_page.items(), key=lambda kv: -len(kv[1])):
            page = titles.get(title)
            if not page:
                continue
            for _, _, body in find_templates(page.get("wikitext", "")):
                name, _, _ = parse_template(body)
                name = name.strip()
                if not name or spent >= args.max_calls:
                    continue
                call = "{{" + body + "}}"
                # A handful of samples per template name, so the call budget
                # reaches every template instead of one large page's calls.
                if call not in done and tried[name] >= args.samples:
                    continue
                if call not in done:
                    tried[name] += 1
                    data = api_get(client, manifest["api"], {"action": "expandtemplates", "text": call, "prop": "wikitext", "title": title})
                    done[call] = (data.get("expandtemplates") or {}).get("wikitext", "")
                    spent += 1
                    time.sleep(args.pause)
                hits = credit_template(done[call], missed)
                if hits:
                    credit[name] += hits
                    pages_hit[name].add(title)
        lines += ["", "## Templates whose expansion holds sentences the engine lacks", "",
                  f"Rendered sentences missing from the engine on {len(by_page)} pages; {spent} template calls expanded.", "",
                  "| template | sentences it holds | pages |", "|---|---:|---:|"]
        lines += [f"| `{n}` | {c} | {len(pages_hit[n])} |" for n, c in credit.most_common(40)]
        if credit:
            lines += ["", "```yaml", "template_inline:", *[f"  - {n}" for n, _ in credit.most_common(40)], "```",
                      "", "An infobox that writes the page's own opening line shows up here too. Do NOT splice it: the call would stop being an infobox and its facts would be lost."]
    path = out / "SUGGESTED_DECLARATIONS.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
