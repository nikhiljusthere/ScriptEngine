"""What the wiki says about the scene a line tells: its chapter, who appears in it, the groups there, and the
chapter page's own telling of the moment. Code only, built once, read by the resolve pass.

Why: on Made in Abyss (resolve v2, 2026-11-25) every remaining miss had its answer in the store, but Qwen was left
to find it with optional lookups, and in most misses it made none. Group words came back as member lists that changed
from page to page, while the chapter's appearance list intersected with a group's Members section gives the members
present exactly (Chapter 66: Riko, Reg, Nanachi, Faputa, Meinya and the five of Hail Hex). Pointing words had their
antecedent in the chapter page's telling ("Thus, they find..." follows "He tells them that they wanted..."). So the
resolve pass puts this card in front of Qwen and checks answers against it, instead of hoping Qwen asks.

Per-wiki words live in `overrides.yaml` under `resolve:` with these defaults:
- `cast_section`: the chapter page section that lists who appears ("Character Appearances", "Characters in Order
  of Appearance", "Characters by Appearance", ... on nine of the fourteen wikis); a regex on the section name.
- `absent_tags`: the tags after a name in that list that mean the character is not there in person.
- `member_section`: the section of a group page that lists its members.
- `chapter_types`, `episode_types`: the page types of chapter and episode pages (default `chapter`, `episode`; a
  wiki whose chapters are typed `episode_manga` declares that).
Nothing here names a series.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from scriptengine.ingest import reader
from scriptengine.stores.facts import FactStore

CAST_SECTION = r"appearance|^characters?\b(?!.*cover)"
ABSENT_TAGS = ("Mentioned", "Mention", "Memories", "Memory", "Flashback", "Picture", "Photo", "Cameo", "Silhouette")
MEMBER_SECTION = r"^members\b"
PASSING_LINE = "Listed only as mentioned, remembered or seen in a flashback: "
_WORDS = re.compile(r"[a-z']+")


def _content(text: str) -> set[str]:
    return {w for w in _WORDS.findall((text or "").lower()) if len(w) > 3}


@dataclass
class Card:
    chapters: list[str] = field(default_factory=list)
    present: list[str] = field(default_factory=list)        # appears in person, in the wiki's order
    passing: list[str] = field(default_factory=list)        # listed with an absence tag (mentioned, memories ...)
    groups: dict[str, list[str]] = field(default_factory=dict)   # group page -> its members present
    telling: list[str] = field(default_factory=list)        # the chapter page's sentences around this moment
    moment: tuple[str, int] | None = None                   # (chapter page, sentence) when the match is strong

    def text(self) -> str:
        if not self.chapters:
            return ""
        out = [f"Chapter: {'; '.join(self.chapters)}"]
        if self.present:
            out.append("Who appears in it, per the wiki: " + ", ".join(self.present))
        if self.passing:
            out.append(PASSING_LINE + ", ".join(self.passing))
        for group, members in self.groups.items():
            out.append(f"Group {group}: of its members, these appear in the chapter: {', '.join(members)}")
        if self.telling:
            out.append("The chapter page's own telling of this moment:\n" + " ".join(self.telling))
        return "\n".join(out)


class Scenes:
    def __init__(self, store: FactStore, overrides: dict[str, Any] | None = None):
        cfg = ((overrides or {}).get("resolve") or {})
        cast_re = re.compile(str(cfg.get("cast_section") or CAST_SECTION), re.I)
        member_re = re.compile(str(cfg.get("member_section") or MEMBER_SECTION), re.I)
        absent = [str(t) for t in (cfg.get("absent_tags") or ABSENT_TAGS)]
        self._absent = re.compile(r"\((?:[^)]*\b(?:%s)\b[^)]*)\)" % "|".join(map(re.escape, absent)), re.I)
        c = store.connection
        self.page_type = {r[0]: r[1] or "" for r in c.execute("SELECT title, page_type FROM documents")}
        chapter_types = {str(x) for x in (cfg.get("chapter_types") or ["chapter"])}
        episode_types = {str(x) for x in (cfg.get("episode_types") or ["episode"])}
        self.chapter_pages = [t for t, p in self.page_type.items() if p in chapter_types]
        self.episode_pages = {t for t, p in self.page_type.items() if p in episode_types}
        self.label = {(r[0], r[1]): r[2] for r in c.execute("SELECT doc_title, content_hash, chapter FROM meaning") if r[2]}
        # a page's sections (name, text) and each section's sentences
        sections: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for title, crumb, text in c.execute(
                "SELECT d.title, s.breadcrumb, s.text FROM sections s JOIN documents d ON d.id = s.document_id"
                " WHERE length(s.text) > 0 ORDER BY d.title, s.ordinal"):
            sections[title].append((crumb or "", text or ""))
        links: dict[str, list[tuple[str, str]]] = defaultdict(list)   # source page -> (section, target name)
        for source, section, target in c.execute(
                "SELECT s.name, e.section, t.name FROM edges e JOIN nodes s ON s.id = e.source_id"
                " JOIN nodes t ON t.id = e.target_id ORDER BY e.id"):
            links[source].append((section or "", target))
        kinds = {r[0]: r[1] for r in c.execute(
            "SELECT n.name, d.page_type FROM nodes n JOIN documents d ON d.id = n.document_id")}
        resolved = {r[0] for r in c.execute("SELECT name FROM nodes WHERE is_resolved = 1")}
        alias = {r[0].lower(): r[1] for r in c.execute(
            "SELECT a.alias, n.name FROM aliases a JOIN nodes n ON n.id = a.node_id WHERE n.is_resolved = 1")}
        by_length = sorted(resolved, key=len, reverse=True)

        def canonical(name: str) -> str:
            # A link written with its epithet lands on a stub node named 'Srajo Srajo "The Mysterious"' (the
            # Members tables): the page is the longest resolved name the string starts with.
            if name in resolved:
                return name
            if name.lower() in alias:
                return alias[name.lower()]
            return next((r for r in by_length if len(r) > 2 and name.startswith(r)), name)
        links = {page: [(section, canonical(name)) for section, name in found] for page, found in links.items()}
        self.cast: dict[str, tuple[list[str], list[str]]] = {}
        self.telling: dict[str, list[str]] = {}
        for page in self.chapter_pages:
            listed = " ".join(text for crumb, text in sections[page] if cast_re.search(crumb.split(" / ")[-1]))
            present, passing = [], []
            for section, name in links.get(page, []):
                if not cast_re.search(section.split(" / ")[-1]) or kinds.get(name) not in ("character", "creature", None):
                    continue
                if name in present or name in passing:
                    continue
                (passing if self._tagged_absent(name, listed) else present).append(name)
            self.cast[page] = (present, passing)
            self.telling[page] = [s for crumb, text in sections[page] if not cast_re.search(crumb.split(" / ")[-1])
                                  for s in reader._sentences(text)]
        self.members: dict[str, list[str]] = {}
        for page, crumbs in sections.items():
            if any(member_re.search(crumb.split(" / ")[0]) for crumb, _ in crumbs):
                names = [name for section, name in links.get(page, [])
                         if member_re.search(section.split(" / ")[0]) and name != page]
                self.members[page] = list(dict.fromkeys(names))
        chapter_set = self._chapter_set = set(self.chapter_pages)
        self.adapts: dict[str, list[str]] = defaultdict(list)
        for page, ptype in self.page_type.items():
            if page in self.episode_pages:
                self.adapts[page] = list(dict.fromkeys(n for _, n in links.get(page, []) if n in chapter_set))

    def _tagged_absent(self, name: str, listed: str) -> bool:
        """Whether the cast list tags this name as not there in person ("Gaburoon (Mentioned)")."""
        for spelling in (name, re.sub(r"\s*\([^)]*\)$", "", name)):
            m = re.search(r"(?<!\w)" + re.escape(spelling) + r"(?!\w)", listed)
            if m:
                tail = re.match(r"(?:\s*/?\s*\([^)]*\))*", listed[m.end():]).group(0)
                return bool(self._absent.search(tail))
        return False

    def _numbered(self, label: str) -> list[str]:
        m = re.search(r"(\d+)", label or "")
        if not m:
            return []
        n = int(m.group(1))
        hit = [t for t in self.chapter_pages if (x := re.search(r"(\d+)\D*$", t)) and int(x.group(1)) == n]
        words = re.sub(r"[\d\s]+$", "", label).strip().lower()
        if words:
            return [t for t in hit if words in t.lower()] or hit
        prefix = lambda t: len(re.sub(r"\d+\D*$", "", t).split())  # noqa: E731
        least = min((prefix(t) for t in hit), default=0)
        return [t for t in hit if prefix(t) == least]

    def chapters_for(self, page: str, content_hash: str) -> list[str]:
        if page in self._chapter_set:
            return [page]
        label = self.label.get((page, content_hash))
        if label:
            return self._numbered(label)[:1]
        if page in self.episode_pages:
            return self.adapts.get(page, [])[:4]
        return []

    def card(self, page: str, content_hash: str, line: str) -> Card:
        card = Card(chapters=self.chapters_for(page, content_hash))
        for chapter in card.chapters:
            present, passing = self.cast.get(chapter, ([], []))
            card.present += [n for n in present if n not in card.present]
            card.passing += [n for n in passing if n not in card.passing and n not in card.present]
        here = set(card.present)
        for group, members in self.members.items():
            there = [m for m in members if m in here]
            if len(there) >= 2:
                card.groups[group] = there
        if card.chapters and page not in card.chapters:
            sentences = self.telling.get(card.chapters[0], [])
            mine = _content(line)
            if sentences and mine:
                best = max(range(len(sentences)), key=lambda k: len(mine & _content(sentences[k])))
                shared = len(mine & _content(sentences[best]))
                if shared >= 2:
                    card.telling = sentences[max(0, best - 2): best + 2]
                if shared >= max(3, len(mine) // 2):
                    card.moment = (card.chapters[0], best)
        elif card.chapters:
            card.moment = (page, -1)   # the line is the chapter page's own telling
        return card


def scene_key(card: Card, page: str, content_hash: str, words: str) -> tuple:
    """Lines that tell the same moment of the same chapter, with the same words, get one answer."""
    if card.moment and card.moment[1] >= 0:
        return ("moment", card.moment[0], card.moment[1], words.strip().lower())
    return ("line", page, content_hash, words.strip().lower())



def coverage(scenes: "Scenes", cards: list[Card]) -> dict[str, int]:
    """How much of the card a wiki gives, for `resolve --count`: an empty card on a wiki means the pass there runs on
    the passage alone (a wiki without chapter cast lists, or whose chapter pages are typed otherwise)."""
    return {"chapter pages": len(scenes.chapter_pages),
            "chapter pages with a cast": sum(1 for p in scenes.chapter_pages if scenes.cast.get(p, ([], []))[0]),
            "group pages with members": sum(1 for m in scenes.members.values() if len(m) >= 2),
            "ends with a chapter": sum(1 for c in cards if c.chapters),
            "ends with a cast": sum(1 for c in cards if c.present),
            "ends with a telling": sum(1 for c in cards if c.telling or c.moment)}
