"""The manga, read page by page: panels, who is in them, what they show, and
every balloon word for word.

The wiki paraphrases; the anime's subtitles are the adaptation's wording. The
printed page is the source both come from, and it is the only place a line of
dialogue exists exactly as written, with a page and a panel to cite. It is
also a second witness: where a page and a wiki line disagree on who did
something, one of them is wrong, and that is a better check than reading the
same wiki sentence twice.

The method is the one the owner's ChapterCut workflow settled on for these
pages (Shorts Mania, `analysis/scripting/write_script.py`), kept as it was
measured there:

1. **Read the page whole.** One call a page: its panels in reading order with
   their bounds, who is in each, what it shows, each balloon with its
   speaker. Low effort: with thinking off the same read found a tenth fewer
   panels.
2. **Zoom on every panel.** One call a panel: the page small for context, the
   panel enlarged, and nothing of the first answer. Lettering that is a blur
   on the whole page is legible here.
3. **Merge in code.** The close look supplies the wording. Where the two
   reads name different speakers for the same balloon, the speaker is "?":
   two looks that disagree are not a fact.

The model is told the cast (fixed features and labelled faces, a file the
series keeps in `manga/`) and the names the wiki lists for the chapter, for
spelling. It is NOT given the wiki's synopsis: a page read knowing the plot
reports the plot, and the store would then hold the wiki twice.

Nothing here names a series. A scan's file names carry volume, chapter and
page ("... - c012 (v02) - p045 [tags].jpg"); another naming is one regular
expression in `overrides.yaml` (`manga_file_pattern`).
"""

from __future__ import annotations

import base64
import difflib
import io
import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

PROMPT_VERSION = "manga-2026-11-22.1"
FILE_PATTERN = (
    r"- c(?P<chapter>\d+)(?:x(?P<extra>\d+))? \((?P<volume>v\d+)\) - p(?P<first>\d+)(?:-(?P<last>\d+))?"
    r"(?P<rest>.*)\.(?:jpe?g|png|webp)$"
)
# Bracketed tags a scan puts on pages that are not story.
NOT_STORY_TAGS = frozenset({"cover", "toc", "characters", "credits", "extra", "afterword", "bonus"})
_IGNORED_TAGS = frozenset({"dig", "digital", "hq"})
PAGE_HEIGHT, SPREAD_HEIGHT = 1600, 1800
CONTEXT_HEIGHT, PANEL_HEIGHT = 900, 1300
CONTACTS = ("HITS", "BLOCKED", "DODGED", "MISSES")

LEAD = ("You are reading manga pages so that what they show can be retold exactly as drawn "
        "(pages read right to left, top to bottom).\n")
READ = (
    "Below is ONE page. Write only what is DRAWN, never what you remember of the series. Name people by the CAST "
    "features (a label like 'bald old man' for someone not in the cast). Trace each limb to its body; read each "
    "balloon's tail to find its speaker.\n"
    "Return ONLY JSON:\n"
    '{"kind": "story | not_story", "panels": [{"n": 1, "box": [x0, y0, x1, y1], "place": "where it is, a few words", '
    '"who": ["names of the people in it"], '
    '"action": "<actor> <verb> <target>, one sentence; for a panel of talk or reaction, what it shows", '
    '"contact": "HITS | BLOCKED | DODGED | MISSES | UNCLEAR | NONE", '
    '"text": [{"who": "speaker (balloon tail), Narration for a caption box, Sign for written signs, Sound for a '
    'sound effect", "says": "the balloon or caption, word for word"}], '
    '"open": "what only a later panel or the next page can answer, or empty"}], '
    '"summary": "what happens on this page, one or two sentences"}\n'
    "kind: not_story for a page that is no part of the story (credits, a cover or title illustration, a contents "
    "or character list, an advert): then panels = []. "
    "box = panel bounds as fractions 0-1 of this page (x from the left, y from the top); panels in reading order. "
    "contact: NONE when the panel has no attack. For an attack never guess: HITS needs a visible impact on the "
    "target; if the page does not show how it ends, contact = UNCLEAR and say what is open."
)
ZOOM = (
    "Image 1 is a whole manga page, for context (read right to left). Image 2 is ONE panel of that page, enlarged. "
    "Describe ONLY that panel, only what is drawn in it. Name people by the CAST features; trace each limb to the "
    "body it belongs to; a balloon belongs to whoever its tail points at.\n"
    "Return ONLY JSON:\n"
    '{"place": "where it is, a few words", "who": ["names of the people in it"], '
    '"action": "<actor> <verb> <target>, one sentence; for talk or reaction, what it shows", '
    '"contact": "HITS | BLOCKED | DODGED | MISSES | UNCLEAR | NONE", '
    '"text": [{"who": "speaker (balloon tail), Narration, Sign or Sound", "says": "word for word"}], '
    '"open": "what only a later panel can answer, or empty"}\n'
    "contact: NONE when there is no attack in this panel; HITS only with a visible impact on the target; else UNCLEAR."
)


MARKED = (
    "\nThe panels of this page were marked by hand. There are exactly {count}, in reading order, with these bounds "
    "(fractions of the page, x from the left, y from the top):\n{boxes}\n"
    "Answer for each of them under its number, with its `box` as given. Do not add, merge or split panels."
)


def manga_dir(paths, *parts: str) -> Path:
    return paths.root.joinpath("manga", *parts)


def _tags(rest: str) -> list[str]:
    return [tag.strip() for tag in re.findall(r"[\[{]([^\]}]*)[\]}]", rest)]


def chapter_page(store, chapter: int, extra: int | None, title: str) -> str | None:
    """The wiki's page for a chapter. An extra ("c042x1 [Side Story #2 - ...]")
    is found by its own label and number, never by the chapter it follows."""
    rows = [
        row["title"] for row in store.connection.execute(
            "SELECT title FROM documents WHERE page_type = 'chapter' ORDER BY title")
    ]
    if extra is None:
        wanted = [t for t in rows if re.search(rf"(?<!\d)0*{chapter}$", t)]
        # The main run is the largest family of titles; "Side Story Chapter 004" is not Chapter 4.
        families: dict[str, int] = {}
        for t in rows:
            families[re.sub(r"\s*\d+$", "", t)] = families.get(re.sub(r"\s*\d+$", "", t), 0) + 1
        main = max(families, key=families.get) if families else ""
        return next((t for t in wanted if re.sub(r"\s*\d+$", "", t) == main), None)
    found = re.match(r"\s*(?P<label>[^#\d]+?)\s*#?\s*(?P<number>\d+)", title or "")
    if not found:
        return None
    label, number = found["label"].strip().lower(), int(found["number"])
    return next(
        (t for t in rows if label in t.lower() and re.search(rf"(?<!\d)0*{number}$", t)), None)


def import_series(paths, root: Path, pattern: str = "") -> dict[str, int]:
    """Index every page file under `root` into `manga/pages.json`."""
    from PIL import Image

    from scriptengine.config import load_overrides
    from scriptengine.stores.facts import FactStore

    pattern = pattern or load_overrides(paths).get("manga_file_pattern") or FILE_PATTERN
    matcher = re.compile(pattern, re.IGNORECASE)
    pages: list[dict[str, Any]] = []
    report = {"files": 0, "pages": 0, "unparsed": 0, "story": 0, "chapters": 0, "chapters_on_wiki": 0}
    with FactStore(paths.facts_db) as store:
        wiki: dict[tuple[int, int | None, str], str | None] = {}
        for file in sorted(Path(root).rglob("*")):
            if not file.is_file() or file.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
                continue
            report["files"] += 1
            found = matcher.search(file.name)
            if not found:
                report["unparsed"] += 1
                continue
            tags = _tags(found["rest"])
            kinds = [tag for tag in tags if tag.lower() in NOT_STORY_TAGS]
            names = [tag for tag in tags if tag.lower() not in NOT_STORY_TAGS | _IGNORED_TAGS]
            title = names[0] if names else ""
            chapter = int(found["chapter"])
            extra = int(found["extra"]) if found["extra"] else None
            key = (chapter, extra, title)
            if key not in wiki:
                wiki[key] = chapter_page(store, chapter, extra, title)
            with Image.open(file) as image:
                width, height = image.size
            first = int(found["first"])
            pages.append({
                "id": f"{found['volume']}p{first:03d}", "volume": found["volume"], "chapter": chapter,
                "extra": extra, "page": first, "last": int(found["last"]) if found["last"] else first,
                "title": title, "tags": kinds, "kind": "not_story" if kinds else "story",
                "spread": width > height, "wiki_page": wiki[key], "width": width, "height": height,
                "file": str(file.relative_to(root)),
            })
        report["chapters"] = len(wiki)
        report["chapters_on_wiki"] = sum(1 for page in wiki.values() if page)
    pages.sort(key=lambda page: (page["volume"], page["page"]))
    report["pages"] = len(pages)
    report["story"] = sum(1 for page in pages if page["kind"] == "story")
    target = manga_dir(paths, "pages.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"root": str(root), "pages": pages}, ensure_ascii=False, indent=0), encoding="utf-8")
    return report


def owner_panels(paths, page: dict[str, Any]) -> list[dict[str, Any]] | None:
    """The panels of a page as the owner marked them, when he has.

    `manga/owner_pages/<volume>/p<page>.json` (or `<page id>.json`), in the
    shape his panel marker writes: `{"panels": [{"n", "box", "poly",
    "shows"}]}`, bounds as page fractions. A marked page is read with these
    panels and no others: the model's own panel-finding matched 69% of his
    panels on the pages where the two were compared, and every later step
    (the zoom, the speaker of a balloon) stands on the panel being right.
    `shows`, where he wrote one, replaces the model's account of the panel.
    """
    folder = manga_dir(paths, "owner_pages")
    for file in (folder / page["volume"] / f"p{page['page']:03d}.json", folder / f"{page['id']}.json"):
        if file.exists():
            marked = json.loads(file.read_text(encoding="utf-8")).get("panels") or []
            out = []
            for number, panel in enumerate(marked, start=1):
                box = panel.get("box")
                if not (isinstance(box, list) and len(box) >= 4):
                    continue
                out.append({
                    "n": number, "box": [min(1.0, max(0.0, float(v))) for v in box[:4]],
                    "poly": panel.get("poly") or None, "shows": str(panel.get("shows") or "").strip(),
                })
            return out or None
    return None


def pages(paths) -> tuple[Path, list[dict[str, Any]]]:
    index = json.loads(manga_dir(paths, "pages.json").read_text(encoding="utf-8"))
    return Path(index["root"]), index["pages"]


# ── What the model is shown ────────────────────────────────────────────────


def _picture(image, height: int) -> dict[str, Any]:
    from PIL import Image

    image = image.convert("RGB")
    if image.height > height:
        image = image.resize((round(image.width * height / image.height), height), Image.LANCZOS)
    if image.width > 2 * height:
        image = image.resize((2 * height, round(image.height * 2 * height / image.width)), Image.LANCZOS)
    held = io.BytesIO()
    image.save(held, "JPEG", quality=90)
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(held.getvalue()).decode()}}


def cast_text(paths) -> str:
    """`manga/cast.md`: the fixed features of everyone who can appear. Without
    it the model knows the leads and reads every dark-haired watcher as one."""
    file = manga_dir(paths, "cast.md")
    if not file.exists():
        return ""
    text = re.sub(r"(?s)^# .*?\n\n.*?\n\n", "", file.read_text(encoding="utf-8"), count=1)
    return "CAST (identify people by these fixed features, never by position in the panel):\n" + text.strip() + "\n\n"


def cast_picture(paths, root: Path) -> list[dict[str, Any]]:
    """`manga/cast.json`: labelled face crops from real pages, as one sheet.
    A face is matched to a labelled picture far better than to a description."""
    from PIL import Image, ImageDraw, ImageFont

    file = manga_dir(paths, "cast.json")
    if not file.exists():
        return []
    tiles = json.loads(file.read_text(encoding="utf-8"))["tiles"]
    cell_w, cell_h, columns = 340, 330, 5
    sheet = Image.new("RGB", (columns * cell_w, -(-len(tiles) // columns) * cell_h), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    for index, tile in enumerate(tiles):
        source = next((p for p in (root / tile["page"], root.parent / tile["page"]) if p.exists()), None)
        if source is None:
            continue
        image = Image.open(source).convert("RGB")
        width, height = image.size
        x0, y0, x1, y1 = tile["box"]
        face = image.crop((int(x0 * width), int(y0 * height), int(x1 * width), int(y1 * height)))
        face.thumbnail((cell_w - 10, cell_h - 40))
        x, y = (index % columns) * cell_w, (index // columns) * cell_h
        sheet.paste(face, (x + 5, y + 34))
        draw.rectangle((x, y, x + cell_w - 1, y + cell_h - 1), outline="black")
        draw.text((x + 8, y + 5), tile["name"], fill="black", font=font)
    return [
        {"type": "text", "text": "CAST REFERENCE (labelled faces from other pages; match the people you see to "
                                 "these, not to their position):"},
        _picture(sheet, sheet.height),
    ]


def crop(root: Path, page: dict[str, Any], box: list[float] | None, pad: float = 0.015,
         poly: list[list[float]] | None = None):
    """A panel cut from its page. `poly` is the owner's outline of a panel
    that is not a rectangle: what lies outside it is whited out, so the
    neighbour's balloon in the corner is not read as this panel's."""
    from PIL import Image, ImageDraw

    image = Image.open(root / page["file"])
    if not box:
        return image
    width, height = image.size
    x0, y0, x1, y1 = (max(0.0, box[0] - pad), max(0.0, box[1] - pad), min(1.0, box[2] + pad), min(1.0, box[3] + pad))
    if x1 - x0 < 0.05 or y1 - y0 < 0.05:
        return image   # a degenerate box from the model: the whole page is safer
    left, top = int(x0 * width), int(y0 * height)
    out = image.crop((left, top, int(x1 * width), int(y1 * height)))
    if poly and len(poly) >= 3:
        mask = Image.new("L", out.size, 0)
        ImageDraw.Draw(mask).polygon([(x * width - left, y * height - top) for x, y in poly], fill=255)
        out = Image.composite(out.convert("RGB"), Image.new("RGB", out.size, "white"), mask)
    return out


def _json_in(text: str) -> dict[str, Any] | None:
    start, end = (text or "").find("{"), (text or "").rfind("}")
    if start < 0 or end <= start:
        return None
    for candidate in (text[start:end + 1], re.sub(r",\s*([}\]])", r"\1", text[start:end + 1])):
        try:
            loaded = json.loads(candidate)
            return loaded if isinstance(loaded, dict) else None
        except ValueError:
            continue
    return None


def _text(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list):
        return []
    return [
        {"who": str(item.get("who") or "").strip(), "says": str(item.get("says") or "").strip()}
        for item in value if isinstance(item, dict) and str(item.get("says") or "").strip()
    ]


def _who(value: Any) -> list[str]:
    if isinstance(value, str):
        value = re.split(r"\s*,\s*|\s+and\s+", value)
    return [str(name).strip() for name in (value or []) if str(name).strip()]


def _contact(value: Any) -> str:
    value = str(value or "").upper().strip()
    return value if value in CONTACTS or value == "UNCLEAR" else "NONE"


def _panel(entry: dict[str, Any], number: int, box: list[float] | None = None) -> dict[str, Any]:
    return {
        "n": number, **({"box": box} if box is not None else {}),
        "place": str(entry.get("place") or "").strip(), "who": _who(entry.get("who")),
        "action": str(entry.get("action") or "").strip(), "contact": _contact(entry.get("contact")),
        "text": _text(entry.get("text")), "open": str(entry.get("open") or "").strip(),
    }


def _stage_file(paths, stage: str, volume: str) -> Path:
    return manga_dir(paths, stage, f"{volume}.jsonl")


def _stored(paths, stage: str) -> dict[Any, dict[str, Any]]:
    """Records of one stage under the current prompt: read by page id, zoom
    by (page id, panel)."""
    out: dict[Any, dict[str, Any]] = {}
    folder = manga_dir(paths, stage)
    if not folder.exists():
        return out
    for file in sorted(folder.glob("*.jsonl")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("prompt_version") != PROMPT_VERSION:
                continue
            out[record["id"] if stage == "read" else (record["id"], record["n"])] = record
    return out


def _names_for(store, cache: dict[str | None, str], wiki_page: str | None) -> str:
    """The wiki's names for a chapter, for spelling only."""
    if wiki_page not in cache:
        names: list[str] = []
        if wiki_page:
            names = [
                row["name"] for row in store.connection.execute(
                    "SELECT t.name AS name FROM edges e JOIN nodes s ON s.id = e.source_id"
                    " JOIN nodes t ON t.id = e.target_id JOIN documents d ON d.id = t.document_id"
                    " WHERE s.name = ? COLLATE NOCASE AND d.page_type IN ('character', 'creature')"
                    " GROUP BY t.name ORDER BY MIN(e.id)", (wiki_page,),
                )
            ][:40]
        cache[wiki_page] = (
            "People who appear in this chapter, in order (wiki; use these spellings): " + ", ".join(names) + "\n\n"
            if names else ""
        )
    return cache[wiki_page]


def read_series(paths, settings=None, stage: str = "read", effort: str = "low", workers: int = 8,
                limit: int = 0, only: str = "", marked_only: bool = False) -> dict[str, int]:
    """Stage `read`: one call a page. Stage `zoom`: one call a panel of every
    page already read. Both resume; `only` keeps to one volume ("v03");
    `marked_only` keeps to pages whose panels the owner has marked."""
    import httpx

    from scriptengine.config import get_settings
    from scriptengine.stores.facts import FactStore

    if stage not in ("read", "zoom"):
        raise ValueError("stage is read or zoom")
    settings = settings or get_settings()
    root, index = pages(paths)
    lead = LEAD + cast_text(paths)
    faces = cast_picture(paths, root)
    report = {"asked": 0, "answered": 0, "failed": 0, "already": 0, "panels": 0, "not_story": 0}
    done = _stored(paths, stage)
    jobs: list[tuple[dict[str, Any], dict[str, Any] | None, str]] = []
    with FactStore(paths.facts_db) as store:
        names: dict[str | None, str] = {}
        # With no hand-made cast sheet (`manga/cast.json`), each chapter's people are shown from the wiki's own
        # pictures of them (manga_story.face_sheet); built here, in the thread that holds the store.
        chapter_faces: dict[str | None, list[dict[str, Any]]] = {}
        if not faces:
            from scriptengine import manga_story

            for page in index:
                if page["wiki_page"] not in chapter_faces:
                    chapter_faces[page["wiki_page"]] = manga_story.chapter_faces(paths, store, page["wiki_page"])
        if stage == "read":
            for page in index:
                if only and page["volume"] != only:
                    continue
                marks = owner_panels(paths, page)
                if marked_only and not marks:
                    continue
                # A page read before it was marked is read again with the marks.
                if page["id"] in done and bool(done[page["id"]].get("marked")) == bool(marks):
                    report["already"] += 1
                    continue
                jobs.append((page, None, _names_for(store, names, page["wiki_page"])))
        else:
            read = _stored(paths, "read")
            by_id = {page["id"]: page for page in index}
            for page_id, record in read.items():
                page = by_id.get(page_id)
                if page is None or (only and page["volume"] != only):
                    continue
                if marked_only and not record.get("marked"):
                    continue
                for panel in record.get("panels") or []:
                    box = panel.get("box") or [0, 0, 1, 1]
                    if box[2] - box[0] <= 0.05 or box[3] - box[1] <= 0.04:
                        continue
                    # A zoom made on other bounds (before the page was marked) is not this panel's.
                    held = done.get((page_id, panel["n"]))
                    if held is not None and held.get("of_box", box) == box:
                        report["already"] += 1
                        continue
                    jobs.append((page, panel, _names_for(store, names, page["wiki_page"])))
    if limit:
        jobs = jobs[:limit]
    client = httpx.Client(timeout=settings.llm_timeout_seconds * 4)
    base = (settings.llm_base_url or "").rstrip("/")

    def ask(content: list[dict[str, Any]], budget: int) -> dict[str, Any] | None:
        body: dict[str, Any] = {
            "model": settings.llm_model, "temperature": 0.0, "max_tokens": budget, "stream": False,
            "messages": [{"role": "user", "content": content}],
        }
        if effort and effort != "default":
            body["reasoning_effort"] = effort
        for _ in (1, 2):   # an answer that is no JSON is asked once more
            try:
                response = client.post(f"{base}/chat/completions", json=body)
                response.raise_for_status()
                found = _json_in(response.json()["choices"][0]["message"].get("content") or "")
            except Exception:  # noqa: BLE001 - retried, then counted
                found = None
            if found is not None:
                return found
        return None

    def one(job):
        page, panel, spelled = job
        opening = [{"type": "text", "text": lead + spelled}] + (faces or chapter_faces.get(page["wiki_page"]) or [])
        if panel is None:
            marks = owner_panels(paths, page)
            question = READ
            if marks:
                question += MARKED.format(count=len(marks), boxes="\n".join(
                    f"{mark['n']}: {[round(v, 3) for v in mark['box']]}" for mark in marks))
            answer = ask(opening + [
                {"type": "text", "text": "THE PAGE:"},
                _picture(crop(root, page, None), SPREAD_HEIGHT if page["spread"] else PAGE_HEIGHT),
                {"type": "text", "text": question},
            ], 8000)
            if answer is None or not isinstance(answer.get("panels"), list):
                return page, None
            not_story = str(answer.get("kind") or "").strip().lower() == "not_story" and not marks
            panels = []
            if marks:
                # The owner's panels, each with what the model said under its number.
                said = {}
                for entry in answer["panels"]:
                    if isinstance(entry, dict) and str(entry.get("n", "")).isdigit():
                        said.setdefault(int(entry["n"]), entry)
                for mark in marks:
                    held = _panel(said.get(mark["n"], {}), mark["n"], mark["box"])
                    held.update({key: mark[key] for key in ("poly", "shows") if mark.get(key)})
                    panels.append(held)
            else:
                for number, entry in enumerate(answer["panels"], start=1):
                    if not isinstance(entry, dict):
                        continue
                    box = entry.get("box")
                    ok = isinstance(box, list) and len(box) >= 4 and all(isinstance(v, (int, float)) for v in box[:4])
                    box = [min(1.0, max(0.0, float(v))) for v in box[:4]] if ok else [0.0, 0.0, 1.0, 1.0]
                    panels.append(_panel(entry, number, box))
            return page, {
                "id": page["id"], "prompt_version": PROMPT_VERSION, "kind": "not_story" if not_story else "story",
                "panels": [] if not_story else panels, "summary": str(answer.get("summary") or "").strip(),
                **({"marked": True} if marks else {}),
            }
        answer = ask(opening + [
            {"type": "text", "text": "THE PAGE (context):"}, _picture(crop(root, page, None), CONTEXT_HEIGHT),
            {"type": "text", "text": "THE PANEL, enlarged:"}, _picture(crop(root, page, panel["box"], poly=panel.get("poly")), PANEL_HEIGHT),
            {"type": "text", "text": ZOOM},
        ], 4000)
        if answer is None:
            return page, None
        return page, {"id": page["id"], "prompt_version": PROMPT_VERSION, **_panel(answer, panel["n"]),
                      "of_box": panel["box"]}

    report["asked"] = len(jobs)
    manga_dir(paths, stage).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for page, record in pool.map(one, jobs):
            if record is None:
                report["failed"] += 1
                continue
            with _stage_file(paths, stage, page["volume"]).open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            report["answered"] += 1
            if stage == "read":
                report["panels"] += len(record["panels"])
                report["not_story"] += record["kind"] == "not_story"
    return report


# ── Merge and store ────────────────────────────────────────────────────────


def _flat(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", (text or "").lower())


def _same_person(a: str, b: str) -> bool:
    a, b = _flat(a), _flat(b)
    return bool(a) and bool(b) and (a in b or b in a)


def merge(panel: dict[str, Any], close: dict[str, Any] | None) -> dict[str, Any]:
    """One panel from its two reads. The close look gives the wording; a
    contact the two do not share is UNCLEAR; a balloon whose speaker the two
    name differently has the speaker "?"."""
    if panel.get("shows"):
        # The owner wrote what this panel shows: that is what it shows.
        panel = {**panel, "action": panel["shows"]}
        close = {**close, "action": panel["shows"]} if close else close
    if not close:
        return {**panel, "reads": 1}
    out = dict(panel)
    first, second = panel["contact"], close["contact"]
    if first in CONTACTS and second in CONTACTS and first != second:
        out["contact"] = "UNCLEAR"
    elif second == "NONE":
        out["contact"] = "NONE"
    elif "UNCLEAR" in (first, second):
        out["contact"] = "UNCLEAR"
    else:
        out["contact"] = second
    text = [dict(line) for line in close["text"]]
    for line in text:
        match = max(
            panel["text"], default=None,
            key=lambda held: difflib.SequenceMatcher(None, _flat(held["says"]), _flat(line["says"])).ratio(),
        )
        if match is not None and difflib.SequenceMatcher(
            None, _flat(match["says"]), _flat(line["says"])
        ).ratio() >= 0.55 and not _same_person(match["who"], line["who"]):
            line["who"] = "?"
    # People both reads name; a name only one read gives is left to the action text.
    seen = [name for name in close["who"] if any(_same_person(name, other) for other in panel["who"])]
    out.update(
        who=seen, action=close["action"] or panel["action"], place=close["place"] or panel["place"],
        text=text or panel["text"], open=close["open"] or panel["open"], reads=2,
        who_first=panel["who"], who_close=close["who"],
    )
    return out


def store_path(paths) -> Path:
    return paths.root / "manga.db"


def build_store(paths) -> dict[str, int]:
    """`manga.db`: pages, panels and lines, rebuilt whole from the files."""
    _, index = pages(paths)
    read, zoom = _stored(paths, "read"), _stored(paths, "zoom")
    target = store_path(paths)
    if target.exists():
        target.unlink()
    db = sqlite3.connect(target)
    db.executescript(
        """
        CREATE TABLE pages(id TEXT PRIMARY KEY, volume TEXT, chapter INTEGER, extra INTEGER, page INTEGER,
            last INTEGER, title TEXT, wiki_page TEXT, kind TEXT, summary TEXT, file TEXT);
        CREATE TABLE panels(page_id TEXT, n INTEGER, x0 REAL, y0 REAL, x1 REAL, y1 REAL, place TEXT, who TEXT,
            action TEXT, contact TEXT, open TEXT, reads INTEGER, PRIMARY KEY (page_id, n));
        CREATE TABLE lines(page_id TEXT, panel INTEGER, idx INTEGER, speaker TEXT, text TEXT,
            PRIMARY KEY (page_id, panel, idx));
        CREATE VIRTUAL TABLE search USING fts5(kind, page_id, ref, text);
        """
    )
    counts = {"pages": 0, "read": 0, "panels": 0, "panels_read_twice": 0, "lines": 0, "lines_speaker_unsure": 0}
    for page in index:
        record = read.get(page["id"])
        kind = (record or {}).get("kind") or page["kind"]
        db.execute("INSERT INTO pages VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
            page["id"], page["volume"], page["chapter"], page["extra"], page["page"], page["last"],
            page["title"], page["wiki_page"], kind, (record or {}).get("summary"), page["file"],
        ))
        counts["pages"] += 1
        if record is None:
            continue
        counts["read"] += 1
        if record.get("summary"):
            db.execute("INSERT INTO search VALUES ('page', ?, '', ?)", (page["id"], record["summary"]))
        for panel in record.get("panels") or []:
            merged = merge(panel, zoom.get((page["id"], panel["n"])))
            box = merged.get("box") or [0, 0, 1, 1]
            db.execute("INSERT INTO panels VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                page["id"], merged["n"], *box[:4], merged["place"], json.dumps(merged["who"], ensure_ascii=False),
                merged["action"], merged["contact"], merged["open"], merged["reads"],
            ))
            counts["panels"] += 1
            counts["panels_read_twice"] += merged["reads"] == 2
            db.execute("INSERT INTO search VALUES ('panel', ?, ?, ?)", (
                page["id"], str(merged["n"]), " ".join([merged["place"], " ".join(merged["who"]), merged["action"]]),
            ))
            for position, line in enumerate(merged["text"]):
                db.execute("INSERT INTO lines VALUES (?,?,?,?,?)", (
                    page["id"], merged["n"], position, line["who"], line["says"]))
                counts["lines"] += 1
                counts["lines_speaker_unsure"] += line["who"] in ("?", "")
                db.execute("INSERT INTO search VALUES ('line', ?, ?, ?)", (
                    page["id"], f"{merged['n']}.{position}", line["says"]))
    from scriptengine import manga_story   # digest, flow and ground, where those stages have run

    counts.update(manga_story.store_story(paths, db))
    db.commit()
    db.close()
    return counts


def find(paths, query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Panels and lines matching `query`, each with its volume, chapter and page."""
    db = sqlite3.connect(f"file:{store_path(paths)}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    terms = " OR ".join(f'"{word}"' for word in re.findall(r"\w+", query))
    rows = db.execute(
        "SELECT s.kind, s.page_id, s.ref, s.text, p.volume, p.chapter, p.page, p.wiki_page FROM search s"
        " JOIN pages p ON p.id = s.page_id WHERE search MATCH ? ORDER BY rank LIMIT ?", (terms, limit),
    ).fetchall() if terms else []
    db.close()
    return [dict(row) for row in rows]
