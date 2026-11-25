"""What kind of hard end each line holds, sorted before any model reads it.

Why: on Made in Abyss (reports/mia/resolve_lab/FINDINGS.md, 2026-11-25) the claim ends a line does not name were
wrong mostly in FORM, not in who they meant. Each kind has its own convention:
- "both groups" is stored as one row per group page;
- "the rest of the group" as one row per member present;
- "breaks her arm" as "Riko's arm", but "crushes his body" as the person;
- "it" as the shortest phrase with "it" resolved.

One prompt for every line got 132 of 184 reader-named pointing words right. A rule file per kind, loaded only for
lines of that kind, got 154. So every line is first tagged here (code only, no model), and the claims pass loads the
rule files of the kinds its lines carry (`claims-extract --by-kind`).

The kinds are read from the words of the line with English word lists. Nothing here names a series; a wiki's own
group pages come from its store (pages with a Members section).
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from scriptengine.stores.facts import FactStore

# Order is the order the rule files are given in. "plain" is a line with none of the others.
KINDS = ("two_groups", "subset", "one_member", "group", "family", "possessive", "description", "pointer", "two_object", "plain")

_GROUP_NOUN = r"(?:group|groups|team|teams|party|parties|crew|crews|troupe|troupes|squad|squads|band|gang|tribe|clan|unit|army|members|villagers|trio|duo|pair)"
_RE = {
    # "both groups", "the two teams", "the teams": more than one group at once
    "two_groups": re.compile(r"\b(?:both|the two|the (?:groups|teams|parties|crews|troupes|squads))\b(?:\s+(?:groups|teams|parties|crews|troupes|squads))?", re.I),
    # some members of a group, not all of it
    "subset": re.compile(r"\b(?:the rest of|all of the|the others?\b|the other (?:members|villagers|\w+s)\b|the remaining)", re.I),
    # one member of a group or kind
    "one_member": re.compile(r"\bone of (?:the|their|them|his|her|its|\w+'s)\b", re.I),
    # one group as one end
    "group": re.compile(rf"\b(?:the|his|her|their|its|this|that)\s+(?:\w+\s+)?{_GROUP_NOUN}\b", re.I),
    # a family word, which is a person the wiki may name ("their mother")
    "family": re.compile(r"\b(?:his|her|their|its|\w+'s)\s+(?:\w+\s+)?(?:mother|father|parents?|sister|brother|siblings?|son|daughter|children|child|husband|wife|grandmother|grandfather|aunt|uncle|cousin|twin|foster \w+)\b", re.I),
    # something that belongs to someone the line does not name
    "possessive": re.compile(r"\b(?:his|her|their|its)\s+\w", re.I),
    # someone described instead of named
    "description": re.compile(r"\b(?:the|a|an|that|this)\s+(?:\w+\s+)?(?:boy|girl|man|woman|men|women|child|children|kid|kids|baby|orphans?|creature|beast|monster|predator|stranger|teacher|leader|elder|figure|person|people|villager|soldier|guard|captain|voice|survivors?|thing|one|former|latter)\b", re.I),
    # a word that points back
    "pointer": re.compile(r"\b(?:he|she|they|them|him|it|this|these|those|himself|herself|themselves|itself)\b", re.I),
    # a verb with a person and a thing: which one is the object is a convention
    "two_object": re.compile(r"\b(?:gives?|gave|giving|tells?|told|telling|shows?|showed|shown|teaches|taught|offers?|offered|hands? over|handed|brings?|brought|leads?|led|sends?|sent|lends?|lent)\b", re.I),
}

DDL = (
    "CREATE TABLE IF NOT EXISTS line_kinds ("
    " doc_title TEXT NOT NULL, content_hash TEXT NOT NULL, kinds TEXT NOT NULL,"
    " PRIMARY KEY (doc_title, content_hash))"
)


def kinds_of(line: str) -> tuple[str, ...]:
    """The kinds of hard end a line holds, in KINDS order; ("plain",) when it holds none."""
    text = re.sub(r"\((?:Chapter|Episode|Side Story|Volume|Season|Movie)[^)]*\)", " ", line or "")
    found = [k for k in KINDS[:-1] if _RE[k].search(text)]
    # A line may carry several kinds; each kind's rule file is then given. Overlap costs a few prompt lines, not rows.
    return tuple(found) or ("plain",)


def _tagged(store: FactStore) -> dict[tuple[str, str], str]:
    from scriptengine.index.chunker import sentence_content_hash
    from scriptengine.ingest import meaning as meaning_pass

    units, _ = meaning_pass.plan(store)
    return {(u.doc_title, sentence_content_hash(s)): ",".join(kinds_of(s)) for u in units for s in u.sentences}


def count(store: FactStore) -> dict[str, Any]:
    """The survey without writing anything: for a wiki no pass has read yet."""
    each, alone = Counter(), Counter()
    rows = _tagged(store)
    for kinds in rows.values():
        ks = kinds.split(",")
        each.update(ks)
        if len(ks) == 1:
            alone[ks[0]] += 1
    return {"lines": len(rows), "carry": {k: each[k] for k in KINDS if each[k]}, "only_this_kind": {k: alone[k] for k in KINDS if alone[k]}}


def build(store: FactStore) -> dict[str, Any]:
    """Tag every in-scope line (the meaning and claims passes' own scope) and store the tags."""
    store.connection.execute(DDL)
    rows = _tagged(store)
    store.connection.execute("DELETE FROM line_kinds")
    store.connection.executemany("INSERT INTO line_kinds VALUES (?, ?, ?)", [(d, h, k) for (d, h), k in rows.items()])
    store.connection.commit()
    return survey(store)


def survey(store: FactStore) -> dict[str, Any]:
    """How many stored lines carry each kind (a line may carry several), and how many carry none."""
    each, alone = Counter(), Counter()
    total = 0
    for (kinds,) in store.connection.execute("SELECT kinds FROM line_kinds"):
        ks = kinds.split(",")
        total += 1
        each.update(ks)
        if len(ks) == 1:
            alone[ks[0]] += 1
    events = None
    try:
        events = store.connection.execute(
            "SELECT COUNT(*) FROM line_kinds k JOIN meaning m ON m.doc_title = k.doc_title AND m.content_hash = k.content_hash"
            " WHERE m.class = 'event'").fetchone()[0]
    except Exception:  # noqa: BLE001 - no meaning table yet: the wiki has not been read
        pass
    return {"lines": total, "event_lines_classed": events, "carry": {k: each[k] for k in KINDS if each[k]}, "only_this_kind": {k: alone[k] for k in KINDS if alone[k]}}


def kinds_for(store: FactStore) -> dict[tuple[str, str], tuple[str, ...]]:
    """(page, line hash) -> kinds, for the claims pass."""
    try:
        return {(d, h): tuple(k.split(",")) for d, h, k in store.connection.execute("SELECT doc_title, content_hash, kinds FROM line_kinds")}
    except Exception:  # noqa: BLE001 - not built: every line is read as before
        return {}


# kind -> its rule file in franchise_kit/resolve/ (several kinds share one where the owner's rulings are the same)
RULE_FILE = {"two_groups": "group", "subset": "group", "group": "group", "one_member": "one_member", "family": "family",
             "possessive": "possessive", "description": "thing_or_person", "pointer": "thing_or_person",
             "two_object": "two_object"}


def rules_dir():
    from pathlib import Path

    return Path(__file__).resolve().parents[2] / "franchise_kit" / "resolve"


def rule_part(name: str, part: str) -> str:
    """One part ("When extracting" / "When resolving") of a rule file; empty when the file or part is missing."""
    path = rules_dir() / f"{name}.md"
    if not path.exists():
        return ""
    text = path.read_text()
    m = re.search(rf"^## {re.escape(part)}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    body = m.group(1).strip() if m else ""
    return "" if body.startswith("(nothing extra") else body


def extracting_rules(kinds: set[str] | tuple[str, ...]) -> str:
    """The extraction notes for a request whose lines carry these kinds, each file once, in KINDS order."""
    files = []
    for kind in KINDS:
        name = RULE_FILE.get(kind)
        if kind in kinds and name and name not in files:
            files.append(name)
    parts = [rule_part(name, "When extracting") for name in files]
    return "\n".join(p for p in parts if p)


# ---- one stored end, for the resolve pass ----
# The line sort above reads a whole line; the resolve pass asks about ONE stored end ("the rest of the group",
# "her arm", "it"), so it reads the end's own words, anchored at their start (the e8 sort, resolve lab 2026-11-25).
_END_GROUP = rf"(?:{_GROUP_NOUN[3:-1]}|expedition)"
_FAMILY_WORD = re.compile(r"\b(?:mother|father|parents?|sister|brother|siblings?|son|daughter|children|child|husband|wife|grandmother|grandfather|aunt|uncle|cousin|twin)\b", re.I)
_POINTER_WORD = re.compile(r"(?:it|this|that|these|those|them|they|he|she|him|her|itself|themselves|himself|herself)", re.I)
UNNAMED_START = re.compile(r"^(?:the|a|an|his|her|their|its|this|that|these|those|one of|some of|both|all|each)\b", re.I)

# end kind -> its rule file
END_FILE = {"one_member": "one_member", "subset": "group", "two_groups": "group", "group": "group", "family": "family",
            "possessive": "possessive", "pointer": "thing_or_person", "description": "thing_or_person"}


def end_kind(words: str) -> str:
    """The kind of one stored end that names no entity, from its words alone."""
    w = (words or "").strip()
    if re.match(r"^one of\b", w, re.I):
        return "one_member"
    if re.match(r"^(?:the rest of|all of the|all the|the other|the others\b|the remaining)", w, re.I):
        return "subset"
    if re.match(r"^both\b", w, re.I) or re.match(rf"^(?:the two|the)\s+(?:\w+\s+)?(?:groups|teams|parties|crews|troupes|squads)$", w, re.I):
        return "two_groups"
    if re.search(rf"\b{_END_GROUP}$", w, re.I):
        return "group"
    if re.match(r"^(?:his|her|their|its|the \w+'s|\w+'s)\s+", w, re.I) and _FAMILY_WORD.search(w):
        return "family"
    if re.match(r"^(?:his|her|their|its)\s+\w", w, re.I) or re.match(r"^the \w+'s\s+\w", w, re.I):
        return "possessive"
    if _POINTER_WORD.fullmatch(w):
        return "pointer"
    return "description"


_INNER_POINTER = re.compile(r"\b(?:he|she|they|them|him|it|his|her|their|its|himself|herself|themselves|itself)\b", re.I)


def is_unnamed(words: str) -> bool:
    """Whether stored words stand for someone or something the line does not name, so the resolve pass asks.

    On Made in Abyss three of four "the ..." / "a ..." ends are things that are rightly their words ("a cliff",
    "the elevator", "that they should talk now"); asking about those spends a lookup loop on nothing. A description
    is asked only when it describes a someone (`_RE["description"]`: boy, creature, figure, one ...) or holds a
    pointing word ("a flock of them")."""
    w = (words or "").strip()
    # "that they should talk now" is a clause; "that kid" is someone
    if not w or (re.match(r"^that\b", w, re.I) and len(w.split()) > 3) or len(w.split()) > 8:
        return bool(w) and bool(_POINTER_WORD.fullmatch(w))
    if _POINTER_WORD.fullmatch(w):
        return True
    if not UNNAMED_START.match(w):
        return False
    if end_kind(w) != "description":
        return True
    return bool(_RE["description"].search(w) or _INNER_POINTER.search(w) or _RE["group"].search(w))
