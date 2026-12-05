"""The anime as a source: what is said when, read from the video files.

A wiki says what happens in an episode. The episode says it at a time: the
line at 08:44, the title card at 08:18, the scene that runs from 13:30 to
14:05. That is what a script needs to point at footage, and it is not on the
wiki at all.

`transcripts.py` built the first version of this for one series from a caption
archive that happens to carry speaker labels. Most series are not in that
archive (Made in Abyss is not). What every series does have, once the owner
has the episodes, is the files: a Blu-ray rip carries its subtitles as a text
track with start and end times to the hundredth of a second, and its chapter
marks (Avant, OP, Part A, Part B, ED, Next). This module reads those.

Per file it writes `series/<name>/transcripts/<key>.json` in the shape
`transcripts.py` already stores, so the dialogue store, the embedding and the
commands built on them work unchanged, plus what the archive never had:

    t0 / t1     each line's start and end in seconds
    chapters    the file's own chapter marks
    page        the wiki page this file is (declared, never matched by guess)
    kind        "line" for speech, "sign" for on-screen text and songs,
                decided by the file's own Signs track

Which file is which episode is declared in the series' overrides (`anime:
works:`), because a release names its files however it likes. A file no rule
matches (a creditless opening) is listed and left alone.

Speakers: a subtitle track does not say who is talking. `speaker` is written
`None` here and filled by the scene pass (`anime_scenes.py`), which looks at
the frames.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VIDEO_SUFFIXES = {".mkv", ".mp4", ".m4v", ".webm", ".avi"}
TEXT_SUBTITLE_CODECS = {"ass", "ssa", "subrip", "srt", "webvtt", "mov_text"}

_ASS_OVERRIDE = re.compile(r"\{[^}]*\}")
_ASS_DRAWING = re.compile(r"\\p[1-9]")


def run_json(arguments: list[str]) -> dict[str, Any]:
    done = subprocess.run(arguments, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"{arguments[0]} failed: {done.stderr.strip()[:300]}")
    return json.loads(done.stdout or "{}")


def probe(path: Path) -> dict[str, Any]:
    """Streams, duration and chapters of one video file."""
    data = run_json([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-show_chapters",
        "-of", "json", str(path),
    ])
    return {
        "duration": float((data.get("format") or {}).get("duration") or 0.0),
        "streams": data.get("streams") or [],
        "chapters": [
            {
                "start": round(float(c.get("start_time") or 0.0), 2),
                "end": round(float(c.get("end_time") or 0.0), 2),
                "title": ((c.get("tags") or {}).get("title") or "").strip(),
            }
            for c in data.get("chapters") or []
        ],
    }


def subtitle_streams(streams: list[dict[str, Any]], language: str = "eng") -> list[dict[str, Any]]:
    """The text subtitle tracks in the wanted language, in file order.

    Picture subtitles (PGS, VobSub) are bitmaps; reading them needs OCR and
    the same release nearly always carries a text track beside them.
    """
    out = []
    position = -1
    for stream in streams:
        if stream.get("codec_type") != "subtitle":
            continue
        position += 1
        tags = stream.get("tags") or {}
        if stream.get("codec_name") not in TEXT_SUBTITLE_CODECS:
            continue
        if language and (tags.get("language") or language) != language:
            continue
        out.append({"position": position, "title": (tags.get("title") or "").strip(),
                    "codec": stream.get("codec_name")})
    return out


def choose(tracks: list[dict[str, Any]], wanted: list[str]) -> dict[str, Any] | None:
    """The first track whose title contains a wanted phrase, wanted order first."""
    for phrase in wanted:
        for track in tracks:
            if phrase.lower() in track["title"].lower():
                return track
    return None


def extract_ass(path: Path, position: int) -> str:
    """One subtitle track as ASS text (ffmpeg converts SRT and the rest)."""
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "track.ass"
        done = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(path), "-map", f"0:s:{position}", str(target)],
            capture_output=True, text=True, check=False,
        )
        if done.returncode != 0 or not target.exists():
            raise RuntimeError(f"subtitle extraction failed: {done.stderr.strip()[:300]}")
        return target.read_text(encoding="utf-8-sig", errors="replace")


def _seconds(stamp: str) -> float:
    hours, minutes, seconds = stamp.strip().split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def parse_ass(text: str) -> list[dict[str, Any]]:
    """The `Dialogue:` events of an ASS file, in time order, as plain text.

    Override tags (`{\\an8}`) are dropped and `\\N` is a line break in the
    picture, a space in a sentence. An event that draws a shape (`\\p1`) is
    not text. A sign is usually typeset as several identical events stacked
    for the outline and the fill; those collapse to one.
    """
    fields: list[str] | None = None
    events: list[dict[str, Any]] = []
    seen: set[tuple[float, float, str]] = set()
    for raw in text.splitlines():
        if raw.startswith("Format:") and "Text" in raw:
            fields = [name.strip() for name in raw[7:].split(",")]
            continue
        if not raw.startswith("Dialogue:") or not fields:
            continue
        parts = raw[9:].strip().split(",", len(fields) - 1)
        if len(parts) != len(fields):
            continue
        event = dict(zip(fields, parts))
        body = event.get("Text", "")
        if _ASS_DRAWING.search(body):
            continue
        clean = _ASS_OVERRIDE.sub("", body).replace("\\N", " ").replace("\\n", " ").replace("\\h", " ")
        clean = re.sub(r"\s+", " ", clean).strip()
        if not clean:
            continue
        start, end = _seconds(event["Start"]), _seconds(event["End"])
        key = (round(start, 2), round(end, 2), clean)
        if key in seen:
            continue
        seen.add(key)
        events.append({
            "t0": round(start, 2), "t1": round(end, 2), "text": clean,
            "style": event.get("Style", "").strip(), "name": event.get("Name", "").strip(),
        })
    events.sort(key=lambda e: (e["t0"], e["t1"]))
    return events


def clock(seconds: float) -> str:
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


def declared_works(overrides: dict[str, Any] | None) -> list[dict[str, Any]]:
    return list(((overrides or {}).get("anime") or {}).get("works") or [])


def match_work(name: str, works: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The declared work a file name belongs to, with its number filled in.

    `{n}` in `key` and `page` takes the first capture group as an integer, so
    one rule covers a season: `key: "S1E{n:02d}"`.
    """
    for work in works:
        found = re.search(str(work.get("match") or ""), name)
        if not found:
            continue
        number = int(found.group(1)) if found.groups() and found.group(1).isdigit() else None
        fill = {"n": number} if number is not None else {}
        return {
            "key": str(work.get("key", "")).format(**fill),
            "season": str(work.get("season", "")),
            "page": str(work.get("page", "")).format(**fill),
            "number": number,
        }
    return None


def read_file(path: Path, work: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    """One video file as a transcript document."""
    info = probe(path)
    # A release whose embedded tracks are not in the wanted language (Parasyte's
    # French-only rip, 2026-12-06) is read from sidecar files instead: <key>.ass
    # for the full track and, if present, <key>.signs.ass, each already timed to
    # this file's audio.
    side = config.get("subtitle_dir")
    if side and (Path(side) / f"{work['key']}.ass").exists():
        full_file = Path(side) / f"{work['key']}.ass"
        events = parse_ass(full_file.read_text(encoding="utf-8-sig", errors="replace"))
        signs_file = Path(side) / f"{work['key']}.signs.ass"
        sign_keys = ({(e["t0"], e["text"]) for e in parse_ass(signs_file.read_text(encoding="utf-8-sig", errors="replace"))}
                     if signs_file.exists() else set())
        return _document(path, work, info, events, sign_keys, f"sidecar subtitle file: {full_file.name}", config)
    tracks = subtitle_streams(info["streams"], str(config.get("language", "eng")))
    full = choose(tracks, list(config.get("subtitles") or ["Full"])) or (tracks[-1] if tracks else None)
    signs = choose(tracks, list(config.get("signs") or ["Sign"]))
    if full is None:
        raise RuntimeError("no text subtitle track")
    events = parse_ass(extract_ass(path, full["position"]))
    sign_keys: set[tuple[float, str]] = set()
    if signs is not None and signs["position"] != full["position"]:
        sign_keys = {(e["t0"], e["text"]) for e in parse_ass(extract_ass(path, signs["position"]))}
    return _document(path, work, info, events, sign_keys, f"video subtitle track: {full['title'] or full['codec']}", config)


def _document(path: Path, work: dict[str, Any], info: dict[str, Any], events: list[dict[str, Any]],
              sign_keys: set[tuple[float, str]], source: str, config: dict[str, Any]) -> dict[str, Any]:
    # A fansub may label speakers by initial or nickname ("S", "SDad"): `anime: speaker_labels:` names the page
    # each label means. A label not listed is kept as written for the speaker check to settle.
    labels = config.get("speaker_labels") or {}
    lines = []
    for event in events:
        kind = "sign" if (event["t0"], event["text"]) in sign_keys else "line"
        lines.append({
            "ts": clock(event["t0"]), "t0": event["t0"], "t1": event["t1"],
            # A fansub that fills the actor field has told us who speaks.
            "speaker": labels.get(event["name"], event["name"]) or None, "text": event["text"], "kind": kind,
        })
    return {
        "episode": work["key"], "season": work["season"], "page": work["page"],
        "title": "", "source": source,
        "file": path.name, "duration": round(info["duration"], 2),
        "chapters": info["chapters"], "credits": {},
        "lines": lines, "n_lines": sum(1 for line in lines if line["kind"] == "line"),
    }


def import_videos(paths, root: Path, overrides: dict[str, Any] | None, workers: int = 4) -> dict[str, Any]:
    """Read every declared video under `root` into the transcript store."""
    from scriptengine.transcripts import build_db

    config = (overrides or {}).get("anime") or {}
    works = declared_works(overrides)
    if not works:
        return {"status": "no_anime_works"}
    files = sorted(p for p in root.rglob("*") if p.suffix.lower() in VIDEO_SUFFIXES)
    jobs: list[tuple[Path, dict[str, Any]]] = []
    unmatched: list[str] = []
    for path in files:
        work = match_work(path.name, works)
        (jobs.append((path, work)) if work else unmatched.append(path.name))
    base: Path = paths.transcripts
    base.mkdir(parents=True, exist_ok=True)

    def one(job: tuple[Path, dict[str, Any]]) -> dict[str, Any]:
        path, work = job
        try:
            doc = read_file(path, work, config)
        except Exception as error:  # noqa: BLE001 - one file must not stop the import
            return {"key": work["key"], "error": str(error), "file": path.name}
        doc["path"] = str(path)
        (base / f"{work['key']}.json").write_text(
            json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8"
        )
        return {"key": work["key"], "lines": doc["n_lines"], "signs": len(doc["lines"]) - doc["n_lines"],
                "duration": doc["duration"], "chapters": len(doc["chapters"]), "page": doc["page"],
                "file": path.name}

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        results = list(pool.map(one, jobs))
    manifest = {
        "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "local video files (embedded subtitle tracks and chapter marks)",
        "root": str(root),
        "files": results,
        "unmatched": unmatched,
    }
    (base / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    build_db(paths)
    good = [r for r in results if "error" not in r]
    return {
        "status": "ok", "files": len(good), "failed": [r for r in results if "error" in r],
        "lines": sum(r["lines"] for r in good), "signs": sum(r["signs"] for r in good),
        "hours": round(sum(r["duration"] for r in good) / 3600, 2), "unmatched": unmatched,
    }
