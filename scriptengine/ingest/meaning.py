"""The per-line meaning index: what kind of statement each sentence is, and
who it is about.

`events` answers "who did what to whom" for nine verbs, and most of a wiki is
not that. On Made in Abyss the events pilot proposed a row for 106 of 463
windows; the other 357 are what a creature looks like, what a relic does, who
someone's teacher is, why a chapter was renamed. They were read and nothing was
written down, so the store could not say of a given line whether it is
something that happened or something that is true.

This is the R1 build (`reports/comprehension/COUNCIL_r1-per-line-meaning.md`),
on the rulings that council made:

* the unit is the **sentence**, the `split_sentences` atom the chunker and the
  `meaning` table's durable key already share;
* the class is one of four, drawn from a **closed set** after the model answers
  (`MEANING_CLASSES`); an answer outside the set is stored as unclassified, not
  coerced;
* participants are names the page already has. The model is handed the list
  and may not add to it; a name it returns that is not on the list is dropped
  for an event and kept, marked `unresolved`, on a trait or trivia line only
  when the sentence itself contains it;
* `chapter` is the citation that covers the sentence, read by the citation
  layer, never the model;
* `arc_index` is not set here. It is the time axis's to give (a model-free
  backfill), and `is_event` is derived from it by the table's own CHECK.

Nothing here runs during a query. The reader is `retrieve/meaning.py`.

A page's lead is read as a unit of its own, stored under `-<document id>`
with `section_ordinal = -1`: a lead is not a section, and leaving leads out
left a tenth of the wiki's sentences without a row.
"""

from __future__ import annotations

import json
import logging
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from scriptengine.config import SeriesPaths, Settings, get_settings
from scriptengine.index.chunker import sentence_content_hash, split_sentences
from scriptengine.llm.client import LLMClient, LLMRateLimited, LLMUnavailable
from scriptengine.stores.facts import MEANING_CLASSES, FactStore

logger = logging.getLogger(__name__)

PROMPT_VERSION = "meaning-2026-11-22.3"
# Earlier versions, and what each later one changed about a request. A row
# of an earlier version stands for a unit none of its changes touch, so a fix
# re-asks the units it changed and not the corpus.
#   .2  a sentence with a line break inside it is written on one prompt line
#   .3  a name written as a possessive ("Lyza's") is seen as that name, so
#       it is offered and no longer dropped as "not in the window"
CHANGED_SINCE = {
    "meaning-2026-11-22.1": ("multiline", "possessive"),
    "meaning-2026-11-22.2": ("possessive",),
}

# One request carries a run of consecutive sentences from one section, so the
# model can see who "he" is. Bounded on both counts: a long list section is one
# "sentence" of a thousand characters, and twelve of those is not a window.
MAX_LINES = 10
MAX_CHARS = 1800
# How many names a request offers. The ones the window itself uses always fit;
# the rest are the page's other links, nearest first.
MAX_NAMES = 60

SYSTEM = """You label the lines of a fiction-wiki passage. Answer with JSON only: no prose, no code fences.

Answer exactly in this shape, one object per numbered line, in order:
{"lines": [{"n": 1, "class": "...", "participants": ["..."]}]}

`class` is exactly one of:
- event: the line says something happened in the story at some point: someone did something, went somewhere, met, fought, died, changed, found out. A line that recounts what took place is an event even when it also describes.
- standing state: the line says how things are over a stretch of the story: who or what someone is, a role, rank, relationship, ownership, where a place or creature is found, how a thing works, a rule of the world.
- trait: the line describes a quality of its subject: appearance, personality, habit, skill, strength, behaviour.
- trivia: the line is about the work rather than the story: names and translations, production, release, adaptation differences, popularity, references, where something appears in a chapter or episode, a list of headings or links.

Choose by what the line mainly does. When a line is a plain list of names or a caption, it is trivia unless it says something happened.

`participants` are the people, creatures, groups, places and things the line is about. Use only names from the "Names" list, spelled as listed. If the line uses a pronoun or a description and the passage makes clear who it is, give that name. Give [] when the line is about none of the listed names. Never add a name that is not on the list."""

def unified_system(verbs: frozenset[str]) -> str:
    """One read for both layers: every line's class and participants, and the
    events the event lines state.

    The events pass and this one read the same sentences. Asked separately
    that is two requests a window, each re-reading the rules and re-thinking
    the passage; asked together the model does the reading once. The event
    half is the events pass's own vocabulary and rules (`events.VERB_DEFINITIONS`),
    said about a line instead of a quote: an event here hangs on the line that
    states it, so its quote is that line, word for word, by construction.
    """
    from scriptengine.ingest.events import VERB_DEFINITIONS

    defs = "\n".join(f"- {verb}: {VERB_DEFINITIONS.get(verb, verb)}" for verb in sorted(verbs))
    return f"""You label the lines of a fiction-wiki passage, and extract the events its lines state. Answer with JSON only: no prose, no code fences.

Answer exactly in this shape, one object per numbered line, in order:
{{"lines": [{{"n": 1, "class": "...", "participants": ["..."], "events": [{{"subject": "...", "verb": "...", "object": "..." or null}}]}}]}}

`class` is exactly one of:
- event: the line says something happened in the story at some point: someone did something, went somewhere, met, fought, died, changed, found out. A line that recounts what took place is an event even when it also describes.
- standing state: the line says how things are over a stretch of the story: who or what someone is, a role, rank, relationship, ownership, where a place or creature is found, how a thing works, a rule of the world.
- trait: the line describes a quality of its subject: appearance, personality, habit, skill, strength, behaviour.
- trivia: the line is about the work rather than the story: names and translations, production, release, adaptation differences, popularity, references, where something appears in a chapter or episode, a list of headings or links.

Choose by what the line mainly does. When a line is a plain list of names or a caption, it is trivia unless it says something happened.

`participants` are the people, creatures, groups, places and things the line is about. Use only names from the "Names" list, spelled as listed. If the line uses a pronoun or a description and the passage makes clear who it is, give that name. Give [] when the line is about none of the listed names. Never add a name that is not on the list.

`events` is [] for most lines. A line gets an entry only when it states that one of these things happened; `verb` must be exactly one of these words, never a synonym or another tense:
{defs}

Rules for events:
- An event is something the line says happened. A description of who a character is, their powers, a list of who is present, a rule of the story, a plan, an intention ("intends to", "plans to"), a hypothetical or a teaser is not an event, whatever the line's class.
- The subject does the verb and the object is the one it is done to. Both are characters, creatures, groups or places, never a technique or an item: when a technique or weapon does something, its user is the subject. Give the fullest name the passage uses for each (a real name or codename, not a pronoun); when the line says "he" or "she" and the passage makes clear who it is, give that name. One name per role: "Gojo and Nanami fight Mahito" is two events.
- If a verb takes no object in the line, set "object" to null. Never repeat the subject as the object unless the line says the subject did it to themselves.
- Pick the most specific verb the line states. An outcome the line does not state in words is not an outcome: use `fought`, or no event.
- Never supply a subject or an object the passage does not state. A passive sentence that does not say who did it, or a pronoun whose person the passage does not make clear, is no event: skip it rather than guess.
- Only what the passage itself states, however well you know the series.

Examples for events (names invented; read the direction of each sentence carefully):
- "Mira was captured by the Order and imprisoned." -> subject "the Order", verb "captured", object "Mira" (passive voice: the doer is the one after "by")
- "Vos was knocked out by Kade." -> subject "Kade", verb "defeated", object "Vos"
- "Before departing to the capital, Kade said goodbye to Mira." -> no event (a journey toward a place is not an arrival there, and a goodbye is not a meeting)
- "Kade dodged Vos's blade and drove a fist into his jaw." -> subject "Kade", verb "fought", object "Vos" (the line does not say the fight ended)
- "Mira's spear, Thorn, pierced the Wraith." -> subject "Mira", verb "fought", object "the Wraith" (the weapon's user is the subject)"""


_TEMPLATE = """Series: {series}
Page: {page} ({page_type})
Section: {section}

Names: {names}

Lines:
{lines}"""



@dataclass(frozen=True)
class Unit:
    """One request: a run of sentences from one section."""

    section_id: int
    doc_title: str
    breadcrumb: str
    ordinals: tuple[int, ...]
    sentences: tuple[str, ...]


def subject_of(title: str) -> str:
    """`Reg/Relationships` and `Reg/Image Gallery` are pages about Reg."""
    return title.split("/", 1)[0].strip()


def build_units(section_id: int, doc_title: str, breadcrumb: str, text: str) -> list[Unit]:
    """Cut a section's sentences into requests, in order, none skipped."""
    units: list[Unit] = []
    ordinals: list[int] = []
    held: list[str] = []
    size = 0
    for ordinal, sentence in enumerate(split_sentences(text or "")):
        if held and (len(held) >= MAX_LINES or size + len(sentence) > MAX_CHARS):
            units.append(Unit(section_id, doc_title, breadcrumb, tuple(ordinals), tuple(held)))
            ordinals, held, size = [], [], 0
        ordinals.append(ordinal)
        held.append(sentence)
        size += len(sentence)
    if held:
        units.append(Unit(section_id, doc_title, breadcrumb, tuple(ordinals), tuple(held)))
    return units


class NamePool:
    """The names a wiki has, and which of them a given window may use.

    Built once per run on the store's thread. A name is a resolved node's own
    title or one of its aliases; a subpage (`Reg/Relationships`) stands for its
    root. Nothing is excluded by type: a relic, a place and a creature are all
    things a line can be about, which is what separates this pool from the
    events pass's, where only something that can act belongs.
    """

    _WORD = re.compile(r"[\w'’-]+", re.UNICODE)
    _PRONOUNS = frozenset(
        "he she it they him her them his hers its their who whom this that one".split()
    )

    def __init__(self, store: FactStore) -> None:
        self.canonical: dict[str, tuple[int, str]] = {}
        # The same names by their words, for finding them in running text:
        # "Sherumi and Menae (Hail Hex)" is written with brackets and read
        # without them.
        self._by_words: dict[tuple[str, ...], str] = {}
        self._by_first: dict[str, list[tuple[str, ...]]] = {}
        self._linked: dict[str, list[str]] = {}
        # An instalment is where a line is cited, not what it is about. The
        # pilot attached "Made in Abyss Chapter 039" to "On their way down,
        # they see various creatures.(Chapter 39)": the citation marker is
        # text the page for that chapter answers to. The chapter is already
        # the row's `chapter`; as a participant it is noise on every cited
        # line of the wiki.
        from scriptengine.ingest.events import NON_PARTICIPANT_TYPES

        instalments = sorted(NON_PARTICIPANT_TYPES | {"volume"})
        marks = ",".join("?" * len(instalments))
        rows = list(store.connection.execute(
            "SELECT n.id, n.name FROM nodes n"
            " LEFT JOIN documents d ON d.id = n.document_id"
            f" WHERE n.is_resolved = 1 AND (d.page_type IS NULL OR d.page_type NOT IN ({marks}))",
            instalments,
        ))
        kept = {int(row["id"]) for row in rows}
        for row in rows:
            name = (row["name"] or "").strip()
            if name and "/" not in name:
                self._add(name, int(row["id"]), name)
        # An alias several pages share goes to the first one added. A page titled "<alias> (<qualifier>)" bears the
        # alias only as its title without the brackets, so it comes last: "Kaiju No. 8" is Kafka's alias and the bare
        # title of "Kaiju No. 8 (anime)" and "(manga)", and the anime was taken for Kafka in claims and `about` lists
        # (Kaiju No. 8 final audit, 2026-11-26).
        rows = list(store.connection.execute(
            "SELECT a.alias, n.id, n.name FROM aliases a"
            " JOIN nodes n ON n.id = a.node_id WHERE n.is_resolved = 1"
        ))
        rows.sort(key=lambda r: (r["name"] or "").strip().lower().startswith((r["alias"] or "").strip().lower() + " ("))
        for row in rows:
            alias = (row["alias"] or "").strip()
            name = (row["name"] or "").strip()
            if (
                alias and int(row["id"]) in kept and "/" not in name
                and alias.lower() not in self._PRONOUNS and len(alias) > 2
            ):
                self._add(alias, int(row["id"]), name)
        for row in store.connection.execute(
            "SELECT c.doc_title AS page, n.name AS name FROM chunk_nodes cn"
            " JOIN chunks c ON c.id = cn.chunk_id JOIN nodes n ON n.id = cn.node_id"
            " WHERE n.is_resolved = 1 ORDER BY c.id"
        ):
            name = subject_of(row["name"] or "")
            bucket = self._linked.setdefault(row["page"], [])
            if name and name.lower() in self.canonical and name not in bucket:
                bucket.append(name)

    def _add(self, written: str, node_id: int, canonical: str) -> None:
        folded = written.lower()
        if folded in self.canonical:
            return
        self.canonical[folded] = (node_id, canonical)
        words = tuple(self._fold(w) for w in self._WORD.findall(written))
        if words and words not in self._by_words:
            self._by_words[words] = canonical
            self._by_first.setdefault(words[0], []).append(words)

    @staticmethod
    def _fold(word: str) -> str:
        """A word as it is compared: lower case, without a possessive ending.

        "the base of Lyza's whistle" names Lyza. Compared as written,
        "lyza's" is not "lyza": the name was not offered unless the page
        linked it elsewhere, and when the model gave it anyway the guard
        dropped it as not in the window. Three of the participant misses in
        the row audits (Srajo, Riko, Lyza) were this.

        Marks are folded too: romanized prose writes "Tōji" and "Ittōsai"
        for the pages Toji Gion and Ito Ittosai, and their lines were neither
        offered the page nor kept it (Vagabond final audit, 2026-11-26).
        """
        word = "".join(c for c in unicodedata.normalize("NFKD", word) if not unicodedata.combining(c))
        word = word.lower().replace("’", "'")
        return word[:-2] if word.endswith("'s") and len(word) > 2 else word.rstrip("'")

    def mentioned(self, text: str, possessives: bool = True) -> list[str]:
        """Canonical names whose title or alias the text spells out, in order.
        `possessives=False` is the comparison as it was before the fold, kept
        to tell which requests the fold changed."""
        words = [
            self._fold(w) if possessives else w.lower() for w in self._WORD.findall(text)
        ]
        found: list[str] = []
        for i, word in enumerate(words):
            for phrase in self._by_first.get(word, ()):
                if tuple(words[i : i + len(phrase)]) == phrase:
                    name = self._by_words[phrase]
                    if name not in found:
                        found.append(name)
        return found

    def offered(self, unit: Unit) -> list[str]:
        """The names one request may use: the page's subject, every name the
        window spells, then the page's other links until the list is full."""
        names: list[str] = []
        subject = subject_of(unit.doc_title)
        if subject.lower() in self.canonical:
            names.append(self.canonical[subject.lower()][1])
        for name in self.mentioned(" ".join(unit.sentences)):
            if name not in names:
                names.append(name)
        for name in self._linked.get(unit.doc_title, ()):
            if len(names) >= MAX_NAMES:
                break
            if name not in names and name.lower() in self.canonical:
                names.append(name)
        return names[:MAX_NAMES]

    def node_of(self, name: str) -> tuple[int, str] | None:
        return self.canonical.get((name or "").strip().lower())


def one_line(sentence: str) -> str:
    """A sentence as one physical line of the prompt.

    The splitter keeps a line break inside a sentence when no full stop ends
    the first part: "Character visuals\n\nRiko." is one sentence. Numbered as
    it stood, the model saw two lines under one number, and from there to the
    end of the request every answer was for the line before it: "Reg." got
    Riko, "Tepaste." got Faputa (row audit, 2026-11-22; 10 of the 190
    one-name lines in the corpus carried a neighbour's name).
    """
    return _LINE_BREAK.sub(" / ", sentence.strip())


def is_multiline(unit: Unit) -> bool:
    return any("\n" in sentence.strip() for sentence in unit.sentences)


def prompt_for(series: str, unit: Unit, page_type: str, names: list[str]) -> str:
    lines = "\n".join(f"{i}. {one_line(s)}" for i, s in enumerate(unit.sentences, start=1))
    return _TEMPLATE.format(
        series=series, page=unit.doc_title, page_type=page_type or "page",
        section=unit.breadcrumb or "(lead)", names="; ".join(names) or "(none)",
        lines=lines,
    )


_LINE_BREAK = re.compile(r"\s*\n\s*")

# One line object: no braces inside, except the event objects of the unified
# read, which are one level down and hold none themselves.
_LINE_OBJECT = re.compile(r"\{(?:[^{}]|\{[^{}]*\})*\}")


def parse_response(text: str) -> dict[int, dict[str, Any]]:
    """`{line number: {"class": ..., "participants": [...]}}`; `{}` when the
    answer holds no line the pass can read.

    Read one line object at a time, not as one document. At low effort the
    model gets every line right and then closes the wrapper wrong: `...}]` with
    the last brace missing, or `...},]}` with a comma too many. Four of the
    first forty requests failed that way, identically on every retry because
    the temperature is 0, so ten good lines were thrown away for a bracket.
    A line object has no nested braces, which is what makes each one findable
    on its own.
    """
    out: dict[int, dict[str, Any]] = {}
    # Past the wrapper's opening bracket, so the wrapper itself (an object
    # holding flat objects, exactly what a line with events looks like) is
    # never taken for a line.
    body = text or ""
    if "[" in body:
        body = body[body.index("[") + 1 :]
    for match in _LINE_OBJECT.finditer(body):
        try:
            entry = json.loads(match.group(0))
        except (json.JSONDecodeError, ValueError):
            continue
        if not isinstance(entry, dict) or "n" not in entry:
            continue
        try:
            number = int(entry.get("n"))
        except (TypeError, ValueError):
            continue
        participants = entry.get("participants")
        out[number] = {
            "class": str(entry.get("class") or "").strip().lower(),
            "participants": [str(p).strip() for p in participants if str(p).strip()]
            if isinstance(participants, list) else [],
            "events": [e for e in entry.get("events") or [] if isinstance(e, dict)]
            if isinstance(entry.get("events"), list) else [],
        }
    return out


def settle(
    unit: Unit, answer: dict[int, dict[str, Any]], offered: list[str], pool: NamePool
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Turn one answer into rows, applying the guards after the model.

    Every sentence of the unit gets a row. A line the model skipped, or gave a
    class outside the four, is stored unclassified (`class` NULL): the line
    was read, and "the model did not say" is a different fact from "the line
    was never asked about", which is what a missing row would mean.
    """
    allowed = {name.lower(): name for name in offered}
    spelled_out = set(pool.mentioned(" ".join(unit.sentences)))
    subject = subject_of(unit.doc_title).lower()
    stats = {"lines": 0, "classified": 0, "unclassified": 0, "participants": 0,
             "dropped_off_list": 0, "dropped_not_in_window": 0, "unresolved_kept": 0}
    rows: list[dict[str, Any]] = []
    for position, (ordinal, sentence) in enumerate(zip(unit.ordinals, unit.sentences), start=1):
        entry = answer.get(position) or {}
        label = entry.get("class") if entry.get("class") in MEANING_CLASSES else None
        kept: list[dict[str, Any]] = []
        for name in entry.get("participants") or []:
            canonical = allowed.get(name.lower())
            if canonical is None:
                # Not a name this request offered. On an event that is a
                # participant the wiki has no page for, or an invention, and
                # either way not a node; elsewhere the sentence's own words
                # are kept, marked, so "voiced by Mariya Ise" is not emptied.
                if label in ("trait", "trivia", "standing state") and name.lower() in sentence.lower():
                    kept.append({"name": name, "node": None, "unresolved": True})
                    stats["unresolved_kept"] += 1
                else:
                    stats["dropped_off_list"] += 1
                continue
            node = pool.node_of(canonical)
            # On the list but nowhere in what the model read: the page links
            # to it somewhere else. The subject is the exception, since a
            # page's sentences are about it without naming it.
            if canonical not in spelled_out and canonical.lower() != subject:
                stats["dropped_not_in_window"] += 1
                continue
            if node is not None and not any(p.get("node") == node[0] for p in kept):
                kept.append({"name": node[1], "node": node[0]})
        stats["lines"] += 1
        stats["classified" if label else "unclassified"] += 1
        stats["participants"] += len(kept)
        rows.append({
            "section_id": unit.section_id, "sentence_ordinal": ordinal,
            "content_hash": sentence_content_hash(sentence), "class": label,
            "participants": json.dumps(kept, ensure_ascii=False) if kept else None,
        })
    return rows, stats


def sentence_chapters(text: str) -> dict[int, str]:
    """Sentence ordinal -> the chapter its covering citation names.

    The citation layer's own reading (`citations.attribute`: a reference covers
    the sentences before it), so the column says what a script's tag would.
    Rendered without the brackets, with its work: "17", "Side Story 4".
    """
    from scriptengine.retrieve import citations as cite

    out: dict[int, str] = {}
    for ordinal, cited in enumerate(cite.attribute(text or "")):
        if cited.locator.chapter:
            work = f"{cited.locator.work} " if cited.locator.work else ""
            out[ordinal] = f"{work}{cited.locator.chapter}"
    return out


def plan(store: FactStore) -> tuple[list[Unit], dict[str, Any]]:
    """Every request the pass makes, and what it leaves out, counted.

    The scope is the events pass's `--scope all` sections: every section that
    holds a countable sentence and is not furniture, by the wiki's own
    declarations. One scope for both passes, so "read" means one thing.
    """
    from scriptengine.ingest import events

    pages, by_page = events.scope_plan(store, "all")
    units: list[Unit] = []
    sentences = 0
    for page in pages:
        for section in by_page[page]:
            built = build_units(
                int(section["id"]), page, section["breadcrumb"] or section["title"] or "",
                (section["text"] or "").strip(),
            )
            units.extend(built)
            sentences += sum(len(u.sentences) for u in built)
    # Leads, for every page that has one worth reading: the page's own
    # opening, which is where it says what the thing is.
    from scriptengine.ingest.wikitext import strip_markup

    lead_sentences = 0
    for row in store.connection.execute("SELECT id, title, lead FROM documents ORDER BY id"):
        text = strip_markup(row["lead"] or "").strip()
        if not events.panel_sentences(text):
            continue
        built = build_units(-int(row["id"]), row["title"], "", text)
        units.extend(built)
        lead_sentences += sum(len(u.sentences) for u in built)
    return units, {
        "pages": len(pages), "sections": len({u.section_id for u in units if u.section_id > 0}),
        "requests": len(units), "sentences": sentences + lead_sentences,
        "lead_sentences": lead_sentences,
    }


Key = tuple[int, int, str]


def stored_keys(store: FactStore) -> dict[Key, str]:
    """`(section, sentence, content hash)` of every stored row, and the
    prompt version it was read under."""
    return {
        (int(r["section_id"]), int(r["sentence_ordinal"]), r["content_hash"]): r["prompt_version"] or ""
        for r in store.connection.execute(
            "SELECT section_id, sentence_ordinal, content_hash, prompt_version FROM meaning"
        )
    }


def request_changed(unit: Unit, version: str, pool: "NamePool | None") -> bool:
    """Whether today's request for this unit differs from the one `version`
    sent. An unknown version is taken to differ."""
    if version == PROMPT_VERSION:
        return False
    changes = CHANGED_SINCE.get(version)
    if changes is None:
        return True
    if "multiline" in changes and is_multiline(unit):
        return True
    if "possessive" in changes and pool is not None:
        text = " ".join(unit.sentences)
        if pool.mentioned(text) != pool.mentioned(text, possessives=False):
            return True
    return False


def unit_is_read(unit: Unit, stored: dict[Key, str], pool: "NamePool | None" = None) -> bool:
    """Every sentence of the unit has a row that today's request would give."""
    versions = [
        stored.get((unit.section_id, ordinal, sentence_content_hash(sentence)))
        for ordinal, sentence in zip(unit.ordinals, unit.sentences)
    ]
    if any(version is None for version in versions):
        return False
    return not any(request_changed(unit, version, pool) for version in set(versions))


def _answer_budget() -> int:
    import os

    return int(os.environ.get("SCRIPTENGINE_MEANING_TOKENS", "4096"))


def extract_series(
    paths: SeriesPaths,
    settings: Settings | None = None,
    limit: int | None = None,
    refresh: bool = False,
    workers: int = 8,
    progress: Any = None,
    respell: list[str] | None = None,
) -> dict[str, Any]:
    """Classify every sentence in scope, skipping what is current.

    `respell` reads again the units whose window spells one of these words,
    current or not: a name declared after the read (`name_aliases`, "Kabura"
    for Kabura Honda) was neither offered for those lines nor kept by the
    window guard, so their `about` lists miss the page (2026-11-26 final
    audits). Other units are left as they are.

    A sentence is current when a row with its content hash exists under this
    `PROMPT_VERSION`; a unit is asked again only if one of its sentences is
    not. So a re-run after a parser fix reads the sections that changed and no
    others, which is the per-line invalidation the council asked for in place
    of the events pass's per-page one.
    """
    from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

    from scriptengine.ingest.events import _effort_body

    settings = settings or get_settings()
    client = LLMClient(settings)
    if not client.available():
        raise LLMUnavailable(f"No model at {client.settings.llm_base_url}.")

    report: dict[str, Any] = {
        "requests": 0, "cached_requests": 0, "failed_requests": 0, "rows": 0,
        "lines": 0, "classified": 0, "unclassified": 0, "participants": 0,
        "dropped_off_list": 0, "dropped_not_in_window": 0, "unresolved_kept": 0,
        "by_class": {},
    }
    with FactStore(paths.facts_db) as store:
        store.ensure_meaning()
        units, scope = plan(store)
        report["scope"] = scope
        pool = NamePool(store)
        page_types = {
            row["title"]: row["page_type"] or ""
            for row in store.connection.execute("SELECT title, page_type FROM documents")
        }
        revids = {
            row["title"]: row["revid"]
            for row in store.connection.execute("SELECT title, revid FROM documents")
        }
        section_text = {
            int(row["id"]): row["text"] or ""
            for row in store.connection.execute("SELECT id, text FROM sections")
        }
        section_ordinals = {
            int(row["id"]): int(row["ordinal"])
            for row in store.connection.execute("SELECT id, ordinal FROM sections")
        }
        from scriptengine.ingest.wikitext import strip_markup
        from scriptengine.stores.facts import LEAD_ORDINAL

        for row in store.connection.execute("SELECT id, lead FROM documents"):
            section_text[-int(row["id"])] = strip_markup(row["lead"] or "").strip()
            section_ordinals[-int(row["id"])] = LEAD_ORDINAL
        stored = {} if refresh else stored_keys(store)
        todo: list[Unit] = []
        wanted = {NamePool._fold(w) for word in respell or [] for w in NamePool._WORD.findall(word)}
        report["respelled"] = 0
        for unit in units:
            done = unit_is_read(unit, stored, pool)
            if done and wanted and wanted & {NamePool._fold(w) for w in NamePool._WORD.findall(" ".join(unit.sentences))}:
                done = False
                report["respelled"] += 1
            if done:
                report["cached_requests"] += 1
            else:
                todo.append(unit)
        if limit:
            todo = todo[:limit]
        chapters: dict[int, dict[int, str]] = {}

        def ask(unit: Unit):
            offered = pool.offered(unit)
            prompt = prompt_for(paths.name, unit, page_types.get(unit.doc_title, ""), offered)
            last: Exception | None = None
            for _ in range(3):
                try:
                    answer = client.complete(
                        prompt, system=SYSTEM, temperature=0.0,
                        max_tokens=_answer_budget(), extra_body=_effort_body(),
                    )
                except LLMRateLimited:
                    raise
                except LLMUnavailable as error:
                    last = error
                    continue
                parsed = parse_response(answer)
                if parsed:
                    return unit, offered, parsed
                last = LLMUnavailable("answer was not the requested JSON")
            raise last or LLMUnavailable("no answer")

        def save(unit: Unit, offered: list[str], parsed: dict[int, dict[str, Any]]) -> None:
            rows, stats = settle(unit, parsed, offered, pool)
            cited = chapters.setdefault(
                unit.section_id, sentence_chapters(section_text.get(unit.section_id, ""))
            )
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            for row in rows:
                store.connection.execute(
                    "INSERT OR REPLACE INTO meaning"
                    " (section_id, sentence_ordinal, content_hash, class, is_event,"
                    "  participants, arc_index, chapter, doc_title, section_ordinal,"
                    "  revid, prompt_version, model, extracted_at)"
                    " VALUES (?, ?, ?, ?, 0, ?, NULL, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        row["section_id"], row["sentence_ordinal"], row["content_hash"],
                        row["class"], row["participants"],
                        cited.get(row["sentence_ordinal"]), unit.doc_title,
                        section_ordinals.get(unit.section_id, 0),
                        revids.get(unit.doc_title), PROMPT_VERSION,
                        settings.llm_model, stamp,
                    ),
                )
                label = row["class"] or "unclassified"
                report["by_class"][label] = report["by_class"].get(label, 0) + 1
            store.connection.commit()
            report["requests"] += 1
            report["rows"] += len(rows)
            for key, count in stats.items():
                report[key] += count
            if progress is not None:
                progress(report)

        pending = iter(todo)
        in_flight: dict[Any, Unit] = {}
        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:

            def submit() -> None:
                for unit in pending:
                    in_flight[executor.submit(ask, unit)] = unit
                    return

            for _ in range(max(1, workers) * 2):
                submit()
            while in_flight:
                done, _ = wait(in_flight, return_when=FIRST_COMPLETED)
                for future in done:
                    unit = in_flight.pop(future)
                    try:
                        save(*future.result())
                    except LLMRateLimited:
                        for other in in_flight:
                            other.cancel()
                        raise
                    except Exception as error:  # noqa: BLE001 - one unit must not stop the run
                        logger.warning(
                            "meaning for %r / %r failed: %s",
                            unit.doc_title, unit.breadcrumb, error,
                        )
                        report["failed_requests"] += 1
                    submit()
    return report
