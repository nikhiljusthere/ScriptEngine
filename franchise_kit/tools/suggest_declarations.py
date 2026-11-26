#!/usr/bin/env python3
"""Suggest the declarations a new wiki needs, from the store and the wiki's own API.

    scriptengine/.venv/bin/python franchise_kit/tools/suggest_declarations.py --series <name>
    scriptengine/.venv/bin/python franchise_kit/tools/suggest_declarations.py --series <name> --no-network
    # -> reports/<name>/SUGGESTED_DECLARATIONS.md
    # -> reports/<name>/SURVEY_suggested_overrides.yaml (the proposals of part 3, as YAML)

Two things were found by hand on every one of the thirteen wikis set up on
2026-11-23, and each is mechanical:

  1. HOW THE WIKI CITES. A citation is either a template (`{{Ref|m|216|3}}`)
     whose grammar the wiki documents in `Template:<name>` and its `/doc`, or
     prose inside `<ref>` ("''Series'' Manga: Chapter 12 (Page 3)"). This reads
     every `<ref>` body and citation call, folds the digits, counts the shapes,
     fetches the citation template's own source, and proposes rules.

  2. WHICH TEMPLATES HOLD TEXT THE PARSER DROPPED. `render_diff` lists rendered
     sentences the engine lacks. This asks the wiki to expand each template call
     on a page with a miss and credits the template whose expansion contains the
     sentence. `{{HD}}` (the series title), `{{Volume}}` boxes, `{{Translation}}`
     in headings, Dandadan's 147 `{{<Character>/Abilities}}` sub-templates were
     all found that way, by hand.

  3. WHAT THE READING PASSES NEED DECLARED, from the series' own store, no
     network and no model (added 2026-11-24, after Made in Abyss declared
     these last and paid for every model reading in between):

       line_classes                sections that are quotes or lyrics
       line_classes_by_page_type   page types that are only gallery captions
       line_classes_by_opening     the mark a quote template's line opens with
       chronology_sections         top-level sections told in story order
                                   (their citations rise from part to part)
       events.axis.chapter_axis    the chapter pages' number, previous and
                                   title fields
       reader_aliases              a page whose aliases name a group
       name_aliases                a word of a page's name the prose uses
                                   alone ("Kabura" for Kabura Honda)

     Each proposal carries its evidence and one of two marks: `certain` (the
     store shows it mechanically) or `needs a person`, with why. They are
     written to reports/<name>/SURVEY_suggested_overrides.yaml under a marker
     line, below what `survey_wiki.py` writes there.

It only SUGGESTS. Whether a number is a chapter or an omake, a volume's extra
page, is the wiki's statement to read, never a guess: check each rule against
the template source printed beside it before copying it into overrides.yaml.
Model-free; one request per distinct template call, politely paced.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scriptengine.config import series_paths  # noqa: E402
from scriptengine.ingest.wikitext import find_templates, parse_template  # noqa: E402

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
_REF = re.compile(r"<ref(?:\s[^>/]*)?>(.*?)</ref>", re.S)
_INSTALMENT = re.compile(r"(chapter|episode|volume)\s+(\d+)", re.I)
_WORDS = re.compile(r"\w+", re.UNICODE)


def fold_shape(body: str) -> str:
    """A reference body with its digits folded: the wiki's shape of citation."""
    return re.sub(r"\d+", "N", body.strip())[:110]


def ref_shapes(texts: list[str]) -> collections.Counter:
    shapes: collections.Counter = collections.Counter()
    for text in texts:
        for body in _REF.findall(text):
            if body.strip():
                shapes[fold_shape(body)] += 1
    return shapes


def propose_ref_rule(shape: str) -> str | None:
    """A candidate `citation_ref_tags` rule for a shape that names an instalment
    as `<word> N`, or None. The pattern anchors on the shape's own words, so a
    spin-off's title in front keeps its chapters out of the main series."""
    match = re.search(r"(chapter|episode)\s+N", shape, re.I)
    if not match:
        return None
    role = match.group(1).lower()
    before = re.sub(r"[^\w' ]", " ", shape[: match.start()]).strip()
    stem = re.escape(before.split("N")[0].strip()[-40:]).replace("\\ ", " ") if before else ""
    word = "Chapter" if role == "chapter" else "Episode"
    pattern = (stem + r"[^\n]{0,12}?" if stem else "") + r"\[?\[?" + word + r"\s+([\d.\-]+)"
    # Single-quoted YAML: a backslash stays a backslash.
    return "  - match: '" + pattern.replace("'", "''") + f"'\n    as: {role}"


def tokens(text: str) -> list[str]:
    return [w.lower() for w in _WORDS.findall(text)]


def credit_template(expansion: str, missed: list[list[str]], floor: float = 0.8) -> int:
    """How many missed sentences (as token lists) this expansion contains.

    A sentence counts when `floor` of its words occur, in order, as one run of
    the expansion's words; a template that merely mentions a character's name
    does not get credit for a paragraph.
    """
    words = tokens(re.sub(r"<[^>]+>|\[\[|\]\]|\{\{|\}\}|'{2,}", " ", expansion))
    joined = " " + " ".join(words) + " "
    hits = 0
    for sentence in missed:
        if len(sentence) < 4:
            continue
        need = max(4, int(len(sentence) * floor))
        probe = " " + " ".join(sentence[:need]) + " "
        if probe in joined:
            hits += 1
    return hits


def api_get(client: httpx.Client, api: str, params: dict) -> dict:
    for attempt in range(4):
        try:
            response = client.get(api, params={**params, "format": "json"}, timeout=60)
            response.raise_for_status()
            return response.json()
        except Exception:  # noqa: BLE001
            time.sleep(2 + 3 * attempt)
    return {}


# ── 3. What the reading passes need declared, from the store alone ───────────

MARKER = "# --- proposals from suggest_declarations.py (regenerated; do not edit below this line) ---"
_HEADING = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)
_OPENS_QUOTED = re.compile(r'^\s*(?:\([^)]{1,80}\)\s*)?["“‘«「『]')
_GALLERY_BLOCK = re.compile(r"<gallery\b.*?</gallery\s*>", re.S | re.I)
_GROUP_ALIAS = re.compile(
    r"^(?:(?P<a>[\w.\- ]+?)(?:'s|’s) (?:party|team|group|crew|squad|gang|unit|company|band)|team (?P<b>[\w.\- ]+))$", re.I)
QUOTE_SHARE = 0.6      # of a heading's lines that open with a quotation mark
POEM_SHARE = 0.6       # of a heading's sections that hold a <poem> block
GALLERY_SHARE = 0.9    # of a page type's pages that are galleries and nothing else
RISING_SHARE = 0.85    # of adjacent parts whose citations do not fall back
RISING_GAP = 3         # chapters; flashback.GAP, the overlap neighbouring arcs have
RETELLING_CITES = 5    # cited lines a part, below which a section is a list and not a retelling


def _ro(path: Path):
    import sqlite3

    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def _parts(breadcrumb: str) -> list[str]:
    return [part.strip() for part in (breadcrumb or "").split(" / ") if part.strip()]


def _outermost(shares: dict[str, tuple], under: dict[str, set[str]]) -> list[str]:
    """Headings that qualify and do not always sit under another that does."""
    return [title for title in shares if not (under[title] and under[title] <= set(shares) - {title})]


def propose_quote_sections(connection) -> list[dict]:
    """Headings whose lines are quotations: most physical lines open with a
    quotation mark, on more than one page. (Made in Abyss: `Quotes`, 162
    lines the model classed four ways.)"""
    held: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    pages: dict[str, set[str]] = collections.defaultdict(set)
    under: dict[str, set[str]] = collections.defaultdict(set)
    for row in connection.execute(
        "SELECT s.title, s.breadcrumb, s.text, d.title AS page FROM sections s JOIN documents d ON d.id = s.document_id"
    ):
        lines = [line for line in (row["text"] or "").split("\n") if line.strip()]
        if not lines:
            continue
        parts = _parts(row["breadcrumb"] or row["title"])
        for depth, part in enumerate(parts):
            held[part]["lines"] += len(lines)
            held[part]["quoted"] += sum(1 for line in lines if _OPENS_QUOTED.match(line))
            pages[part].add(row["page"])
            if depth:
                under[part].add(parts[0])
            else:
                under[part].add("")
    shares = {
        title: (count["quoted"], count["lines"], len(pages[title])) for title, count in held.items()
        if count["lines"] >= 12 and len(pages[title]) >= 2 and count["quoted"] / count["lines"] >= QUOTE_SHARE
    }
    under = {title: found - {""} if "" not in found else set() for title, found in under.items()}
    return [
        {"title": title, "evidence": f"{shares[title][0]} of {shares[title][1]} lines open with a quotation mark, on {shares[title][2]} pages"}
        for title in sorted(_outermost(shares, under), key=lambda t: -shares[t][1])
    ]


_CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")
_ENDS = re.compile(r"[.!?][\"”’)\]]?\s*$")
_INTERLANGUAGE = re.compile(r"^\s*[a-z]{2,3}(?:-[a-z]{2,8})?:\S")


def propose_lyric_sections(connection, pages: list[dict]) -> list[dict]:
    """Headings that hold a song's words. Two signs, either is enough:

    - the wiki wrote a `<poem>` block under the heading (read from the stored
      wikitext);
    - the lines under it are verse in two scripts: nearly all short and
      without a full stop, and a tenth or more of them in kana, kanji or
      hangul alone. A cast list or a track list is short lines too, and a
      chapter list has both scripts on one line; it is the original-language
      text on lines of its own beside the translation that says "lyrics". This
      is what finds them where the `<poem>` sat inside a template the series
      splices (Made in Abyss keeps its lyrics in a tab strip).
    """
    sections: collections.Counter = collections.Counter()
    with_poem: collections.Counter = collections.Counter()
    where: dict[str, set[str]] = collections.defaultdict(set)
    under: dict[str, set[str]] = collections.defaultdict(set)
    counted: set[tuple] = set()
    for page in pages:
        text = page.get("wikitext") or ""
        marks = [(m.start(), len(m.group(1)), m.group(2).strip()) for m in _HEADING.finditer(text)]
        open_titles: list[tuple[int, str]] = []
        for at, (start, level, title) in enumerate(marks):
            end = marks[at + 1][0] if at + 1 < len(marks) else len(text)
            open_titles = [held for held in open_titles if held[0] < level] + [(level, title)]
            sections[title] += 1
            under[title].add(open_titles[0][1] if len(open_titles) > 1 else "")
            # The heading's own body, to the next heading of any level.
            if "<poem" in text[start:end].lower():
                for held_level, held_title in open_titles:
                    # Once a heading, however many of its sub-headings hold verse.
                    mark = (page["title"], held_title, max((s for s, l, t in marks[: at + 1] if l == held_level and t == held_title), default=start))
                    if mark not in counted:
                        counted.add(mark)
                        with_poem[held_title] += 1
                    where[held_title].add(page["title"])
    found: dict[str, tuple[int, str]] = {
        title: (with_poem[title], f"a <poem> block under {with_poem[title]} of {sections[title]} sections of this name, on {len(where[title])} pages")
        for title in with_poem if len(where[title]) >= 2 and with_poem[title] / sections[title] >= POEM_SHARE
    }
    verse: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    verse_pages: dict[str, set[str]] = collections.defaultdict(set)
    for row in connection.execute(
        "SELECT s.title, s.breadcrumb, s.text, d.title AS page FROM sections s JOIN documents d ON d.id = s.document_id"
    ):
        lines = [line for line in (row["text"] or "").split("\n") if line.strip()]
        parts = _parts(row["breadcrumb"] or row["title"])
        # "ja:深界七層" is a link to the wiki's other-language edition, not a line of a song.
        lines = [line for line in lines if not _INTERLANGUAGE.match(line)]
        for depth, part in enumerate(parts):
            verse[part]["lines"] += len(lines)
            verse[part]["short"] += sum(1 for line in lines if len(line.split()) <= 14 and not _ENDS.search(line) and "|" not in line)
            verse[part]["other_script"] += sum(
                1 for line in lines if _CJK.search(line) and len(re.findall(r"[A-Za-z]", line)) < 3)
            verse_pages[part].add(row["page"])
            under[part].add(parts[0] if depth else "")
    for title, count in verse.items():
        if title in found or count["lines"] < 30 or len(verse_pages[title]) < 2:
            continue
        if count["short"] / count["lines"] >= 0.8 and count["other_script"] / count["lines"] >= 0.1:
            found[title] = (count["lines"], f"{count['short']} of {count['lines']} lines are short and unstopped, {count['other_script']} of them in kana, kanji or hangul, on {len(verse_pages[title])} pages")
    under = {title: held - {""} if "" not in held else set() for title, held in under.items()}
    # Parts that qualify and always sit under one heading ("Kanji" and "Full
    # Version" under "Lyrics", where the song is in English and the heading as
    # a whole has too little of the other script): the heading is what to
    # declare, when its own lines are verse-shaped.
    for title in list(found):
        tops = under.get(title) or set()
        if len(tops) == 1:
            top = next(iter(tops))
            count = verse.get(top)
            # 0.7, not the 0.8 asked of a heading on its own: its parts have
            # already shown the two scripts, and a translation's lines end in
            # full stops more often (Gachiakuta's Lyrics: 466 of 583).
            if top not in found and count and count["lines"] >= 30 and count["short"] / count["lines"] >= 0.7:
                parts = sorted(t for t in found if under.get(t) == {top})
                found[top] = (count["lines"], f"{count['short']} of {count['lines']} lines are short and unstopped, on {len(verse_pages[top])} pages; its parts {', '.join(parts)} are verse in two scripts")
    return [
        {"title": title, "evidence": found[title][1]}
        for title in sorted(_outermost(found, under), key=lambda t: -found[t][0])
    ]


def propose_gallery_types(connection, pages: list[dict]) -> list[dict]:
    """Page types whose pages are galleries and nothing else: outside
    `<gallery>` blocks, templates and headings the wikitext has no sentence.
    Every line such a page gives the store is a caption."""
    types = {row["title"]: row["page_type"] for row in connection.execute("SELECT title, page_type FROM documents")}
    lines = collections.Counter()
    for row in connection.execute(
        "SELECT d.page_type, s.text FROM sections s JOIN documents d ON d.id = s.document_id"
    ):
        lines[row["page_type"]] += sum(1 for line in (row["text"] or "").split("\n") if line.strip())
    # A page that is only a gallery has no heading: its captions are its lead.
    from scriptengine.ingest.wikitext import strip_markup

    for row in connection.execute("SELECT page_type, lead FROM documents"):
        lines[row["page_type"]] += sum(1 for line in strip_markup(row["lead"] or "").split("\n") if line.strip())
    total: collections.Counter = collections.Counter()
    only: collections.Counter = collections.Counter()
    for page in pages:
        page_type = types.get(page["title"])
        if page_type is None:
            continue
        text = page.get("wikitext") or ""
        # With `gallery_captions` the crawl stores a gallery as its captions,
        # one bullet a picture, and the `<gallery>` tag is gone. Such a page
        # is still known by the wiki's own name for it: a subpage called
        # "... Gallery". (`<gallery>` is MediaWiki's word, not a series'.)
        named = "/" in page["title"] and "gallery" in page["title"].rsplit("/", 1)[1].lower()
        captions = re.findall(r"^\*+\s*(.+)$", text, flags=re.M) if named else []
        if "<gallery" not in text.lower() and not captions:
            total[page_type] += 1
            # A gallery subpage with no caption at all holds nothing else either.
            only[page_type] += named and len(tokens(re.sub(r"\{\{[^{}]*\}\}|<[^>]+>|\[\[[^\]]*\]\]", " ", text))) < 12
            continue
        inside = len(tokens(" ".join(_GALLERY_BLOCK.findall(text)))) + len(tokens(" ".join(captions)))
        rest = re.sub(r"^\*+\s*.+$", " ", _GALLERY_BLOCK.sub(" ", text), flags=re.M) if named else _GALLERY_BLOCK.sub(" ", text)
        while True:                      # templates, innermost first
            stripped = re.sub(r"\{\{[^{}]*\}\}", " ", rest)
            if stripped == rest:
                break
            rest = stripped
        rest = _HEADING.sub(" ", rest)
        rest = re.sub(r"\[\[(?:Category|File|Image|[a-z\-]{2,12}):[^\]]*\]\]|<[^>]+>|__[A-Z]+__|\|-\||^[\w ]+=\s*$", " ", rest, flags=re.M)
        total[page_type] += 1
        # What is left outside the blocks is tab labels ("Anime", "Manga",
        # "Reg Anime Design EN") and captions a spliced tab strip repeats:
        # a handful of words, or under half of what the blocks hold (0.41 at
        # most on Made in Abyss's 88 gallery pages). An article with a
        # gallery at its foot has many times more outside than inside.
        outside = len(tokens(rest))
        only[page_type] += outside < 12 or outside <= 0.5 * inside
    return [
        {"page_type": page_type, "evidence": f"{only[page_type]} of {count} pages are <gallery> blocks or caption lists and nothing else; {lines[page_type]} caption lines in the store"}
        for page_type, count in sorted(total.items(), key=lambda kv: -kv[1])
        if count >= 2 and only[page_type] / count >= GALLERY_SHARE and lines[page_type] > 0
    ]


def propose_quote_types(connection) -> list[dict]:
    """Page types whose pages are quotations and nothing else (a wiki that
    keeps each character's quotes on a `<Name>/Quotes` page)."""
    from scriptengine.ingest.wikitext import strip_markup

    lines: collections.Counter = collections.Counter()
    quoted: collections.Counter = collections.Counter()
    pages: dict[str, set[str]] = collections.defaultdict(set)

    def take(page_type: str, page: str, text: str) -> None:
        held = [line for line in (text or "").split("\n") if line.strip() and not _INTERLANGUAGE.match(line)]
        lines[page_type] += len(held)
        quoted[page_type] += sum(1 for line in held if _OPENS_QUOTED.match(line))
        if held:
            pages[page_type].add(page)

    for row in connection.execute(
        "SELECT d.page_type, d.title, s.text FROM sections s JOIN documents d ON d.id = s.document_id"
    ):
        take(row["page_type"], row["title"], row["text"])
    for row in connection.execute("SELECT page_type, title, lead FROM documents"):
        take(row["page_type"], row["title"], strip_markup(row["lead"] or ""))
    return [
        {"page_type": page_type, "evidence": f"{quoted[page_type]} of {count} lines open with a quotation mark, on {len(pages[page_type])} pages"}
        for page_type, count in sorted(lines.items(), key=lambda kv: -kv[1])
        if count >= 12 and len(pages[page_type]) >= 2 and quoted[page_type] / count >= QUOTE_SHARE
    ]


def propose_openings(connection) -> list[dict]:
    """The mark a quote template's rendered line opens with, where one mark
    opens the lead of many pages (Made in Abyss: `“ |` on 109 pages)."""
    from scriptengine.ingest.reader import _sentences
    from scriptengine.ingest.wikitext import strip_markup

    seen: dict[str, set[str]] = collections.defaultdict(set)
    example: dict[str, str] = {}
    for row in connection.execute("SELECT title, lead FROM documents"):
        for line in _sentences(strip_markup(row["lead"] or "").strip()):
            head = re.match(r"^\s*([^\w\s](?:\s?[^\w\s]){0,2})", line)
            if head and head.group(1)[0] in "“\"‘«「『":
                mark = head.group(1).strip()
                # A bare quotation mark opens ordinary prose too ("Reg" is...).
                if len(mark) > 1:
                    seen[mark].add(row["title"])
                    example.setdefault(mark, line[:90])
    return [
        {"opening": mark, "evidence": f"opens a lead line on {len(found)} pages, e.g. {example[mark]!r}"}
        for mark, found in sorted(seen.items(), key=lambda kv: -len(kv[1])) if len(found) >= 10
    ]


def propose_chronologies(connection) -> list[dict]:
    """Top-level sections written in the order things happened: from one
    part to the next, the chapters cited do not fall back. A part that does
    fall back is what `flashback --build` then reads as told out of order,
    so the section has to rise almost everywhere for that to mean anything."""
    from statistics import median

    from scriptengine.ingest.meaning import sentence_chapters

    by_page: dict[tuple[str, str], list[float]] = collections.defaultdict(list)
    cites: collections.Counter = collections.Counter()
    for row in connection.execute(
        "SELECT d.title AS page, s.breadcrumb, s.text FROM sections s JOIN documents d ON d.id = s.document_id"
        " ORDER BY d.id, s.ordinal"
    ):
        parts = _parts(row["breadcrumb"])
        if len(parts) < 2:
            continue
        cited = [int(c) for c in sentence_chapters(row["text"] or "").values() if re.fullmatch(r"\d+", c or "")]
        if cited:
            by_page[(parts[0], row["page"])].append(median(cited))
            cites[(parts[0], row["page"])] += len(cited)
    pairs: collections.Counter = collections.Counter()
    rising: collections.Counter = collections.Counter()
    pages: collections.Counter = collections.Counter()
    parts_seen: collections.Counter = collections.Counter()
    cited_lines: collections.Counter = collections.Counter()
    for (top, page), middles in by_page.items():
        if len(middles) < 3:
            continue
        pages[top] += 1
        parts_seen[top] += len(middles)
        cited_lines[top] += cites[(top, page)]
        for before, after in zip(middles, middles[1:]):
            pairs[top] += 1
            rising[top] += after >= before - RISING_GAP
    out = []
    for top, count in sorted(pages.items(), key=lambda kv: -kv[1]):
        if count < 5 or not pairs[top]:
            continue
        share = rising[top] / pairs[top]
        dense = cited_lines[top] / parts_seen[top]
        # A list of abilities rises too, each cited once or twice where it
        # first appears (Made in Abyss: 88% rising, 2.9 cited lines a part).
        # A retelling cites line after line (its History: 21.6 a part).
        out.append({"title": top, "rising": share >= RISING_SHARE and dense >= RETELLING_CITES,
                    "evidence": f"on {count} pages with three or more cited parts, {rising[top]} of {pairs[top]} steps from one part to the next do not fall back ({share:.0%}); {dense:.1f} cited lines a part"})
    return out


_PREVIOUS = re.compile(r"prev|before|preced")
_NEXT = re.compile(r"next|succe|after")
_NUMBER = re.compile(r"chapter|episode|number|^no\.?$|^num")


def propose_chapter_axis(connection) -> dict | None:
    """What the instalment pages offer a chapter axis: the field holding the
    number, and the previous and title fields that chain a chapter numbered
    apart from the main run to its neighbours. Whether the wiki's events sit
    on a chapter axis at all, or on its arc pages, is a choice the survey's
    S4 and S5 inform; this reports the fields and never makes it."""
    facts: dict[str, dict[str, dict[str, str]]] = collections.defaultdict(lambda: collections.defaultdict(dict))
    page_titles: dict[str, set[str]] = collections.defaultdict(set)
    for row in connection.execute(
        "SELECT d.page_type, d.title, LOWER(f.key) AS key, f.value FROM documents d"
        " JOIN nodes n ON n.document_id = d.id JOIN facts f ON f.node_id = n.id"
    ):
        facts[row["page_type"]][row["title"]][row["key"]] = re.sub(r"\s+", " ", str(row["value"] or "")).strip()
        page_titles[row["page_type"]].add(row["title"].lower())
    # The instalment pages: the largest page type whose pages name the one
    # before them, or carry a number of their own. On a manga wiki that is
    # the chapters; an episode type is smaller and is not what citations cite.
    chosen, chosen_rank = None, (False, 0)
    for page_type, pages in facts.items():
        if len(pages) < 10:
            continue
        keys = collections.Counter(key for held in pages.values() for key in held)
        chained = any(_PREVIOUS.search(key) and count >= 0.8 * len(pages) for key, count in keys.items())
        numbered = any(
            _NUMBER.search(key) and count >= 0.8 * len(pages)
            and sum(1 for held in pages.values() if re.fullmatch(r"\d+", held.get(key, ""))) >= 0.8 * count
            for key, count in keys.items()
        )
        # Where a page type is called a chapter, the choice is among those:
        # an episode type with tidier fields is still not what a citation cites.
        named_chapter = "chapter" in page_type.lower()
        rank = (named_chapter, len(pages))
        if (chained or numbered or named_chapter) and (chosen is None or rank > chosen_rank):
            chosen, chosen_rank = page_type, rank
    if chosen is None:
        return None
    page_type, pages = chosen, facts[chosen]
    count = len(pages)
    keys = collections.Counter(key for held in pages.values() for key in held)
    out: dict = {"page_types": [page_type], "evidence": [], "apart": 0}
    number = None
    for key, held_count in keys.items():
        if held_count < 0.8 * count or not _NUMBER.search(key):
            continue
        values = [held[key] for held in pages.values() if key in held]
        whole = [int(v) for v in values if re.fullmatch(r"\d+", v)]
        if len(whole) >= 0.8 * len(values) and (number is None or len(whole) > number[1]):
            number = (key, len(whole), len(values), len(whole) - len(set(whole)))
    if number:
        out["number_key"] = number[0]
        out["apart"] = number[2] - number[1]
        out["evidence"].append(f"`{number[0]}` is a whole number on {number[1]} of {count} `{page_type}` pages"
                               + (f"; {number[3]} of them repeat another page's number (a second series of chapters?)" if number[3] else ", each its own"))
        if out["apart"]:
            out["evidence"].append(f"{out['apart']} pages carry a number that is not a whole number (numbered apart from the main run):"
                                   " these are what `previous_key` places")
    else:
        out["evidence"].append(f"no field of the {count} `{page_type}` pages holds the chapter's number (it is in the page title):"
                               " `number_key` has nothing to read")
    previous = [key for key, held_count in keys.most_common() if _PREVIOUS.search(key)]
    following = [key for key, held_count in keys.most_common() if _NEXT.search(key)]
    chain = None
    for previous_key in previous[:2]:
        named = [held[previous_key].lower() for held in pages.values() if held.get(previous_key)]
        for title_key in keys:
            if title_key == previous_key or _PREVIOUS.search(title_key) or _NEXT.search(title_key):
                continue
            titles = {held[title_key].lower() for held in pages.values() if held.get(title_key)}
            if len(titles) < 0.8 * count:
                continue
            hit = sum(1 for name in named if name in titles)
            if named and (chain is None or hit / len(named) > chain[0]):
                chain = (hit / len(named), previous_key, title_key, hit, len(named))
        by_title = sum(1 for name in named if name in page_titles[page_type])
        if named and by_title >= 0.8 * len(named) and (chain is None or chain[0] < 0.8):
            out["evidence"].append(f"`{previous_key}` names the previous page by its page title on {by_title} of {len(named)} pages:"
                                   " there is no title field for `title_key` to name")
            chain = None
            break
    if chain and chain[0] >= 0.8:
        out.update(previous_key=chain[1], title_key=chain[2])
        out["evidence"].append(f"`{chain[1]}` names another page's `{chain[2]}` on {chain[3]} of {chain[4]} pages that have it"
                               + (f"; a `{following[0]}` field is there too" if following else ""))
    elif previous and chain:
        out["evidence"].append(f"a `{chain[1]}` field exists; its values match a title field on few pages (best: `{chain[2]}`, {chain[3]} of {chain[4]})")
    elif not previous:
        out["evidence"].append("the pages carry no previous or next field")
    arcs = [f"`{row[0]}` ({row[1]})" for row in connection.execute(
        "SELECT page_type, COUNT(*) FROM documents WHERE page_type LIKE '%arc%' OR page_type LIKE '%saga%' GROUP BY 1")]
    out["choice"] = ("this wiki also has arc pages (" + ", ".join(arcs) + "): chapter axis or arc axis is a choice, see S4 and S5 of SURVEY.md"
                     if arcs else "this wiki has no arc pages, so the chapter is the only order it states; still read S5 of SURVEY.md before declaring")
    # Where another kind of page lists the chapters it adapts: a section whose
    # links go to chapter pages and to little else, on pages that are not chapters.
    links: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    sources: dict[str, set[str]] = collections.defaultdict(set)
    for row in connection.execute(
        "SELECT e.section, sd.title AS source, sd.page_type AS source_type, td.page_type AS target_type FROM edges e"
        " JOIN nodes s ON s.id = e.source_id JOIN documents sd ON sd.id = s.document_id"
        " JOIN nodes t ON t.id = e.target_id LEFT JOIN documents td ON td.id = t.document_id"
        " WHERE e.section IS NOT NULL AND e.section != ''"
    ):
        if row["source_type"] == page_type or " / " in row["section"]:
            continue
        links[row["section"]]["all"] += 1
        links[row["section"]]["chapters"] += row["target_type"] == page_type
        sources[row["section"]].add(row["source"])
    # A debut field links one chapter a page; a list of what is adapted links several.
    adapted = [
        (section, count["chapters"], count["all"], len(sources[section])) for section, count in links.items()
        if len(sources[section]) >= 5 and count["chapters"] >= 0.7 * count["all"]
        and count["chapters"] >= 1.5 * len(sources[section])
    ]
    out["adapted_candidates"] = [
        f"`{section}`: on {pages_n} pages that are not `{page_type}` pages, {hit} of {total} links under it go to `{page_type}` pages"
        for section, hit, total, pages_n in sorted(adapted, key=lambda item: -item[3])
    ]
    return out


def propose_group_pages(connection) -> list[dict]:
    """Pages one of whose aliases names a group after a person ("Riko's
    party", "Team Riko"). Readers write such a group in their own words
    ("Riko's group"); `reader_aliases` stores their answer under the page.
    The words below are built from the alias and are candidates only."""
    out = []
    for row in connection.execute(
        "SELECT n.name, GROUP_CONCAT(a.alias, '|') AS aliases FROM aliases a JOIN nodes n ON n.id = a.node_id"
        " WHERE n.is_resolved = 1 GROUP BY n.id"
    ):
        leaders = []
        for alias in (row["aliases"] or "").split("|"):
            found = _GROUP_ALIAS.match(alias.strip())
            if found and alias.strip().lower() != row["name"].lower():
                leader = (found.group("a") or found.group("b")).strip().title()
                if leader not in leaders:
                    leaders.append(leader)
        for leader in leaders:
            out.append({"page": row["name"],
                        "words": [f"{leader}'s group", f"{leader}'s team", f"{leader}'s party", f"Team {leader}", f"{leader}'s crew"],
                        "evidence": f"aliases of this page: {', '.join(sorted(a for a in row['aliases'].split('|') if _GROUP_ALIAS.match(a.strip())))}"})
    return out


_NAME_WORD = re.compile(r"[A-Z][\w'’-]*\w", re.UNICODE)


def _plain(word: str) -> str:
    import unicodedata

    return "".join(c for c in unicodedata.normalize("NFKD", word) if not unicodedata.combining(c)).lower()


def propose_short_names(connection, least: int = 3) -> list[dict]:
    """One word of a page's name that the prose uses alone for it ("Kabura" for
    Kabura Honda, "Beatrix" for Beatrix Amerhauser, "Higurashi" for Kanta
    Higurashi). The store has no alias for it, so the meaning pass neither
    offers the page for that line nor keeps it when the model gives it: most of
    the `about` lists the 2026-11-26 final audits called short of a named
    subject (zom100, tengoku, cotn, glt) were this.

    A word is proposed when it is one word of exactly one page's name (so
    "Funayama", shared by Toru Funayama and the Funayama Orphanage, is not), is
    no page's title or alias already, and stands alone in the prose at least
    `least` times, written with a capital where it is not a sentence's first
    word (so "Rain" of a chapter titled "The Sound of Rain" is not). Instalment
    pages are left out, as the meaning pass leaves them out."""
    from scriptengine.ingest.events import NON_PARTICIPANT_TYPES

    skip = sorted(NON_PARTICIPANT_TYPES | {"volume"})
    marks = ",".join("?" * len(skip))
    names = [r["name"] for r in connection.execute(
        "SELECT n.name FROM nodes n LEFT JOIN documents d ON d.id = n.document_id WHERE n.is_resolved = 1"
        f" AND (d.page_type IS NULL OR d.page_type NOT IN ({marks}))", skip)]
    whole = {(r[0] or "").strip().lower() for r in connection.execute("SELECT name FROM nodes")}
    whole |= {(r[0] or "").strip().lower() for r in connection.execute("SELECT alias FROM aliases")}
    owners: dict[str, set[str]] = collections.defaultdict(set)
    for name in names:
        if not name or "/" in name or "(" in name:
            continue
        words = _NAME_WORD.findall(name)
        if len(words) != 2 or len(re.findall(r"\S+", name)) != 2:
            continue
        for word in words:
            if len(word) >= 3:
                owners[_plain(word)].add(name)
    whole = {_plain(w) for w in whole}
    wanted = {w: next(iter(o)) for w, o in owners.items() if len(o) == 1 and w not in whole}
    if not wanted:
        return []
    alone: collections.Counter = collections.Counter()
    lower: collections.Counter = collections.Counter()
    texts = [r[0] or "" for r in connection.execute("SELECT text FROM sections")]
    texts += [r[0] or "" for r in connection.execute("SELECT lead FROM documents")]
    for text in texts:
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
            tokens = re.findall(r"[\w'’-]+", sentence)
            for i, token in enumerate(tokens):
                bare = re.sub(r"['’]s?$", "", token)
                # "Denshichirō" is the page Denshichiro Yoshioka: marks folded, as the meaning pass folds them.
                key = _plain(bare)
                if key not in wanted:
                    continue
                if not bare[0].isupper():
                    lower[key] += 1
                    continue
                full = _NAME_WORD.findall(wanted[key])
                # Inside the full name ("Kabura Honda", "Honda Kabura") it is the page's title, already matched.
                span = {_plain(t) for t in tokens[max(0, i - len(full) + 1): i + len(full)]}
                if all(_plain(part) in span for part in full):
                    continue
                if i > 0:
                    alone[key] += 1
    out = []
    for key, count in alone.most_common():
        if count >= least and lower[key] * 4 <= count:
            word = next(w for w in _NAME_WORD.findall(wanted[key]) if _plain(w) == key)
            out.append({"page": wanted[key], "word": word,
                        "evidence": f"alone {count} times mid-sentence" + (f", {lower[key]} in lower case" if lower[key] else "")})
    return out


def store_proposals(series: str, paths, pages: list[dict]) -> tuple[list[str], list[str]]:
    """(lines for the report, lines of YAML) for part 3."""
    connection = _ro(paths.facts_db)
    quotes, lyrics = propose_quote_sections(connection), propose_lyric_sections(connection, pages)
    galleries, openings = propose_gallery_types(connection, pages), propose_openings(connection)
    galleries = galleries + [item for item in propose_quote_types(connection)
                             if item["page_type"] not in {held["page_type"] for held in galleries}]
    chronologies, axis, groups = propose_chronologies(connection), propose_chapter_axis(connection), propose_group_pages(connection)
    short_names = propose_short_names(connection)
    connection.close()
    md = ["", "## What the reading passes need declared (from the store alone)", "",
          "`certain`: the store shows it mechanically. `needs a person`: the evidence is here, the decision is not.", "",
          "| key | value | mark | evidence |", "|---|---|---|---|"]
    yml = [MARKER, f"# series: {series}", "# `certain` proposals can be copied as they stand; the others say why they need a person.", ""]

    def row(key: str, value: str, mark: str, evidence: str) -> None:
        md.append(f"| `{key}` | {value} | {mark} | {evidence} |")

    section_titles = [(item, "quotations") for item in quotes] + [(item, "verse") for item in lyrics]
    if section_titles:
        yml += ["line_classes:", "  trivia:"]
        for item, kind in section_titles:
            row("line_classes.trivia", f"`{item['title']}`", "certain", f"{kind}: {item['evidence']}")
            yml.append(f"    - {json.dumps(item['title'], ensure_ascii=False)}    # certain. {kind}: {item['evidence']}")
        yml.append("")
    if galleries:
        yml += ["line_classes_by_page_type:", "  trivia:"]
        for item in galleries:
            row("line_classes_by_page_type.trivia", f"`{item['page_type']}`", "certain", item["evidence"])
            yml.append(f"    - {item['page_type']}    # certain. {item['evidence']}")
        yml.append("")
    if openings:
        yml += ["line_classes_by_opening:", "  trivia:"]
        for item in openings:
            row("line_classes_by_opening.trivia", f"`{item['opening']}`", "certain", item["evidence"])
            yml.append(f"    - {json.dumps(item['opening'], ensure_ascii=False)}    # certain. {item['evidence']}")
        yml.append("")
    rising = [item for item in chronologies if item["rising"]]
    if rising:
        yml.append("chronology_sections:")
        for item in rising:
            row("chronology_sections", f"`{item['title']}`", "certain", item["evidence"])
            yml.append(f"  - {json.dumps(item['title'], ensure_ascii=False)}    # certain. {item['evidence']}")
        yml.append("")
    for item in chronologies:
        if not item["rising"]:
            row("chronology_sections", f"not `{item['title']}`", "", item["evidence"])
            yml.append(f"# not chronology_sections: {item['title']}. {item['evidence']}")
    if axis:
        mark = "needs a person: " + axis["choice"]
        value = ", ".join(f"{k}: {axis[k]}" for k in ("page_types", "number_key", "previous_key", "title_key") if k in axis)
        row("events.axis.chapter_axis", value, mark, "; ".join(axis["evidence"]))
        for candidate in axis.get("adapted_candidates") or []:
            row("events.axis.chapter_axis.adapted_sections", candidate.split(":")[0], "needs a person: is this where a page lists the chapters it adapts?", candidate.split(": ", 1)[1])
        yml += ["", f"# {mark}. " + "; ".join(axis["evidence"]),
                "events:", "  axis:", "    chapter_axis:", f"      page_types: [{', '.join(axis['page_types'])}]"]
        if "number_key" in axis:
            yml.append(f"      number_key: {axis['number_key']}")
        for candidate in axis.get("adapted_candidates") or []:
            yml.append(f"      # adapted_sections candidate, needs a person (is this where a page lists the chapters it adapts?): {candidate}")
        if "previous_key" in axis:
            yml += [f"      previous_key: {axis['previous_key']}", f"      title_key: {axis['title_key']}"]
        yml.append("")
    if groups:
        yml += ["# needs a person: the page is found, the words readers will use for it are a guess built from its alias.",
                "reader_aliases:"]
        for item in groups:
            row("reader_aliases", f"`{item['page']}`: {', '.join(item['words'])}", "needs a person: the words are built from the alias", item["evidence"])
            yml.append(f"  {json.dumps(item['page'], ensure_ascii=False)}:    # {item['evidence']}")
            yml += [f"    - {json.dumps(word, ensure_ascii=False)}" for word in item["words"]]
        yml.append("")
    if short_names:
        # Measured 2026-11-26 on six wikis: about two in three are a person's given or family name; the rest are a
        # word of a group, place or title ("Knights" for Arklow Knights, "Club" for Club Jam) or a word two
        # characters share in the story though one page holds it ("Granny" is Turbo Granny and Seiko Ayase).
        yml += ["# needs a person: keep the given and family names of people; drop a word of a group, place or title,",
                "# and a word the story uses for someone else too. Lands on `index`; the meaning pass reads it.",
                "name_aliases:"]
        by_page: dict[str, list[dict]] = {}
        for item in short_names:
            by_page.setdefault(item["page"], []).append(item)
            row("name_aliases", f"`{item['page']}`: {item['word']}", "needs a person: is the word this page's name?", item["evidence"])
        for page, items in by_page.items():
            yml.append(f"  {json.dumps(page, ensure_ascii=False)}: {json.dumps([i['word'] for i in items], ensure_ascii=False)}"
                       f"    # {'; '.join(i['word'] + ': ' + i['evidence'] for i in items)}")
        yml.append("")
    if len(md) == 7:
        md.append("| (nothing) | | | the store shows none of these shapes |")
    return md, yml


def undeclared(yml: list[str], overrides: dict) -> list[str]:
    """The `certain` proposals the series' overrides.yaml does not hold yet,
    as `key: value`. What the `survey` step of the pipeline prints, so a
    person sees at once whether there is anything to copy."""
    import yaml

    proposed = yaml.safe_load("\n".join(line for line in yml if not line.lstrip().startswith("#"))) or {}
    missing = []
    for key in ("line_classes", "line_classes_by_page_type", "line_classes_by_opening"):
        for wanted, values in (proposed.get(key) or {}).items():
            held = {str(v).lower() for v in ((overrides.get(key) or {}).get(wanted) or [])}
            missing += [f"{key}.{wanted}: {value}" for value in values or [] if str(value).lower() not in held]
    held = {str(v).lower() for v in overrides.get("chronology_sections") or []}
    missing += [f"chronology_sections: {value}" for value in proposed.get("chronology_sections") or []
                if str(value).lower() not in held]
    return missing


def write_overrides_proposals(out: Path, yml: list[str]) -> Path:
    """Under the marker line of SURVEY_suggested_overrides.yaml; what
    `survey_wiki.py` wrote above it is kept."""
    path = out / "SURVEY_suggested_overrides.yaml"
    above = path.read_text(encoding="utf-8").split(MARKER)[0].rstrip("\n") if path.exists() else ""
    path.write_text((above + "\n\n" if above else "") + "\n".join(yml).rstrip("\n") + "\n", encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--series", required=True)
    parser.add_argument("--max-calls", type=int, default=400, help="template calls to expand")
    parser.add_argument("--pause", type=float, default=0.3)
    parser.add_argument("--samples", type=int, default=6, help="calls expanded per template name")
    parser.add_argument("--no-network", action="store_true")
    args = parser.parse_args()

    paths = series_paths(args.series)
    manifest = json.loads(paths.manifest.read_text(encoding="utf-8"))
    out = ROOT / "reports" / args.series
    out.mkdir(parents=True, exist_ok=True)
    pages = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(paths.wikitext.glob("*.json"))]
    lines = [f"# Suggested declarations: `{args.series}`", "",
             "Suggestions only. Read each rule against the template source printed with it.", ""]

    # 1. citations -------------------------------------------------------------
    shapes = ref_shapes([p.get("wikitext", "") for p in pages])
    calls: collections.Counter = collections.Counter()
    param_sets: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for page in pages:
        for citation in page.get("citations", []):
            name = citation.get("template", "")
            calls[name] += 1
            param_sets[name][tuple(sorted(k for k in citation.get("params", {}) if not k.startswith("_")))] += 1
    lines += ["## How the wiki cites", "", f"`<ref>` bodies: {sum(shapes.values())}, {len(shapes)} distinct shapes (digits folded).", "", "| count | shape |", "|---:|---|"]
    lines += [f"| {n} | `{shape}` |" for shape, n in shapes.most_common(15)]
    rules = list(dict.fromkeys(r for r in (propose_ref_rule(s) for s, _ in shapes.most_common(15)) if r))
    if rules:
        lines += ["", "Candidate `citation_ref_tags` (first match wins; put a spin-off's rule above the main one):", "", "```yaml", "citation_ref_tags:", *rules, "```"]
    lines += ["", "Citation templates called (name: calls; parameter sets seen):", ""]
    for name, n in calls.most_common(6):
        lines.append(f"- `{name}`: {n}; " + ", ".join(f"{list(k) or '(positional)'} x{c}" for k, c in param_sets[name].most_common(4)))
    client = httpx.Client(headers={"User-Agent": UA}, follow_redirects=True)
    if not args.no_network:
        for name, n in calls.most_common(3):
            if n < 10 or name.lower() in {"references", "reflist"}:
                continue
            data = api_get(client, manifest["api"], {"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "titles": f"Template:{name}|Template:{name}/doc|Template:{name}/Content|Template:{name}/contents"})
            for page in (data.get("query") or {}).get("pages", {}).values():
                text = ((page.get("revisions") or [{}])[0].get("slots", {}).get("main", {}) or {}).get("*", "")
                if text:
                    lines += ["", f"### `{page['title']}` (the wiki's own grammar)", "", "```", text[:1500], "```"]
            time.sleep(args.pause)

    # 2. templates that hold dropped text ---------------------------------------
    misses_path = ROOT / "reports" / args.series / "render_diff_misses.jsonl"
    if misses_path.exists() and not args.no_network:
        rows = [json.loads(l) for l in misses_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        rows = [r for r in rows if r["context"] in ("", None, "article") and r["verdict"] in ("missing", "altered")]
        by_page: dict[str, list[list[str]]] = collections.defaultdict(list)
        for r in rows:
            by_page[r["page"]].append(tokens(r["sentence"]))
        titles = {p["title"]: p for p in pages}
        credit: collections.Counter = collections.Counter()
        pages_hit: dict[str, set[str]] = collections.defaultdict(set)
        done: dict[str, str] = {}
        tried: collections.Counter = collections.Counter()
        spent = 0
        for title, missed in sorted(by_page.items(), key=lambda kv: -len(kv[1])):
            page = titles.get(title)
            if not page:
                continue
            for _, _, body in find_templates(page.get("wikitext", "")):
                name, _, _ = parse_template(body)
                name = name.strip()
                if not name or spent >= args.max_calls:
                    continue
                call = "{{" + body + "}}"
                # A handful of samples per template name, so the call budget
                # reaches every template instead of one large page's calls.
                if call not in done and tried[name] >= args.samples:
                    continue
                if call not in done:
                    tried[name] += 1
                    data = api_get(client, manifest["api"], {"action": "expandtemplates", "text": call, "prop": "wikitext", "title": title})
                    done[call] = (data.get("expandtemplates") or {}).get("wikitext", "")
                    spent += 1
                    time.sleep(args.pause)
                hits = credit_template(done[call], missed)
                if hits:
                    credit[name] += hits
                    pages_hit[name].add(title)
        lines += ["", "## Templates whose expansion holds sentences the engine lacks", "",
                  f"Rendered sentences missing from the engine on {len(by_page)} pages; {spent} template calls expanded.", "",
                  "| template | sentences it holds | pages |", "|---|---:|---:|"]
        lines += [f"| `{n}` | {c} | {len(pages_hit[n])} |" for n, c in credit.most_common(40)]
        if credit:
            lines += ["", "```yaml", "template_inline:", *[f"  - {n}" for n, _ in credit.most_common(40)], "```",
                      "", "An infobox that writes the page's own opening line shows up here too. Do NOT splice it: the call would stop being an infobox and its facts would be lost."]
    # 3. what the reading passes need declared, from the store ----------------------
    if paths.facts_db.exists():
        md, yml = store_proposals(args.series, paths, pages)
        lines += md
        print(f"wrote {write_overrides_proposals(out, yml)}")
        from scriptengine.config import load_overrides

        missing = undeclared(yml, load_overrides(paths))
        needs = sum(1 for line in yml if "needs a person" in line)
        print(f"Proposals marked certain and not yet in series/{args.series}/overrides.yaml: {len(missing)}"
              + ("" if not missing else "\n  " + "\n  ".join(missing)))
        print(f"Proposals that need a person: {needs} (the time axis, an adaptation section, a group's words)."
              f" Read reports/{args.series}/SURVEY.md and SURVEY_suggested_overrides.yaml, edit overrides.yaml,"
              " then `pipeline --from templates` if a declaration changes the text, else `pipeline`.")
    path = out / "SUGGESTED_DECLARATIONS.md"
    if args.no_network and path.exists():
        # Without the network parts 1 (the template's own grammar) and 2
        # (templates holding dropped text) are thinner than a full run's: a
        # report made with the network keeps them, and only part 3 is renewed.
        kept = path.read_text(encoding="utf-8").split("\n## What the reading passes need declared")[0].rstrip("\n")
        if "## Templates whose expansion holds" in kept or "(the wiki's own grammar)" in kept:
            lines = kept.split("\n") + md if paths.facts_db.exists() else kept.split("\n")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
