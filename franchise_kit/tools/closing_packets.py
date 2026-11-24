"""Packets for the readers who close a series' text layers, and what comes back.

    python franchise_kit/tools/closing_packets.py fix    --series mia --out <dir>   # rows a model could not settle
    python franchise_kit/tools/closing_packets.py worked-out --series mia --out <dir>   # claims whose ends the model worked out
    python franchise_kit/tools/closing_packets.py narrative --series mia --out <dir>    # synopsis and History lines not classed as events
    python franchise_kit/tools/closing_packets.py screen --series mia --out <dir> --read <dir1>,<dir2>   # unread rows where a fault is likely
    python franchise_kit/tools/closing_packets.py collect --series mia --dir <dir> --to <file.jsonl>
    python franchise_kit/tools/closing_packets.py audit  --series mia --out <dir>   # blind samples of the final rows
    python franchise_kit/tools/closing_packets.py score  --dir <dir> --md <report.md>
    python franchise_kit/tools/closing_packets.py audit  --series mia --out <dir> --layers states,flashback --size 100000
    python franchise_kit/tools/closing_packets.py rulings --series mia --dir <dir> --to <file.jsonl>   # every row of a small layer, ruled on
    python franchise_kit/tools/closing_packets.py brief  --series mia --dir <dir>[,<dir>] --kind audit|fixes   # what to start next, and its cost

The cheap model reads every row twice (`read-check`, `pronouns`). What it
cannot settle is small and is exactly where it is weakest: who a pronoun is,
rows its two readings dispute, event lines it found nothing in, and ability
rows read off headings. `fix` writes those as packets: each a passage of the
wiki with the rows under it. A stronger reader rules on every row of a packet
and writes `<packet>.out.json` beside it (the workflow scripts in
`franchise_kit/workflows/` run one reader a packet). `collect` turns the
verdicts into ledger lines; append them to the series' ledger.jsonl and run
`ledger-apply`, whose guards still decide what lands.

`audit` draws a blind sample of each layer as it stands after that, for the
same kind of reader to mark right or wrong, and `score` adds them up. On Made
in Abyss: 949 rows fixed by 8 readers in under three minutes, 1,367 audited
by 14.

A wiki's own name for a group the passages call otherwise goes in
overrides.yaml as `reader_aliases: {"Hello Abyss": ["Riko's group"]}`; a
reader's answer in one of those words is stored under the page.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scriptengine import ledger  # noqa: E402
from scriptengine.config import load_overrides, series_paths  # noqa: E402
from scriptengine.index.chunker import split_sentences  # noqa: E402
from scriptengine.ingest import pronouns, reader  # noqa: E402
from scriptengine.stores.facts import FactStore  # noqa: E402

READER = "claude-opus-reader"


def _render(store, rows, tag, layer, per_unit, index, extra=None, shuffle=None):
    units = reader.build_units(store, rows, layer, per_unit)
    if shuffle is not None:
        shuffle.shuffle(units)
    blocks, count = [], 0
    for unit in units:
        lines = "\n".join(f"{unit.first + o + 1}. {s}" for o, s in enumerate(unit.sentences))
        shown = []
        for row in unit.rows:
            count += 1
            row_id = f"{tag}{count}"
            index[row_id] = {"task": tag, "layer": layer, "key": row.key}
            where = f"line {row.line + 1}" if row.line is not None else "line unknown: find the quote"
            shown.append(f"[{row_id}] ({where}): {row.shown}")
            if extra and row.key in extra:
                shown.append("      " + extra[row.key])
        blocks.append((len(unit.rows), (
            f"### Page: {unit.doc_title} | Section: {unit.breadcrumb or '(lead)'}\n"
            f"Passage (lines {unit.first + 1} to {unit.first + len(unit.sentences)} of {unit.total}):\n{lines}\n\n"
            "Rows:\n" + "\n".join(shown) + "\n"
        )))
    return blocks


def fresh(out: Path) -> Path:
    """The folder to write packets into. A folder that already holds readers'
    answers is set aside under a dated name first.

    Row ids are positions (`D1`, `D2`, ...), and `collect` and `score` join an
    answer to a row through this folder's index.json. Packets rebuilt into a
    folder with answers in it would pair yesterday's verdict for `D17` with
    whatever row is seventeenth today, and `collect` would write that to the
    ledger. The pipeline rebuilds packets whenever a step before them runs
    again (`--from read`), so this is the ordinary case, not a rare one.
    """
    if out.is_dir() and any(out.glob("*.out.json")):
        from datetime import datetime

        aside = out.with_name(f"{out.name}.answered-{datetime.now():%Y%m%d-%H%M%S}")
        out.rename(aside)
        print(f"{out} held readers' answers: set aside as {aside.name} (collect or score it from there)")
    out.mkdir(parents=True, exist_ok=True)
    return out


def _write(out: Path, name: str, blocks, rows_per_packet: int, manifest: dict) -> None:
    total = sum(block[0] for block in blocks)
    parts = max(1, round(total / rows_per_packet))
    files: list[list[str]] = [[]]
    count = 0
    for size, text in blocks:
        if count >= total / parts * len(files) and len(files) < parts:
            files.append([])
        files[-1].append(text)
        count += size
    for number, held in enumerate(files, start=1):
        (out / f"{name}_{number}.md").write_text("\n\n".join(held), encoding="utf-8")
    manifest[name] = [f"{name}_{number}" for number in range(1, len(files) + 1)]
    print(f"{name}: {total} rows in {len(files)} packets")


def fix(series: str, out: Path) -> None:
    paths = series_paths(series)
    fresh(out)
    index: dict = {}
    manifest: dict = {}
    with FactStore(paths.facts_db) as store:
        connection = store.connection
        _write(out, "pron", _render(store, pronouns.candidates(store), "P", "claims", 12, index), 135, manifest)

        by_key = {row.key: row for row in reader.load_rows(store, "claims")}
        said, disputed = {}, []
        for item in reader.settle(store, "claims")["rows"]:
            key = json.dumps(item["key"], ensure_ascii=False)
            if key not in by_key:
                continue
            said[key] = "automated readers said: " + "; ".join(
                f"{stance}: {r['verdict']}" + (f" to {json.dumps(r['to'], ensure_ascii=False)}" if r["to"] else "")
                + (f" ({r['why'][:80]})" if r.get("why") else "")
                for stance, r in item["readings"].items()
            )
            disputed.append(by_key[key])
        _write(out, "disp", _render(store, disputed, "D", "claims", 12, index, extra=said), 110, manifest)

        empty = [
            reader.Row("empty", json.dumps([r[0], r[1]], ensure_ascii=False), r[2], r[3],
                       "(an event line with no row: what does it say happened?)")
            for r in connection.execute(
                "SELECT m.doc_title, m.content_hash, m.section_id, m.sentence_ordinal FROM meaning m"
                " WHERE m.class = 'event' AND m.section_id > 0"
                " AND EXISTS (SELECT 1 FROM claims c WHERE c.doc_title = m.doc_title AND c.content_hash = m.content_hash)"
                " AND NOT EXISTS (SELECT 1 FROM claims c WHERE c.doc_title = m.doc_title"
                " AND c.content_hash = m.content_hash AND c.none_reason IS NULL)"
            )
        ]
        _write(out, "empty", _render(store, empty, "E", "claims", 12, index), 110, manifest)

        blocks = []
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        for number, row in enumerate(connection.execute(
            "SELECT character, name, kind, acquired, section FROM abilities ORDER BY character, name"
        ) if "abilities" in tables else [], start=1):
            section = connection.execute(
                "SELECT d.title, s.text FROM sections s JOIN documents d ON d.id = s.document_id"
                " WHERE (d.title = ? COLLATE NOCASE OR d.title LIKE ?) AND s.breadcrumb = ?"
                " ORDER BY LENGTH(d.title) LIMIT 1",
                (row["character"], row["character"] + "/%", row["section"]),
            ).fetchone()
            text = " ".join((section["text"] if section else "").split()[:260])
            index[f"A{number}"] = {"task": "A", "layer": "abilities",
                                   "key": json.dumps([row["character"], row["name"]], ensure_ascii=False)}
            blocks.append((1, (
                f"[A{number}] character: {row['character']} | ability: {row['name']} | kind: {row['kind']}"
                f" | acquired: {row['acquired']}\n  heading it was read from: {row['section']}"
                f" (page: {section['title'] if section else '?'})\n  text under that heading: {text or '(no text found)'}\n"
            )))
        if blocks:
            _write(out, "abil", blocks, 110, manifest)
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


_DESCRIBES = __import__("re").compile(
    r"^(?:the|a|an|his|her|their|its|this|that|these|those|one of|some of|both|all)\b", __import__("re").IGNORECASE
)


def worked_out(series: str, out: Path) -> None:
    """Packets of the claims whose ends the model had to work out.

    A blind audit of Made in Abyss found 6% of model-written claims faulty,
    and nine in eleven of those were rows where a name is stored that the
    line does not write (a pronoun the model resolved), a pointing word was
    left, or the subject is a description ("the boy"). That is three claims
    in ten; the rest copy both ends from the line and were wrong one time
    in seventy. So the readers get this part, not the layer.
    """
    paths = series_paths(series)
    fresh(out)
    index: dict = {}
    manifest: dict = {}
    with FactStore(paths.facts_db) as store:
        connection = store.connection
        held = {}
        for r in connection.execute(
            "SELECT doc_title, content_hash, subject_name, predicate, object_name, subject_node, object_node, model"
            " FROM claims WHERE none_reason IS NULL"
        ):
            held[json.dumps([r[0], r[1], r[2], r[3], r[4]], ensure_ascii=False)] = (r[5], r[6], r[7])
        names = {row[0]: row[1] for row in connection.execute("SELECT id, name FROM nodes")}
        lines: dict[int, list[str]] = {}
        chosen = []
        for row in reader.load_rows(store, "claims"):
            if row.key not in held or row.line is None:
                continue
            subject_node, object_node, model = held[row.key]
            if model == "reader":
                continue
            if row.section_id not in lines:
                found = reader.section_text(store, row.section_id)
                lines[row.section_id] = reader._sentences(found[2]) if found else []
            if row.line >= len(lines[row.section_id]):
                continue
            line = lines[row.section_id][row.line]
            _page, _hash, subject, _predicate, obj = json.loads(row.key)
            weak = False
            for side, node, name in (("subject", subject_node, subject), ("object", object_node, obj)):
                if node is not None:
                    weak = weak or not pronouns._written(store, node, names.get(node, ""), line)
                elif name and pronouns._is_anaphor(name):
                    weak = True
                elif side == "subject" and name and _DESCRIBES.match(name.strip()) and len(name.split()) <= 6:
                    weak = True
            if weak:
                chosen.append(row)
        _write(out, "claim", _render(store, chosen, "D", "claims", 12, index), 135, manifest)
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def narrative(series: str, out: Path, sections: list[str]) -> None:
    """Packets of the lines in story-telling sections that are NOT classed as
    events. A synopsis or a History recounts what happened, so a line there
    classed as a standing state or a trait is where the class faults were
    (six of the nine wrong classes in the blind audit); on Made in Abyss
    that is 582 of 13,825 lines."""
    paths = series_paths(series)
    fresh(out)
    index: dict = {}
    manifest: dict = {}
    wanted = {name.strip().lower() for name in sections}
    with FactStore(paths.facts_db) as store:
        rows = []
        for row in store.connection.execute(
            "SELECT m.doc_title, m.content_hash, m.section_id, m.sentence_ordinal, m.class, s.breadcrumb"
            " FROM meaning m JOIN sections s ON s.id = m.section_id WHERE m.class != 'event'"
            " ORDER BY m.section_id, m.sentence_ordinal"
        ):
            if (row["breadcrumb"] or "").split(" / ")[0].strip().lower() in wanted:
                rows.append(reader.Row("narrative", json.dumps([row[0], row[1]], ensure_ascii=False), row[2], row[3],
                                       f"this line is classed: {row['class']}"))
        _write(out, "reclass", _render(store, rows, "N", "claims", 12, index), 120, manifest)
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


_RE = __import__("re")
_NOT_DONE = _RE.compile(
    r"\b(?:not|never|neither|nor|no longer|unable|fails? to|failed to|refus\w+|decid\w+ to|plans? to|planned to|"
    r"wants? to|wanted to|wish\w* to|tries to|tried to|attempt\w* to|intend\w* to|about to|order\w* \w+ to|"
    r"ask\w* \w+ to|tell\w* \w+ to|told \w+ to|will|would|should|could|if)\b", _RE.IGNORECASE)
_HELPER_END = _RE.compile(
    r"\b(?:makes?|made|does|did|causes?|caused|lets?|gets?|got|has|had|leaves?|left|gives?|gave|turns?|keeps?|kept)$",
    _RE.IGNORECASE)
_POINTS = _RE.compile(r"\b(?:his|her|their|its|one|ones|other|others|same|former|latter)\b", _RE.IGNORECASE)
_SUBJECT_PRONOUN = _RE.compile(r"\b(?:he|she|they|who)\s+(?:\w+\s+){0,2}$", _RE.IGNORECASE)
_OBJECT_PRONOUN = _RE.compile(r"^\s+(?:\w+\s+){0,1}(?:him|her|them)\b", _RE.IGNORECASE)


def screen(series: str, out: Path, read_dirs: list[Path], story: list[str]) -> None:
    """Packets of the rows no reader has read where a fault is LIKELY, found
    without a model. What a blind audit found wrong in the unread rows of
    Made in Abyss, turned into four tests on a claim and three on a line's
    class:

    claims  - a pronoun stands right at the predicate in a line that names two
              characters, while the row stores a name ("she asks for more"
              given to the wrong one of the two);
            - "not", a plan or an order near the predicate (stored as done);
            - the predicate ends on a helper verb ("caused", "makes": cut);
            - an end with a pointing word inside it ("a new one", "their body").
    classes - one of the model's readings wanted another class;
            - an event outside the story-telling sections, or in a page lead.

    That was 2,310 of 8,915 unread claims and 1,531 of 13,243 unread lines:
    a quarter and an eighth of what reading everything would cost. `read_dirs`
    are earlier packet folders; rows in their indexes are left out.
    """
    paths = series_paths(series)
    fresh(out)
    index: dict = {}
    manifest: dict = {}
    already: set[str] = set()
    for folder in read_dirs:
        if (folder / "index.json").exists():
            already |= {held["key"] for held in json.loads((folder / "index.json").read_text(encoding="utf-8")).values()}
    narrative_tops = {name.strip().lower() for name in story}
    with FactStore(paths.facts_db) as store:
        connection = store.connection
        types = {row[0]: (row[1] or "") for row in connection.execute(
            "SELECT n.id, d.page_type FROM nodes n JOIN documents d ON d.id = n.document_id")}
        people = [(row[0], row[1]) for row in connection.execute("SELECT id, name FROM nodes WHERE is_resolved = 1")
                  if len(row[1]) >= 4 and types.get(row[0]) == "character"]
        named = _RE.compile(
            r"(?<![\w-])(" + "|".join(_RE.escape(name) for _, name in sorted(people, key=lambda x: -len(x[1])))
            + r")(?![\w-])") if people else None
        lines: dict[int, list[str]] = {}

        def line_of(row) -> str:
            if row.section_id not in lines:
                found = reader.section_text(store, row.section_id)
                lines[row.section_id] = reader._sentences(found[2]) if found else []
            held = lines[row.section_id]
            return held[row.line] if row.line is not None and row.line < len(held) else ""

        held_claims = {
            json.dumps([r[0], r[1], r[2], r[3], r[4]], ensure_ascii=False): (r[5], r[6], r[7])
            for r in connection.execute(
                "SELECT doc_title, content_hash, subject_name, predicate, object_name, subject_node, object_node, model"
                " FROM claims WHERE none_reason IS NULL")
        }
        chosen = []
        for row in reader.load_rows(store, "claims"):
            if row.key not in held_claims or row.key in already:
                continue
            subject_node, object_node, model = held_claims[row.key]
            line = line_of(row)
            if model == "reader" or not line:
                continue
            _page, _hash, subject, predicate, obj = json.loads(row.key)
            words = (predicate or "").split() or [""]
            start = line.lower().find(words[0].lower()) if words[0] else -1
            end = line.lower().find(words[-1].lower(), max(start, 0)) if words[-1] else -1
            before = line[max(0, start - 22):start] if start >= 0 else ""
            after = line[end + len(words[-1]):end + len(words[-1]) + 22] if end >= 0 else ""
            window = line[max(0, start - 45):start + len(predicate or "") + 8] if start >= 0 else line
            two = named is not None and len(set(named.findall(line))) >= 2
            likely = (
                (two and ((subject_node is not None and _SUBJECT_PRONOUN.search(before))
                          or (object_node is not None and _OBJECT_PRONOUN.search(after))))
                or bool(_NOT_DONE.search(window))
                or bool(_HELPER_END.search((predicate or "").strip()))
                or any(node is None and name and _POINTS.search(name) and len(name.split()) <= 5
                       for node, name in ((subject_node, subject), (object_node, obj)))
            )
            if likely:
                chosen.append(row)
        _write(out, "claim", _render(store, chosen, "D", "claims", 12, index), 135, manifest)

        readings = reader.stored(store, "meaning")
        where = {row[0]: (row[1] or "") for row in connection.execute("SELECT id, breadcrumb FROM sections")}
        classes = {(row[0], row[1]): row[2] for row in connection.execute(
            "SELECT doc_title, content_hash, class FROM meaning")}
        picked = []
        for row in reader.load_rows(store, "meaning"):
            page, content_hash = json.loads(row.key)[:2]
            key = json.dumps([page, content_hash], ensure_ascii=False)
            if key in already:
                continue
            now = classes.get((page, content_hash))
            top = where.get(row.section_id, "").split(" / ")[0].strip().lower()
            likely = (
                any("class" in (said.get("to") or {}) for said in readings.get(row.key, {}).values())
                or (now == "event" and (row.section_id <= 0 or top not in narrative_tops))
            )
            if likely:
                picked.append(reader.Row("class", key, row.section_id, row.line, f"this line is classed: {now}"))
        _write(out, "class", _render(store, picked, "N", "claims", 12, index), 120, manifest)
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def collect(series: str, directory: Path, target: Path, date: str) -> None:
    paths = series_paths(series)
    index = json.loads((directory / "index.json").read_text(encoding="utf-8"))
    answers = {}
    for file in sorted(glob.glob(str(directory / "*.out.json"))):
        for row in json.loads(Path(file).read_text(encoding="utf-8"))["rows"]:
            answers[row["id"]] = row
    print(f"{len(answers)} answers, {len([k for k in index if k not in answers])} rows unanswered")
    aliases = {
        str(word).lower(): page
        for page, words in (load_overrides(paths).get("reader_aliases") or {}).items() for word in words
    }
    entries, stats = [], collections.Counter()
    with FactStore(paths.facts_db) as store:
        split: dict[int, list[str]] = {}

        def line_of(page: str, content_hash: str) -> str:
            row = store.connection.execute(
                "SELECT section_id, sentence_ordinal FROM meaning WHERE doc_title = ? AND content_hash = ?"
                " AND section_id > 0", (page, content_hash),
            ).fetchone()
            if row is None:
                return ""
            if row[0] not in split:
                text = store.connection.execute("SELECT text FROM sections WHERE id = ?", (row[0],)).fetchone()
                split[row[0]] = list(split_sentences(text[0] if text else ""))
            return split[row[0]][row[1]] if row[1] < len(split[row[0]]) else ""

        def canon(name) -> str:
            name = str(name or "").strip()
            if name.lower() in aliases:
                return aliases[name.lower()]
            node = ledger._node(store, name) or (ledger._node(store, name[4:]) if name.lower().startswith("the ") else None)
            return node[1] if node else name

        for row_id, answer in answers.items():
            if row_id not in index:
                continue
            task, key = index[row_id]["task"], json.loads(index[row_id]["key"])
            base = {"readers": [READER], "date": date}
            note = answer.get("note") or ""
            if task == "P":
                page, content_hash, subject, predicate, obj, side = key
                names = []
                for name in answer.get("is") or []:
                    name = canon(name)
                    if name and name not in names:
                        names.append(name)
                if not names:
                    stats["pronoun left as it is"] += 1
                    continue
                line, word = line_of(page, content_hash), subject if side == "subject" else obj
                entries.append({**base, "layer": "claims", "page": page, "line": line, "subject": subject,
                                "predicate": predicate, "object": obj, "verdict": "correct",
                                "to": {side: names[0]}, "why": f"\"{word}\" is {names[0]}" + (f" ({note})" if note else "")})
                for name in names[1:]:
                    entries.append({**base, "layer": "claims", "page": page, "line": line, "verdict": "add",
                                    "predicate": predicate, "subject": name if side == "subject" else subject,
                                    "object": name if side == "object" else obj, "why": f"\"{word}\" is also {name}"})
                stats["pronoun named"] += 1
            elif task == "D":
                page, content_hash, subject, predicate, obj = key
                line, verdict = line_of(page, content_hash), answer.get("verdict")
                row = {**base, "layer": "claims", "page": page, "line": line, "subject": subject,
                       "predicate": predicate, "object": obj, "why": note}
                if verdict == "correct":
                    to = {k: canon(v) for k, v in (answer.get("to") or {}).items() if k in ("subject", "object")}
                    if to:
                        entries.append({**row, "verdict": "correct", "to": to})
                elif verdict == "remove":
                    entries.append({**row, "verdict": "remove"})
                for more in answer.get("add") or []:
                    entries.append({**base, "layer": "claims", "page": page, "line": line, "verdict": "add",
                                    "subject": canon(more.get("subject")), "predicate": more.get("predicate"),
                                    "object": canon(more.get("object")) if more.get("object") else None,
                                    "why": "someone the line is also about"})
                stats[f"disputed: {verdict}"] += 1
            elif task == "E":
                page, content_hash = key
                line = line_of(page, content_hash)
                for claim in answer.get("claims") or []:
                    entries.append({**base, "layer": "claims", "page": page, "line": line, "verdict": "add",
                                    "subject": canon(claim.get("subject")), "predicate": claim.get("predicate"),
                                    "object": canon(claim.get("object")) if claim.get("object") else None,
                                    "why": "read from the line by a reader"})
                if answer.get("class") in ("standing state", "trait", "trivia"):
                    entries.append({**base, "layer": "meaning", "page": page, "line": line, "verdict": "correct",
                                    "to": {"class": answer["class"]}, "why": note or "not an event"})
                    stats["empty line: not an event"] += 1
                stats["empty line: given claims"] += bool(answer.get("claims"))
            elif task == "N":
                page, content_hash = key
                line = line_of(page, content_hash)
                if answer.get("class") in ("event", "standing state", "trait", "trivia"):
                    entries.append({**base, "layer": "meaning", "page": page, "line": line, "verdict": "correct",
                                    "to": {"class": answer["class"]}, "why": note})
                    stats[f"narrative line: now {answer['class']}"] += 1
                else:
                    stats["narrative line: class kept"] += 1
                if answer.get("class") == "event":
                    for claim in answer.get("claims") or []:
                        entries.append({**base, "layer": "claims", "page": page, "line": line, "verdict": "add",
                                        "subject": canon(claim.get("subject")), "predicate": claim.get("predicate"),
                                        "object": canon(claim.get("object")) if claim.get("object") else None,
                                        "why": "read from the line by a reader"})
            elif task == "A":
                character, name = key
                entry = {**base, "layer": "abilities", "character": character, "name": name,
                         "verdict": answer.get("verdict"), "why": note}
                if entry["verdict"] == "correct":
                    entry["to"] = {k: v for k, v in (answer.get("to") or {}).items() if k in ("name", "kind", "acquired")}
                entries.append(entry)
                stats[f"ability: {entry['verdict']}"] += 1
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("".join(json.dumps(entry, ensure_ascii=False) + "\n" for entry in entries), encoding="utf-8")
    print(f"{len(entries)} ledger lines -> {target}")
    for name, count in sorted(stats.items()):
        print(f"  {count:>5}  {name}")


def audit(series: str, out: Path, size: int, seed: int, layers: set[str] | None = None) -> None:
    paths = series_paths(series)
    fresh(out)
    rng = random.Random(seed)
    index: dict = {}
    manifest: dict = {}

    def sample(rows, count):
        rows = list(rows)
        rng.shuffle(rows)
        return rows[:count]

    with FactStore(paths.facts_db) as store:
        connection = store.connection
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        wanted = lambda name: layers is None or name in layers  # noqa: E731
        if wanted("events"):
            _write(out, "events", _render(store, sample(reader.load_rows(store, "events"), size), "EV", "events", 6, index, shuffle=rng), 100, manifest)
        if wanted("relations"):
            _write(out, "relations", _render(store, sample(reader.load_rows(store, "relations"), size), "RL", "relations", 6, index, shuffle=rng), 100, manifest)
        rows = reader.load_rows(store, "claims") if wanted("claims") else []
        by_reader = {
            json.dumps([r[0], r[1], r[2], r[3], r[4]], ensure_ascii=False) for r in connection.execute(
                "SELECT doc_title, content_hash, subject_name, predicate, object_name FROM claims"
                " WHERE model = 'reader' AND none_reason IS NULL")
        }
        # Two strata: what the model wrote, and what a reader changed or added.
        chosen = sample([r for r in rows if r.key not in by_reader], size * 3 // 5) \
            + sample([r for r in rows if r.key in by_reader], size * 2 // 5)
        strata = {row.key: ("reader" if row.key in by_reader else "model") for row in chosen}
        if wanted("claims"):
            _write(out, "claims", _render(store, chosen, "CL", "claims", 6, index, shuffle=rng), 100, manifest)
        for row_id, held in index.items():
            if held["task"] == "CL":
                held["stratum"] = strata.get(held["key"], "")
        if wanted("meaning"):
            _write(out, "meaning", _render(store, sample(reader.load_rows(store, "meaning"), size), "MN", "meaning", 6, index, shuffle=rng), 100, manifest)
        if "states" in tables and wanted("states"):
            checked = {
                json.dumps(list(r), ensure_ascii=False) for r in connection.execute(
                    "SELECT doc_title, content_hash, entity_node, dimension, change, value FROM states"
                    " WHERE source = 'claims' AND checked = 1")
            }
            held = [row for row in reader.load_rows(store, "states") if row.key in checked]
            _write(out, "states", _render(store, sample(held, size * 2 // 3), "ST", "states", 6, index, shuffle=rng), 100, manifest)
        if "flashbacks" in tables and wanted("flashback"):
            told = []
            for r in connection.execute(
                "SELECT f.doc_title, f.content_hash, f.section_id, f.told_arc, f.before_arc, f.basis, m.sentence_ordinal"
                " FROM flashbacks f JOIN meaning m ON m.doc_title = f.doc_title AND m.content_hash = f.content_hash"
                " AND m.section_id = f.section_id WHERE f.checked = 1"
            ):
                when = f"told in chapter {r[3]}" if r[3] is not None else "no chapter cited"
                bound = (f"; stored as happening BEFORE the events of chapter {r[4]}" if r[4] is not None
                         else "; no bound stored")
                told.append(reader.Row("flashback", json.dumps([r[0], r[1]], ensure_ascii=False), r[2], r[6],
                                       f"this line is stored as backstory or a flashback ({when}{bound}; found by: {r[5]})"))
            _write(out, "flashback", _render(store, sample(told, size // 3), "FB", "claims", 5, index, shuffle=rng), 100, manifest)
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def score(directory: Path, report: Path | None) -> None:
    index = json.loads((directory / "index.json").read_text(encoding="utf-8"))
    names = {"EV": "events", "RL": "relations", "CL": "claims", "MN": "line classes", "ST": "state changes",
             "FB": "told later than it happened"}
    tally: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    wrong = []
    for file in sorted(glob.glob(str(directory / "*.out.json"))):
        for row in json.loads(Path(file).read_text(encoding="utf-8"))["rows"]:
            held = index.get(row["id"])
            if held is None:
                continue
            layer = names.get(held["task"], held["task"]) + (f" ({held['stratum']})" if held.get("stratum") else "")
            tally[layer][row.get("verdict") or "?"] += 1
            if row.get("verdict") != "right":
                wrong.append((layer, row["id"], row.get("verdict"), row.get("note") or "", held["key"]))
    lines = ["| layer | read | right | wrong | unsure | right of those settled |", "|---|---:|---:|---:|---:|---:|"]
    for layer, counts in sorted(tally.items()):
        settled = counts["right"] + counts["wrong"]
        lines.append(f"| {layer} | {sum(counts.values())} | {counts['right']} | {counts['wrong']} | {counts['unsure']} |"
                     f" {counts['right'] / settled:.1%} |" if settled else f"| {layer} | 0 | 0 | 0 | 0 | |")
    print("\n".join(lines))
    if report:
        body = ["# Blind audit of the final rows", "", *lines, "", "## Rows not marked right", ""]
        body += [f"- `{row_id}` {layer}, {verdict}: {note} — `{key[:160]}`" for layer, row_id, verdict, note, key in wrong]
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text("\n".join(body) + "\n", encoding="utf-8")
    (directory / "not_right.json").write_text(json.dumps(wrong, ensure_ascii=False), encoding="utf-8")


def rulings(series: str, directory: Path, target: Path, date: str) -> None:
    """Where every row of a small layer was read (`audit --layers states,flashback
    --size 100000`), the verdicts are rulings: right keeps the row, wrong or
    unsure takes it out of what is served. Written as ledger lines."""
    paths = series_paths(series)
    index = json.loads((directory / "index.json").read_text(encoding="utf-8"))
    entries, stats = [], collections.Counter()
    with FactStore(paths.facts_db) as store:
        split: dict[int, list[str]] = {}

        def line_of(page: str, content_hash: str) -> str:
            row = store.connection.execute(
                "SELECT section_id, sentence_ordinal FROM meaning WHERE doc_title = ? AND content_hash = ?"
                " AND section_id > 0", (page, content_hash),
            ).fetchone()
            if row is None:
                return ""
            if row[0] not in split:
                text = store.connection.execute("SELECT text FROM sections WHERE id = ?", (row[0],)).fetchone()
                split[row[0]] = list(split_sentences(text[0] if text else ""))
            return split[row[0]][row[1]] if row[1] < len(split[row[0]]) else ""

        for file in sorted(glob.glob(str(directory / "*.out.json"))):
            for row in json.loads(Path(file).read_text(encoding="utf-8"))["rows"]:
                held = index.get(row["id"])
                if held is None or held["task"] not in ("ST", "FB"):
                    continue
                key = json.loads(held["key"])
                verdict = "keep" if row.get("verdict") == "right" else "remove"
                base = {"readers": [READER], "date": date, "verdict": verdict, "why": row.get("note") or ""}
                if held["task"] == "ST":
                    page, content_hash, node, dimension, change, value = key
                    name = store.connection.execute("SELECT name FROM nodes WHERE id = ?", (node,)).fetchone()
                    entries.append({**base, "layer": "states", "page": page, "line": line_of(page, content_hash),
                                    "who": name[0] if name else "", "dimension": dimension, "change": change,
                                    "value": value or ""})
                else:
                    entries.append({**base, "layer": "flashback", "page": key[0], "line": line_of(key[0], key[1])})
                stats[f"{entries[-1]['layer']}: {verdict}"] += 1
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("".join(json.dumps(entry, ensure_ascii=False) + "\n" for entry in entries), encoding="utf-8")
    print(f"{len(entries)} ledger lines -> {target}")
    for name, count in sorted(stats.items()):
        print(f"  {count:>5}  {name}")


# Reader tokens a row, measured on Made in Abyss with Opus 5.5 at medium
# effort: 0.7 thousand on the long runs, 1.2 thousand on the short ones.
TOKENS_A_ROW = (700, 1200)
# manifest name -> what the workflow script calls the task or the layer.
_AUDIT_LAYERS = {"events": "events", "relations": "relations", "claims": "claims", "meaning": "meaning",
                 "states": "states", "flashback": "flashback"}
_FIX_TASKS = {"pron": "pron", "disp": "disp", "empty": "empty", "abil": "abil", "claim": "claim", "reclass": "class",
              "class": "class"}


def brief(series: str, directories: list[Path], kind: str) -> None:
    """What a person starts next, and what it will cost, for packet folders
    already written. The readers are agents of a workflow, which the pipeline
    cannot start: this prints the script, its arguments ready to paste, the
    rows and the token range, and the commands that bring the verdicts back.
    """
    repo = Path(__file__).resolve().parents[2]
    script = repo / "franchise_kit" / "workflows" / ("blind_audit.js" if kind == "audit" else "reader_fixes.js")
    names = _AUDIT_LAYERS if kind == "audit" else _FIX_TASKS
    key = "layer" if kind == "audit" else "task"
    total_rows = total_packets = 0
    print(f"READERS NEEDED ({'blind audit' if kind == 'audit' else 'fixes'}, series {series}). Nothing below is started for you.")
    for directory in directories:
        if not (directory / "manifest.json").exists():
            print(f"\n  {directory}: no packets here")
            continue
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        index = json.loads((directory / "index.json").read_text(encoding="utf-8")) if (directory / "index.json").exists() else {}
        held = [{key: names.get(name, name), "name": packet_name} for name, files in manifest.items() for packet_name in files
                if (directory / f"{packet_name}.md").exists() and (directory / f"{packet_name}.md").stat().st_size > 0]
        rows = len(index)
        total_rows += rows
        total_packets += len(held)
        if not rows:
            print(f"\n  {directory}: 0 rows, nothing to read")
            continue
        args = {"dir": str(directory), "repo": str(repo), "series": series,
                "notes": "<one or two sentences on how this wiki writes: who 'they' is, the page name of the party>",
                "packets": held}
        print(f"\n  {directory}: {rows} rows in {len(held)} packets, about "
              f"{rows * TOKENS_A_ROW[0] / 1e6:.1f} to {rows * TOKENS_A_ROW[1] / 1e6:.1f}M reader tokens, one reader a packet")
        print(f"    workflow script: {script}")
        print(f"    args: {json.dumps(args, ensure_ascii=False)}")
        if kind == "audit":
            print(f"    then: python franchise_kit/tools/closing_packets.py score --dir {directory}"
                  f" --md reports/{series}/audits/{directory.name}.md")
        else:
            print(f"    then: python franchise_kit/tools/closing_packets.py collect --series {series} --dir {directory}"
                  f" --to {directory}/ledger_lines.jsonl")
    print(f"\n  In all: {total_rows} rows, {total_packets} readers, about {total_rows * TOKENS_A_ROW[0] / 1e6:.1f} to"
          f" {total_rows * TOKENS_A_ROW[1] / 1e6:.1f}M reader tokens. Check the plan limit first (8M tokens moved a"
          " 5-hour window by about 60 points).")
    if kind == "audit":
        print("  After scoring: read the rows not marked right for a CAUSE a rule in overrides.yaml removes, before"
              " any more reading. A small layer with faults is read whole (`audit --layers <layer> --size 100000`,"
              " then `rulings`).")
    else:
        print("  Before the whole run: start two packets of the largest folder alone and read what changed (on Made"
              " in Abyss that pilot cut 2,309 screened claims to 394). After `collect`: read a sample of the ledger"
              f" lines, append them to series/{series}/ledger.jsonl, and run the pipeline again; its next step"
              " applies them.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("fix", "worked-out", "narrative", "screen", "collect", "audit", "score", "rulings", "brief"))
    parser.add_argument("--kind", default="fixes", choices=("audit", "fixes"), help="brief: which workflow the folders are for.")
    parser.add_argument("--series")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--to", type=Path)
    parser.add_argument("--md", type=Path)
    parser.add_argument("--date", default="")
    parser.add_argument("--size", type=int, default=300)
    parser.add_argument("--seed", type=int, default=2311)
    parser.add_argument("--sections", default="Synopsis,History,Plot", help="narrative: top-level section titles that tell the story.")
    parser.add_argument("--read", default="", help="screen: earlier packet folders, comma separated; their rows are left out.")
    parser.add_argument("--layers", default="", help="audit: only these layers, comma separated (events, relations, claims, meaning, states, flashback). With a large --size, every row of a small layer.")
    args = parser.parse_args()
    if args.mode == "brief":
        brief(args.series, [Path(item) for item in str(args.dir).split(",") if item], args.kind)
    elif args.mode == "fix":
        fix(args.series, args.out)
    elif args.mode == "worked-out":
        worked_out(args.series, args.out)
    elif args.mode == "screen":
        screen(args.series, args.out, [Path(item) for item in args.read.split(",") if item], args.sections.split(","))
    elif args.mode == "narrative":
        narrative(args.series, args.out, args.sections.split(","))
    elif args.mode == "collect":
        collect(args.series, args.dir, args.to, args.date)
    elif args.mode == "audit":
        audit(args.series, args.out, args.size, args.seed, set(args.layers.split(",")) if args.layers else None)
    elif args.mode == "rulings":
        rulings(args.series, args.dir, args.to, args.date)
    else:
        score(args.dir, args.md)


if __name__ == "__main__":
    main()
