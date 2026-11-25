"""Who or what a claim end the line does not name stands for, one end at a time, with lookups over the wiki.

Why this exists: on Made in Abyss (reports/mia/resolve_lab/FINDINGS.md, 2026-11-25) Qwen given only the passage
named about two thirds of the pointing words the Claude readers named; given lookups of its own (a page, a section,
a chapter's synopsis and appearances, an episode, the anime scenes that adapt a chapter, a full-text search, a
page's links), plus one rule file per kind of end (`franchise_kit/resolve/`, loaded alone for that kind), it named
154 of 184 in the readers' form.

The owner ruled the same day that no kind has a fixed form: an end stores what its words mean in THAT sentence
(the RUBRIC, "Claim ends the line does not name"). So the builders below follow the rule files, not the readers'
older forms, and the answers are proposals only: `ledger_entries` writes them as ledger lines for a person to read
before `ledger-apply`, as the pronouns pass does. Nothing here changes a claim.

Nothing here names a series. Chapter and episode pages come from their page types, the chapters an episode adapts
from the chapter pages it links to, the anime scenes from the series' anime.db when it has one.
"""

from __future__ import annotations

import json
import logging
import re
import sqlite3
import threading
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import httpx

from scriptengine.config import SeriesPaths, Settings, get_settings
from scriptengine.index.chunker import sentence_content_hash
from scriptengine.ingest import line_kinds, reader
from scriptengine.ingest import meaning as meaning_pass
from scriptengine.llm.client import LLMClient, LLMUnavailable
from scriptengine.stores.facts import FactStore

PROMPT_VERSION = "resolve-2026-11-25.2"
LAYER = "resolve"
STANCE = "R"
MAX_LOOKS = 8
ANSWER_BUDGET = 12288
GROUP_KINDS = ("group", "two_groups", "subset")
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Case:
    """One stored end to settle."""

    key: str          # the readings row key: JSON of page, line hash, subject, predicate, object, side
    page: str
    content_hash: str
    section_id: int
    line: int         # 0-based sentence of the section
    side: str         # "subject" | "object"
    words: str        # the stored words of that end
    subject: str
    predicate: str
    obj: str


def candidates(store: FactStore) -> list[Case]:
    """Every claim end that links to no entity and whose words are a pointing word or a description."""
    out: dict[str, Case] = {}
    for row in reader.load_rows(store, "claims"):
        if row.line is None:
            continue
        page, content_hash, subject, predicate, obj = json.loads(row.key)
        nodes = store.connection.execute(
            "SELECT subject_node, object_node FROM claims WHERE doc_title = ? AND content_hash = ?"
            " AND COALESCE(subject_name, '') = ? AND COALESCE(predicate, '') = ? AND COALESCE(object_name, '') = ?",
            (page, content_hash, subject or "", predicate or "", obj or ""),
        ).fetchone()
        if nodes is None:
            continue
        for side, words, node in (("subject", subject, nodes[0]), ("object", obj, nodes[1])):
            if node is None and line_kinds.is_unnamed(words or ""):
                key = json.dumps([page, content_hash, subject, predicate, obj, side], ensure_ascii=False)
                out[key] = Case(key, page, content_hash, row.section_id, row.line, side, words or "",
                                subject or "", predicate or "", obj or "")
    return list(out.values())


def _cut(text: str, n: int) -> str:
    text = re.sub(r"[ \t]+", " ", text or "").strip()
    return text if len(text) <= n else text[:n] + " [...cut]"


def _number(text: Any) -> int | None:
    m = re.search(r"\d+", str(text or ""))
    return int(m.group(0)) if m else None


class Lookups:
    """Read-only lookups over one series' store, safe to call from worker threads.

    The store's own connection belongs to the thread that opened it (the e7 run crashed on exactly that), so the
    lookups keep their own read-only connection behind a lock."""

    def __init__(self, paths: SeriesPaths):
        self.con = sqlite3.connect(f"file:{paths.facts_db}?mode=ro", uri=True, check_same_thread=False)
        self.lock = threading.Lock()
        rows = self.q("SELECT title, page_type FROM documents")
        self.titles = {t.lower(): t for t, _ in rows}
        self.chapters = [t for t, pt in rows if pt == "chapter"]
        self.episodes = [t for t, pt in rows if pt == "episode"]
        # the chapters an episode adapts: the chapter pages its page links to
        chapter_set = set(self.chapters)
        self.adapted_by: dict[str, set[str]] = defaultdict(set)
        for episode, target in self.q(
            "SELECT s.name, t.name FROM edges e JOIN nodes s ON s.id = e.source_id JOIN nodes t ON t.id = e.target_id"
            " JOIN documents d ON d.id = s.document_id WHERE d.page_type = 'episode'"):
            if target in chapter_set:
                self.adapted_by[target].add(episode)
        self.groups = sorted({t for (t,) in self.q(
            "SELECT DISTINCT d.title FROM documents d LEFT JOIN sections s ON s.document_id = d.id"
            " WHERE (s.breadcrumb LIKE 'Members%' AND length(s.text) > 0)"
            " OR d.page_type IN ('organization', 'organisation', 'faction', 'group')")})
        self.anime: dict[str, list[tuple[str, str, str]]] = {}
        self.anime_episode: dict[str, str] = {}
        anime_db = paths.root / "anime.db"
        if anime_db.exists():
            a = sqlite3.connect(f"file:{anime_db}?mode=ro", uri=True)
            self.anime_episode = {page: ep for ep, page in a.execute("SELECT episode, page FROM videos") if page}
            scenes: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
            for ep, title, summary, chars in a.execute("SELECT episode, title, summary, characters FROM scenes ORDER BY episode, scene"):
                scenes[ep].append((title or "", summary or "", chars or ""))
            self.anime = dict(scenes)
            a.close()

    def q(self, sql: str, args: tuple = ()) -> list[tuple]:
        with self.lock:
            return self.con.execute(sql, args).fetchall()

    def node_of(self, name: str) -> tuple[int, str] | None:
        name = str(name or "").strip()
        rows = self.q("SELECT id, name FROM nodes WHERE name = ? COLLATE NOCASE AND is_resolved = 1", (name,)) or self.q(
            "SELECT n.id, n.name FROM aliases a JOIN nodes n ON n.id = a.node_id WHERE a.alias = ? COLLATE NOCASE"
            " AND n.is_resolved = 1", (name,))
        return (int(rows[0][0]), rows[0][1]) if rows else None

    def title(self, name: Any) -> str | None:
        name = str(name or "").strip()
        if name.lower() in self.titles:
            return self.titles[name.lower()]
        node = self.node_of(name)
        return self.titles.get(node[1].lower()) if node else None

    def _sections(self, title: str) -> list[tuple[str, str]]:
        return [(b or "(lead)", x) for b, x in self.q(
            "SELECT s.breadcrumb, s.text FROM sections s JOIN documents d ON d.id = s.document_id WHERE d.title = ?"
            " AND length(s.text) > 0 ORDER BY s.ordinal", (title,))]

    def _numbered(self, pages: list[str], n: int, label: str) -> list[str]:
        """Pages whose title ends in number n; a label with words ("Side Story 4") keeps the pages with those words."""
        hit = [t for t in pages if (m := re.search(r"(\d+)\D*$", t)) and int(m.group(1)) == n]
        words = re.sub(r"[\d\s]+$", "", str(label or "")).strip().lower()
        if words:
            return [t for t in hit if words in t.lower()] or hit
        # No words: the plain run ("... Chapter 005", not "... Side Story Chapter 005"), the title with the shortest
        # part before its number. A tie is listed back to the model, which then asks with a label.
        prefix = lambda t: len(re.sub(r"\d+\D*$", "", t).split())  # noqa: E731
        least = min((prefix(t) for t in hit), default=0)
        return [t for t in hit if prefix(t) == least]

    # -- the lookups Qwen may ask for --
    def page(self, a: dict) -> str:
        t = self.title(a.get("title"))
        if not t:
            return f"No page titled {a.get('title')!r}. Try search."
        pt, lead = self.q("SELECT page_type, lead FROM documents WHERE title = ?", (t,))[0]
        from scriptengine.ingest.wikitext import strip_markup

        return f"Page {t} ({pt})\nLead: {_cut(strip_markup(lead or ''), 3000)}\nSections: " + "; ".join(b for b, _ in self._sections(t))

    def section(self, a: dict) -> str:
        t = self.title(a.get("title"))
        if not t:
            return f"No page titled {a.get('title')!r}. Try search."
        want = str(a.get("section") or "").lower()
        rows = self._sections(t)
        hit = [r for r in rows if r[0].lower() == want or r[0].lower().startswith(want + " /")] or [r for r in rows if want and want in r[0].lower()]
        if not hit:
            return f"Page {t} has no section {a.get('section')!r}. Its sections: " + "; ".join(r[0] for r in rows)
        return _cut("\n\n".join(f"[{t} / {b}]\n{x}" for b, x in hit), 12000)

    def chapter(self, a: dict) -> str:
        n = _number(a.get("n"))
        if n is None:
            return "Give the chapter number."
        hit = self._numbered(self.chapters, n, str(a.get("label") or ""))
        if not hit:
            return f"No chapter page numbered {n}."
        if len(hit) > 1:
            return f"Several chapter pages are numbered {n}: " + "; ".join(hit) + ". Ask for one with \"label\" (its words, e.g. the part of the title before the number)."
        return _cut(f"[{hit[0]}]\n" + "\n".join(f"{b}: {_cut(x, 8000)}" for b, x in self._sections(hit[0])), 14000)

    def episode(self, a: dict) -> str:
        n = _number(a.get("n"))
        if n is None:
            return "Give the episode number."
        season = _number(a.get("season"))
        label = str(a.get("label") or "") or (f"Season {season}" if season and season > 1 else "")
        hit = self._numbered(self.episodes, n, label)
        if not hit:
            return f"No episode page numbered {n}."
        if len(hit) > 1:
            return f"Several episode pages are numbered {n}: " + "; ".join(hit) + ". Ask with \"label\" or \"season\"."
        return _cut(f"[{hit[0]}]\n" + "\n".join(f"{b}: {_cut(x, 8000)}" for b, x in self._sections(hit[0])), 14000)

    def anime_scenes(self, a: dict) -> str:
        n = _number(a.get("chapter"))
        if n is None:
            return "Give the manga chapter number."
        out = []
        for chapter in self._numbered(self.chapters, n, str(a.get("label") or "")):
            for page in sorted(self.adapted_by.get(chapter, ())):
                for title, summary, chars in self.anime.get(self.anime_episode.get(page, ""), []):
                    out.append(f"- [{page}: {title}] {_cut(summary, 200)} (on screen: {chars or 'not listed'})")
        if not out:
            return f"No anime scenes for chapter {n}."
        return _cut(f"Anime scenes of the episodes that adapt chapter {n} (described from the picture):\n" + "\n".join(out), 9000)

    def search(self, a: dict) -> str:
        words = re.findall(r"[A-Za-z0-9']+", str(a.get("words") or ""))
        if not words:
            return "Give some words."
        try:
            rows = self.q("SELECT c.doc_title, c.breadcrumb, c.text FROM chunks_fts f JOIN chunks c ON c.id = f.rowid"
                          " WHERE chunks_fts MATCH ? ORDER BY rank LIMIT 6", (" OR ".join(f'"{w}"' for w in words),))
        except sqlite3.Error as error:
            return f"Search failed: {error}"
        low = [w.lower() for w in words]
        out = []
        for doc, crumb, text in rows:
            sentences = re.split(r"(?<=[.!?])\s+", text or "")
            best = sorted(sentences, key=lambda s: -sum(w in s.lower() for w in low))[:2]
            out.append(f"- [{doc} / {crumb}] " + _cut(" ... ".join(best), 500))
        return "\n".join(out) or "Nothing found."

    def links(self, a: dict) -> str:
        t = self.title(a.get("title"))
        node = self.node_of(t or str(a.get("title") or ""))
        if not node:
            return f"No page or node {a.get('title')!r}."
        by: dict[str, list[str]] = defaultdict(list)
        for section, name in self.q("SELECT e.section, t.name FROM edges e JOIN nodes t ON t.id = e.target_id WHERE e.source_id = ? LIMIT 400", (node[0],)):
            if name not in by[section]:
                by[section].append(name)
        return f"Pages {node[1]} links to, by section:\n" + "\n".join(f"- {s}: {', '.join(v[:25])}" for s, v in list(by.items())[:20])

    def tools(self) -> dict[str, Any]:
        found = {"page": self.page, "section": self.section, "chapter": self.chapter, "episode": self.episode,
                 "search": self.search, "links": self.links}
        if self.anime:
            found["anime"] = self.anime_scenes
        return found

    def menu(self) -> str:
        lines = [
            '{"look": "page", "title": "<page>"}                 the page\'s opening text and its section names',
            '{"look": "section", "title": "<page>", "section": "<section name>"}   one section\'s full text (a group page\'s "Members")',
            '{"look": "chapter", "n": <chapter number>, "label": "<words before the number, if any>"}   that chapter page: synopsis, who appears',
            '{"look": "episode", "n": <episode number>, "season": <season, if any>}   that episode page',
        ]
        if self.anime:
            lines.append('{"look": "anime", "chapter": <chapter number>, "label": "..."}   the anime scenes that adapt the chapter, with who is on screen')
        lines += ['{"look": "search", "words": "<a few words>"}       lines anywhere in the wiki with those words',
                  '{"look": "links", "title": "<page>"}               the pages that page links to, by section']
        return "\n".join(lines)


COMMON = """You settle one end of a statement taken from one line of a fiction-wiki passage. You can look things up in the wiki before you answer. Every reply is ONE JSON object, nothing else: no prose, no code fences.

To look something up, reply with one of:
{menu}

Read the statement as a sentence with a blank, and fill ONLY the blank: not the other end, not the thing done, not a third person the line mentions. Decide what the words mean in THIS sentence, from the scene and the wiki's facts: the same words can mean someone else on another line. Look things up whenever the passage does not settle it outright. Use only what you are shown or look up.

When you know, reply in the answer form below. `from`: copy the few words of what you read that settle it, and say where. `sure`: true only if what you copied settles it."""


class Context:
    """The passage and the other pages' tellings of the same chapter, built once per run."""

    def __init__(self, store: FactStore):
        self.store = store
        self.pool = meaning_pass.NamePool(store)
        self.chapter = {(r[0], r[1]): r[2] for r in store.connection.execute("SELECT doc_title, content_hash, chapter FROM meaning")}
        self.sections: dict[int, tuple[str, str, list[str]]] = {}
        self.text: dict[tuple[str, str], str] = {}
        self.by_chapter: dict[str, list[tuple[str, str]]] = defaultdict(list)
        # Leads are units too (section id = -document id); loaded here because the workers may not touch the
        # store's connection, which belongs to this thread.
        ids = [(row[0], row[1]) for row in store.connection.execute("SELECT s.id, d.title FROM sections s JOIN documents d ON d.id = s.document_id")]
        ids += [(-row[0], row[1]) for row in store.connection.execute("SELECT id, title FROM documents")]
        for (sid, doc) in ids:
            found = reader.section_text(store, sid)
            lines = reader._sentences(found[2]) if found else []
            self.sections[sid] = (doc, found[1] if found else "", lines)
            for line in lines:
                key = (doc, sentence_content_hash(line))
                self.text[key] = line
                if self.chapter.get(key):
                    self.by_chapter[self.chapter[key]].append(key)

    def section(self, sid: int) -> tuple[str, str, list[str]]:
        return self.sections.get(sid, ("", "", []))

    @staticmethod
    def _words(text: str) -> set[str]:
        return {w for w in re.findall(r"[a-z']+", (text or "").lower()) if len(w) > 3}

    def evidence(self, case: Case) -> tuple[str, str]:
        doc, crumb, lines = self.section(case.section_id)
        at = min(case.line, max(0, len(lines) - 1))
        lo = max(0, at - 8)
        out = [f"Page: {case.page}\nSection: {crumb or '(lead)'}\n\nPassage (the line is number {at + 1}):\n"
               + "\n".join(f"{n + 1}. {lines[n]}" for n in range(lo, min(len(lines), at + 2)))]
        seen = set(self.pool.mentioned(" ".join(lines[lo:at + 2])))
        chapter = self.chapter.get((case.page, case.content_hash))
        line = lines[at] if lines else ""
        if chapter:
            mine = self._words(line)
            others = sorted((k for k in self.by_chapter.get(chapter, []) if k[0] != case.page), key=lambda k: -len(mine & self._words(self.text[k])))[:8]
            others = [k for k in others if len(mine & self._words(self.text[k])) >= 2]
            if others:
                out.append(f"How other pages of the wiki tell the same chapter ({chapter}):\n" + "\n".join(f"- [{k[0]}] {self.text[k]}" for k in others))
                for k in others:
                    seen |= set(self.pool.mentioned(self.text[k]))
            out.append(f"This line tells chapter {chapter}.")
        return "\n\n".join(out), "; ".join(sorted(seen)) or "(none)"


def _blank(case: Case) -> tuple[str, str]:
    if case.side == "subject":
        return f"___ | {case.predicate} | {case.obj or '(nothing)'}", f"Who or what is the blank, the one who \"{case.predicate}\"?"
    return f"{case.subject} | {case.predicate} | ___", f"Who or what is the blank, the one {case.subject} \"{case.predicate}\"? It is not {case.subject}."


def rule_files(case: Case) -> tuple[str, list[str]]:
    kind = line_kinds.end_kind(case.words)
    files = [line_kinds.END_FILE[kind]]
    if line_kinds._RE["two_object"].search(case.predicate or ""):
        files.append("two_object")
    return kind, files


def system_for(case: Case, lookups: Lookups) -> tuple[str, str]:
    kind, files = rule_files(case)
    parts = [line_kinds.rule_part(name, "When resolving") for name in files]
    if not parts[0]:
        raise FileNotFoundError(f"No 'When resolving' part in {line_kinds.rules_dir()}/{files[0]}.md")
    system = COMMON.replace("{menu}", lookups.menu()) + "\n\n" + "\n\n".join(p for p in parts if p)
    if kind in GROUP_KINDS and lookups.groups:
        system += "\n\nGroup pages in this wiki: " + "; ".join(lookups.groups)
    return kind, system


def _possessed(words: str, owner: str) -> str:
    words = re.sub(r"^(?:the|a|an)\s+(?=\w+'s\s)", "", words)
    return re.sub(r"\b(?:his|her|their|its|\w+'s)\b(?=\s+\w)", owner + "'s", words, count=1, flags=re.I)


def build(kind: str, answer: dict[str, Any], words: str) -> list[str]:
    """The stored end(s) the answer means, by the rule file's form; [] when it settles nothing."""
    s = lambda x: str(x or "").strip()  # noqa: E731
    names = lambda key: [s(x) for x in (answer.get(key) or []) if s(x)] if isinstance(answer.get(key), list) else ([s(answer.get(key))] if s(answer.get(key)) else [])  # noqa: E731
    if kind in GROUP_KINDS:
        return names("is") or names("phrase")
    if kind == "possessive":
        owner, means = s(answer.get("owner")), s(answer.get("means"))
        if means == "people":
            return names("people")
        if not owner:
            return []
        return [owner] if means == "owner" else [_possessed(words, owner)]
    if kind == "family":
        if s(answer.get("person")):
            return [s(answer.get("person"))]
        return [_possessed(words, s(answer.get("owner")))] if s(answer.get("owner")) else []
    if kind == "one_member":
        if names("is"):
            return names("is")
        # one person's own ("one of her arms"); not "their", whose owner came back as a group page and made
        # "one of Umbra Hands's bodies" (pilot v2, 2026-11-25)
        if s(answer.get("owner")) and re.search(r"\b(?:his|her|its)\b", words, re.I):
            return [_possessed(words, s(answer.get("owner")))]
        return names("one")
    # pointer / description (thing_or_person)
    if s(answer.get("kind")) == "thing":
        return names("phrase")
    return names("is") or names("phrase")


def _chat(settings: Settings, messages: list[dict[str, str]], effort: str) -> tuple[str, int]:
    """One turn of a multi-turn exchange (LLMClient asks one prompt; the lookups need the conversation)."""
    body: dict[str, Any] = {"model": settings.llm_model, "messages": messages, "temperature": 0.0,
                            "max_tokens": ANSWER_BUDGET, "stream": False}
    if effort:
        body["reasoning_effort"] = effort
    try:
        response = httpx.post(f"{(settings.llm_base_url or '').rstrip('/')}/chat/completions", json=body,
                              headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                              timeout=settings.llm_timeout_seconds)
        response.raise_for_status()
        data = response.json()
    except Exception as error:  # noqa: BLE001 - one failure mode for the caller
        raise LLMUnavailable(str(error)[:200]) from error
    return (data["choices"][0]["message"].get("content") or "").strip(), int((data.get("usage") or {}).get("completion_tokens") or 0)


def settle_one(case: Case, context: Context, lookups: Lookups, settings: Settings, effort: str) -> dict[str, Any]:
    kind, system = system_for(case, lookups)
    evidence, names = context.evidence(case)
    statement, question = _blank(case)
    prompt = (f"{evidence}\n\nNames met so far: {names}\n\nThe statement, from the line: {statement}\n"
              f"The line's words for the blank: \"{case.words}\"\n{question}")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    tools = lookups.tools()
    looks: list[dict[str, Any]] = []
    tokens = 0
    for _ in range(MAX_LOOKS + 3):
        text, used = _chat(settings, messages, effort)
        tokens += used
        m = re.search(r"\{.*\}", text, re.S)
        try:
            answer = json.loads(m.group(0)) if m else None
        except ValueError:
            answer = None
        if not isinstance(answer, dict):
            messages += [{"role": "assistant", "content": text}, {"role": "user", "content": "Reply with ONE JSON object only."}]
            continue
        if "look" in answer:
            if len(looks) >= MAX_LOOKS:
                messages += [{"role": "assistant", "content": json.dumps(answer)}, {"role": "user", "content": "No more lookups. Answer now."}]
                continue
            tool = tools.get(str(answer.get("look")))
            try:
                result = tool(answer) if tool else "Unknown lookup. Use one of: " + ", ".join(tools)
            except Exception as error:  # noqa: BLE001 - a failed lookup is told to the model, not fatal
                result = f"Lookup failed ({type(error).__name__}). Try another."
            looks.append({**answer, "chars": len(result)})
            messages += [{"role": "assistant", "content": json.dumps(answer, ensure_ascii=False)}, {"role": "user", "content": f"Lookup result:\n{result}"}]
            continue
        return {"kind": kind, "answer": answer, "is": build(kind, answer, case.words), "looks": looks, "tokens": tokens}
    return {"kind": kind, "answer": None, "is": [], "looks": looks, "tokens": tokens, "error": "no answer"}


def ask(paths: SeriesPaths, cases: list[Case] | None = None, settings: Settings | None = None, effort: str = "low",
        workers: int = 8, limit: int = 0, layer: str = LAYER) -> dict[str, Any]:
    """Give every candidate without an answer one, stored in `readings` (layer `resolve`). `cases` asks these
    instead (how the pass is measured on ends whose answer is known), and `layer` keeps such a run apart."""
    from concurrent.futures import ThreadPoolExecutor

    settings = settings or get_settings()
    if not LLMClient(settings).available():
        raise LLMUnavailable(f"No model at {settings.llm_base_url}.")
    report: dict[str, Any] = {"asked": 0, "failed": 0, "named": 0, "left": 0, "lookups": 0, "tokens": 0, "by_kind": {}}
    lookups = Lookups(paths)
    with FactStore(paths.facts_db) as store:
        reader.ensure(store)
        have = {r[0] for r in store.connection.execute(
            "SELECT row_key FROM readings WHERE layer = ? AND stance = ? AND prompt_version = ?", (layer, STANCE, PROMPT_VERSION))}
        todo = [c for c in (cases if cases is not None else candidates(store)) if c.key not in have]
        if limit:
            todo = todo[:limit]
        report["todo"] = len(todo)
        # The same words on the same line are asked once and the answer goes to every row that has them: asked row
        # by row, "both groups move forward" got three different member lists on one line (pilot, 2026-11-25).
        shared: dict[tuple[str, str, str], list[Case]] = defaultdict(list)
        for case in todo:
            shared[(case.page, case.content_hash, case.words.strip().lower())].append(case)
        report["asked_once_for"] = len(shared)
        context = Context(store)

        def one(case: Case) -> tuple[Case, dict[str, Any] | None]:
            try:
                return case, settle_one(case, context, lookups, settings, effort)
            except Exception:  # noqa: BLE001 - one bad case is a failed case, not a dead run
                logger.exception("resolve: %s", case.key)
                return case, None

        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
            for first, got in executor.map(one, [group[0] for group in shared.values()]):
                report["asked"] += 1
                if got is None:
                    report["failed"] += 1
                    continue
                report["lookups"] += len(got["looks"])
                report["tokens"] += got["tokens"]
                report["by_kind"][got["kind"]] = report["by_kind"].get(got["kind"], 0) + 1
                answer = got["answer"] or {}
                for case in shared[(first.page, first.content_hash, first.words.strip().lower())]:
                    store.connection.execute(
                        "INSERT OR REPLACE INTO readings (layer, row_key, stance, verdict, to_json, says, why,"
                        " prompt_version, model, read_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (layer, case.key, STANCE, "correct" if got["is"] else "keep",
                         json.dumps({"is": got["is"], "kind": got["kind"], "answer": answer, "asked_as": first.key,
                                     "looks": [{k: v for k, v in look.items() if k != "chars"} for look in got["looks"]]}, ensure_ascii=False),
                         str(answer.get("from") or "")[:400], "sure" if answer.get("sure") is True else "unsure",
                         PROMPT_VERSION, settings.llm_model, stamp),
                    )
                    report["named" if got["is"] else "left"] += 1
                store.connection.commit()
    return report


def ledger_entries(store: FactStore, date: str = "", layer: str = LAYER) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """The answers as ledger lines ("correct" to the first end, "add" for the rest), and why the others were left.

    Proposals only: a person reads the file before it goes into ledger.jsonl. An answer is left when it is not
    sure, names nothing, repeats the stored words, or names the row's other end; a group answer is left when it
    copied no evidence (`from`), because member lists for group words were the pronouns pass's worst rows."""
    from scriptengine import ledger

    said = {r[0]: (json.loads(r[1] or "{}"), r[2], r[3]) for r in store.connection.execute(
        "SELECT row_key, to_json, why, says FROM readings WHERE layer = ? AND stance = ? AND prompt_version = ?",
        (layer, STANCE, PROMPT_VERSION))}
    entries: list[dict[str, Any]] = []
    left: dict[str, int] = defaultdict(int)
    context_lines: dict[int, list[str]] = {}
    for case in candidates(store):
        if case.key not in said:
            continue
        got, sure, says = said[case.key]
        built = [str(x).strip() for x in got.get("is") or [] if str(x).strip()]
        if sure != "sure":
            left["not sure"] += 1
            continue
        if not built:
            left["names nothing"] += 1
            continue
        if [b.lower() for b in built] == [case.words.lower()]:
            left["the stored words again"] += 1
            continue
        if got.get("kind") in GROUP_KINDS and not (says or "").strip():
            left["a group answer with no evidence"] += 1
            continue
        other = case.obj if case.side == "subject" else case.subject
        canon = [(ledger._node(store, b) or (None, b))[1] for b in built]
        if other and any(c.lower() == other.lower() for c in canon):
            left["the answer is the row's other end"] += 1
            continue
        if case.section_id not in context_lines:
            found = reader.section_text(store, case.section_id)
            context_lines[case.section_id] = reader._sentences(found[2]) if found else []
        held = context_lines[case.section_id]
        line = held[case.line] if case.line < len(held) else ""
        base = {"layer": "claims", "page": case.page, "line": line, "readers": ["qwen-resolve"], "kind": got.get("kind")}
        if date:
            base["date"] = date
        entries.append({**base, "subject": case.subject, "predicate": case.predicate, "object": case.obj,
                        "verdict": "correct", "to": {case.side: canon[0]}, "why": f"\"{case.words}\" is {canon[0]}: {says}"[:400]})
        for name in canon[1:]:
            entries.append({**base, "verdict": "add", "predicate": case.predicate,
                            "subject": name if case.side == "subject" else case.subject,
                            "object": name if case.side == "object" else case.obj,
                            "why": f"\"{case.words}\" is also {name}"})
    return entries, dict(left)
