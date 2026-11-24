"""What can be checked about the anime store without looking at a frame.

The vision pass wrote, for 13,000 shots, who is in each and who speaks each
line. Sixty shots were read by eye; nothing was checked at scale. Most of what
can go wrong leaves a trace that needs no model to see: a speaker the scene
never shows, a line that calls out the name of the one said to speak it, a
character the episode's own wiki page and the chapters it adapts never
mention, a "speaker" that is a subtitle style name. `check` finds those and
writes them as a worklist: the shots to look at again, one at a time and at
full size, which is the expensive step and is spent only here.

Nothing is changed in the store. Each flag names its reason, so a count is a
measurement and not a verdict: an off-screen voice is a real thing, and a
flag is a reason to look.
"""

from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter, defaultdict
from typing import Any

from scriptengine import anime_scenes
from scriptengine.stores.facts import FactStore

# Lines with these in the speaker field are not speech by a character.
_NOT_A_CHARACTER = {"narrator"}


def _names(value: str | None) -> list[str]:
    try:
        return [str(name) for name in json.loads(value or "[]")]
    except ValueError:
        return []


def _called_out(name: str, text: str) -> bool:
    """Whether a line calls `name` out: the name alone, or set off by a comma
    or closing mark ("Riko!", "Reg, wait", "wait, Reg")."""
    first = re.escape(name.split()[0])
    return bool(re.search(
        rf"(^|[,!?…]\s*){first}\s*([,!?…]|$)", text.strip(), flags=re.IGNORECASE,
    ))


def _linked_names(store: FactStore, page: str) -> set[str]:
    """Every name the wiki links with an instalment: pages its own page or
    the chapters it adapts link to, and pages that link to one of those (a
    character page naming its debut). Lower-cased names and aliases."""
    connection = store.connection
    sources = [page] + [
        row[0] for row in connection.execute(
            "SELECT DISTINCT t.name FROM edges e JOIN nodes s ON s.id = e.source_id"
            " JOIN nodes t ON t.id = e.target_id JOIN documents d ON d.id = t.document_id"
            " WHERE s.name = ? COLLATE NOCASE AND e.section = 'Adapted From' COLLATE NOCASE"
            " AND d.page_type = 'chapter'", (page,),
        )
    ]
    ids: set[int] = set()
    for source in sources:
        ids.update(row[0] for row in connection.execute(
            "SELECT e.target_id FROM edges e JOIN nodes s ON s.id = e.source_id WHERE s.name = ? COLLATE NOCASE",
            (source,)))
        ids.update(row[0] for row in connection.execute(
            "SELECT e.source_id FROM edges e JOIN nodes t ON t.id = e.target_id WHERE t.name = ? COLLATE NOCASE",
            (source,)))
    names: set[str] = set()
    for chunk in (sorted(ids)[i:i + 500] for i in range(0, len(ids), 500)):
        marks = ",".join("?" * len(chunk))
        names.update(row[0].lower() for row in connection.execute(
            f"SELECT name FROM nodes WHERE id IN ({marks})", chunk))
        names.update(row[0].lower() for row in connection.execute(
            f"SELECT alias FROM aliases WHERE node_id IN ({marks})", chunk))
    return names


def _settled(flag: dict[str, Any], held: dict[int, dict[str, Any]]) -> bool:
    """Whether the looks taken since answer this flag: two later looks that
    both show the name, or both give the line the speaker it has. An
    off-screen voice is a real thing, and once two full-size looks have heard
    it the flag has done its work."""
    later = [held[n] for n in sorted(held) if (held[n].get("described", {}).get("action") or "").strip()]
    if len(later) < 2:
        return False
    if flag.get("line") is not None:
        said = [(look.get("speakers") or {}).get(str(flag["line"])) for look in later]
        return all(who == flag.get("speaker") for who in said)
    if flag.get("name"):
        return all(flag["name"] in (look["described"].get("characters") or []) for look in later)
    return False


def check(paths) -> dict[str, Any]:
    """Every flag, by reason, and the shots they point at."""
    anime = sqlite3.connect(f"file:{anime_scenes.store_path(paths)}?mode=ro", uri=True)
    anime.row_factory = sqlite3.Row
    flags: list[dict[str, Any]] = []

    def flag(reason: str, episode: str, shot: int | None, **more: Any) -> None:
        flags.append({"reason": reason, "episode": episode, "shot": shot, **more})

    videos = {row["episode"]: row["page"] for row in anime.execute("SELECT episode, page FROM videos")}
    shots: dict[str, dict[int, sqlite3.Row]] = defaultdict(dict)
    for row in anime.execute("SELECT * FROM shots"):
        shots[row["episode"]][row["shot"]] = row
        if not (row["action"] or "").strip():
            flag("shot has no description", row["episode"], row["shot"])
    scenes = {(row["episode"], row["scene"]): row for row in anime.execute("SELECT * FROM scenes")}

    with FactStore(paths.facts_db) as store:
        known = {
            row[0].lower() for row in store.connection.execute("SELECT name FROM nodes WHERE is_resolved = 1")
        } | {row[0].lower() for row in store.connection.execute("SELECT alias FROM aliases")}
        told: dict[str, str] = {}
        linked: dict[str, set[str]] = {}
        for episode, page in videos.items():
            # Everything the wiki says of this instalment: its own synopsis
            # and the chapters it adapts.
            told[episode] = (
                anime_scenes.synopsis_for(store, page, limit=200_000) + " "
                + anime_scenes.adapted_for(store, page, limit=400_000)
            ).lower()
            linked[episode] = _linked_names(store, page)

    # A character the wiki never mentions for this instalment.
    for episode, held in shots.items():
        seen: dict[str, list[int]] = defaultdict(list)
        for number, row in held.items():
            for name in _names(row["characters"]):
                seen[name].append(number)
        for name, numbers in seen.items():
            # The synopsis text alone was too strict a witness: it names who
            # the plot turns on, and 332 of Made in Abyss's 417 open flags
            # were a pet, a villager or a henchman three looks agreed on
            # (Meinya, Maaa, Gallice) whom no synopsis mentions. The wiki
            # still places each of them in the instalment by a link.
            if told.get(episode) and name.split()[0].lower() not in told[episode] \
                    and name.lower() not in linked.get(episode, set()):
                for number in numbers:
                    flag("character the wiki does not mention for this instalment", episode, number, name=name)

    for row in anime.execute("SELECT * FROM lines WHERE kind = 'line' ORDER BY episode, idx"):
        speaker = (row["speaker"] or "").strip()
        episode, number = row["episode"], row["shot"]
        if not speaker:
            continue
        if speaker.lower() in _NOT_A_CHARACTER:
            continue
        if speaker.lower() not in known:
            flag("speaker is not a character", episode, number, line=row["idx"], speaker=speaker, text=row["text"])
            continue
        scene = scenes.get((episode, row["scene"]))
        nearby = set()
        for offset in (-2, -1, 0, 1, 2):
            near = shots[episode].get((number or 0) + offset)
            if near is not None:
                nearby.update(_names(near["characters"]))
        in_scene = set(_names(scene["characters"])) if scene is not None else set()
        if scene is not None:
            for at in range(scene["s0"], scene["s1"] + 1):
                near = shots[episode].get(at)
                if near is not None:
                    in_scene.update(_names(near["characters"]))
        if speaker not in in_scene:
            flag("speaker is in no shot of the scene", episode, number, line=row["idx"], speaker=speaker, text=row["text"])
        elif speaker not in nearby:
            flag("speaker is not in the shots around the line", episode, number, line=row["idx"],
                 speaker=speaker, text=row["text"], weak=True)
        if _called_out(speaker, row["text"] or ""):
            flag("the line calls out its own speaker's name", episode, number, line=row["idx"],
                 speaker=speaker, text=row["text"])

    for (episode, number), scene in scenes.items():
        shown = set()
        for at in range(scene["s0"], scene["s1"] + 1):
            near = shots[episode].get(at)
            if near is not None:
                shown.update(_names(near["characters"]))
        for name in _names(scene["characters"]):
            if name not in shown:
                flag("scene lists a character none of its shots shows", episode, scene["s0"], scene=number, name=name)

    unspoken = Counter()
    for row in anime.execute(
        "SELECT episode, COUNT(*) FROM lines WHERE kind = 'line' AND (speaker IS NULL OR speaker = '') GROUP BY episode"
    ):
        unspoken[row[0]] = row[1]
    anime.close()

    held_looks = {episode: looks(paths, episode) for episode in shots}
    for item in flags:
        if item["shot"] is not None and _settled(item, held_looks[item["episode"]].get(item["shot"], {})):
            item["settled"] = True
    by_reason = Counter(item["reason"] for item in flags)
    worklist: dict[tuple[str, int], list[str]] = defaultdict(list)
    for item in flags:
        if item["shot"] is not None and not item.get("weak") and not item.get("settled"):
            worklist[(item["episode"], item["shot"])].append(item["reason"])
    return {
        "shots": sum(len(held) for held in shots.values()),
        "flags": flags,
        "by_reason": dict(by_reason.most_common()),
        "settled": sum(1 for item in flags if item.get("settled")),
        "worklist": [
            {"episode": episode, "shot": number, "reasons": sorted(set(reasons))}
            for (episode, number), reasons in sorted(worklist.items())
        ],
        "lines_without_speaker": dict(unspoken),
    }


# ── Looking again ───────────────────────────────────────────────────────────
#
# The first pass saw sixteen frames to a sheet, four to a picture, at low
# effort. A flagged shot is looked at again on its own: every frame a
# full-size picture, the shot before and after for who is talking to whom,
# and no effort field, so the server thinks as long as it wants. Where the
# second look agrees with the first, the shot is settled. Where it does not,
# a third look sees the shot alone and the majority of the three stands.

LOOK_NOTE = """

Here the frames are not laid out on a sheet. Each frame is its own full-size picture, and the line of text before it gives the number of the shot it belongs to and its time. Answer for every shot you are shown."""


def _frame(video: str, seconds: float) -> bytes:
    import subprocess

    width, height = anime_scenes.FRAME_SIZE
    return subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{max(0.0, seconds):.3f}", "-i", video, "-frames:v", "1",
         "-vf", f"scale={width}:{height}", "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "3", "-"],
        capture_output=True, check=False,
    ).stdout


def _picture(data: bytes) -> dict[str, Any]:
    import base64

    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(data).decode()}}


def look_file(paths, key: str):
    return anime_scenes.anime_dir(paths, "second_look", f"{key}.jsonl")


def looks(paths, key: str) -> dict[int, dict[int, dict[str, Any]]]:
    """shot -> look number -> record, for one episode."""
    out: dict[int, dict[int, dict[str, Any]]] = defaultdict(dict)
    target = look_file(paths, key)
    if target.exists():
        for line in target.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                out[record["shot"]][record["look"]] = record
    return out


def _first(paths, key: str) -> tuple[dict[int, dict[str, Any]], dict[str, str]]:
    """What the first pass stored for an episode: shots, and line speakers."""
    shots = {shot["shot"]: shot for shot in anime_scenes.described_shots(paths, key, corrected=False)}
    speakers: dict[str, str] = {}
    described = anime_scenes.anime_dir(paths, "described", f"{key}.jsonl")
    if described.exists():
        for line in described.read_text(encoding="utf-8").splitlines():
            if line.strip():
                speakers.update(json.loads(line).get("speakers") or {})
    return shots, speakers


def _differs(first: dict[str, Any] | None, first_speakers: dict[str, str], record: dict[str, Any]) -> bool:
    seen = set((first or {}).get("characters") or [])
    if not first or not (first.get("action") or "").strip():
        return True
    if seen != set(record["described"].get("characters") or []):
        return True
    return any(
        (first_speakers.get(index) or "") != (who or "")
        for index, who in (record.get("speakers") or {}).items()
    )


def look_again(paths, worklist: list[dict[str, Any]], look: int = 2, settings=None,
               workers: int = 8, limit: int = 0, effort: str = "", force: bool = False) -> dict[str, int]:
    """One request a flagged shot. `look` 2 shows the shot with its
    neighbours; 3 is asked only for shots whose second look differs from the
    first, and shows the shot alone."""
    import json as _json
    from concurrent.futures import ThreadPoolExecutor

    import httpx

    from scriptengine.config import get_settings

    settings = settings or get_settings()
    report = {"asked": 0, "answered": 0, "failed": 0, "already": 0, "differs_from_first": 0}
    faces = anime_scenes.portraits(paths)
    docs = {doc["episode"]: doc for doc in anime_scenes._documents(paths)}
    wanted: dict[str, list[int]] = defaultdict(list)
    for item in worklist:
        wanted[item["episode"]].append(int(item["shot"]))
    jobs = []
    with FactStore(paths.facts_db) as store:
        for key, numbers in sorted(wanted.items()):
            doc = docs.get(key)
            shots_file = anime_scenes.anime_dir(paths, "shots", f"{key}.json")
            if doc is None or not shots_file.exists():
                continue
            record = _json.loads(shots_file.read_text(encoding="utf-8"))
            by_number = {shot["shot"]: shot for shot in record["shots"]}
            have = looks(paths, key)
            first, first_speakers = _first(paths, key)
            page = doc.get("page") or ""
            cast = anime_scenes.cast_for(store, page)
            reference = anime_scenes.cast_sheet(cast, faces, anime_scenes.anime_dir(paths, "cast", f"{key}.jpg"))
            context = (cast, anime_scenes.synopsis_for(store, page), anime_scenes.adapted_for(store, page), reference)
            for number in sorted(set(numbers)):
                if number not in by_number:
                    continue
                if look in have.get(number, {}):
                    report["already"] += 1
                    continue
                if look == 3 and 2 not in have.get(number, {}):
                    continue
                if look == 3 and not force and not _differs(first.get(number), first_speakers, have[number][2]):
                    continue
                around = [number] if look == 3 else [n for n in (number - 1, number, number + 1) if n in by_number]
                jobs.append((doc, key, record["fps"], number, [by_number[n] for n in around], context,
                             first.get(number), first_speakers))
    if limit:
        jobs = jobs[:limit]
    client = httpx.Client(timeout=settings.llm_timeout_seconds * 4)
    base = (settings.llm_base_url or "").rstrip("/")

    def one(job):
        doc, key, fps, number, shots, (cast, synopsis, adapted, reference), first, first_speakers = job
        content: list[dict[str, Any]] = []
        if reference:
            content += [{"type": "text", "text": "Reference portraits of the cast:"},
                        _picture(reference.read_bytes())]
        for shot in shots:
            frames = anime_scenes.tiles_for(shot)
            if shot["shot"] != number:
                frames = [frames[len(frames) // 2]]   # a neighbour is context: one frame
            for frame in frames:
                seconds = frame / fps
                data = _frame(doc["path"], seconds)
                if not data:
                    continue
                content.append({"type": "text", "text": f"Shot {shot['shot']}, at {int(seconds) // 60:02d}:{seconds % 60:04.1f}:"})
                content.append(_picture(data))
        text, line_indexes = anime_scenes.prompt_for(paths.name, doc, shots, cast, synopsis, adapted)
        content.append({"type": "text", "text": text})
        body = {
            "model": settings.llm_model, "temperature": 0.0, "max_tokens": 12288, "stream": False,
            "messages": [
                {"role": "system", "content": anime_scenes.SYSTEM + LOOK_NOTE},
                {"role": "user", "content": content},
            ],
        }
        if effort:
            body["reasoning_effort"] = effort
        try:
            response = client.post(f"{base}/chat/completions", json=body)
            response.raise_for_status()
            answer = response.json()["choices"][0]["message"].get("content") or ""
        except Exception as error:  # noqa: BLE001 - counted
            return key, None, str(error)
        settled = anime_scenes.settle(anime_scenes.parse_answer(answer), shots, cast, line_indexes)
        described = next((shot for shot in settled["shots"] if shot["shot"] == number), None)
        if described is None:
            return key, None, "the shot is not in the answer"
        target = next(shot for shot in shots if shot["shot"] == number)
        mine = {
            str(index): settled["speakers"].get(str(index), "")
            for index in line_indexes
            if target["t0"] <= doc["lines"][index]["t0"] < target["t1"] and doc["lines"][index].get("kind") == "line"
        }
        record = {"episode": key, "shot": number, "look": look, "window": [shot["shot"] for shot in shots],
                  "described": described, "speakers": mine}
        return key, record, "differs" if _differs(first, first_speakers, record) else "same"

    report["asked"] = len(jobs)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for key, record, outcome in pool.map(one, jobs):
            if record is None:
                report["failed"] += 1
                continue
            target = look_file(paths, key)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("a", encoding="utf-8") as handle:
                handle.write(_json.dumps(record, ensure_ascii=False) + "\n")
            report["answered"] += 1
            report["differs_from_first"] += outcome == "differs"
    return report


def speaker_votes(paths, doc: dict[str, Any]) -> dict[str, dict[str, str]]:
    """line index -> witness -> name, for every spoken line of an episode.
    A witness that gave no name ("?", or never asked) is absent."""
    key = doc["episode"]
    _, first_speakers = _first(paths, key)
    words = text_speakers(paths, key)
    held = looks(paths, key)
    votes: dict[str, dict[str, str]] = {}
    for index, line in enumerate(doc["lines"]):
        if line.get("kind") != "line":
            continue
        mine: dict[str, str] = {}
        if first_speakers.get(str(index)):
            mine["first"] = first_speakers[str(index)]
        if words.get(str(index)):
            mine["words"] = words[str(index)]
        votes[str(index)] = mine
    for number in sorted(held):
        for look, record in sorted(held[number].items()):
            for index, who in (record.get("speakers") or {}).items():
                if who and index in votes:
                    votes[index][f"look{look}"] = who
    return votes


def settled_speaker(votes: dict[str, str]) -> str:
    """The name at least two witnesses give, when no other name has as many;
    "" when there is none."""
    counts = Counter(votes.values()).most_common(2)
    if not counts or counts[0][1] < 2 or (len(counts) > 1 and counts[1][1] == counts[0][1]):
        return ""
    return counts[0][0]


def speaker_standing(votes: dict[str, str]) -> tuple[str, str]:
    """(how a line's speaker stands, the name).

    The looks are one kind of witness: the same model at the same frames,
    and two of them share a mistake (two later looks gave "I'm gonna go all
    out excavating today!" to Torka; the words say Riko). So:

    - "words and a look": the reading of the words and at least one look
      name the same one. Two unlike witnesses.
    - "looks, words silent": the first pass and a later look agree and the
      words gave no name.
    - "later looks only": two later looks agree, the first pass does not,
      the words gave no name. Nothing is changed on it.
    - "looks against the words": two or more looks agree and the words name
      someone else. Read by eye this was a coin flip, so nothing is changed
      on it.
    - "one witness", "no witness", "all differ".
    """
    if not votes:
        return "no witness", ""
    words = votes.get("words", "")
    looks = Counter(name for witness, name in votes.items() if witness != "words")
    if words and looks.get(words):
        return "words and a look", words
    top = looks.most_common(2)
    agreed = top[0][0] if top and top[0][1] >= 2 and (len(top) == 1 or top[1][1] < top[0][1]) else ""
    if agreed and not words:
        # Two LATER looks alone are the weakest pair: read by eye on shots
        # where the looks disagreed, the first pass (which saw the shot in
        # its sheet, among its neighbours) was right three times in three and
        # the later look had misread who was on screen.
        if votes.get("first") == agreed:
            return "looks, words silent", agreed
        return "later looks only", agreed
    if agreed:
        return "looks against the words", agreed
    return ("one witness" if len(votes) == 1 else "all differ"), ""


def speaker_state(paths) -> dict[str, Any]:
    """How every spoken line stands, and the shots still to look at: a line
    is settled when two witnesses agree, and a shot is looked at again while
    one of its lines is not."""
    anime = sqlite3.connect(f"file:{anime_scenes.store_path(paths)}?mode=ro", uri=True)
    shot_of = {(row[0], row[1]): row[2] for row in anime.execute("SELECT episode, idx, shot FROM lines")}
    anime.close()
    counts: Counter[str] = Counter()
    worklist: dict[tuple[str, int], int] = {}
    for doc in anime_scenes._documents(paths):
        key = doc["episode"]
        held = looks(paths, key)
        for index, votes in speaker_votes(paths, doc).items():
            counts["lines"] += 1
            standing, _name = speaker_standing(votes)
            counts[standing] += 1
            if settled_speaker(votes):
                counts["two witnesses agree"] += 1
                continue
            shot = shot_of.get((key, int(index)))
            if shot is not None and len(held.get(shot, {})) < 2:
                worklist[(key, shot)] = 3 if 2 in held.get(shot, {}) else 2
    return {
        "counts": dict(counts),
        "worklist": [{"episode": key, "shot": shot, "look": look} for (key, shot), look in sorted(worklist.items())],
    }


def reconcile(paths) -> dict[str, int]:
    """Write `anime/corrections/<episode>.json` from the looks on disk.

    The later looks are the same model looking again, so they share its
    habits: read by eye, they add people the first pass missed (Belaf beside
    Nanachi, Marulk in a group) far more reliably than they take people
    away (Riko renamed Kiyui, Moogie left unnamed). So:

    - a name is ADDED to a shot when both later looks give it and both keep
      every name the first pass gave (a swap adds nothing);
    - a name the first pass gave is TAKEN OFF only when both later looks
      leave it out and a check had flagged that very name on that shot (a
      character the wiki never mentions for the instalment);
    - a shot the first pass never described takes the latest description;
    - a line's speaker is set where the reading of the words alone and a
      look name the same one, or two looks agree and the words gave no name
      (`speaker_standing`). Looks that agree against the words change
      nothing.

    A shot with one later look, or two that disagree with each other, is
    left as it was and counted as open. A "speaker" that is not a character
    (a subtitle file's own label for a style or a note) is cleared whatever
    the looks say. `anime-build` reads the corrections.
    """
    report = {"shots_looked_at": 0, "shots_confirmed": 0, "shots_changed": 0, "shots_open": 0,
              "names_added": 0, "names_taken_off": 0, "speakers_changed": 0, "labels_cleared": 0}
    flagged: dict[tuple[str, int], set[str]] = defaultdict(set)
    for item in check(paths)["flags"]:
        if item.get("name") and item.get("shot") is not None and "wiki does not mention" in item["reason"]:
            flagged[(item["episode"], int(item["shot"]))].add(item["name"])
    with FactStore(paths.facts_db) as store:
        known = {
            row[0].lower() for row in store.connection.execute("SELECT name FROM nodes WHERE is_resolved = 1")
        } | {row[0].lower() for row in store.connection.execute("SELECT alias FROM aliases")}
    out_dir = anime_scenes.anime_dir(paths, "corrections")
    out_dir.mkdir(parents=True, exist_ok=True)
    for doc in anime_scenes._documents(paths):
        key = doc["episode"]
        first, first_speakers = _first(paths, key)
        fixed: dict[str, Any] = {"shots": {}, "speakers": {}}
        for index, line in enumerate(doc["lines"]):
            label = (line.get("speaker") or "").strip()
            if label and not first_speakers.get(str(index)) and label.lower() not in known \
                    and label.lower() not in _NOT_A_CHARACTER:
                fixed["speakers"][str(index)] = ""
                report["labels_cleared"] += 1
        for number, held in sorted(looks(paths, key).items()):
            report["shots_looked_at"] += 1
            before = first.get(number) or {}
            later = [held[n]["described"] for n in sorted(held) if (held[n]["described"].get("action") or "").strip()]
            had = list(before.get("characters") or [])
            if not (before.get("action") or "").strip():
                if later:
                    fixed["shots"][str(number)] = later[-1]
                    report["shots_changed"] += 1
                else:
                    report["shots_open"] += 1
            elif len(later) < 2:
                # One later look that agrees settles nothing either way.
                same = later and set(later[0].get("characters") or []) == set(had)
                report["shots_confirmed" if same else "shots_open"] += 1
            else:
                both = set(later[0].get("characters") or []) & set(later[1].get("characters") or [])
                neither = [
                    name for name in had
                    if all(name not in (look.get("characters") or []) for look in later)
                ]
                # A name is added only when the later looks keep everyone the
                # first pass saw and see one more. Where they swap a name
                # (Kiyui for Nat, Shiggy for Reg seen from behind, Mitty for
                # Nanachi: all three read by eye) the first pass was right,
                # and "adding" the swapped-in name put someone in the shot
                # who is not there.
                kept_all = all(set(had) <= set(look.get("characters") or []) for look in later)
                added = [
                    name for name in later[-1].get("characters") or []
                    if kept_all and name in both and name not in had
                ]
                dropped = [name for name in neither if name in flagged.get((key, number), set())]
                if added or dropped:
                    fixed["shots"][str(number)] = {
                        "characters": [name for name in had if name not in dropped] + added,
                    }
                    report["shots_changed"] += 1
                    report["names_added"] += len(added)
                    report["names_taken_off"] += len(dropped)
                elif set(later[0].get("characters") or []) == set(later[1].get("characters") or []) == set(had):
                    report["shots_confirmed"] += 1
                else:
                    report["shots_open"] += 1
        for index, votes in sorted(speaker_votes(paths, doc).items(), key=lambda item: int(item[0])):
            was = first_speakers.get(index) or (doc["lines"][int(index)].get("speaker") or "")
            standing, name = speaker_standing(votes)
            if standing not in ("words and a look", "looks, words silent"):
                continue
            if name and name != was and index not in fixed["speakers"]:
                fixed["speakers"][index] = name
                report["speakers_changed"] += 1
        target = out_dir / f"{key}.json"
        if fixed["shots"] or fixed["speakers"]:
            target.write_text(json.dumps(fixed, ensure_ascii=False, indent=1), encoding="utf-8")
        elif target.exists():
            target.unlink()
    return report


# ── Who speaks, read from the words alone ───────────────────────────────────
#
# Every look above is the same vision model looking at the same faces, so two
# looks share a mistake (Nat taken for Kiyui in every frame of a scene). On a
# sample of unflagged shots a second look gave another speaker for one line
# in four. The words carry evidence a face does not: who is called by name,
# who answers whom, how each one talks, what the wiki says each says. This
# reading sees no picture and none of the vision pass's names, so where it
# and a look agree, two unlike witnesses agree.

SPEAKERS_VERSION = "speakers-text-2026-11-23.1"
SPEAKER_LINES = 40
SPEAKER_CONTEXT = 8

SPEAKERS_SYSTEM = """You are given the subtitle lines of one stretch of an anime episode, in order, with what a wiki says happens in the episode and in the manga chapters it adapts. There is no picture. For each numbered line, say who speaks it.

Answer with JSON only, no prose, no code fences:
{"speakers": {"1": "Name", "2": "?"}}

- A name from the Cast list, spelled as listed. "Narrator" for narration over the picture. "?" when the lines and the wiki's telling do not let you tell.
- Work from what is said: a person called by name is being spoken to, so someone else is speaking; a question and its answer come from two people; each character has a way of talking; the wiki's telling says who says and does what at this point of the story.
- Consecutive lines are often one person carrying on, and a subtitle may break one sentence across two lines.
- Do not fill a line with a guess. "?" is the right answer when two people could equally have said it.
- The lines marked (earlier) are shown so you can follow the conversation; do not answer for them."""

_SPEAKERS_TEMPLATE = """Series: {series}
Episode: {episode}{title}

Cast (the wiki's list for this episode):
{cast}

Synopsis of the whole episode:
{synopsis}

The manga chapters this episode adapts, as the wiki tells them:
{adapted}

Lines ({t0} to {t1}; "---" marks a change of scene):
{lines}"""


def speakers_file(paths, key: str):
    return anime_scenes.anime_dir(paths, "speakers_text", f"{key}.json")


def text_speakers(paths, key: str) -> dict[str, str]:
    """line index -> the name the words-only reading gave ("" for "?")."""
    target = speakers_file(paths, key)
    if not target.exists():
        return {}
    held = json.loads(target.read_text(encoding="utf-8"))
    return held.get("speakers") or {} if held.get("version") == SPEAKERS_VERSION else {}


def read_speakers(paths, settings=None, workers: int = 8, effort: str = "low", limit: int = 0) -> dict[str, int]:
    """Ask who speaks every subtitle line, from the lines and the wiki alone."""
    from concurrent.futures import ThreadPoolExecutor

    from scriptengine.config import get_settings
    from scriptengine.llm.client import LLMClient, LLMUnavailable

    settings = settings or get_settings()
    client = LLMClient(settings)
    if not client.available():
        raise LLMUnavailable(f"No model at {client.settings.llm_base_url}.")
    report = {"episodes": 0, "requests": 0, "failed": 0, "lines": 0, "named": 0, "left": 0}
    anime = sqlite3.connect(f"file:{anime_scenes.store_path(paths)}?mode=ro", uri=True)
    scene_of = {(row[0], row[1]): row[2] for row in anime.execute("SELECT episode, idx, scene FROM lines")}
    anime.close()
    jobs = []
    held: dict[str, dict[str, str]] = {}
    with FactStore(paths.facts_db) as store:
        for doc in anime_scenes._documents(paths):
            key = doc["episode"]
            held[key] = text_speakers(paths, key)
            spoken = [(index, line) for index, line in enumerate(doc["lines"]) if line.get("kind") == "line"]
            todo = [index for index, _ in spoken if str(index) not in held[key]]
            if not todo:
                continue
            report["episodes"] += 1
            page = doc.get("page") or ""
            cast = anime_scenes.cast_for(store, page)
            head = {
                "series": paths.name, "episode": page or key,
                "title": f" ({doc['title']})" if doc.get("title") else "",
                "cast": "\n".join(f"- {name}" for name, _ in cast) or "(the wiki lists none)",
                "synopsis": anime_scenes.synopsis_for(store, page, limit=6000) or "(none on the wiki)",
                "adapted": anime_scenes.adapted_for(store, page, limit=9000) or "(the wiki lists none)",
            }
            names = {name.lower(): name for name, _ in cast} | {"narrator": "Narrator"}
            position = {index: at for at, (index, _) in enumerate(spoken)}
            for start in range(0, len(todo), SPEAKER_LINES):
                batch = todo[start:start + SPEAKER_LINES]
                before = spoken[max(0, position[batch[0]] - SPEAKER_CONTEXT):position[batch[0]]]
                shown, scene = [], None
                for index, line in before:
                    shown.append(f"(earlier) [{anime_scenes._clock(line['t0'])}] {line['text']}")
                    scene = scene_of.get((key, index))
                for number, index in enumerate(batch, start=1):
                    line = doc["lines"][index]
                    if scene is not None and scene_of.get((key, index)) != scene:
                        shown.append("---")
                    scene = scene_of.get((key, index))
                    shown.append(f"{number}. [{anime_scenes._clock(line['t0'])}] {line['text']}")
                prompt = _SPEAKERS_TEMPLATE.format(
                    **head, t0=anime_scenes._clock(doc["lines"][batch[0]]["t0"]),
                    t1=anime_scenes._clock(doc["lines"][batch[-1]]["t0"]), lines="\n".join(shown),
                )
                jobs.append((key, batch, prompt, names))
    if limit:
        jobs = jobs[:limit]

    def one(job):
        key, batch, prompt, names = job
        try:
            answer = client.complete(
                prompt, system=SPEAKERS_SYSTEM, temperature=0.0, max_tokens=8192,
                extra_body={"reasoning_effort": effort} if effort else None,
            )
            found = json.loads(answer[answer.index("{"): answer.rindex("}") + 1]).get("speakers") or {}
        except Exception:  # noqa: BLE001 - counted; the lines stay unasked and a rerun asks again
            return key, None
        out = {}
        for number, index in enumerate(batch, start=1):
            if str(number) in found:
                out[str(index)] = names.get(str(found[str(number)] or "").strip().lower(), "")
        return key, out

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for key, out in pool.map(one, jobs):
            report["requests"] += 1
            if out is None:
                report["failed"] += 1
                continue
            held[key].update(out)
            report["lines"] += len(out)
            report["named"] += sum(1 for name in out.values() if name)
            report["left"] += sum(1 for name in out.values() if not name)
            target = speakers_file(paths, key)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                json.dumps({"version": SPEAKERS_VERSION, "speakers": held[key]}, ensure_ascii=False), encoding="utf-8",
            )
    return report
