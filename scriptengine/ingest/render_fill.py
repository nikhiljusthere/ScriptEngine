"""Put back the sentence an infobox template writes about its own page.

Some infoboxes print the page's opening line themselves from their parameters:
Vagabond's `{{Chapter|title=The Real Thing|...}}` renders "The Real Thing is the
100th chapter of the Vagabond manga series" under the box, and no such sentence
is in the wikitext, so 327 chapter pages lost their first line. Splicing the
template inline (`template_inline`) would replace the infobox call and lose its
facts. This does the narrower thing: ask the wiki for the page as rendered, take
the first paragraph(s) before the first heading that the stored wikitext does
not already contain, and write them into the stored wikitext just AFTER the
infobox, which stays.

`overrides.yaml`:

    render_fill: {types: [chapter], blocks: 1}

Off unless declared. Idempotent (a sentence already in the wikitext is not added
twice). Like the template splice, it edits the stored wikitext and must run
after every crawl, before `index`; the `templates` step does that.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

import httpx

from scriptengine.config import SeriesPaths
from scriptengine.ingest.crawler import load_manifest
from scriptengine.ingest.wikitext import find_templates, infobox_candidates, parse_template

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
_WORD = re.compile(r"\w+", re.UNICODE)
_SKIP_CLASSES = ("navbox", "navibox", "notice", "mbox", "toc", "infobox", "portable-infobox", "quick-answers", "gallery")


def words(text: str) -> list[str]:
    return [w.lower() for w in _WORD.findall(text)]


def plain(wikitext: str) -> str:
    """Wikitext reduced to the words a reader would see, templates dropped."""
    out = wikitext
    for start, end, _ in reversed(find_templates(out)):
        out = out[:start] + " " + out[end:]
    out = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", out)
    return re.sub(r"'{2,}|</?[A-Za-z][^>]*>", " ", out)


def lead_paragraphs(html: str, limit: int = 1) -> list[str]:
    """Paragraphs of the rendered page before its first heading, outside boxes."""
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    root = soup.select_one(".mw-parser-output") or soup
    found: list[str] = []
    for element in root.find_all(["p", "h2", "h3"]):
        if element.name in ("h2", "h3"):
            break
        classes = " ".join(c for parent in [element, *element.parents] for c in (getattr(parent, "get", lambda *_: [])("class") or []))
        if any(skip in classes.lower() for skip in _SKIP_CLASSES) or element.find_parent(["aside", "table"]):
            continue
        for junk in element.select("sup.reference, style, script"):
            junk.decompose()
        text = re.sub(r"\s+", " ", element.get_text(" ")).strip()
        text = re.sub(r"\s+([,.;:!?)])", r"\1", text)
        # An unfilled parameter the wiki printed as it stands (`{{{rname}}}`): it
        # would be read back as a template call and never compare equal.
        text = re.sub(r"\s*\{\{\{[^{}]*\}\}\}", "", text)
        if len(words(text)) >= 6:
            found.append(text)
        if len(found) >= limit:
            break
    return found


def missing_from(wikitext: str, paragraphs: list[str]) -> list[str]:
    have = " " + " ".join(words(plain(wikitext))) + " "
    return [p for p in paragraphs if " " + " ".join(words(p)) + " " not in have]


def insert_after_infobox(wikitext: str, paragraphs: list[str]) -> str:
    """The paragraphs go straight after the page's infobox call, or first."""
    block = "\n\n" + "\n\n".join(paragraphs) + "\n"
    candidates = infobox_candidates(wikitext)
    if candidates:
        wanted = candidates[0][0]
        for start, end, body in find_templates(wikitext.split("\n==", 1)[0]):
            from scriptengine.ingest.wikitext import fold_template_colons, normalise_title

            name = normalise_title(fold_template_colons(parse_template(body)[0].strip().lstrip(":")))
            if name == wanted:
                return wikitext[:end] + block + wikitext[end:]
    return block.lstrip("\n") + "\n" + wikitext


def fill_series(paths: SeriesPaths, overrides: dict[str, Any], *, pause: float = 0.3) -> dict[str, Any]:
    spec = overrides.get("render_fill") or {}
    types = {str(t).lower() for t in spec.get("types") or []}
    limit = int(spec.get("blocks") or 1)
    if not types:
        return {"status": "not_declared", "pages": 0, "filled": 0}
    api = load_manifest(paths).get("api", "")
    cache = paths.root / "rendered"
    cache.mkdir(exist_ok=True)
    client = httpx.Client(headers={"User-Agent": UA}, follow_redirects=True)
    seen = filled = already = 0
    for page_path in sorted(paths.wikitext.glob("*.json")):
        data = json.loads(page_path.read_text(encoding="utf-8"))
        if str(data.get("page_type", "")).lower() not in types:
            continue
        seen += 1
        target = cache / (hashlib.sha1(data["title"].encode("utf-8")).hexdigest() + ".html")
        if not target.exists():
            for attempt in range(4):
                try:
                    reply = client.get(api, params={"action": "parse", "page": data["title"], "prop": "text", "format": "json", "formatversion": "2", "disableeditsection": "1", "disabletoc": "1", "disablelimitreport": "1"}, timeout=60)
                    reply.raise_for_status()
                    target.write_text(reply.json()["parse"]["text"], encoding="utf-8")
                    break
                except Exception:  # noqa: BLE001
                    time.sleep(2 + 3 * attempt)
            time.sleep(pause)
        if not target.exists():
            continue
        new = missing_from(data["wikitext"], lead_paragraphs(target.read_text(encoding="utf-8"), limit))
        if not new:
            already += 1
            continue
        data["wikitext"] = insert_after_infobox(data["wikitext"], new)
        page_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        filled += 1
    return {"status": "ok", "pages": seen, "filled": filled, "already_held": already}
