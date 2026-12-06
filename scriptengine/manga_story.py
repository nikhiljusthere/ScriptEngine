"""The manga understood as a story: what carries from panel to panel, why a page happens, and how a reading stands
against the wiki and the anime.

`manga.py` reads a page whole and then every panel alone. Each of those looks at one picture and cannot answer what
the owner asked for (2026-12-06): a blow thrown in panel 3 lands in panel 4; a parasite hides because of what a
neighbour said twelve pages back; a scene pays off a promise from three chapters earlier. Three more stages:

1. **digest** (text, one call a chapter). What the chapter's pages showed, retold from the manga's own reads, so a
   later page can be told the story so far without the wiki. Built from the merged read+zoom accounts only.
2. **flow** (vision, one call a page). The page with its panels numbered on it, the previous page's last panel,
   every panel's merged account in order, the earlier pages of this chapter and the digests of every earlier
   chapter. For each panel: what it continues from the panel before, what it adds, the outcome of something begun
   earlier, and why it happens, with the chapter it goes back to where the cause lies there. For the page: what
   happens and why. The wiki is still not shown: a page read knowing the plot reports the plot (manga.py).
3. **ground** (text, one call a page, after the blind reads). The page as read against the wiki chapter's own
   summary and the anime's subtitle lines that adapt its balloons: each panel `agrees`, `contradicts` or
   `not_covered`. Nothing is overwritten: a contradiction is a flag for a look. A balloon's speaker is settled by
   code only where two unlike witnesses agree (playbook rule): the anime's labelled speaker for the matching
   subtitle line, and one of the two page reads.

Order: `read` and `zoom` (manga.py), then `digest`, `flow`, `ground`; each resumes, and each record carries the
prompt version so a changed prompt re-asks. Nothing here names a series.
"""

from __future__ import annotations

import difflib
import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from scriptengine import manga

STORY_VERSION = "manga-story-2026-12-06.2"

DIGEST = (
    "Below are the pages of ONE manga chapter as a reader recorded them: for each page, its panels in reading order "
    "(who is in it, what happens, what is said). Retell the chapter as one connected account, 120 to 220 words: who "
    "does what, in order, and why where the pages show why; name the people; keep every event that a later chapter "
    "could refer back to (a death, a discovery, a promise, a wound, a secret learned, someone meeting someone). "
    "Only what the pages record; no guessing about the series.\n"
    'Return ONLY JSON: {"digest": "...", "threads": ["a thing left open at the end of the chapter", "..."]}'
)

FLOW = (
    "You are reading ONE manga page as part of a story. Pages read right to left, top to bottom; the panels are "
    "numbered on the page in reading order, and panel n+1 follows panel n in time unless the page shows otherwise.\n"
    "Given: the story so far (earlier chapters), this chapter's earlier pages, the last panel of the previous page, "
    "and what was recorded of each panel of this page. Work out the continuity:\n"
    "- continues: what this panel carries on from the panel before it (or from the previous page for panel 1): the "
    "same blow, the same conversation, a reaction to it. Empty if it starts something new.\n"
    "- adds: what happens in this panel, as the next step of that sequence, one sentence.\n"
    "- result: the outcome of something begun in an earlier panel or page that this panel shows (a blow lands or is "
    "dodged, a question is answered, a plan works). Empty if none.\n"
    "- why: why it happens, if the pages so far show why. If the cause is on an earlier page or chapter, say what "
    "it is and give that chapter number in refers_to. Empty rather than a guess.\n"
    "Also, for the page: story = what happens on this page and why, 2 to 4 sentences, connected to what came "
    "before; open = what the page leaves unanswered.\n"
    "Correct the recorded panels only where the page itself plainly shows otherwise (wrong person, wrong speaker); "
    "say so in fixes.\n"
    'Return ONLY JSON: {"panels": [{"n": 1, "continues": "", "adds": "", "result": "", "why": "", '
    '"refers_to": [{"chapter": 0, "what": ""}]}], "story": "", "open": "", '
    '"fixes": [{"n": 1, "field": "who | action | speaker", "was": "", "is": "", "because": ""}]}'
)

GROUND = (
    "A manga page was read by a vision model without the wiki. Below: what it recorded (per panel, with the page's "
    "continuity), the wiki's summary of this chapter, and anime subtitle lines whose wording matches the page's "
    "balloons (with the anime's speaker label and what the anime shows at that moment: the same scene drawn again, "
    "a second witness for who is there and what they do). For each panel decide how the reading stands against "
    "the wiki:\n"
    "- agrees: the wiki tells the same thing (same people, same act, same outcome).\n"
    "- contradicts: the wiki tells it differently (another person does it, another outcome, another speaker). Say "
    "exactly what differs.\n"
    "- not_covered: the wiki does not mention it (most small panels).\n"
    "The page is the primary source and the wiki a paraphrase: a detail the wiki leaves out is not_covered, not a "
    "contradiction. Never rewrite the reading.\n"
    "The anime is an adaptation, not a copy: it draws people in another style, cuts some manga scenes, adds scenes "
    "of its own, and moves or rewords lines. A panel with no matching subtitle is a scene the anime may not have; "
    "an anime moment that does not fit the page may be the anime's own. Neither is a contradiction: use the anime "
    "only where it plainly shows the same moment.\n"
    'Return ONLY JSON: {"panels": [{"n": 1, "wiki": "agrees | contradicts | not_covered", "note": ""}], '
    '"page": "agrees | contradicts | mixed | not_covered"}'
)

VERDICTS = ("agrees", "contradicts", "not_covered")

IDENTIFY = (
    "Some people on this manga page could not be named for sure: the two earlier looks disagreed, or only "
    "described them. Name each one, using every clue the page and the references give, as a careful reader would:\n"
    "1. the FACE SHEET: the wiki's own pictures of the people in this chapter; match face, hair, eyes, build, "
    "clothes, age (anime-art pictures are drawn differently from the manga: go by lasting features);\n"
    "2. the same person elsewhere: the people named for sure on this page and the pages around it, by outfit and "
    "look (the person in the school uniform with the same haircut in panel 2 is the one in panel 5);\n"
    "3. the wiki's summary of this chapter: who is in the scene and what each does;\n"
    "4. what the panel shows them doing or saying.\n"
    "Name a person only when the clues point to one name. A crowd, a passer-by or someone the clues do not settle "
    "stays a short description (\"a schoolboy\"); give no name rather than a guess.\n"
    'Return ONLY JSON: {"panels": [{"n": 1, "who": ["final list of everyone in the panel"], '
    '"named": [{"was": "how the earlier look put it", "is": "the name, or a description", '
    '"by": "face sheet | outfit in panel N | wiki summary | what they say | unsettled", "sure": true}]}]}'
)


# ── Inputs ──────────────────────────────────────────────────────────────────


def _records(paths, stage: str, version: str) -> dict[Any, dict[str, Any]]:
    folder = manga.manga_dir(paths, stage)
    out: dict[Any, dict[str, Any]] = {}
    if not folder.exists():
        return out
    for file in sorted(folder.glob("*.jsonl")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                if record.get("prompt_version") == version:
                    out[record["id"]] = record
    return out


def merged_pages(paths, identified: bool = True) -> dict[str, list[dict[str, Any]]]:
    """Every read page's panels, each merged from its two reads (manga.merge), with the identify stage's names
    where it settled them."""
    read, zoom = manga._stored(paths, "read"), manga._stored(paths, "zoom")
    named = _records(paths, "identify", STORY_VERSION) if identified else {}
    out = {}
    for page_id, record in read.items():
        if record.get("kind") == "not_story":
            continue
        panels = [manga.merge(panel, zoom.get((page_id, panel["n"]))) for panel in record.get("panels") or []]
        fixes = {p["n"]: p for p in (named.get(page_id) or {}).get("panels") or []}
        for panel in panels:
            if panel["n"] in fixes and fixes[panel["n"]]["who"]:
                panel["who_agreed"] = panel["who"]
                panel["who"] = fixes[panel["n"]]["who"]
        out[page_id] = panels
    return out


# ── Who is who: the wiki's own pictures ─────────────────────────────────────


def known_people(store) -> set[str]:
    return {row["title"] for row in store.connection.execute(
        "SELECT title FROM documents WHERE page_type IN ('character', 'creature')")}


def _image_paths(paths) -> dict[str, Path]:
    """The wiki's file names (any case of the first letter, spaces or underscores) to the downloaded files."""
    file = paths.root / "images" / "images.jsonl"
    out: dict[str, Path] = {}
    if not file.exists():
        return out
    for line in file.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("path"):
            local = Path(row["path"])
            local = local if local.is_absolute() else paths.root / "images" / local
            out[_file_key(row["file"])] = local
    return out


def _file_key(name: str) -> str:
    name = re.sub(r"^(?:File|Image):", "", name.strip(), flags=re.I).replace("_", " ").strip()
    return name[:1].upper() + name[1:]


_IMAGE = re.compile(r"([^|\n=\[\]{}<>]+?\.(?:png|jpe?g|gif|webp))", re.I)


def portrait_files(paths, title: str) -> list[str]:
    """A character page's own pictures of the character, manga ones first.

    The infobox fields whose name says manga and image (`mangaImage`; a <gallery> in it gives one per age) come
    first; then the other infobox image fields, except live-action ones. Which field is which is read from the
    field names, so no wiki's template is named here."""
    file = paths.wikitext / f"{title.replace('/', '_').replace(':', '_')}.json"
    if not file.exists():
        return []
    text = json.loads(file.read_text(encoding="utf-8")).get("wikitext") or ""
    head = text.split("\n==", 1)[0]
    fields = re.findall(r"(?ms)^\|\s*([^=|\n]+?)\s*=\s*(.*?)(?=^\||^}})", head)
    manga_first, rest = [], []
    for key, value in fields:
        low = key.lower()
        if not any(word in low for word in ("image", "picture", "img")) or "live" in low:
            continue
        found = [_file_key(name) for name in _IMAGE.findall(value)]
        (manga_first if "manga" in low else rest).extend(found)
    return list(dict.fromkeys(manga_first + rest))


def portraits(paths, title: str) -> tuple[list[str], list[str]]:
    """(manga pictures, other pictures) of a character, as `portrait_files` finds them. The anime draws people
    differently from the manga (owner, 2026-12-06), so the sheet says which art a picture is."""
    file = paths.wikitext / f"{title.replace('/', '_').replace(':', '_')}.json"
    if not file.exists():
        return [], []
    text = json.loads(file.read_text(encoding="utf-8")).get("wikitext") or ""
    head = text.split("\n==", 1)[0]
    manga_art, other = [], []
    for key, value in re.findall(r"(?ms)^\|\s*([^=|\n]+?)\s*=\s*(.*?)(?=^\||^}})", head):
        low = key.lower()
        if not any(word in low for word in ("image", "picture", "img")) or "live" in low:
            continue
        (manga_art if "manga" in low else other).extend(_file_key(n) for n in _IMAGE.findall(value))
    return list(dict.fromkeys(manga_art)), [f for f in dict.fromkeys(other) if f not in manga_art]


def face_sheet(paths, names: list[str], per_person: int = 2):
    """One labelled sheet of the wiki's pictures of `names`, or None when none is on disk."""
    from PIL import Image, ImageDraw, ImageFont

    on_disk = _image_paths(paths)
    tiles: list[tuple[str, Path]] = []
    for name in names:
        manga_art, other = portraits(paths, name)
        found = [(f"{name} (manga)", on_disk[f]) for f in manga_art if f in on_disk]
        if not found:
            # Only where the wiki has no manga picture on disk: anime art, labelled as such.
            found = [(f"{name} (anime art)", on_disk[f]) for f in other if f in on_disk]
        tiles.extend(found[:per_person])
    if not tiles:
        return None
    cell_w, cell_h, columns = 300, 360, 6
    sheet = Image.new("RGB", (columns * cell_w, -(-len(tiles) // columns) * cell_h), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for index, (name, path) in enumerate(tiles):
        try:
            picture = Image.open(path)
            picture.seek(0)
            picture = picture.convert("RGB")
        except Exception:  # noqa: BLE001 - a broken download is left out
            continue
        picture.thumbnail((cell_w - 10, cell_h - 36))
        x, y = (index % columns) * cell_w, (index // columns) * cell_h
        sheet.paste(picture, (x + 5, y + 30))
        draw.rectangle((x, y, x + cell_w - 1, y + cell_h - 1), outline="black")
        draw.text((x + 6, y + 5), name[:34], fill="black", font=font)
    return sheet


_SHEETS: dict[tuple[str, str | None], list[dict[str, Any]]] = {}


def chapter_faces(paths, store, wiki_page: str | None) -> list[dict[str, Any]]:
    """The face sheet of the people the wiki lists for a chapter, as message content (cached)."""
    key = (str(paths.root), wiki_page)
    if key not in _SHEETS:
        names = chapter_people(store, wiki_page)
        sheet = face_sheet(paths, names) if names else None
        _SHEETS[key] = [] if sheet is None else [
            {"type": "text", "text": "FACE SHEET (the wiki's own pictures of the people in this chapter; match the "
                                     "people you see to these by face, hair and clothes, never by position). A "
                                     "picture labelled 'anime art' is drawn in the anime's style, which differs from "
                                     "the manga's: match it by lasting features (hairstyle, glasses, scars, build, "
                                     "age), not the exact drawing. A character also changes across the series "
                                     "(age, haircut, clothes):"},
            manga._picture(sheet, min(sheet.height, 1400)),
        ]
    return _SHEETS[key]


def chapter_people(store, wiki_page: str | None) -> list[str]:
    if not wiki_page:
        return []
    known = known_people(store)
    return [
        row["name"] for row in store.connection.execute(
            "SELECT t.name AS name FROM edges e JOIN nodes s ON s.id = e.source_id"
            " JOIN nodes t ON t.id = e.target_id JOIN documents d ON d.id = t.document_id"
            " WHERE s.name = ? COLLATE NOCASE AND d.page_type IN ('character', 'creature')"
            " GROUP BY t.name ORDER BY MIN(e.id)", (wiki_page,))
        if row["name"] in known
    ][:24]


def unsure_people(panel: dict[str, Any], known: set[str]) -> list[str]:
    """The people of a panel not named for sure: named by one read and not the other, or by a description
    rather than a wiki page's name."""
    agreed = panel.get("who") or []
    either = (panel.get("who_first") or []) + (panel.get("who_close") or [])
    lower = {name.lower() for name in known}
    out = [n for n in either if not any(manga._same_person(n, a) for a in agreed)]
    out += [n for n in agreed if n.lower() not in lower]
    return list(dict.fromkeys(out))


def panel_text(panel: dict[str, Any]) -> str:
    said = " / ".join(f'{line["who"] or "?"}: "{line["says"]}"' for line in panel.get("text") or [])
    who = ", ".join(panel.get("who") or panel.get("who_first") or [])
    contact = panel.get("contact")
    return (f'{panel["n"]}. [{who}] {panel.get("action", "")}'
            + (f" (contact: {contact})" if contact and contact != "NONE" else "")
            + (f" | {said}" if said else ""))


def page_text(panels: list[dict[str, Any]]) -> str:
    return "\n".join(panel_text(panel) for panel in panels)


def chapter_key(page: dict[str, Any]) -> tuple[int, int]:
    return (page["chapter"], page["extra"] or 0)


def numbered_page(root: Path, page: dict[str, Any], panels: list[dict[str, Any]]):
    """The page with every panel's outline and number drawn on it, so the model says "panel 4" of the right one."""
    from PIL import Image, ImageDraw, ImageFont

    image = Image.open(root / page["file"]).convert("RGB")
    width, height = image.size
    draw = ImageDraw.Draw(image, "RGBA")
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(40, width // 22))
    except OSError:
        font = ImageFont.load_default()
    for panel in panels:
        box = panel.get("box") or [0, 0, 1, 1]
        outline = panel.get("poly") or [[box[0], box[1]], [box[2], box[1]], [box[2], box[3]], [box[0], box[3]]]
        draw.line([(x * width, y * height) for x, y in outline + outline[:1]], fill=(230, 30, 30, 255),
                  width=max(4, width // 400))
        x, y = box[0] * width + width * 0.012, box[1] * height + height * 0.008
        label = str(panel["n"])
        right, bottom = draw.textbbox((x, y), label, font=font)[2:]
        draw.rectangle((x - 6, y - 4, right + 6, bottom + 6), fill=(230, 30, 30, 235))
        draw.text((x, y), label, fill="white", font=font)
    return image


def wiki_chapter(store, wiki_page: str | None) -> tuple[str, str | None]:
    """The wiki chapter's own summary paragraphs, and the episode its infobox names."""
    if not wiki_page:
        return "", None
    rows = store.connection.execute(
        "SELECT c.level, c.breadcrumb, c.text FROM chunks c JOIN documents d ON d.id = c.document_id"
        " WHERE d.title = ? ORDER BY c.id", (wiki_page,)).fetchall()
    head = next((row["text"] for row in rows if row["level"] == 0), "")
    episode = re.search(r"^Episode:\s*(.+)$", head, re.M)
    body = [row["text"] for row in rows if row["level"] == 2]
    return "\n".join(body), (episode.group(1).strip() if episode else None)


_WORD = re.compile(r"[a-z0-9']+")


def _words(text: str) -> list[str]:
    return _WORD.findall((text or "").lower().replace("\\n", " "))


def subtitle_matches(transcripts: Path, balloons: list[tuple[int, int, str]], episodes: list[str],
                     threshold: float = 0.55) -> dict[tuple[int, int], dict[str, Any]]:
    """For each balloon (panel, index, words) the anime subtitle line it adapts, by wording, within the episodes
    the chapter's infobox names (and the ones either side, where an adaptation runs on). Code only.

    The scan's translation and the subtitles' are different translations of one line, so the match is loose: a
    line counts when its words and the balloon's overlap by `threshold` (Dice) or read alike by the same ratio.
    """
    if not transcripts.exists() or not balloons:
        return {}
    db = sqlite3.connect(f"file:{transcripts}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    marks = ",".join("?" * len(episodes)) if episodes else ""
    rows = db.execute(
        "SELECT episode, ts, speaker, text FROM lines WHERE kind = 'line'"
        + (f" AND episode IN ({marks})" if marks else ""), episodes).fetchall()
    db.close()
    lines = [(row, set(_words(row["text"])), " ".join(_words(row["text"]))) for row in rows]
    out: dict[tuple[int, int], dict[str, Any]] = {}
    for n, index, text in balloons:
        words = set(_words(text))
        flat = " ".join(_words(text))
        if len(words) < 3:
            continue   # "Huh?" matches everything
        best, score = None, 0.0
        for row, other, other_flat in lines:
            if not other:
                continue
            dice = 2 * len(words & other) / (len(words) + len(other))
            if dice < threshold * 0.6:
                continue
            ratio = max(dice, difflib.SequenceMatcher(None, flat, other_flat).ratio())
            if ratio > score:
                best, score = row, ratio
        if best is not None and score >= threshold:
            out[(n, index)] = {"episode": best["episode"], "ts": best["ts"], "speaker": best["speaker"],
                               "text": best["text"], "score": round(score, 3)}
    return out


def _seconds(ts: str) -> float | None:
    parts = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", ts or "")]
    if not parts:
        return None
    total = 0.0
    for part in parts:
        total = total * 60 + part
    return total


def anime_at(anime_db: Path, episode: str, ts: str) -> dict[str, Any] | None:
    """What the anime shows when a subtitle line is spoken: its scene's summary and the shot's description, from
    `anime.db` (anime_scenes.build_store). The owner's second witness for a panel (2026-12-06): the anime adapts
    the page, so the shot under the matching line is the same moment drawn again."""
    seconds = _seconds(ts)
    if seconds is None or not anime_db.exists():
        return None
    db = sqlite3.connect(f"file:{anime_db}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    shot = db.execute("SELECT shot, scene, characters, action, location FROM shots WHERE episode = ? AND t0 <= ?"
                      " AND t1 > ? LIMIT 1", (episode, seconds + 0.05, seconds + 0.05)).fetchone()
    scene = db.execute("SELECT scene, title, summary FROM scenes WHERE episode = ? AND t0 <= ? AND t1 > ? LIMIT 1",
                       (episode, seconds + 0.05, seconds + 0.05)).fetchone()
    db.close()
    if shot is None and scene is None:
        return None
    return {"shot": shot["shot"] if shot else None, "shot_action": shot["action"] if shot else "",
            "shot_characters": shot["characters"] if shot else "", "scene": scene["scene"] if scene else None,
            "scene_summary": scene["summary"] if scene else ""}


def episode_keys(transcripts: Path, episode_page: str | None) -> list[str]:
    """`Episode 4` (the wiki's page) as the transcript keys of that episode and the ones either side."""
    if not episode_page or not transcripts.exists():
        return []
    found = re.search(r"(\d+)\s*$", episode_page)
    if not found:
        return []
    db = sqlite3.connect(f"file:{transcripts}?mode=ro", uri=True)
    keys = [row[0] for row in db.execute("SELECT DISTINCT episode FROM lines")]
    db.close()
    number = int(found.group(1))
    wanted = []
    for key in keys:
        digits = re.search(r"(\d+)\s*$", key)
        if digits and abs(int(digits.group(1)) - number) <= 1:
            wanted.append(key)
    return wanted


# ── Stages ──────────────────────────────────────────────────────────────────


def _asker(settings, effort: str):
    import httpx

    client = httpx.Client(timeout=settings.llm_timeout_seconds * 4)
    base = (settings.llm_base_url or "").rstrip("/")

    def ask(content: list[dict[str, Any]] | str, budget: int) -> dict[str, Any] | None:
        body: dict[str, Any] = {
            "model": settings.llm_model, "temperature": 0.0, "max_tokens": budget, "stream": False,
            "messages": [{"role": "user", "content": content}],
        }
        if effort and effort != "default":
            body["reasoning_effort"] = effort
        for attempt in (1, 2):
            if attempt == 2:
                # Same request at temperature 0 thinks the same way again: four Parasyte flow pages ran to the
                # 6,000-token cap on every try (2026-12-06). The second try is with thinking off.
                body["reasoning_effort"] = "none"
            try:
                response = client.post(f"{base}/chat/completions", json=body)
                response.raise_for_status()
                found = manga._json_in(response.json()["choices"][0]["message"].get("content") or "")
            except Exception:  # noqa: BLE001 - retried, then counted
                found = None
            if found is not None:
                return found
        return None

    return ask


def _append(paths, stage: str, volume: str, record: dict[str, Any]) -> None:
    folder = manga.manga_dir(paths, stage)
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{volume}.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def _str(value: Any) -> str:
    return str(value or "").strip()


def run(paths, stage: str, settings=None, effort: str = "low", workers: int = 8, limit: int = 0,
        only: str = "", marked_only: bool = False) -> dict[str, int]:
    from scriptengine.config import get_settings
    from scriptengine.stores.facts import FactStore

    if stage not in ("identify", "digest", "flow", "ground"):
        raise ValueError("stage is identify, digest, flow or ground")
    settings = settings or get_settings()
    ask = _asker(settings, effort)
    root, index = manga.pages(paths)
    merged = merged_pages(paths, identified=stage != "identify")
    read = manga._stored(paths, "read")
    done = _records(paths, stage, STORY_VERSION)
    report = {"asked": 0, "answered": 0, "failed": 0, "already": 0, "waiting": 0}
    story = [page for page in index if page["id"] in merged and (not only or page["volume"] == only)
             and (not marked_only or read.get(page["id"], {}).get("marked"))]

    chapters: dict[tuple[int, int], list[dict[str, Any]]] = {}
    for page in story:
        chapters.setdefault(chapter_key(page), []).append(page)

    if stage == "digest":
        jobs = []
        for key, members in sorted(chapters.items()):
            ident = f"ch{key[0]:04d}x{key[1]}"
            if ident in done:
                report["already"] += 1
                continue
            jobs.append((ident, members))
        jobs = jobs[:limit] if limit else jobs

        def one(job):
            ident, members = job
            text = "\n\n".join(f"PAGE {m['page']}:\n{page_text(merged[m['id']])}" for m in members)
            answer = ask(DIGEST + "\n\n" + text, 3000)
            if not answer or not _str(answer.get("digest")):
                return members[0]["volume"], None
            return members[0]["volume"], {
                "id": ident, "prompt_version": STORY_VERSION, "chapter": members[0]["chapter"],
                "extra": members[0]["extra"], "wiki_page": members[0]["wiki_page"],
                "pages": [m["id"] for m in members], "digest": _str(answer["digest"]),
                "threads": [_str(t) for t in answer.get("threads") or [] if _str(t)],
            }

    else:
        digests = _records(paths, "digest", STORY_VERSION)
        flows = _records(paths, "flow", STORY_VERSION) if stage == "ground" else {}
        identified = _records(paths, "identify", STORY_VERSION)
        jobs = []
        for page in story:
            if page["id"] in done:
                report["already"] += 1
                continue
            if stage in ("flow", "ground") and page["id"] not in identified:
                report["waiting"] += 1
                continue
            if stage == "ground" and page["id"] not in flows:
                report["waiting"] += 1
                continue
            jobs.append(page)
        jobs = jobs[:limit] if limit else jobs
        order = {page["id"]: i for i, page in enumerate(index)}
        faces = manga.cast_picture(paths, root)
        lead = manga.LEAD + manga.cast_text(paths)
        transcripts = paths.root / "transcripts.db"
        # Everything the workers need from the fact store is read here, once a chapter: its connection is not
        # shared across threads.
        wiki_cache: dict[str | None, tuple[str, str | None]] = {}
        face_cache: dict[str | None, list[dict[str, Any]]] = {}
        with FactStore(paths.facts_db) as store:
            known = known_people(store)
            for wiki_page in {page["wiki_page"] for page in story}:
                wiki_cache[wiki_page] = wiki_chapter(store, wiki_page)
                face_cache[wiki_page] = chapter_faces(paths, store, wiki_page) if stage in ("identify", "flow") else []

        def before(page):
            """Digests of the chapters before this one, and this chapter's earlier pages."""
            key = chapter_key(page)
            earlier = [d for d in digests.values() if (d["chapter"], d["extra"] or 0) < key]
            earlier.sort(key=lambda d: (d["chapter"], d["extra"] or 0))
            so_far = "\n".join(f"Chapter {d['chapter']}: {d['digest']}" for d in earlier) or "(this is the start)"
            members = chapters[key]
            prior = [m for m in members if order[m["id"]] < order[page["id"]]]
            # The last eight pages in full, the rest by their page summary: a chapter of 40 pages stays readable.
            lines = []
            for m in prior[:-8]:
                lines.append(f"PAGE {m['page']}: {_str(read[m['id']].get('summary'))}")
            for m in prior[-8:]:
                lines.append(f"PAGE {m['page']}:\n{page_text(merged[m['id']])}")
            return so_far, "\n".join(lines) or "(first page of the chapter)", prior

        def one(page):
            panels = merged[page["id"]]
            if stage == "identify":
                unsure = {p["n"]: unsure_people(p, known) for p in panels}
                unsure = {n: names for n, names in unsure.items() if names}
                if not unsure:
                    return page["volume"], {"id": page["id"], "prompt_version": STORY_VERSION, "panels": [],
                                            "asked": False}
                summary, _ = wiki_cache[page["wiki_page"]]
                near = [m for m in chapters[chapter_key(page)] if abs(order[m["id"]] - order[page["id"]]) <= 3]
                sure = []
                for m in near:
                    for p in merged[m["id"]]:
                        names = [n for n in p.get("who") or [] if n in known]
                        if names:
                            sure.append(f"page {m['page']} panel {p['n']}: {', '.join(names)}")
                content: list[dict[str, Any]] = [{"type": "text", "text": lead}]
                content += face_cache[page["wiki_page"]] or faces
                content += [
                    {"type": "text", "text": "THIS PAGE, panels numbered in reading order:"},
                    manga._picture(numbered_page(root, page, panels),
                                   manga.SPREAD_HEIGHT if page["spread"] else manga.PAGE_HEIGHT)]
                for p in panels:
                    if p["n"] in unsure:
                        content += [{"type": "text", "text": f"PANEL {p['n']} enlarged; not settled: "
                                     + ", ".join(unsure[p["n"]]) + f"; the looks said: {panel_text(p)}"},
                                    manga._picture(manga.crop(root, page, p.get("box"), poly=p.get("poly")),
                                                   manga.CONTEXT_HEIGHT)]
                content += [
                    {"type": "text", "text": "NAMED FOR SURE ON THIS PAGE AND THE PAGES AROUND IT:\n"
                                             + ("\n".join(sure) or "(nobody)")},
                    {"type": "text", "text": f"THE WIKI'S SUMMARY OF {page['wiki_page']}:\n" + (summary or "(none)")},
                    {"type": "text", "text": IDENTIFY + "\nAnswer only for panels " + ", ".join(map(str, unsure))},
                ]
                answer = ask(content, 4000)
                if not answer or not isinstance(answer.get("panels"), list):
                    return page["volume"], None
                out_panels = []
                for entry in answer["panels"]:
                    if not (isinstance(entry, dict) and str(entry.get("n", "")).isdigit()
                            and int(entry["n"]) in unsure):
                        continue
                    named = [{"was": _str(x.get("was")), "is": _str(x.get("is")), "by": _str(x.get("by")),
                              "sure": bool(x.get("sure"))} for x in entry.get("named") or [] if isinstance(x, dict)]
                    # A name the model was not sure of is not stored as a name.
                    unsure_names = {x["is"] for x in named if not x["sure"]}
                    who = [w for w in manga._who(entry.get("who")) if w not in unsure_names]
                    out_panels.append({"n": int(entry["n"]), "who": who, "named": named})
                return page["volume"], {"id": page["id"], "prompt_version": STORY_VERSION, "panels": out_panels,
                                        "asked": True}
            if stage == "flow":
                so_far, chapter_so_far, prior = before(page)
                content: list[dict[str, Any]] = [{"type": "text", "text": lead}] + (
                    face_cache[page["wiki_page"]] or faces) + [
                    {"type": "text", "text": "STORY SO FAR (earlier chapters, from the manga's own pages):\n" + so_far},
                    {"type": "text", "text": f"THIS CHAPTER (Chapter {page['chapter']}) BEFORE THIS PAGE:\n" + chapter_so_far},
                ]
                if prior:
                    last_page = prior[-1]
                    last = (merged.get(last_page["id"]) or [None])[-1]
                    if last:
                        content += [{"type": "text", "text": "THE PREVIOUS PAGE'S LAST PANEL:"},
                                    manga._picture(manga.crop(root, last_page, last.get("box"), poly=last.get("poly")),
                                                   manga.CONTEXT_HEIGHT)]
                content += [
                    {"type": "text", "text": "THIS PAGE, panels numbered in reading order:"},
                    manga._picture(numbered_page(root, page, panels),
                                   manga.SPREAD_HEIGHT if page["spread"] else manga.PAGE_HEIGHT),
                    {"type": "text", "text": "WHAT WAS RECORDED OF EACH PANEL:\n" + page_text(panels)},
                    {"type": "text", "text": FLOW},
                ]
                answer = ask(content, 6000)
                if not answer or not isinstance(answer.get("panels"), list):
                    return page["volume"], None
                said = {int(p["n"]): p for p in answer["panels"]
                        if isinstance(p, dict) and str(p.get("n", "")).isdigit()}
                out_panels = []
                for panel in panels:
                    entry = said.get(panel["n"], {})
                    refers = [
                        {"chapter": int(r["chapter"]), "what": _str(r.get("what"))}
                        for r in entry.get("refers_to") or []
                        if isinstance(r, dict) and str(r.get("chapter", "")).isdigit() and int(r["chapter"]) > 0
                    ]
                    out_panels.append({"n": panel["n"], "continues": _str(entry.get("continues")),
                                       "adds": _str(entry.get("adds")), "result": _str(entry.get("result")),
                                       "why": _str(entry.get("why")), "refers_to": refers})
                fixes = [
                    {k: (int(f[k]) if k == "n" else _str(f.get(k))) for k in ("n", "field", "was", "is", "because")}
                    for f in answer.get("fixes") or []
                    if isinstance(f, dict) and str(f.get("n", "")).isdigit() and _str(f.get("is"))
                ]
                return page["volume"], {"id": page["id"], "prompt_version": STORY_VERSION, "panels": out_panels,
                                        "story": _str(answer.get("story")), "open": _str(answer.get("open")),
                                        "fixes": fixes}
            # ground
            flow = flows[page["id"]]
            summary, episode = wiki_cache[page["wiki_page"]]
            balloons = [(p["n"], i, line["says"]) for p in panels for i, line in enumerate(p.get("text") or [])]
            matches = subtitle_matches(transcripts, balloons, episode_keys(transcripts, episode))
            steps = {p["n"]: p for p in flow["panels"]}
            recorded = "\n".join(
                panel_text(p) + (f"\n   continuity: {steps[p['n']]['adds']}"
                                 + (f" (result: {steps[p['n']]['result']})" if steps[p['n']]['result'] else "")
                                 + (f" (why: {steps[p['n']]['why']})" if steps[p['n']]['why'] else "")
                                 if p["n"] in steps else "")
                for p in panels)
            anime_db = paths.root / "anime.db"
            for m in matches.values():
                m["on_screen"] = anime_at(anime_db, m["episode"], m["ts"])
            anime = "\n".join(
                f'panel {n} balloon {i}: [{m["episode"]} {m["ts"]}] {m["speaker"] or "?"}: "{m["text"]}"'
                + (f'\n   on screen then: {m["on_screen"]["shot_action"]} (scene: {m["on_screen"]["scene_summary"][:300]})'
                   if m.get("on_screen") else "")
                for (n, i), m in sorted(matches.items())) or "(none matched)"
            answer = None
            verdicts: dict[int, dict[str, str]] = {}
            page_verdict = "not_covered"
            if summary:
                answer = ask(GROUND + f"\n\nTHE PAGE AS READ (page {page['page']}; page story: {flow['story']}):\n"
                             + recorded + f"\n\nTHE WIKI'S SUMMARY OF {page['wiki_page']}:\n" + summary
                             + "\n\nANIME SUBTITLE LINES MATCHING THE BALLOONS:\n" + anime, 4000)
                if not answer or not isinstance(answer.get("panels"), list):
                    return page["volume"], None
                for entry in answer["panels"]:
                    if isinstance(entry, dict) and str(entry.get("n", "")).isdigit():
                        verdict = _str(entry.get("wiki")).lower()
                        verdicts[int(entry["n"])] = {"wiki": verdict if verdict in VERDICTS else "not_covered",
                                                     "note": _str(entry.get("note"))}
                page_verdict = _str(answer.get("page")).lower() or "not_covered"
            speakers = []
            for (n, i), m in sorted(matches.items()):
                panel = next(p for p in panels if p["n"] == n)
                line = panel["text"][i]
                speakers.append({"n": n, "idx": i, "says": line["says"], "page_speaker": line["who"],
                                 "anime": m, "settled": settle(line["who"], panel, i, m.get("speaker"))})
            return page["volume"], {
                "id": page["id"], "prompt_version": STORY_VERSION, "wiki_page": page["wiki_page"],
                "episode": episode, "page": page_verdict,
                "panels": [{"n": p["n"], **verdicts.get(p["n"], {"wiki": "not_covered", "note": ""})} for p in panels],
                "speakers": speakers,
            }

    report["asked"] = len(jobs)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for volume, record in pool.map(one, jobs):
            if record is None:
                report["failed"] += 1
                continue
            _append(paths, stage, volume, record)
            report["answered"] += 1
    return report


def settle(page_speaker: str, panel: dict[str, Any], index: int, anime_speaker: str | None) -> str | None:
    """A balloon's speaker where two unlike witnesses agree: the anime's labelled speaker, and the page's merged
    speaker or, where the two page reads split ("?"), either of them. None where they do not agree."""
    if not anime_speaker:
        return None
    if page_speaker and page_speaker != "?":
        return page_speaker if manga._same_person(page_speaker, anime_speaker) else None
    for who in (panel.get("who_first") or []) + (panel.get("who_close") or []):
        if manga._same_person(who, anime_speaker):
            return anime_speaker
    return None


def store_story(paths, db: sqlite3.Connection) -> dict[str, int]:
    """Add the digest, flow and ground records to `manga.db` (called by manga.build_store)."""
    digests = _records(paths, "digest", STORY_VERSION)
    flows = _records(paths, "flow", STORY_VERSION)
    grounds = _records(paths, "ground", STORY_VERSION)
    named = _records(paths, "identify", STORY_VERSION)
    db.executescript(
        """
        CREATE TABLE chapters(id TEXT PRIMARY KEY, chapter INTEGER, extra INTEGER, wiki_page TEXT, digest TEXT,
            threads TEXT);
        CREATE TABLE flow(page_id TEXT, n INTEGER, continues TEXT, adds TEXT, result TEXT, why TEXT, refers_to TEXT,
            PRIMARY KEY (page_id, n));
        CREATE TABLE page_story(page_id TEXT PRIMARY KEY, story TEXT, open TEXT, fixes TEXT, wiki TEXT);
        CREATE TABLE ground(page_id TEXT, n INTEGER, wiki TEXT, note TEXT, PRIMARY KEY (page_id, n));
        CREATE TABLE who_named(page_id TEXT, n INTEGER, was TEXT, name TEXT, by TEXT, sure INTEGER);
        CREATE TABLE anime_lines(page_id TEXT, panel INTEGER, idx INTEGER, episode TEXT, ts TEXT,
            anime_speaker TEXT, anime_text TEXT, score REAL, settled TEXT, PRIMARY KEY (page_id, panel, idx));
        """
    )
    counts = {"people_named": 0, "people_left_unsettled": 0, "chapters": 0, "pages_with_flow": 0, "panels_with_flow": 0, "pages_grounded": 0,
              "panels_contradicting": 0, "balloons_matched": 0, "speakers_settled": 0}
    for page_id, record in named.items():
        for panel in record.get("panels") or []:
            if panel["who"]:
                db.execute("UPDATE panels SET who = ? WHERE page_id = ? AND n = ?",
                           (json.dumps(panel["who"], ensure_ascii=False), page_id, panel["n"]))
            for entry in panel["named"]:
                db.execute("INSERT INTO who_named VALUES (?,?,?,?,?,?)", (
                    page_id, panel["n"], entry["was"], entry["is"], entry["by"], int(entry["sure"])))
                counts["people_named" if entry["sure"] else "people_left_unsettled"] += 1
    for record in digests.values():
        db.execute("INSERT INTO chapters VALUES (?,?,?,?,?,?)", (
            record["id"], record["chapter"], record["extra"], record["wiki_page"], record["digest"],
            json.dumps(record["threads"], ensure_ascii=False)))
        db.execute("INSERT INTO search VALUES ('chapter', ?, '', ?)", (record["pages"][0], record["digest"]))
        counts["chapters"] += 1
    for page_id, record in flows.items():
        ground = grounds.get(page_id) or {}
        db.execute("INSERT INTO page_story VALUES (?,?,?,?,?)", (
            page_id, record["story"], record["open"], json.dumps(record["fixes"], ensure_ascii=False),
            ground.get("page")))
        db.execute("INSERT INTO search VALUES ('story', ?, '', ?)", (page_id, record["story"]))
        counts["pages_with_flow"] += 1
        for panel in record["panels"]:
            db.execute("INSERT INTO flow VALUES (?,?,?,?,?,?,?)", (
                page_id, panel["n"], panel["continues"], panel["adds"], panel["result"], panel["why"],
                json.dumps(panel["refers_to"], ensure_ascii=False)))
            counts["panels_with_flow"] += 1
    for page_id, record in grounds.items():
        counts["pages_grounded"] += 1
        for panel in record["panels"]:
            db.execute("INSERT INTO ground VALUES (?,?,?,?)", (page_id, panel["n"], panel["wiki"], panel["note"]))
            counts["panels_contradicting"] += panel["wiki"] == "contradicts"
        for line in record["speakers"]:
            m = line["anime"]
            db.execute("INSERT INTO anime_lines VALUES (?,?,?,?,?,?,?,?,?)", (
                page_id, line["n"], line["idx"], m["episode"], m["ts"], m["speaker"], m["text"], m["score"],
                line["settled"]))
            counts["balloons_matched"] += 1
            if line["settled"]:
                counts["speakers_settled"] += 1
                if line["page_speaker"] in ("?", ""):
                    db.execute("UPDATE lines SET speaker = ? WHERE page_id = ? AND panel = ? AND idx = ?",
                               (line["settled"], page_id, line["n"], line["idx"]))
    return counts
