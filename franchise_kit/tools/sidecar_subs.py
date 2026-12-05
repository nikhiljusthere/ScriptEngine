"""English sidecar subtitles for a rip whose own tracks are in another language.

Usage: sidecar_subs.py --subs DIR --video DIR --out DIR [--key-from-sub REGEX] [--key-from-video REGEX]
       [--keep-styles Default,DefaultTop] [--sign-styles Signs] [--ffsubsync PATH]

Each subtitle file is paired with its episode by the number both names carry. Karaoke and effect lines
(any event with a non-empty Effect field, or a style that is neither dialogue nor sign) are dropped. The rest is
synced to the episode's audio with ffsubsync, then written as <out>/S1E<nn>.ass (dialogue + signs) and
<out>/S1E<nn>.signs.ass (signs only), which scriptengine/anime.py reads through `anime: subtitle_dir:`.
Written for Parasyte (2026-12-06): a French-only Blu-ray rip with English subtitles from another release.
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--subs", required=True)
ap.add_argument("--video", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--key-from-sub", default=r"S01E(\d+)")
ap.add_argument("--key-from-video", default=r"S01E(\d+)")
ap.add_argument("--keep-styles", default="Default,DefaultTop")
ap.add_argument("--sign-styles", default="Signs")
ap.add_argument("--ffsubsync", default=str(Path.home() / ".venvs/subsync/bin/ffsubsync"))
a = ap.parse_args()
keep = set(a.keep_styles.split(","))
signs = set(a.sign_styles.split(","))
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)


def number(path: Path, pattern: str) -> int | None:
    m = re.search(pattern, path.name)
    return int(m.group(1)) if m else None


def clean(text: str, styles: set[str]) -> tuple[str, int]:
    """The file with only the events whose style is in `styles` and whose Effect is empty."""
    lines, kept, fmt = [], 0, None
    for raw in text.splitlines():
        if raw.startswith("Format:") and fmt is None and "Text" in raw and "Effect" in raw:
            fmt = [f.strip() for f in raw[7:].split(",")]
        if raw.startswith(("Dialogue:", "Comment:")):
            if raw.startswith("Comment:") or fmt is None:
                continue
            parts = raw.split(":", 1)[1].split(",", len(fmt) - 1)
            row = dict(zip(fmt, (p.strip() for p in parts)))
            if row.get("Style") not in styles or row.get("Effect"):
                continue
            kept += 1
        lines.append(raw)
    return "\n".join(lines) + "\n", kept


videos = {number(p, a.key_from_video): p for p in Path(a.video).iterdir() if p.suffix.lower() == ".mkv"}
for sub in sorted(Path(a.subs).glob("*.ass")):
    n = number(sub, a.key_from_sub)
    video = videos.get(n)
    if video is None:
        print(f"{sub.name}: no video for episode {n}")
        continue
    key = f"S1E{n:02d}"
    text = sub.read_text(encoding="utf-8-sig", errors="replace")
    full, kept = clean(text, keep | signs)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.ass"
        synced = Path(tmp) / "out.ass"
        src.write_text(full, encoding="utf-8")
        run = subprocess.run([a.ffsubsync, str(video), "-i", str(src), "-o", str(synced)],
                             capture_output=True, text=True)
        if run.returncode != 0 or not synced.exists():
            print(f"{key}: sync failed: {run.stderr.strip()[-300:]}")
            continue
        offset = re.findall(r"offset seconds: ([-\d.]+)", run.stderr)
        score = re.findall(r"score: ([-\d.]+)", run.stderr)
        result = synced.read_text(encoding="utf-8-sig", errors="replace")
    (out / f"{key}.ass").write_text(result, encoding="utf-8")
    sign_text, n_signs = clean(result, signs)
    (out / f"{key}.signs.ass").write_text(sign_text, encoding="utf-8")
    print(f"{key}: {kept} events ({n_signs} signs), offset {offset[-1] if offset else '?'} s, "
          f"score {score[-1] if score else '?'}", flush=True)
