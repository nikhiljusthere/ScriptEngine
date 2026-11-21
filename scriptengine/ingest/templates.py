"""Resolve the wiki's curated list templates into the stored corpus.

The crawler never fetches the Template: namespace, so a page whose entire
"list" section is a bare transclusion -- `{{Ten Shadows Shikigami}}` -- is
stored as 28 characters with no links. The wiki's canonical curated lists live
in exactly those transclusions, invisible to every downstream reader. This
module resolves a declared allowlist of list templates via the MediaWiki
`expandtemplates` action and splices the expanded wikitext into the page's
stored `wikitext`, so the next `index` parses the real list.

Idempotent by construction: once a page's transclusion has been replaced, the
bare `{{Name}}` is gone from its wikitext and a re-run finds nothing to do.
`refresh` after a re-crawl restores the raw wikitext, at which point the
transclusions are found again and re-resolved, against the cache where it has
an entry.

The allowlist lives in `series/<name>/overrides.yaml` under `template_lists:`,
the only place a series-specific decision may live.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from scriptengine.config import SeriesPaths, Settings, get_settings, load_overrides
from scriptengine.ingest.crawler import WikiCrawler, api_base, load_manifest
from scriptengine.ingest.wikitext import find_templates, parse_template

CACHE_NAME = "template_cache.json"


def declared_lists(overrides: dict[str, Any] | None) -> tuple[str, ...]:
    """Template names this wiki wants resolved, in declaration order."""
    raw = (overrides or {}).get("template_lists") or ()
    return tuple(str(name).strip() for name in raw if str(name).strip())


def find_unresolved(
    wikitext: str, declared: tuple[str, ...]
) -> list[tuple[str, int, int]]:
    """`(template_name, start, end)` for each declared top-level transclusion.

    `find_templates` yields only outermost `{{...}}`. A transclusion that has
    already been resolved is no longer a bare `{{Name}}` in the text, which is
    what makes a re-run skip it for free. The `Template:` namespace prefix is
    stripped so a `{{Template:X}}` call matches `X` like the bare call does.
    """
    wanted = {name.lower() for name in declared}
    found: list[tuple[str, int, int]] = []
    for start, end, body in find_templates(wikitext):
        name = parse_template(body)[0].split(":")[-1].strip()
        if name.lower() in wanted:
            found.append((name, start, end))
    return found


def splice(wikitext: str, expansions: dict[str, str]) -> str:
    """Replace every declared transclusion with its expansion.

    Expansions key on template name, matched case-insensitively, and the
    *lookup* is folded too. MediaWiki capitalises a template's first letter for
    you, so `{{ten shadows shikigami}}` and `{{Ten Shadows Shikigami}}` are one
    template and a wiki's editors write both. Matching case-insensitively while
    looking up case-sensitively raised `KeyError` on the first page that
    disagreed with the declaration's spelling.

    Spans are spliced last-to-first so earlier offsets stay valid as the text
    grows.
    """
    folded = {name.lower(): text for name, text in expansions.items()}
    spans: list[tuple[int, int, str]] = []
    for start, end, body in find_templates(wikitext):
        name = parse_template(body)[0].split(":")[-1].strip().lower()
        if name in folded:
            spans.append((start, end, name))
    out = wikitext
    for start, end, name in sorted(spans, key=lambda span: span[1], reverse=True):
        out = out[:start] + folded[name] + out[end:]
    return out


class TemplateCache:
    """The expanded wikitext for each template, keyed by template name."""

    def __init__(self, entries: dict[str, dict[str, str]] | None = None) -> None:
        self.entries = entries or {}

    @classmethod
    def load(cls, path: Path) -> "TemplateCache":
        if not path.exists():
            return cls()
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, TypeError, ValueError):
            return cls()
        return cls(loaded if isinstance(loaded, dict) else {})

    def save(self, path: Path) -> None:
        path.write_text(
            json.dumps(self.entries, ensure_ascii=False, indent=2), encoding="utf-8"
        )


async def _expansions(
    crawler: WikiCrawler,
    base: str,
    names: set[str],
    cache: TemplateCache,
    refresh: bool,
) -> tuple[dict[str, str], int]:
    """`{template_name: expanded_wikitext}` for the names that need fetching."""
    expansions: dict[str, str] = {}
    fetched = 0
    for name in sorted(names):
        if not refresh and name in cache.entries:
            expansions[name] = cache.entries[name]["wikitext"]
            continue
        expanded = await crawler.expand_templates(base, f"{{{{{name}}}}}")
        if not expanded:
            continue
        fetched += 1
        expansions[name] = expanded
        cache.entries[name] = {
            "wikitext": expanded,
            "resolved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
    return expansions, fetched


async def resolve_series(
    paths: SeriesPaths,
    overrides: dict[str, Any] | None = None,
    settings: Settings | None = None,
    *,
    refresh: bool = False,
) -> dict[str, Any]:
    """Splice every declared transclusion's expansion into the stored wikitext.

    Returns a report rather than raising: a wiki with nothing declared, or a
    corpus with nothing unresolved, are both legitimate states of the world.
    """
    settings = settings or get_settings()
    overrides = overrides if overrides is not None else load_overrides(paths)
    declared = declared_lists(overrides)
    if not declared:
        return {"status": "no_template_lists", "templates": 0, "pages_updated": 0}

    manifest = load_manifest(paths)
    wiki_url = manifest.get("wiki", "")
    if not wiki_url:
        return {"status": "no_manifest", "templates": 0, "pages_updated": 0}
    base = api_base(wiki_url)

    cache = TemplateCache.load(paths.root / CACHE_NAME)
    pages_with_unresolved = 0
    pages_updated = 0
    templates_fetched = 0

    async with WikiCrawler(settings) as crawler:
        for page_path in sorted(paths.wikitext.glob("*.json")):
            try:
                data = json.loads(page_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, TypeError, ValueError):
                continue
            wikitext = data.get("wikitext", "")
            spans = find_unresolved(wikitext, declared)
            if not spans:
                continue
            pages_with_unresolved += 1

            names = {name for name, _, _ in spans}
            expansions, fetched = await _expansions(
                crawler, base, names, cache, refresh
            )
            templates_fetched += fetched
            if not expansions:
                continue

            data["wikitext"] = splice(wikitext, expansions)
            page_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            pages_updated += 1

    cache.save(paths.root / CACHE_NAME)
    return {
        "status": "ok",
        "templates_declared": len(declared),
        "templates_fetched": templates_fetched,
        "pages_with_unresolved": pages_with_unresolved,
        "pages_updated": pages_updated,
    }


# ── Inline templates (2026-11-22) ───────────────────────────────────────────
# A list template is a bare call that stands for a whole section. An inline
# template is a call inside a sentence that stands for a few of its words, and
# which words depends on its arguments:
#
#   is the deuteragonist of {{MiA|franchise=}}.        -> Made in Abyss
#   first appears in {{VC|c=2}}                         -> Chapter 2
#   found in the {{Layer link|4}}                       -> Goblets of Giants
#
# The parser drops a template it does not know, so the Made in Abyss corpus read
# "is the deuteragonist of ." -- a sentence with a hole where a name was, on
# 1,006 chapter links, 385 episode links and 325 layer names. No table of names
# could fix that from this side: `{{VC|c=2|full=}}` renders the chapter's
# title, which only the wiki knows. So the wiki is asked, once per distinct
# call, and its answer is spliced in where the call stood.
#
# The allowlist is `template_inline:` in overrides.yaml. Keyed by the whole
# call, not the template name, because the arguments are the content.

INLINE_CACHE_NAME = "template_inline_cache.json"
_INLINE_SEPARATOR = "\n@@SE-INLINE-SEP@@\n"
_INLINE_BATCH = 40
_CITE_TOKEN = "\u27e6SECITE{index}\u27e7"


def declared_inline(overrides: dict[str, Any] | None) -> tuple[str, ...]:
    """Inline template names this wiki wants rendered by the wiki itself."""
    raw = (overrides or {}).get("template_inline") or ()
    return tuple(str(name).strip() for name in raw if str(name).strip())


def _template_key(name: str) -> str:
    return name.strip().replace("_", " ").lower()


def find_inline_calls(
    wikitext: str, declared: tuple[str, ...]
) -> list[tuple[int, int]]:
    """`(start, end)` of every declared call, at any depth, outermost first.

    Unlike a list template, an inline one is usually an argument of something
    else: `| manga_debut = {{VC|c=2}}` sits inside the infobox, and a top-level
    scan never sees it. A declared call is taken whole and not searched
    further, so `{{Layer link|6|{{Layer name|6}}}}` is one call, expanded once.
    A leading `:` is a page transclusion (`{{:List of Episodes/S1}}`), which is
    a different thing with the same braces, and is left alone.
    """
    wanted = {_template_key(name) for name in declared}
    found: list[tuple[int, int]] = []

    def walk(text: str, offset: int) -> None:
        for start, end, body in find_templates(text):
            name = parse_template(body)[0]
            if not name.lstrip().startswith(":") and _template_key(name) in wanted:
                found.append((offset + start, offset + end))
            else:
                walk(body, offset + start + 2)

    walk(wikitext, 0)
    return sorted(found)


def protect_citations(call: str) -> tuple[str, list[str]]:
    """Swap the citations inside a call for tokens the wiki will pass through.

    `{{Quote|Reg|to Riko|I'm going with you.{{Ref|m|010|2}}}}` would come back
    with the reference expanded to the wiki's footnote markup, and the chapter
    it cites would no longer be something the citation grammar can read. The
    reference goes round the expansion instead of through it.
    """
    from scriptengine.ingest.wikitext import CITATION_TEMPLATES

    held: list[str] = []

    def walk(text: str) -> str:
        out: list[str] = []
        cursor = 0
        for start, end, body in find_templates(text):
            out.append(text[cursor:start])
            name = parse_template(body)[0].strip().lower()
            if name.startswith(CITATION_TEMPLATES):
                out.append(_CITE_TOKEN.format(index=len(held)))
                held.append(text[start:end])
            else:
                out.append("{{" + walk(body) + "}}")
            cursor = end
        out.append(text[cursor:])
        return "".join(out)

    # The call itself is a template; walk its body so it is not swapped whole.
    return "{{" + walk(call[2:-2]) + "}}", held


def restore_citations(text: str, held: list[str]) -> str:
    for index, original in enumerate(held):
        text = text.replace(_CITE_TOKEN.format(index=index), original)
    return text


def splice_inline(
    wikitext: str, declared: tuple[str, ...], expansions: dict[str, str]
) -> str:
    """Replace every declared call that has an expansion; leave the rest.

    A call with no expansion (the request failed, the wiki returned nothing)
    stays as it was, so a later run finds it again instead of a hole.
    """
    out = wikitext
    for start, end in sorted(find_inline_calls(wikitext, declared), reverse=True):
        call = wikitext[start:end]
        if call in expansions:
            out = out[:start] + expansions[call] + out[end:]
    return out


_INLINE_FORMAT_TAG = re.compile(
    r"</?(?:span|sup|sub|small|big|i|b|em|strong|font|u|s|cite|abbr)\b[^>]*>",
    re.IGNORECASE,
)
_ENTITY = re.compile(r"&(?:#\d+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]+);")
# Characters that are wikitext syntax. An entity standing for one of them is
# the template's way of *not* writing the syntax, and has to stay an entity.
_SYNTAX_CHARACTERS = frozenset("<>|[]{}=")


def clean_expansion(text: str) -> str:
    """The wiki's expansion, minus the markup that only styled it.

    What comes back is wikitext for a browser: `[[Chapters|<span
    style="color:inherit;">''Made in Abyss</span>]]`, `6<sup>th</sup>&#32;Layer`.
    The parser turns a tag into a space, which is right between two blocks and
    wrong inside a word: the first read "Made in Abyss ." with a space before
    the full stop, the second "6 th&#32;Layer". Inline formatting tags are
    removed without a space, and character entities are decoded, except the
    ones that stand for wikitext syntax.
    """
    import html

    text = _INLINE_FORMAT_TAG.sub("", text)

    def decode(match: re.Match) -> str:
        character = html.unescape(match.group(0))
        if character == match.group(0) or character in _SYNTAX_CHARACTERS:
            return match.group(0)
        return " " if character == "\u00a0" else character

    return _ENTITY.sub(decode, text)


async def _expand_inline(
    crawler: WikiCrawler, base: str, calls: list[str], cache: TemplateCache,
    refresh: bool,
) -> tuple[dict[str, str], int]:
    """`{call: expanded wikitext}`; the cache is keyed by the call text."""
    expansions: dict[str, str] = {}
    todo: list[str] = []
    for call in calls:
        if not refresh and call in cache.entries:
            expansions[call] = clean_expansion(cache.entries[call]["wikitext"])
        else:
            todo.append(call)

    fetched = 0
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

    def keep(call: str, held: list[str], rendered: str) -> None:
        # The cache keeps what the wiki said; the cleaning is ours and is
        # applied on the way out, so changing it never needs a re-fetch.
        raw = restore_citations(rendered.strip("\n"), held)
        cache.entries[call] = {"wikitext": raw, "resolved_at": stamp}
        expansions[call] = clean_expansion(raw)

    for i in range(0, len(todo), _INLINE_BATCH):
        batch = todo[i : i + _INLINE_BATCH]
        protected = [protect_citations(call) for call in batch]
        joined = _INLINE_SEPARATOR.join(text for text, _ in protected)
        rendered = await crawler.expand_templates(base, joined)
        parts = rendered.split(_INLINE_SEPARATOR) if rendered else []
        if len(parts) == len(batch):
            for call, (_, held), part in zip(batch, protected, parts):
                keep(call, held, part)
                fetched += 1
            continue
        # A template that swallowed the separator, or a failed request: ask
        # one at a time so one bad call costs one call.
        for call, (text, held) in zip(batch, protected):
            single = await crawler.expand_templates(base, text)
            if single:
                keep(call, held, single)
                fetched += 1
    return expansions, fetched


async def resolve_inline_series(
    paths: SeriesPaths,
    overrides: dict[str, Any] | None = None,
    settings: Settings | None = None,
    *,
    refresh: bool = False,
) -> dict[str, Any]:
    """Splice the wiki's rendering of every declared inline call into the
    stored wikitext. Idempotent for the same reason `resolve_series` is: a
    spliced call is no longer a call."""
    settings = settings or get_settings()
    overrides = overrides if overrides is not None else load_overrides(paths)
    declared = declared_inline(overrides)
    if not declared:
        return {"status": "no_template_inline", "calls": 0, "pages_updated": 0}
    manifest = load_manifest(paths)
    wiki_url = manifest.get("wiki", "")
    if not wiki_url:
        return {"status": "no_manifest", "calls": 0, "pages_updated": 0}
    base = api_base(wiki_url)

    pages: list[tuple[Path, dict[str, Any], list[str]]] = []
    distinct: dict[str, None] = {}
    for page_path in sorted(paths.wikitext.glob("*.json")):
        try:
            data = json.loads(page_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, TypeError, ValueError):
            continue
        wikitext = data.get("wikitext", "")
        calls = [wikitext[s:e] for s, e in find_inline_calls(wikitext, declared)]
        if calls:
            pages.append((page_path, data, calls))
            distinct.update(dict.fromkeys(calls))

    cache = TemplateCache.load(paths.root / INLINE_CACHE_NAME)
    async with WikiCrawler(settings) as crawler:
        expansions, fetched = await _expand_inline(
            crawler, base, list(distinct), cache, refresh
        )
    cache.save(paths.root / INLINE_CACHE_NAME)

    pages_updated = 0
    left = 0
    for page_path, data, calls in pages:
        updated = splice_inline(data["wikitext"], declared, expansions)
        left += sum(1 for call in calls if call not in expansions)
        if updated != data["wikitext"]:
            data["wikitext"] = updated
            page_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            pages_updated += 1
    return {
        "status": "ok",
        "templates_declared": len(declared),
        "calls": sum(len(calls) for _, _, calls in pages),
        "distinct_calls": len(distinct),
        "calls_fetched": fetched,
        "calls_unresolved": left,
        "pages_updated": pages_updated,
    }
