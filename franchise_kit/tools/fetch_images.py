"""Download a wiki's pictures with the labels the wiki gives them.

    scriptengine/.venv/bin/python franchise_kit/tools/fetch_images.py --series mia            # survey: counts and bytes
    scriptengine/.venv/bin/python franchise_kit/tools/fetch_images.py --series mia --download # fetch into series/<name>/images/

A Fandom gallery page is a labelled picture set: every image on
`Reg/Image Gallery` is filed under Reg, the tab it sits in says whether it is
the anime, the manga or the game, and some carry a caption. That is the
reference set a character-spotting pass needs, and none of it is in the text
corpus (the crawler keeps captions at most).

What is written:

    series/<name>/images/files/<sha1[:2]>/<sha1>.<ext>   one file per distinct image
    series/<name>/images/images.jsonl                    one row per image:
        file      the wiki's file name
        path      where it was saved (absent until downloaded)
        subjects  [{page, kind, tab, caption}] for every place it is used.
                  `page` is the article it is filed under ("Reg" for
                  "Reg/Image Gallery"); `kind` is gallery | infobox | inline.

Nothing here decides who is *in* a picture. A gallery image of Reg often shows
Riko too; the row says where the wiki filed it, which is what it knows.

Pages the crawl left off disk (a gallery with no captions has no text, so the
crawler skips it) are fetched here by title, because their images are exactly
the ones wanted.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.ingest.wikitext import find_templates, parse_template  # noqa: E402

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0 Safari/537.36"
)
IMAGE_EXT = re.compile(r"\.(png|jpe?g|gif|webp|svg|bmp)$", re.IGNORECASE)
GALLERY = re.compile(r"<gallery\b[^>]*>(.*?)</gallery\s*>", re.DOTALL | re.IGNORECASE)
FILE_LINK = re.compile(r"\[\[\s*(?:File|Image)\s*:\s*([^|\]]+)((?:\|[^\[\]]*(?:\[\[[^\]]*\]\][^\[\]]*)*)?)\]\]", re.IGNORECASE)
OPTION = re.compile(r"^\s*(?:link|alt|page|lang|class)\s*=|^\s*(?:thumb|thumbnail|frame|frameless|border|left|right|center|none|upright|\d+\s*px|x\d+\s*px|\d+x\d+\s*px)\s*$", re.IGNORECASE)
NAMED_ARGUMENT = re.compile(r"^\s*([^|=\[\]{}<>]+)=\s*$")
IMAGE_PARAM = re.compile(r"^(image|img|picture|cover)\d*$", re.IGNORECASE)


def clean_name(raw: str) -> str:
    name = raw.strip().replace("_", " ")
    name = re.sub(r"^(?:File|Image)\s*:\s*", "", name, flags=re.IGNORECASE).strip()
    return name[:1].upper() + name[1:] if name else ""


def flat(text: str) -> str:
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text.replace("'''", "").replace("''", "")).strip()


def gallery_rows(block: str) -> list[tuple[str, str]]:
    rows = []
    for raw in block.splitlines():
        parts = raw.strip().split("|")
        name = clean_name(parts[0]) if parts and parts[0].strip() else ""
        if not name or not IMAGE_EXT.search(name):
            continue
        caption = " ".join(p.strip() for p in parts[1:] if p.strip() and not OPTION.match(p))
        rows.append((name, flat(caption)))
    return rows


def images_on_page(title: str, wikitext: str) -> list[dict]:
    """Every image the page uses, with the context the page gives it."""
    subject = title.rsplit("/", 1)[0] if title.lower().endswith(("/image gallery", "/gallery")) else title
    found: list[dict] = []
    spans = list(find_templates(wikitext))

    def add(name: str, kind: str, tab: str = "", caption: str = "") -> None:
        found.append({"file": name, "page": subject, "source_page": title, "kind": kind, "tab": tab, "caption": caption})

    covered: list[tuple[int, int]] = []
    for start, end, body in spans:
        offset = start + 2
        for block in GALLERY.finditer(body):
            head = body[: block.start()]
            pieces = head.split("|")
            named = NAMED_ARGUMENT.match(pieces[-1]) if pieces else None
            if named:
                # An infobox's image switcher: the "caption" is the tab label.
                for name, label in gallery_rows(block.group(1)):
                    add(name, "infobox", tab=label)
            else:
                # `{{Tabber|Anime|<gallery>...}}`: the label is the argument before.
                tab = flat(pieces[-2]) if len(pieces) >= 2 else ""
                for name, caption in gallery_rows(block.group(1)):
                    add(name, "gallery", tab=tab if len(tab) < 40 else "", caption=caption)
            covered.append((offset + block.start(), offset + block.end()))
        _, named_params, _ = parse_template(body)
        for key, value in named_params.items():
            value = (value or "").strip()
            if IMAGE_PARAM.match(key.strip()) and IMAGE_EXT.search(value) and "<" not in value and "[" not in value:
                add(clean_name(value), "infobox")
    for block in GALLERY.finditer(wikitext):
        if any(a <= block.start() < b for a, b in covered):
            continue
        heading = ""
        for match in re.finditer(r"^=+\s*(.*?)\s*=+\s*$", wikitext[: block.start()], flags=re.MULTILINE):
            heading = match.group(1)
        for name, caption in gallery_rows(block.group(1)):
            add(name, "gallery", tab=heading, caption=caption)
    for match in FILE_LINK.finditer(wikitext):
        name = clean_name(match.group(1))
        if not IMAGE_EXT.search(name):
            continue
        options = [p for p in (match.group(2) or "").split("|") if p.strip()]
        caption = " ".join(p.strip() for p in options if not OPTION.match(p))
        add(name, "inline", caption=flat(caption))
    return found


def same_picture(source, row: dict) -> bool:
    """Whether bytes that differ from the wiki's record are still its picture.

    Fandom's image host strips a file's metadata on the way out: 1,306 of
    Made in Abyss's 3,331 files came back 18 to a few thousand bytes short of
    the size the API records, every time, and a strict size check read that
    as a throttle and retried for 33 hours. The picture is the same when it
    decodes and has the recorded width and height.
    """
    try:
        from PIL import Image

        with Image.open(source) as image:
            image.verify()
        with Image.open(source) as image:
            return (image.width, image.height) == (row.get("width"), row.get("height"))
    except Exception:  # noqa: BLE001 - not a picture, or not this one
        return False


def api(client: httpx.Client, base: str, params: dict) -> dict:
    params = dict(params, format="json", formatversion="2")
    for attempt in range(5):
        try:
            response = client.post(base, data=params, timeout=60)
            if response.is_redirect:
                # A wiki that moved (zom-100 -> zombie-100, 2026-11-25) answers every POST with a 301; retried
                # quietly it sat 13 minutes fetching nothing. The address is in series/<id>/manifest.json.
                raise SystemExit(f"{base} moved to {response.headers.get('location')}: "
                                 "change wiki and api in series/<id>/manifest.json")
            response.raise_for_status()
            return response.json()
        except Exception:  # noqa: BLE001 - retried, then surfaced
            if attempt == 4:
                raise
            time.sleep(2 + 3 * attempt)
    return {}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--series", required=True)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--pause", type=float, default=0.4, help="Seconds each worker rests after a file.")
    parser.add_argument("--first", default="infobox", help="Fetch images of this kind before the rest (the portraits a cast sheet needs).")
    args = parser.parse_args()

    paths = series_paths(args.series)
    manifest = json.loads(paths.manifest.read_text(encoding="utf-8"))
    base = manifest["api"]
    wiki_url = manifest.get("wiki", "").rstrip("/")
    out_dir = paths.root / "images"
    (out_dir / "files").mkdir(parents=True, exist_ok=True)

    pages: dict[str, str] = {}
    for path in paths.wikitext.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        pages[data["title"]] = data.get("wikitext") or ""
    absent = [t for t in manifest.get("all_titles") or [] if t not in pages]

    client = httpx.Client(headers={"User-Agent": UA}, follow_redirects=True)
    def take(batch: list[str]) -> None:
        """A batch of pages the crawl left off disk. One odd title can make the
        whole POST answer with HTML; on failure the batch is split until the bad
        title stands alone and is skipped, so a gallery shell cannot stop the
        survey (Zom 100)."""
        try:
            data = api(client, base, {"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "titles": "|".join(batch)})
        except Exception:  # noqa: BLE001
            if len(batch) > 1:
                take(batch[: len(batch) // 2])
                take(batch[len(batch) // 2 :])
            else:
                print("skipped (API did not answer for):", batch[0])
            return
        for page in data.get("query", {}).get("pages", []):
            revision = (page.get("revisions") or [{}])[0]
            pages[page["title"]] = revision.get("slots", {}).get("main", {}).get("content", "")

    for i in range(0, len(absent), 50):
        take(absent[i : i + 50])
        time.sleep(0.3)

    by_file: dict[str, list[dict]] = {}
    for title, wikitext in pages.items():
        for row in images_on_page(title, wikitext):
            by_file.setdefault(row["file"], []).append({k: row[k] for k in ("page", "source_page", "kind", "tab", "caption")})
    names = sorted(by_file)
    print(f"pages read {len(pages)} ({len(absent)} fetched by title), image uses {sum(len(v) for v in by_file.values())}, distinct files {len(names)}")

    info: dict[str, dict] = {}

    def look_up(batch: list[str]) -> None:
        """imageinfo for file names; a name the API cannot answer for is split
        off and skipped rather than ending the survey."""
        try:
            data = api(client, base, {"action": "query", "prop": "imageinfo", "iiprop": "url|size|mime|sha1", "titles": "|".join("File:" + n for n in batch)})
        except Exception:  # noqa: BLE001
            if len(batch) > 1:
                look_up(batch[: len(batch) // 2])
                look_up(batch[len(batch) // 2 :])
            else:
                print("skipped (API did not answer for):", batch[0])
            return
        renamed = {n["to"]: n["from"] for n in data.get("query", {}).get("normalized", [])}
        for page in data.get("query", {}).get("pages", []):
            asked = renamed.get(page["title"], page["title"])
            name = clean_name(asked)
            image = (page.get("imageinfo") or [None])[0]
            if image:
                info[name] = image

    for i in range(0, len(names), 50):
        look_up(names[i : i + 50])
        time.sleep(0.3)
    missing = [n for n in names if n not in info]
    total = sum(i.get("size", 0) for i in info.values())
    print(f"files the wiki has: {len(info)}, named on a page but not found: {len(missing)}, total {total / 1e9:.2f} GB")

    rows = []
    for name in names:
        image = info.get(name)
        row = {"file": name, "subjects": by_file[name]}
        if image:
            ext = Path(name).suffix.lower() or ".bin"
            sha1 = image.get("sha1") or hashlib.sha1(name.encode()).hexdigest()
            row.update(url=image["url"], bytes=image.get("size"), width=image.get("width"), height=image.get("height"), mime=image.get("mime"), sha1=sha1, path=f"files/{sha1[:2]}/{sha1}{ext}")
        rows.append(row)

    def fetch(row: dict) -> str:
        if "url" not in row:
            return "absent"
        target = out_dir / row["path"]
        if target.exists() and (target.stat().st_size == row.get("bytes") or same_picture(target, row)):
            if target.stat().st_size != row.get("bytes"):
                row["served_bytes"] = target.stat().st_size
            return "kept"
        target.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(7):
            try:
                # Fandom's image host answers 403 without a Referer from the
                # wiki, and without `format=original` it re-encodes to WebP
                # (a 4.4 MB PNG came back as 747 KB), which is not the file
                # the wiki's size and sha1 describe.
                url = row["url"] + ("&" if "?" in row["url"] else "?") + "format=original"
                response = client.get(url, timeout=120, headers={"Referer": wiki_url + "/"})
                response.raise_for_status()
                if row.get("bytes") and len(response.content) != row["bytes"]:
                    if not same_picture(io.BytesIO(response.content), row):
                        raise ValueError("neither the wiki's size nor its picture")
                    row["served_bytes"] = len(response.content)
                partial = target.with_suffix(target.suffix + ".part")
                partial.write_bytes(response.content)
                partial.rename(target)
                # A steady trickle. Six workers with no pause fetched 1,951 of
                # 3,331 files and lost 1,306 to the host's throttle, and a
                # second fetcher running beside the first starved both.
                time.sleep(pause)
                return "fetched"
            except Exception:  # noqa: BLE001 - retried, then counted
                # Doubling: the throttle lifts after a quiet spell, and
                # hammering it at a fixed interval keeps it shut.
                time.sleep(min(120, 4 * 2 ** attempt))
        return "failed"

    pause = args.pause
    if args.download:
        # Portraits first: they are few, and the scene pass cannot name anyone
        # without them, while a gallery image missing for an hour costs nothing.
        rows.sort(key=lambda r: (not any(s["kind"] == args.first for s in r["subjects"]), r["file"]))
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            outcomes = list(pool.map(fetch, rows))
        counts = {key: outcomes.count(key) for key in sorted(set(outcomes))}
        print("download:", counts, flush=True)
        for row, outcome in zip(rows, outcomes):
            if outcome in ("failed", "absent"):
                row.pop("path", None)
                row["status"] = outcome

    with (out_dir / "images.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    subjects: dict[str, int] = {}
    for row in rows:
        for page in {s["page"] for s in row["subjects"]}:
            subjects[page] = subjects.get(page, 0) + 1
    top = sorted(subjects.items(), key=lambda kv: -kv[1])[:12]
    print(f"wrote {out_dir / 'images.jsonl'}: {len(rows)} rows, {len(subjects)} subject pages; most pictured: {top}")


if __name__ == "__main__":
    main()
