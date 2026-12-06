"""What is on screen, shot by shot: the anime read as pictures.

`anime.py` reads what is said. This reads what is shown, and where the film
is cut, so that a script written from the engine can be edited to footage:
every line it uses can point at shots with a start and an end.

Three steps, each kept on disk so a later one can be redone alone:

1. **Shots** (`detect_shots`). A shot is one continuous piece of film between
   two cuts. They are found by TransNetV2, a network trained for exactly this,
   on every frame of the file at 48x27. Frame-accurate, and it sees dissolves
   and fades, which a threshold on frame difference does not. A first version
   of this module sampled a frame every two seconds; it could say what a
   stretch was about and could not say where a shot started, which is the one
   thing an edit needs (owner, 2026-11-22).

2. **Shot descriptions** (`describe_series`). Each shot is shown to the vision
   model as one to four frames, on a sheet with its neighbours so the model
   sees the cut in context. Every tile is stamped with its shot number and
   time. The request also carries what the series' other sources know about
   that stretch: the subtitle lines with the shot each falls in, the cast the
   wiki lists for the episode with how each looks, the episode's synopsis, and
   the synopses of the manga chapters it adapts. The answer is checked: a
   shot is one the sheet shows, a character is a name from the cast list, a
   speaker is a line that exists.

3. **Scenes** (`group_series`). Shots are grouped into scenes by a text pass
   over the descriptions, so a scene starts and ends on a cut.

Chapter marks do the cheap part: shots inside the file's `OP` or `ED` chapter
are labelled as credits and not sent to the model.

Nothing here decides anything about the story. It is a description of
pictures, stored beside the frames it describes.
"""

from __future__ import annotations

import base64
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

# A sheet is up to sixteen tiles in order. The model reads it as panels of
# four tiles at 960x540 each; the 4x4 overview at 480x270 a tile is kept for
# people to look at. Why: the server resizes every image to about a megapixel,
# so on one 4x4 sheet a face is ~80 px and the model cannot see glasses. The
# first full-size run named Shiggy (round glasses) "Nat" (no glasses, the same
# helmet) on every shot of S1E01 sheet 21 (2026-11-22); at 960x540 it named him.
FRAME_SIZE = (960, 540)
COLUMNS = 4
ROWS = 4
PER_SHEET = COLUMNS * ROWS
OVERVIEW_TILE = (480, 270)
PANEL_COLUMNS = 2
PANEL_ROWS = 2
PER_PANEL = PANEL_COLUMNS * PANEL_ROWS
CUT_THRESHOLD = 0.5

PROMPT_VERSION = "shots-2026-11-22.3"

# Chapter titles that are credits, not story.
_CREDIT_CHAPTERS = {"op": "opening", "opening": "opening", "ed": "ending", "ending": "ending"}


def anime_dir(paths, *parts: str) -> Path:
    return paths.root.joinpath("anime", *parts)


def _documents(paths, only: str = "") -> list[dict[str, Any]]:
    docs = []
    for file in sorted(paths.transcripts.glob("*.json")):
        if file.name == "manifest.json":
            continue
        doc = json.loads(file.read_text(encoding="utf-8"))
        if doc.get("path") and (not only or doc["episode"] == only):
            docs.append(doc)
    return docs


# ── 1. Shots ────────────────────────────────────────────────────────────────


def frame_rate(video: Path) -> float:
    done = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=r_frame_rate", "-of", "csv=p=0", str(video)],
        capture_output=True, text=True, check=False,
    )
    top, _, bottom = (done.stdout.strip() or "24000/1001").partition("/")
    return float(top) / float(bottom or 1)


def detect_shots(video: Path, model=None) -> dict[str, Any]:
    """Every shot of one file: frame and time of its first and last frame."""
    import numpy as np
    import torch
    from transnetv2_pytorch import TransNetV2

    fps = frame_rate(video)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video), "-an", "-sn", "-vf", "scale=48:27",
         "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        capture_output=True, check=False,
    ).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 27, 48, 3)
    if model is None:
        model = TransNetV2(device="cuda" if torch.cuda.is_available() else "cpu")
        model.eval()
    with torch.no_grad():
        single, _ = model.predict_frames(torch.from_numpy(frames.copy()).to(model.device), quiet=True)
    cuts = TransNetV2.predictions_to_scenes(single.cpu().numpy(), threshold=CUT_THRESHOLD)
    shots = [
        {"shot": number, "f0": int(first), "f1": int(last),
         "t0": round(int(first) / fps, 3), "t1": round((int(last) + 1) / fps, 3)}
        for number, (first, last) in enumerate(cuts, start=1)
    ]
    return {"fps": fps, "frames": int(len(frames)), "shots": shots}


def detect_all(paths, only: str = "", refresh: bool = False, decoders: int = 4) -> dict[str, int]:
    """Shots for every imported video; decoding in parallel, one model."""
    import torch
    from transnetv2_pytorch import TransNetV2

    out = anime_dir(paths, "shots")
    out.mkdir(parents=True, exist_ok=True)
    todo = [d for d in _documents(paths, only) if refresh or not (out / f"{d['episode']}.json").exists()]
    if not todo:
        return {}
    model = TransNetV2(device="cuda" if torch.cuda.is_available() else "cpu")
    model.eval()
    done: dict[str, int] = {}
    # The decode is the slow half and runs in ffmpeg; the model is shared.
    import threading

    lock = threading.Lock()

    def one(doc):
        import numpy as np

        fps = frame_rate(Path(doc["path"]))
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", doc["path"], "-an", "-sn", "-vf", "scale=48:27",
             "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
            capture_output=True, check=False,
        ).stdout
        frames = np.frombuffer(raw, np.uint8).reshape(-1, 27, 48, 3)
        with lock, torch.no_grad():
            single, _ = model.predict_frames(torch.from_numpy(frames.copy()).to(model.device), quiet=True)
            cuts = TransNetV2.predictions_to_scenes(single.cpu().numpy(), threshold=CUT_THRESHOLD)
        shots = [
            {"shot": n, "f0": int(a), "f1": int(b), "t0": round(int(a) / fps, 3), "t1": round((int(b) + 1) / fps, 3)}
            for n, (a, b) in enumerate(cuts, start=1)
        ]
        (out / f"{doc['episode']}.json").write_text(
            json.dumps({"fps": fps, "frames": int(len(frames)), "shots": shots}), encoding="utf-8"
        )
        return doc["episode"], len(shots)

    with ThreadPoolExecutor(max_workers=max(1, decoders)) as pool:
        for key, count in pool.map(one, todo):
            done[key] = count
    return done


# ── 2. Sheets of shots ──────────────────────────────────────────────────────


def tiles_for(shot: dict[str, Any]) -> list[int]:
    """The frames that stand for a shot: more for a longer one, spread evenly
    and never the very first or last frame, which a dissolve leaves muddy."""
    length = shot["f1"] - shot["f0"] + 1
    seconds = shot["t1"] - shot["t0"]
    count = 1 if seconds < 2.0 else 2 if seconds < 6.0 else 3 if seconds < 14.0 else 4
    return [shot["f0"] + int(length * (i + 0.5) / count) for i in range(count)]


def plan_sheets(shots: list[dict[str, Any]]) -> list[list[tuple[int, int]]]:
    """Pack shots into sheets of at most sixteen tiles, in order, no shot split."""
    sheets: list[list[tuple[int, int]]] = []
    current: list[tuple[int, int]] = []
    for shot in shots:
        tiles = [(shot["shot"], frame) for frame in tiles_for(shot)]
        if current and len(current) + len(tiles) > PER_SHEET:
            sheets.append(current)
            current = []
        current.extend(tiles)
    if current:
        sheets.append(current)
    return sheets


def build_sheets(video: Path, record: dict[str, Any], out_dir: Path, key: str) -> list[dict[str, Any]]:
    """One decode of the file; the wanted frames are kept and laid out."""
    from PIL import Image, ImageDraw, ImageFont

    out_dir.mkdir(parents=True, exist_ok=True)
    width, height = FRAME_SIZE
    fps = record["fps"]
    plan = plan_sheets(record["shots"])
    wanted = {frame for sheet in plan for _, frame in sheet}
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except OSError:
        font = ImageFont.load_default()
    process = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", str(video), "-an", "-sn", "-vf", f"scale={width}:{height}",
         "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE,
    )
    size = width * height * 3
    kept: dict[int, bytes] = {}
    number = 0
    last = max(wanted) if wanted else -1
    assert process.stdout is not None
    while number <= last:
        data = process.stdout.read(size)
        if len(data) < size:
            break
        if number in wanted:
            kept[number] = data
        number += 1
    process.stdout.close()
    process.kill()
    process.wait()
    index: list[dict[str, Any]] = []
    for sheet_number, tiles in enumerate(plan, start=1):
        listed, stamped = [], []
        for shot, frame in tiles:
            data = kept.get(frame)
            if data is None:
                continue
            tile = Image.frombytes("RGB", (width, height), data)
            seconds = frame / fps
            label = f"shot {shot}  {int(seconds) // 60:02d}:{seconds % 60:04.1f}"
            draw = ImageDraw.Draw(tile)
            box = draw.textbbox((8, 6), label, font=font)
            draw.rectangle((box[0] - 4, box[1] - 2, box[2] + 4, box[3] + 3), fill=(0, 0, 0))
            draw.text((8, 6), label, fill=(255, 255, 255), font=font)
            stamped.append(tile)
            listed.append({"shot": shot, "t": round(seconds, 2)})
        name = f"{key}_{sheet_number:04d}.jpg"
        small_w, small_h = OVERVIEW_TILE
        sheet = Image.new("RGB", (COLUMNS * small_w, ROWS * small_h), "black")
        for position, tile in enumerate(stamped):
            sheet.paste(tile.resize(OVERVIEW_TILE), ((position % COLUMNS) * small_w, (position // COLUMNS) * small_h))
        sheet.save(out_dir / name, "JPEG", quality=85)
        panels = []
        for start in range(0, len(stamped), PER_PANEL):
            panel = Image.new("RGB", (PANEL_COLUMNS * width, PANEL_ROWS * height), "black")
            for position, tile in enumerate(stamped[start:start + PER_PANEL]):
                panel.paste(tile, ((position % PANEL_COLUMNS) * width, (position // PANEL_COLUMNS) * height))
            panel_name = f"{key}_{sheet_number:04d}_p{start // PER_PANEL + 1}.jpg"
            panel.save(out_dir / panel_name, "JPEG", quality=85)
            panels.append(panel_name)
        shots_here = sorted({tile["shot"] for tile in listed})
        index.append({"sheet": name, "panels": panels, "shots": shots_here, "tiles": listed})
    (out_dir / "index.json").write_text(json.dumps(index), encoding="utf-8")
    return index


def build_all_sheets(paths, workers: int = 4, only: str = "", refresh: bool = False) -> dict[str, Any]:
    jobs = []
    for doc in _documents(paths, only):
        shots_file = anime_dir(paths, "shots", f"{doc['episode']}.json")
        out = anime_dir(paths, "sheets", doc["episode"])
        if not shots_file.exists() or ((out / "index.json").exists() and not refresh):
            continue
        jobs.append((doc, json.loads(shots_file.read_text(encoding="utf-8")), out))

    def one(job):
        doc, record, out = job
        try:
            return doc["episode"], len(build_sheets(Path(doc["path"]), record, out, doc["episode"])), ""
        except Exception as error:  # noqa: BLE001 - one file must not stop the rest
            return doc["episode"], 0, str(error)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        results = list(pool.map(one, jobs))
    return {"built": {k: n for k, n, e in results if not e}, "failed": {k: e for k, n, e in results if e}}


# ── 3. Reading a sheet ──────────────────────────────────────────────────────

# The naming rules are the result of looking, not of drafting
# (`reports/mia/vision_probe/`, 2026-11-22). With one 4x4 picture the model
# named Shiggy "Nat" on every shot: the server shrinks any picture to about a
# megapixel, a face on a sixteen-tile sheet is some eighty pixels, and the
# glasses that tell the two boys apart were not there to see. Panels of four
# tiles fixed the face. The rule that clothes never tell two people apart, and
# the `people` block that settles who is who once for the sheet before any
# shot is described, fixed the rest, except a child seen only from behind,
# which the rules now leave unnamed rather than guessed.
SYSTEM = """You describe the shots of an anime from a sheet of frames. Answer with JSON only: no prose, no code fences.

The first picture, when the wiki has portraits, is a reference: a portrait of each cast member with the name under it. The pictures after it are the sheet of shots, as panels of up to four tiles each, in order. Before you name anyone in a shot, match their face against the reference portraits and the Cast descriptions. Characters in a series often wear the same uniform, helmet or gear, so clothes alone never tell two of them apart. Look at the face: glasses or none, eye colour, hair colour and length, skin, age. Name the cast member whose description fits every one of those; if two fit, leave the person unnamed. Someone seen from behind or too small to read takes the name of the same person in the shot before or after (same place, same clothes, same action); otherwise leave them unnamed.

A shot is one continuous piece of film between two cuts. The sheet shows consecutive shots in reading order (left to right, top to bottom). Each tile is one frame, stamped with the number of the shot it belongs to and its time in the episode. A short shot has one tile; a longer shot has two to four tiles, from its start to its end.

Answer exactly in this shape, one object per shot on the sheet, in order:
{"people": {"Name": "..."}, "shots": [{"shot": 150, "framing": "...", "location": "...", "characters": ["..."], "action": "..."}], "speakers": {"1": "..."}}

- `people`: fill this first. Everyone from the Cast list you can see anywhere on the sheet, settled once for the whole sheet: for each name, the face details you see that match the description (glasses, eyes, hair), the shot where the face is clearest, and every shot that person is in, including shots where the same person is seen from behind or far away. Use these names in `characters` and `speakers`.
- `shot`: the shot number stamped on its tiles.
- `framing`: one of: wide, medium, close-up, detail (an object, a hand, a prop), establishing (a place with no one in focus), text (a title card or written sign).
- `location`: where it is, in a few words. Use the series' own name for the place when the synopsis or the dialogue gives it; otherwise describe it ("a forest path", "a dark cave").
- `characters`: who is visible in this shot. Use only names from the Cast list, spelled as listed, and only when you can tell from how they look or from the dialogue. Someone you cannot name is left out of this list and described in `action` ("a masked man").
- `action`: one plain sentence on what this shot shows: who does what, or what is shown. If the shot has several tiles, say what changes across them. Describe what you see. Do not explain what it means and do not add what the frames do not show.

`speakers`: for each numbered subtitle line, who says it: a name from the Cast list, "Narrator" for narration over the picture, or "?" when the frames and the dialogue do not tell you. Each line is given with the shot it is spoken over; use who that shot is on, whose mouth is open, who the line is said to (a name called out is said by someone else), and what the line says."""

_TEMPLATE = """Series: {series}
Episode: {episode}{title}
Part of the episode: {chapter}
This sheet shows shots {first} to {last}, {t0} to {t1}.

Cast (the wiki's list for this episode, with how each looks):
{cast}

Synopsis of the whole episode (for names of people and places; this sheet is one small part of it):
{synopsis}

The manga chapters this episode adapts, as the wiki tells them (same story, often with more detail on who says and does what):
{adapted}

Subtitle lines in this stretch:
{lines}"""


def chapter_at(chapters: list[dict[str, Any]], t0: float, t1: float) -> str:
    """The chapter mark that holds most of `[t0, t1)`."""
    best, held = "", 0.0
    for chapter in chapters:
        overlap = min(t1, chapter["end"]) - max(t0, chapter["start"])
        if overlap > held:
            best, held = chapter["title"], overlap
    return best


def credit_kind(chapters: list[dict[str, Any]], t0: float, t1: float) -> str:
    """"opening" / "ending" when the stretch sits inside that chapter mark."""
    for chapter in chapters:
        kind = _CREDIT_CHAPTERS.get(chapter["title"].strip().lower())
        if kind and chapter["start"] - 0.5 <= t0 and t1 <= chapter["end"] + 0.5:
            return kind
    return ""


def _clock(seconds: float) -> str:
    minutes, secs = divmod(int(seconds), 60)
    return f"{minutes:02d}:{secs:02d}"


def lines_in(doc: dict[str, Any], t0: float, t1: float) -> list[tuple[int, dict[str, Any]]]:
    """The spoken lines that start inside the window, with their index in
    the transcript (the index is what `speakers` is keyed back to)."""
    return [
        (i, line) for i, line in enumerate(doc["lines"])
        if line["kind"] == "line" and t0 <= line["t0"] < t1
    ]


def cast_for(store, page: str, limit: int = 36) -> list[tuple[str, str]]:
    """`(name, how they look)` for the characters the wiki lists on this
    episode's page, in the wiki's order.

    The list is the page's "Character Appearances" links (or, on a page without
    them, its "Characters" or "Cast" links); the look is the
    first two sentences of each character's own Appearance section. A
    character with no such section is listed by name alone.
    """
    from scriptengine.index.chunker import split_sentences

    rows = []
    # Wikis head the list differently: "Character Appearances" on Made in Abyss, a plain
    # "Characters" on Parasyte, whose every episode got an empty cast under the first rule
    # alone, so its whole vision pass and words-only speaker reading ran without names
    # (86 of 7,750 lines named, 2026-12-06). The later headings are read only when the
    # earlier ones give nothing, so a page with an appearances list keeps exactly it.
    for heading in ("%Appearance%", "Characters%", "Cast%"):
        rows = store.connection.execute(
            # In the order the page lists them, so a cut at `limit` drops the
            # tail of the wiki's own list and not an arbitrary part of it.
            "SELECT t.name AS name FROM edges e"
            " JOIN nodes s ON s.id = e.source_id JOIN nodes t ON t.id = e.target_id"
            " JOIN documents d ON d.id = t.document_id"
            " WHERE s.name = ? COLLATE NOCASE AND e.section LIKE ?"
            " AND d.page_type IN ('character', 'creature')"
            " GROUP BY t.name ORDER BY MIN(e.id)",
            (page, heading),
        ).fetchall()
        if rows:
            break
    cast: list[tuple[str, str]] = []
    for row in rows[:limit]:
        look = store.connection.execute(
            "SELECT s.text FROM sections s JOIN documents d ON d.id = s.document_id"
            " WHERE d.title = ? AND (s.title = 'Appearance' OR s.breadcrumb LIKE 'Appearance%')"
            " ORDER BY s.ordinal LIMIT 1",
            (row["name"],),
        ).fetchone()
        text = ""
        if look and look["text"]:
            from scriptengine.eval.span_recall import decite

            text = " ".join(split_sentences(decite(look["text"]))[:2])[:320]
        cast.append((row["name"], text))
    return cast


def synopsis_for(store, page: str, limit: int = 3500) -> str:
    from scriptengine.eval.span_recall import decite

    rows = store.connection.execute(
        "SELECT s.title, s.text FROM sections s JOIN documents d ON d.id = s.document_id"
        " WHERE d.title = ? COLLATE NOCASE ORDER BY s.ordinal",
        (page,),
    ).fetchall()
    kept = [
        decite(r["text"] or "") for r in rows
        if r["text"] and not re.search(r"appearance|navigation|reference|music|indexing|adapted|trivia|gallery|language", r["title"], re.I)
    ]
    return ("\n".join(kept))[:limit]


def adapted_for(store, page: str, limit: int = 4500) -> str:
    """What the wiki says of the manga chapters this episode adapts.

    The episode page lists them under "Adapted From"; each chapter page has a
    synopsis of its own, written by someone following the manga panel by
    panel, and it often names who says what and what is shown where the
    episode's synopsis only summarises (owner, 2026-11-22). Split evenly
    between the chapters so a long first chapter does not crowd out the rest.
    """
    from scriptengine.eval.span_recall import decite

    chapters = [
        row["name"] for row in store.connection.execute(
            "SELECT DISTINCT t.name AS name FROM edges e"
            " JOIN nodes s ON s.id = e.source_id JOIN nodes t ON t.id = e.target_id"
            " JOIN documents d ON d.id = t.document_id"
            " WHERE s.name = ? COLLATE NOCASE AND e.section = 'Adapted From' COLLATE NOCASE"
            " AND d.page_type = 'chapter' ORDER BY t.name",
            (page,),
        )
    ]
    if not chapters:
        return ""
    share = max(600, limit // len(chapters))
    parts = []
    for chapter in chapters:
        row = store.connection.execute(
            "SELECT s.text FROM sections s JOIN documents d ON d.id = s.document_id"
            " WHERE d.title = ? AND s.title IN ('Synopsis', 'Summary', 'Plot') ORDER BY s.ordinal LIMIT 1",
            (chapter,),
        ).fetchone()
        if row and row["text"]:
            parts.append(f"{chapter}: {decite(row['text'])[:share]}")
    return "\n".join(parts)


def image_data_uri(path: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode()




def portraits(paths) -> dict[str, Path]:
    """page title -> the picture the wiki puts in that page's infobox.

    From the image index `franchise_kit/tools/fetch_images.py` writes: the
    infobox image filed under the page, the anime one where the infobox has a
    tab per medium. Only files that are on disk.
    """
    index = paths.root / "images" / "images.jsonl"
    found: dict[str, tuple[int, Path]] = {}
    if not index.exists():
        return {}
    for raw in index.read_text(encoding="utf-8").splitlines():
        row = json.loads(raw)
        if not row.get("path"):
            continue
        file = paths.root / "images" / row["path"]
        if not file.exists():
            continue
        for subject in row["subjects"]:
            if subject["kind"] != "infobox":
                continue
            rank = {"anime": 0, "": 1}.get(subject["tab"].strip().lower(), 2)
            if subject["page"] not in found or rank < found[subject["page"]][0]:
                found[subject["page"]] = (rank, file)
    return {page: file for page, (_, file) in found.items()}


def cast_sheet(cast, faces: dict[str, Path], target: Path) -> Path | None:
    """A labelled portrait of each cast member the wiki has a picture of.

    Words do not separate two children in the same helmet: the first run named
    Shiggy "Nat" on every shot, from descriptions that both fit. A face
    beside the name does. Returns None when the wiki pictures none of them.
    """
    from PIL import Image, ImageDraw, ImageFont, ImageOps

    known = [(name, faces[name]) for name, _ in cast if name in faces]
    if not known:
        return None
    side, columns = 240, 6
    rows = (len(known) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * side, rows * (side + 34)), "white")
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    draw = ImageDraw.Draw(sheet)
    for position, (name, file) in enumerate(known):
        x, y = (position % columns) * side, (position // columns) * (side + 34)
        try:
            face = ImageOps.fit(Image.open(file).convert("RGB"), (side, side), centering=(0.5, 0.2))
        except OSError:
            continue
        sheet.paste(face, (x, y))
        draw.rectangle((x, y + side, x + side, y + side + 34), fill=(0, 0, 0))
        draw.text((x + 6, y + side + 5), name[:19], fill=(255, 255, 255), font=font)
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target, "JPEG", quality=88)
    return target


def sheet_images(paths, key: str, sheet: dict[str, Any]) -> list[dict[str, Any]]:
    """The sheet as the model sees it: its panels of four large tiles, or the
    one 4x4 sheet where it was built before panels existed."""
    panels = sheet.get("panels") or []
    if not panels:
        return [
            {"type": "text", "text": "The sheet of shots:"},
            {"type": "image_url", "image_url": {"url": image_data_uri(anime_dir(paths, "sheets", key, sheet["sheet"]))}},
        ]
    parts: list[dict[str, Any]] = []
    for number, panel in enumerate(panels, start=1):
        parts.append({"type": "text", "text": f"Shots, part {number} of {len(panels)}:"})
        parts.append({"type": "image_url", "image_url": {"url": image_data_uri(anime_dir(paths, "sheets", key, panel))}})
    return parts


def shot_at(shots: list[dict[str, Any]], seconds: float) -> int:
    for shot in shots:
        if shot["t0"] <= seconds < shot["t1"]:
            return shot["shot"]
    return 0


def prompt_for(series: str, doc: dict[str, Any], shots: list[dict[str, Any]], cast, synopsis: str, adapted: str) -> tuple[str, list[int]]:
    t0, t1 = shots[0]["t0"], shots[-1]["t1"]
    window = lines_in(doc, t0, t1)
    numbered = "\n".join(
        f"{n}. [{_clock(line['t0'])}, shot {shot_at(shots, line['t0'])}] {line['text']}"
        for n, (_, line) in enumerate(window, start=1)
    ) or "(no one speaks)"
    people = "\n".join(f"- {name}: {look}" if look else f"- {name}" for name, look in cast) or "(the wiki lists none)"
    text = _TEMPLATE.format(
        series=series, episode=doc.get("page") or doc["episode"],
        title=f" ({doc['title']})" if doc.get("title") else "",
        chapter=chapter_at(doc.get("chapters") or [], t0, t1) or "(unmarked)",
        first=shots[0]["shot"], last=shots[-1]["shot"], t0=_clock(t0), t1=_clock(t1),
        cast=people, synopsis=synopsis or "(none on the wiki)",
        adapted=adapted or "(the wiki lists none)", lines=numbered,
    )
    return text, [index for index, _ in window]


_OBJECT = re.compile(r"\{[^{}]*\}")
FRAMINGS = ("wide", "medium", "close-up", "detail", "establishing", "text")


def parse_answer(text: str) -> dict[str, Any]:
    """Shot objects and the speakers map, read one object at a time so a
    badly closed wrapper costs nothing (`meaning.parse_response` has the
    history)."""
    shots, speakers = [], {}
    for match in _OBJECT.finditer(text or ""):
        try:
            entry = json.loads(match.group(0))
        except (ValueError, json.JSONDecodeError):
            continue
        if not isinstance(entry, dict):
            continue
        if "shot" in entry:
            shots.append(entry)
        elif entry and all(str(k).isdigit() for k in entry):
            speakers.update(entry)
    return {"shots": shots, "speakers": speakers}


def settle(answer: dict[str, Any], shots: list[dict[str, Any]], cast, line_indexes: list[int]) -> dict[str, Any]:
    """Apply the guards: only shots the sheet shows, only names on the list."""
    names = {name.lower(): name for name, _ in cast}
    by_number = {shot["shot"]: shot for shot in shots}
    described: dict[int, dict[str, Any]] = {}
    for entry in answer.get("shots") or []:
        try:
            number = int(entry.get("shot"))
        except (TypeError, ValueError):
            continue
        if number not in by_number or number in described:
            continue
        seen = entry.get("characters") if isinstance(entry.get("characters"), list) else []
        framing = str(entry.get("framing") or "").strip().lower()
        described[number] = {
            "shot": number, "t0": by_number[number]["t0"], "t1": by_number[number]["t1"],
            "f0": by_number[number]["f0"], "f1": by_number[number]["f1"],
            "framing": framing if framing in FRAMINGS else "",
            "location": str(entry.get("location") or "").strip(),
            "characters": list(dict.fromkeys(
                names[str(n).strip().lower()] for n in seen if str(n).strip().lower() in names
            )),
            "unlisted": [str(n).strip() for n in seen if str(n).strip() and str(n).strip().lower() not in names],
            "action": str(entry.get("action") or "").strip(),
        }
    speakers = {}
    for number, who in (answer.get("speakers") or {}).items():
        if not str(number).isdigit() or not 1 <= int(number) <= len(line_indexes):
            continue
        said = str(who or "").strip()
        if said.lower() in names:
            speakers[str(line_indexes[int(number) - 1])] = names[said.lower()]
        elif said.lower() == "narrator":
            speakers[str(line_indexes[int(number) - 1])] = "Narrator"
    return {"shots": [described[n] for n in sorted(described)], "speakers": speakers,
            "missing": [n for n in by_number if n not in described]}


def describe_series(paths, settings=None, workers: int = 8, limit: int = 0, only: str = "", refresh: bool = False) -> dict[str, Any]:
    """Describe every shot not yet described; one JSONL of sheets per episode."""
    import httpx

    from scriptengine.config import get_settings
    from scriptengine.stores.facts import FactStore

    settings = settings or get_settings()
    out_dir = anime_dir(paths, "described")
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {"sheets": 0, "credit_shots": 0, "cached": 0, "failed": 0, "shots": 0, "shots_missing": 0, "speakers": 0}
    jobs = []
    faces = portraits(paths)
    with FactStore(paths.facts_db) as store:
        for doc in _documents(paths, only):
            key = doc["episode"]
            index_file = anime_dir(paths, "sheets", key, "index.json")
            shots_file = anime_dir(paths, "shots", f"{key}.json")
            if not index_file.exists() or not shots_file.exists():
                continue
            by_number = {s["shot"]: s for s in json.loads(shots_file.read_text(encoding="utf-8"))["shots"]}
            target = out_dir / f"{key}.jsonl"
            if refresh and target.exists():
                target.unlink()
            done = set()
            if target.exists():
                # A sheet described under an older prompt is not done: the
                # first 24 S1E01 sheets were read before the cast reference
                # and the panels existed, and would otherwise be kept.
                done = {
                    row["sheet"] for row in map(json.loads, filter(str.strip, target.read_text(encoding="utf-8").splitlines()))
                    if row.get("prompt_version") == PROMPT_VERSION
                }
            page = doc.get("page") or ""
            cast = cast_for(store, page)
            reference = cast_sheet(cast, faces, anime_dir(paths, "cast", f"{key}.jpg"))
            context = (cast, synopsis_for(store, page), adapted_for(store, page), reference)
            for sheet in json.loads(index_file.read_text(encoding="utf-8")):
                if sheet["sheet"] in done:
                    report["cached"] += 1
                    continue
                jobs.append((doc, key, sheet, [by_number[n] for n in sheet["shots"]], context, target))
    if limit:
        jobs = jobs[:limit]
    client = httpx.Client(timeout=settings.llm_timeout_seconds * 4)
    base = (settings.llm_base_url or "").rstrip("/")

    def one(job):
        doc, key, sheet, shots, (cast, synopsis, adapted, reference), target = job
        chapters = doc.get("chapters") or []
        record = {"sheet": sheet["sheet"], "episode": key, "page": doc.get("page"),
                  "prompt_version": PROMPT_VERSION, "shots": [], "speakers": {}, "missing": []}
        credits = {s["shot"]: credit_kind(chapters, s["t0"], s["t1"]) for s in shots}
        if all(credits.values()):
            record["shots"] = [
                {**{k: s[k] for k in ("shot", "t0", "t1", "f0", "f1")}, "framing": "", "location": "",
                 "characters": [], "unlisted": [], "action": f"The {credits[s['shot']]} credits.", "credit": credits[s["shot"]]}
                for s in shots
            ]
            return target, record, "credit"
        text, line_indexes = prompt_for(paths.name, doc, shots, cast, synopsis, adapted)
        body = {
            "model": settings.llm_model, "temperature": 0.0, "max_tokens": 4096, "stream": False,
            "reasoning_effort": "low",
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": (
                    [{"type": "text", "text": "Reference portraits of the cast:"},
                     {"type": "image_url", "image_url": {"url": image_data_uri(reference)}}]
                    if reference else []
                ) + sheet_images(paths, key, sheet) + [
                    {"type": "text", "text": text},
                ]},
            ],
        }
        last = ""
        # The second and third tries get twice the answer room. A sheet of
        # sixteen one-tile shots with a page of dialogue runs past 4,096
        # tokens, the JSON is cut off, and at temperature 0 the same request
        # is cut off at the same place every time: 57 of 1,811 sheets failed
        # all three tries on the first full run.
        for budget in (4096, 8192, 8192):
            body["max_tokens"] = budget
            try:
                response = client.post(f"{base}/chat/completions", json=body)
                response.raise_for_status()
                answer = response.json()["choices"][0]["message"].get("content") or ""
            except Exception as error:  # noqa: BLE001 - retried, then counted
                last = str(error)
                continue
            settled = settle(parse_answer(answer), shots, cast, line_indexes)
            if settled["shots"]:
                record.update(settled)
                return target, record, "ok"
            last = "no shots in the answer"
        record["error"] = last
        return target, record, "failed"

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for target, record, outcome in pool.map(one, jobs):
            if outcome == "failed":
                report["failed"] += 1
                continue
            with target.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            report["sheets"] += 1
            report["shots"] += len(record["shots"])
            report["credit_shots"] += sum(1 for s in record["shots"] if s.get("credit"))
            report["shots_missing"] += len(record.get("missing") or [])
            report["speakers"] += len(record.get("speakers") or {})
    return report


def fill_missing(paths, settings=None, workers: int = 8, only: str = "") -> dict[str, int]:
    """Ask again for the shots an answer left out, and only for those.

    A sheet's answer is kept when it describes any of its shots, so a shot the
    model skipped stayed undescribed: 215 of 13,497 on the first full run,
    mostly the last tile or two of a busy sheet. The sheet is sent again as it
    was, with the skipped numbers named; what comes back for them is merged
    into the stored record. A shot still missing after that is marked, so it
    is asked once and not on every run.
    """
    import httpx

    from scriptengine.config import get_settings
    from scriptengine.stores.facts import FactStore

    settings = settings or get_settings()
    out_dir = anime_dir(paths, "described")
    report = {"sheets": 0, "shots_asked": 0, "shots_filled": 0, "failed": 0}
    faces = portraits(paths)
    jobs = []
    files: dict[str, list[dict[str, Any]]] = {}
    with FactStore(paths.facts_db) as store:
        for doc in _documents(paths, only):
            key = doc["episode"]
            target = out_dir / f"{key}.jsonl"
            index_file = anime_dir(paths, "sheets", key, "index.json")
            shots_file = anime_dir(paths, "shots", f"{key}.json")
            if not (target.exists() and index_file.exists() and shots_file.exists()):
                continue
            records = [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines() if line.strip()]
            files[key] = records
            owed = [r for r in records if r.get("prompt_version") == PROMPT_VERSION and r.get("missing") and not r.get("refilled")]
            if not owed:
                continue
            by_number = {s["shot"]: s for s in json.loads(shots_file.read_text(encoding="utf-8"))["shots"]}
            sheets = {s["sheet"]: s for s in json.loads(index_file.read_text(encoding="utf-8"))}
            page = doc.get("page") or ""
            cast = cast_for(store, page)
            reference = cast_sheet(cast, faces, anime_dir(paths, "cast", f"{key}.jpg"))
            context = (cast, synopsis_for(store, page), adapted_for(store, page), reference)
            for record in owed:
                sheet = sheets.get(record["sheet"])
                if sheet is not None:
                    jobs.append((doc, key, sheet, [by_number[n] for n in sheet["shots"]], context, record))
    client = httpx.Client(timeout=settings.llm_timeout_seconds * 4)
    base = (settings.llm_base_url or "").rstrip("/")

    def one(job):
        doc, key, sheet, shots, (cast, synopsis, adapted, reference), record = job
        text, line_indexes = prompt_for(paths.name, doc, shots, cast, synopsis, adapted)
        wanted = ", ".join(str(n) for n in record["missing"])
        text += (
            f"\n\nAn earlier answer for this sheet left out shots {wanted}."
            " Describe only those shots, in the same shape, and give `speakers` only for lines spoken over them."
        )
        body = {
            "model": settings.llm_model, "temperature": 0.0, "max_tokens": 4096, "stream": False,
            "reasoning_effort": "low",
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": (
                    [{"type": "text", "text": "Reference portraits of the cast:"},
                     {"type": "image_url", "image_url": {"url": image_data_uri(reference)}}]
                    if reference else []
                ) + sheet_images(paths, key, sheet) + [{"type": "text", "text": text}]},
            ],
        }
        try:
            response = client.post(f"{base}/chat/completions", json=body)
            response.raise_for_status()
            answer = response.json()["choices"][0]["message"].get("content") or ""
        except Exception:  # noqa: BLE001 - counted; the record is left as it was
            return record, None
        return record, settle(parse_answer(answer), shots, cast, line_indexes)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for record, settled in pool.map(one, jobs):
            report["sheets"] += 1
            report["shots_asked"] += len(record["missing"])
            if settled is None:
                report["failed"] += 1
                continue
            wanted = set(record["missing"])
            found = [shot for shot in settled["shots"] if shot["shot"] in wanted]
            record["shots"] = sorted(record["shots"] + found, key=lambda shot: shot["shot"])
            record["missing"] = sorted(wanted - {shot["shot"] for shot in found})
            for line, who in (settled.get("speakers") or {}).items():
                record.setdefault("speakers", {}).setdefault(line, who)
            record["refilled"] = True
            report["shots_filled"] += len(found)
    for key, records in files.items():
        (out_dir / f"{key}.jsonl").write_text(
            "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records), encoding="utf-8"
        )
    return report


def corrections(paths, key: str) -> dict[str, Any]:
    """What a second look changed for one episode (`anime_check.reconcile`):
    `shots` by number, `speakers` by line index, an empty speaker meaning
    "not known"."""
    target = anime_dir(paths, "corrections", f"{key}.json")
    if not target.exists():
        return {"shots": {}, "speakers": {}}
    return json.loads(target.read_text(encoding="utf-8"))


def described_shots(paths, key: str, corrected: bool = True) -> list[dict[str, Any]]:
    """Every described shot of one episode, in order, with the second look's
    corrections laid over the first pass unless `corrected` is off."""
    target = anime_dir(paths, "described", f"{key}.jsonl")
    shots: dict[int, dict[str, Any]] = {}
    if target.exists():
        for line in target.read_text(encoding="utf-8").splitlines():
            if line.strip():
                for shot in json.loads(line)["shots"]:
                    shots[shot["shot"]] = shot
    if corrected:
        for number, shot in corrections(paths, key)["shots"].items():
            shots[int(number)] = {**shots.get(int(number), {}), **shot}
    return [shots[n] for n in sorted(shots)]


# ── 4. Scenes ───────────────────────────────────────────────────────────────

GROUP_SYSTEM = """You group the shots of an anime episode into scenes. Answer with JSON only: no prose, no code fences.

A scene is a run of consecutive shots in one place at one time, about one thing. A new scene starts when the place changes, time jumps, or the story turns to something else (a flashback, a cutaway to other people). Cutting between two people talking in the same place is one scene. Most scenes are 3 to 25 shots; a lone establishing shot belongs with the scene it opens.

You get the shots in order, one per line: number | time | framing | location | who is visible | what it shows, and under a shot any lines spoken over it.

Answer exactly in this shape, scenes in order, every shot in exactly one scene:
{"scenes": [{"shots": "12-27", "title": "...", "location": "...", "summary": "..."}]}

- `shots`: first and last shot number of the scene.
- `title`: a few words naming the scene by what happens in it.
- `location`: the place, as the shots name it.
- `summary`: two or three plain sentences on what happens, from the shots and the lines. Say only what they show or say."""

GROUP_WINDOW = 70


def _shot_line(shot: dict[str, Any], spoken: list[str]) -> str:
    head = (
        f"{shot['shot']} | {_clock(shot['t0'])} | {shot.get('framing') or '-'} | {shot.get('location') or '-'}"
        f" | {', '.join(shot.get('characters') or []) or '-'} | {shot.get('action') or '-'}"
    )
    return head + "".join(f"\n      said: {text}" for text in spoken)


def parse_scenes(text: str, first: int, last: int) -> list[dict[str, Any]]:
    """Scenes out of an answer, forced to cover `first..last` with no gap or
    overlap: a boundary the model left open is closed on the next scene's
    start, because a shot in no scene is a shot an edit cannot find."""
    found = []
    for match in _OBJECT.finditer(text or ""):
        try:
            entry = json.loads(match.group(0))
        except (ValueError, json.JSONDecodeError):
            continue
        numbers = [int(n) for n in re.findall(r"\d+", str(entry.get("shots", "")))] if isinstance(entry, dict) else []
        if numbers and "title" in entry:
            found.append((min(numbers), entry))
    found.sort(key=lambda pair: pair[0])
    scenes = []
    for position, (start, entry) in enumerate(found):
        start = first if position == 0 else max(start, scenes[-1]["s1"] + 1)
        end = found[position + 1][0] - 1 if position + 1 < len(found) else last
        if start > last or end < start:
            continue
        scenes.append({
            "s0": start, "s1": min(end, last), "title": str(entry.get("title") or "").strip(),
            "location": str(entry.get("location") or "").strip(),
            "summary": str(entry.get("summary") or "").strip(),
        })
    return scenes


def _ask_scenes(doc, window: list[int], by_number, spoken, client, base: str, model: str) -> list[dict[str, Any]]:
    """The scenes of one window of shots. A window the model does not answer
    is asked again as two halves, down to a dozen shots, and only then left
    as one scene with nothing in it.

    Left whole on the first failure, six windows of Made in Abyss (about
    seventy shots and five minutes each, among them Faputa's arrival in
    season 2 episode 9) stood as scenes with no title and no summary: found
    by nobody until a search for those beats came back empty. A long window
    of dense dialogue runs past the answer budget, and at temperature 0 the
    same request fails the same way every time, so a retry has to be smaller.
    """
    listing = "\n".join(_shot_line(by_number[n], spoken.get(n, [])) for n in window)
    body = {
        "model": model, "temperature": 0.0, "max_tokens": 4096, "stream": False, "reasoning_effort": "low",
        "messages": [
            {"role": "system", "content": GROUP_SYSTEM},
            {"role": "user", "content": f"Episode: {doc.get('page') or doc['episode']}\nShots {window[0]} to {window[-1]}:\n{listing}"},
        ],
    }
    for _ in range(2):
        try:
            response = client.post(f"{base}/chat/completions", json=body)
            response.raise_for_status()
            found = parse_scenes(response.json()["choices"][0]["message"].get("content") or "", window[0], window[-1])
        except Exception:  # noqa: BLE001 - asked again, then in halves
            found = []
        if found:
            return found
    if len(window) >= 24:
        half = len(window) // 2
        return (_ask_scenes(doc, window[:half], by_number, spoken, client, base, model)
                + _ask_scenes(doc, window[half:], by_number, spoken, client, base, model))
    return [{"s0": window[0], "s1": window[-1], "title": "", "location": "", "summary": ""}]


def _spoken_by_shot(paths, doc: dict[str, Any], shots: list[dict[str, Any]]) -> dict[int, list[str]]:
    speakers: dict[str, str] = {}
    target = anime_dir(paths, "described", f"{doc['episode']}.jsonl")
    for line in target.read_text(encoding="utf-8").splitlines():
        if line.strip():
            speakers.update(json.loads(line).get("speakers") or {})
    spoken: dict[int, list[str]] = {}
    for index, line in enumerate(doc["lines"]):
        if line["kind"] != "line":
            continue
        who = speakers.get(str(index)) or line.get("speaker") or "?"
        spoken.setdefault(shot_at(shots, line["t0"]), []).append(f"{who}: {line['text']}")
    return spoken


def fill_empty_scenes(paths, settings=None, only: str = "") -> dict[str, int]:
    """Ask again for the stored scenes that have no summary, and only those.

    The rest of an episode's scenes stay word for word as they are; the empty
    one is replaced by what its shots are now grouped into, and the scenes
    after it are renumbered. `anime-build` reads the result.
    """
    import httpx

    from scriptengine.config import get_settings

    settings = settings or get_settings()
    client = httpx.Client(timeout=settings.llm_timeout_seconds * 4)
    base = (settings.llm_base_url or "").rstrip("/")
    report = {"episodes": 0, "empty": 0, "filled": 0, "still_empty": 0, "scenes_added": 0}
    for doc in _documents(paths, only):
        target = anime_dir(paths, "scenes", f"{doc['episode']}.json")
        if not target.exists():
            continue
        scenes = json.loads(target.read_text(encoding="utf-8"))
        if not any(not (scene.get("summary") or "").strip() for scene in scenes):
            continue
        report["episodes"] += 1
        shots = described_shots(paths, doc["episode"])
        by_number = {shot["shot"]: shot for shot in shots}
        numbers = [shot["shot"] for shot in shots]
        spoken = _spoken_by_shot(paths, doc, shots)
        out: list[dict[str, Any]] = []
        for scene in scenes:
            if (scene.get("summary") or "").strip():
                out.append(scene)
                continue
            report["empty"] += 1
            window = [n for n in numbers if scene["shots"][0] <= n <= scene["shots"][1]]
            found = _ask_scenes(doc, window, by_number, spoken, client, base, settings.llm_model) if window else []
            if not found or not any((part.get("summary") or "").strip() for part in found):
                report["still_empty"] += 1
                out.append(scene)
                continue
            report["filled"] += 1
            report["scenes_added"] += len(found) - 1
            for part in found:
                inside = [by_number[n] for n in window if part["s0"] <= n <= part["s1"]]
                people: dict[str, int] = {}
                for shot in inside:
                    for name in shot.get("characters") or []:
                        people[name] = people.get(name, 0) + 1
                out.append({
                    "scene": 0, "shots": [part["s0"], part["s1"]],
                    "t0": inside[0]["t0"], "t1": inside[-1]["t1"], "f0": inside[0]["f0"], "f1": inside[-1]["f1"],
                    "title": part["title"], "location": part["location"], "summary": part["summary"],
                    "characters": sorted(people, key=lambda n: -people[n]),
                    "chapter": chapter_at(doc.get("chapters") or [], inside[0]["t0"], inside[-1]["t1"]),
                })
        for number, scene in enumerate(out, start=1):
            scene["scene"] = number
        target.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def group_episode(paths, doc: dict[str, Any], client, base: str, model: str) -> list[dict[str, Any]]:
    """Scenes for one episode, read in overlapping windows so a scene that
    crosses a window's end is decided again with its second half in view."""
    shots = described_shots(paths, doc["episode"])
    if not shots:
        return []
    spoken = _spoken_by_shot(paths, doc, shots)
    by_number = {shot["shot"]: shot for shot in shots}
    numbers = [shot["shot"] for shot in shots]
    scenes: list[dict[str, Any]] = []
    cursor = 0
    while cursor < len(numbers):
        window = numbers[cursor : cursor + GROUP_WINDOW]
        found = _ask_scenes(doc, window, by_number, spoken, client, base, model)
        final_window = cursor + GROUP_WINDOW >= len(numbers)
        if not final_window and len(found) > 1:
            # The last scene may run on past the window: drop it and start the
            # next window where it began.
            redo = found.pop()
            scenes.extend(found)
            cursor = numbers.index(redo["s0"])
        else:
            scenes.extend(found)
            cursor += len(window)
    out = []
    for number, scene in enumerate(scenes, start=1):
        inside = [by_number[n] for n in numbers if scene["s0"] <= n <= scene["s1"]]
        people: dict[str, int] = {}
        for shot in inside:
            for name in shot.get("characters") or []:
                people[name] = people.get(name, 0) + 1
        out.append({
            "scene": number, "shots": [scene["s0"], scene["s1"]],
            "t0": inside[0]["t0"], "t1": inside[-1]["t1"], "f0": inside[0]["f0"], "f1": inside[-1]["f1"],
            "title": scene["title"], "location": scene["location"], "summary": scene["summary"],
            "characters": sorted(people, key=lambda n: -people[n]),
            "chapter": chapter_at(doc.get("chapters") or [], inside[0]["t0"], inside[-1]["t1"]),
        })
    return out


def group_series(paths, settings=None, workers: int = 4, only: str = "", refresh: bool = False) -> dict[str, int]:
    import httpx

    from scriptengine.config import get_settings

    settings = settings or get_settings()
    out_dir = anime_dir(paths, "scenes")
    out_dir.mkdir(parents=True, exist_ok=True)
    client = httpx.Client(timeout=settings.llm_timeout_seconds * 4)
    base = (settings.llm_base_url or "").rstrip("/")
    todo = [d for d in _documents(paths, only) if refresh or not (out_dir / f"{d['episode']}.json").exists()]

    def one(doc):
        scenes = group_episode(paths, doc, client, base, settings.llm_model)
        if scenes:
            (out_dir / f"{doc['episode']}.json").write_text(json.dumps(scenes, ensure_ascii=False, indent=1), encoding="utf-8")
        return doc["episode"], len(scenes)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return dict(pool.map(one, todo))


# ── 5. The store an edit reads ──────────────────────────────────────────────


def store_path(paths) -> Path:
    return paths.root / "anime.db"


def build_store(paths) -> dict[str, int]:
    """Everything above as one SQLite file: shots, scenes and lines, each
    with its exact times, each line with the shot and scene it is spoken in.

    Rebuilt whole from the JSON on disk, so it is never the only copy of
    anything. `f0`/`f1` are frame numbers at `fps`, which is what a cut list
    is written in; `t0`/`t1` are the same boundaries in seconds.
    """
    import sqlite3

    target = store_path(paths)
    if target.exists():
        target.unlink()
    db = sqlite3.connect(target)
    db.executescript(
        """
        CREATE TABLE videos(episode TEXT PRIMARY KEY, page TEXT, season TEXT, file TEXT,
            path TEXT, duration REAL, fps REAL, frames INTEGER, chapters TEXT);
        CREATE TABLE shots(episode TEXT, shot INTEGER, scene INTEGER, t0 REAL, t1 REAL,
            f0 INTEGER, f1 INTEGER, framing TEXT, location TEXT, characters TEXT,
            action TEXT, credit TEXT, PRIMARY KEY (episode, shot));
        CREATE TABLE scenes(episode TEXT, scene INTEGER, s0 INTEGER, s1 INTEGER, t0 REAL,
            t1 REAL, f0 INTEGER, f1 INTEGER, title TEXT, location TEXT, summary TEXT,
            characters TEXT, chapter TEXT, PRIMARY KEY (episode, scene));
        CREATE TABLE lines(episode TEXT, idx INTEGER, t0 REAL, t1 REAL, speaker TEXT,
            text TEXT, kind TEXT, shot INTEGER, scene INTEGER, standing TEXT,
            PRIMARY KEY (episode, idx));
        CREATE VIRTUAL TABLE search USING fts5(kind, episode, ref, text);
        """
    )
    counts = {"videos": 0, "shots": 0, "described": 0, "scenes": 0, "lines": 0, "lines_with_speaker": 0}
    for doc in _documents(paths):
        key = doc["episode"]
        shots_file = anime_dir(paths, "shots", f"{key}.json")
        if not shots_file.exists():
            continue
        record = json.loads(shots_file.read_text(encoding="utf-8"))
        described = {shot["shot"]: shot for shot in described_shots(paths, key)}
        speakers: dict[str, str] = {}
        described_file = anime_dir(paths, "described", f"{key}.jsonl")
        if described_file.exists():
            for line in described_file.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    speakers.update(json.loads(line).get("speakers") or {})
        changed = corrections(paths, key)["speakers"]
        scenes_file = anime_dir(paths, "scenes", f"{key}.json")
        scenes = json.loads(scenes_file.read_text(encoding="utf-8")) if scenes_file.exists() else []
        scene_of = {n: sc["scene"] for sc in scenes for n in range(sc["shots"][0], sc["shots"][1] + 1)}
        db.execute("INSERT INTO videos VALUES (?,?,?,?,?,?,?,?,?)", (
            key, doc.get("page"), doc.get("season"), doc.get("file"), doc.get("path"),
            doc.get("duration"), record["fps"], record["frames"], json.dumps(doc.get("chapters") or []),
        ))
        counts["videos"] += 1
        for shot in record["shots"]:
            seen = described.get(shot["shot"], {})
            db.execute("INSERT INTO shots VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                key, shot["shot"], scene_of.get(shot["shot"]), shot["t0"], shot["t1"], shot["f0"], shot["f1"],
                seen.get("framing"), seen.get("location"), json.dumps(seen.get("characters") or [], ensure_ascii=False),
                seen.get("action"), seen.get("credit"),
            ))
            counts["shots"] += 1
            if seen.get("action"):
                counts["described"] += 1
                db.execute("INSERT INTO search VALUES ('shot', ?, ?, ?)", (
                    key, str(shot["shot"]),
                    " ".join(filter(None, [seen.get("location"), " ".join(seen.get("characters") or []), seen.get("action")])),
                ))
        for scene in scenes:
            db.execute("INSERT INTO scenes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                key, scene["scene"], scene["shots"][0], scene["shots"][1], scene["t0"], scene["t1"],
                scene["f0"], scene["f1"], scene["title"], scene["location"], scene["summary"],
                json.dumps(scene["characters"], ensure_ascii=False), scene.get("chapter"),
            ))
            counts["scenes"] += 1
            db.execute("INSERT INTO search VALUES ('scene', ?, ?, ?)", (
                key, str(scene["scene"]), " ".join([scene["title"], scene["location"], scene["summary"]]),
            ))
        # How each spoken line's speaker stands (`anime_check.speaker_standing`):
        # "words and a look" and "looks, words silent" are two witnesses
        # agreeing; anything else is one model's word or a disagreement. The
        # store gave every tag the same weight, so a reader of it could not
        # tell the 9,802 settled lines of Made in Abyss from the 2,976 that
        # are not (a session cutting shorts from it found three wrong tags
        # and no flag to say they were the doubtful kind).
        from scriptengine import anime_check

        votes = anime_check.speaker_votes(paths, doc)
        for index, line in enumerate(doc["lines"]):
            number = shot_at(record["shots"], line["t0"])
            speaker = speakers.get(str(index)) or line.get("speaker")
            if str(index) in changed:
                speaker = changed[str(index)] or None
            standing = anime_check.speaker_standing(votes[str(index)])[0] if str(index) in votes else None
            db.execute("INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?)", (
                key, index, line["t0"], line["t1"], speaker, line["text"], line["kind"],
                number or None, scene_of.get(number), standing,
            ))
            counts["lines"] += 1
            counts["lines_with_speaker"] += bool(speaker) and line["kind"] == "line"
            db.execute("INSERT INTO search VALUES ('line', ?, ?, ?)", (key, str(index), line["text"]))
    db.commit()
    db.close()
    return counts


def find(paths, query: str, episode: str = "", kind: str = "", limit: int = 8) -> list[dict[str, Any]]:
    """Scenes, shots and lines matching the words, each with its times.

    The answer an edit needs: where in which file, from which frame to which.
    """
    import sqlite3

    db = sqlite3.connect(store_path(paths))
    db.row_factory = sqlite3.Row
    words = " OR ".join(f'"{w}"' for w in re.findall(r"[\w']+", query) if len(w) > 2)
    if not words:
        return []
    clause, arguments = "", [words]
    if episode:
        clause += " AND episode = ?"
        arguments.append(episode)
    if kind:
        clause += " AND kind = ?"
        arguments.append(kind)
    out = []
    for hit in db.execute(
        f"SELECT kind, episode, ref, text, bm25(search) AS score FROM search WHERE search MATCH ?{clause}"
        " ORDER BY score LIMIT ?", [*arguments, limit],
    ):
        table, column = {"scene": ("scenes", "scene"), "shot": ("shots", "shot"), "line": ("lines", "idx")}[hit["kind"]]
        row = db.execute(f"SELECT * FROM {table} WHERE episode = ? AND {column} = ?", (hit["episode"], int(hit["ref"]))).fetchone()
        video = db.execute("SELECT page, file, fps FROM videos WHERE episode = ?", (hit["episode"],)).fetchone()
        out.append({"kind": hit["kind"], "episode": hit["episode"], "page": video["page"], "file": video["file"],
                    "fps": video["fps"], **{k: row[k] for k in row.keys() if k != "episode"}})
    return out
