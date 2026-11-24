"""Does the engine hold what a reader of the wiki sees?

    scriptengine/.venv/bin/python franchise_kit/tools/render_diff.py --series mia --fetch
    scriptengine/.venv/bin/python franchise_kit/tools/render_diff.py --series mia          # re-score from the cache

`audit` measures the extractor against itself: how many pages typed, how many
sentences cited. It cannot see text the parser dropped, because dropped text
is in neither the numerator nor the denominator. Made in Abyss passed the audit
with 310 pages typed `unknown` fixed and still read "Reg is the deuteragonist
of ." -- a template the parser did not know had taken the franchise's name
with it.

This asks the wiki to render each page (`action=parse`), takes the sentences a
reader would see, and looks for each one in what the engine parsed from the
same page: lead, sections and infobox values, straight from the index. Every
rendered sentence is one of

    held      found whole in the engine's text for that page
    altered   most of its words are there, some are not (named, so the cause
              can be read off: a dropped template, an undecoded entity)
    missing   not there

and the report groups the last two by where on the page they came from
(paragraph, list, table, infobox, caption, navigation box), because a missing
navigation row is the parser working and a missing paragraph is not.

Model-free, read-only on the store. Rendered HTML is cached under
`series/<name>/rendered/`, so a parser fix is re-scored in seconds.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.eval.span_recall import decite, sentences  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0 Safari/537.36"
)

# Removed before reading: not text a reader reads as the article.
DROP = (
    "style", "script", "noscript", "sup.reference", ".mw-editsection",
    ".mw-references-wrap", "ol.references", ".references", ".reflist",
    ".toc", "#toc", ".mw-empty-elt", ".noprint", ".printfooter",
)
# Where a block sits, for the report. First match wins, innermost ancestor first.
CONTEXTS = (
    ("infobox", ("portable-infobox", "infobox", "pi-item")),
    ("navigation", ("navbox", "navibox", "nav-box", "mw-collapsed", "miawiki-parent-tab", "wds-tabs__wrapper", "animangafooter")),
    ("notice", ("notice", "mbox", "stub-box", "spoiler-warning", "spoiler-part-box", "spoiler-full-box", "notice-border", "boilerplate")),
    ("gallery", ("wikia-gallery", "gallery", "gallerybox", "wikia-gallery-item")),
    ("caption", ("thumbcaption", "thumb", "lightbox-caption")),
    # Fandom's "quick answers" Q&A widget: questions and answers written by
    # readers and injected into the rendered page, absent from the wikitext
    # (Berserk: ~1,300 blocks, "Provided by: Community").
    ("widget", ("quick-answers", "quick_answers", "trfc161")),
)
BLOCK_TAGS = {
    "p", "li", "dd", "dt", "td", "th", "figcaption", "caption", "blockquote",
    "div", "section", "center", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "figure", "aside",
}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


def context_of(element: Tag) -> str:
    node: Tag | None = element
    while node is not None and isinstance(node, Tag):
        classes = " ".join(node.get("class") or []).lower()
        if node.name == "aside":
            return "infobox"
        if node.name in ("figcaption",):
            return "caption"
        for label, needles in CONTEXTS:
            if any(needle in classes for needle in needles):
                return label
        node = node.parent
    return ""


def rendered_blocks(html: str) -> list[tuple[str, str, str]]:
    """`(kind, context, text)` for each block of text a reader sees."""
    soup = BeautifulSoup(html, "lxml")
    root = soup.select_one(".mw-parser-output") or soup
    for selector in DROP:
        for element in root.select(selector):
            element.decompose()
    groups: dict[int, list[str]] = {}
    owners: dict[int, Tag] = {}
    order: list[int] = []
    for string in root.find_all(string=True):
        if not isinstance(string, NavigableString) or type(string) is not NavigableString:
            continue
        parent = string.parent
        while parent is not None and parent.name not in BLOCK_TAGS:
            parent = parent.parent
        if parent is None:
            continue
        key = id(parent)
        if key not in groups:
            groups[key] = []
            owners[key] = parent
            order.append(key)
        groups[key].append(str(string))
    out = []
    for key in order:
        owner = owners[key]
        if owner.name in HEADINGS:
            continue
        text = re.sub(r"\s+", " ", "".join(groups[key])).strip()
        if not text:
            continue
        kind = {"p": "paragraph", "li": "list", "dd": "list", "dt": "list", "td": "table", "th": "table"}.get(owner.name, "other")
        out.append((kind, context_of(owner), text))
    return out


# A navigation box is a row of links: "Alan • Centralian • Cloth • Eyes". The
# wiki's own class names are not reliable (Gachiakuta's `Navibox`, Zom 100's
# `Chapter Navbox` land as article-body tables), but the shape is: three or more
# short items split by a bullet, or the same block on a large share of pages.
_LINK_LIST = re.compile(r"\s[•·‧▪|]\s")


def looks_like_link_list(text: str) -> bool:
    return len(_LINK_LIST.findall(text)) >= 2 or text.lstrip().startswith(("• ", "· "))


def repeated_blocks(per_page_texts: list[set[str]], minimum: int = 10, share: float = 0.03) -> set[str]:
    """Block texts that appear, word for word, on at least `minimum` pages and on
    `share` of them: furniture the wiki puts on every page (a chapter
    navigation box, a spoiler banner, a hatnote), whatever it is called."""
    seen: collections.Counter = collections.Counter()
    for texts in per_page_texts:
        seen.update(texts)
    floor = max(minimum, int(share * len(per_page_texts)))
    return {text for text, count in seen.items() if count >= floor}


_PUNCT = re.compile(r"[^\w\s]", re.UNICODE)


def tokens(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", decite(text)).lower()
    text = re.sub(r"\[[^\]]{0,24}\]", " ", text)          # leftover [1], [note 2]
    return _PUNCT.sub(" ", text).split()


def engine_text(store: FactStore, title: str) -> str:
    connection = store.connection
    row = connection.execute("SELECT id, lead FROM documents WHERE title = ?", (title,)).fetchone()
    if row is None:
        return ""
    parts = [row["lead"] or ""]
    parts += [r["text"] or "" for r in connection.execute("SELECT text FROM sections WHERE document_id = ? ORDER BY ordinal", (row["id"],))]
    parts += [f"{r['key']} {r['value']}" for r in store.facts_for(title)]
    return "\n".join(parts)


def fetch(client: httpx.Client, api: str, title: str, target: Path) -> str:
    if target.exists():
        return "cached"
    params = {"action": "parse", "page": title, "prop": "text", "format": "json", "formatversion": "2", "disableeditsection": "1", "disabletoc": "1", "disablelimitreport": "1"}
    for attempt in range(4):
        try:
            response = client.get(api, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()
            if "parse" not in data:
                return "absent"
            target.write_text(data["parse"]["text"], encoding="utf-8")
            return "fetched"
        except Exception:  # noqa: BLE001 - retried, then counted
            time.sleep(2 + 3 * attempt)
    return "failed"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--series", required=True)
    parser.add_argument("--fetch", action="store_true", help="render pages not yet in the cache")
    parser.add_argument("--refetch", action="store_true", help="discard the cache first")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out-dir", default=None)
    args = parser.parse_args()

    paths = series_paths(args.series)
    manifest = json.loads(paths.manifest.read_text(encoding="utf-8"))
    cache = paths.root / "rendered"
    cache.mkdir(exist_ok=True)
    out_dir = Path(args.out_dir) if args.out_dir else ROOT / "reports" / args.series
    out_dir.mkdir(parents=True, exist_ok=True)

    with FactStore(paths.facts_db) as store:
        titles = [r["title"] for r in store.connection.execute("SELECT title FROM documents ORDER BY title")]

        def cached(title: str) -> Path:
            return cache / (hashlib.sha1(title.encode("utf-8")).hexdigest() + ".html")

        if args.refetch:
            for path in cache.glob("*.html"):
                path.unlink()
        if args.fetch or args.refetch:
            client = httpx.Client(headers={"User-Agent": UA}, follow_redirects=True)
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                outcomes = list(pool.map(lambda t: fetch(client, manifest["api"], t, cached(t)), titles))
            print("render:", dict(collections.Counter(outcomes)))

        rendered: dict[str, list[tuple[str, str, str]]] = {}
        for title in titles:
            path = cached(title)
            if path.exists():
                rendered[title] = rendered_blocks(path.read_text(encoding="utf-8"))
        furniture = repeated_blocks([{re.sub(r"\s+", " ", t).lower() for _, _, t in blocks} for blocks in rendered.values()])
        reclassified = 0

        totals: collections.Counter = collections.Counter()
        by_place: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
        lost_words: collections.Counter = collections.Counter()
        rows: list[dict] = []
        unrendered = 0
        for title in titles:
            path = cached(title)
            if not path.exists():
                unrendered += 1
                continue
            have = tokens(engine_text(store, title))
            have_joined = " " + " ".join(have) + " "
            have_set = set(have)
            for kind, context, text in rendered[title]:
                if context == "" and (looks_like_link_list(text) or re.sub(r"\s+", " ", text).lower() in furniture):
                    context = "navigation"
                    reclassified += 1
                for sentence in sentences(text, 6):
                    words = tokens(sentence)
                    if len(words) < 6:
                        continue
                    if " " + " ".join(words) + " " in have_joined:
                        verdict = "held"
                    else:
                        absent = [w for w in words if w not in have_set]
                        verdict = "altered" if len(absent) <= max(1, len(words) // 4) else "missing"
                        if verdict == "altered":
                            lost_words.update(absent or ["(order or spacing)"])
                        rows.append({"page": title, "kind": kind, "context": context, "verdict": verdict, "absent": absent[:12], "sentence": sentence[:400]})
                    totals[verdict] += 1
                    by_place[(kind, context or "article")][verdict] += 1

    total = sum(totals.values()) or 1
    article = collections.Counter()
    for (kind, context), counts in by_place.items():
        if context == "article":
            article.update(counts)
    lines = [
        f"# Rendered page vs engine text: `{args.series}`",
        "",
        f"{len(titles) - unrendered} of {len(titles)} indexed pages rendered by the wiki and compared. A sentence is six words or more, the tier-1 panel's own floor.",
        "",
        f"| verdict | all blocks | share | article body only | share |",
        "|---|---:|---:|---:|---:|",
    ]
    article_total = sum(article.values()) or 1
    for verdict in ("held", "altered", "missing"):
        lines.append(f"| {verdict} | {totals[verdict]:,} | {100 * totals[verdict] / total:.2f}% | {article[verdict]:,} | {100 * article[verdict] / article_total:.2f}% |")
    lines += ["", "\"Article body\" leaves out infobox, navigation, notice, gallery and caption blocks, which the next table lists separately.", "", "## By place on the page", "", "| block | where | held | altered | missing |", "|---|---|---:|---:|---:|"]
    for (kind, context), counts in sorted(by_place.items(), key=lambda kv: -(kv[1]["altered"] + kv[1]["missing"])):
        lines.append(f"| {kind} | {context} | {counts['held']:,} | {counts['altered']:,} | {counts['missing']:,} |")
    lines += ["", "## Words most often absent from an altered sentence", "", ", ".join(f"`{w}` {n}" for w, n in lost_words.most_common(40)), "", "## Pages with the most article-body sentences not held", ""]
    per_page = collections.Counter(r["page"] for r in rows if not r["context"])
    lines += [f"- {page}: {n}" for page, n in per_page.most_common(25)]
    (out_dir / "RENDER_DIFF.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # The same numbers for `cli status`, which reads them instead of this prose.
    (out_dir / "render_diff.json").write_text(json.dumps({
        "pages": len(titles) - unrendered, "all": dict(totals), "article": dict(article),
        "article_held_share": round(article["held"] / article_total, 4),
        "navigation_reclassified_blocks": reclassified,
    }, indent=1), encoding="utf-8")
    with (out_dir / "render_diff_misses.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("\n".join(lines[:14]))
    print(f"wrote {out_dir / 'RENDER_DIFF.md'} and render_diff_misses.jsonl ({len(rows)} rows)")


if __name__ == "__main__":
    main()
