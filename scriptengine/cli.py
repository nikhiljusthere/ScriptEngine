"""ScriptEngine command line.

    python -m scriptengine.cli --help

Commands are added as their phase lands. Anything not yet implemented exits
non-zero with a message naming the phase, rather than failing obscurely.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from scriptengine.config import get_settings, script_destination, series_paths

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="A universal knowledge engine over Fandom wikis.",
)
console = Console()


def _not_yet(phase: str, what: str) -> None:
    console.print(f"[yellow]{what} lands in {phase}.[/yellow]")
    raise typer.Exit(code=2)


def _load_overrides(paths) -> dict:
    """Read `series/<name>/overrides.yaml`, the only place series-specific rules live."""
    if not paths.overrides.exists():
        return {}
    import yaml

    loaded = yaml.safe_load(paths.overrides.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        console.print(f"[yellow]Ignoring {paths.overrides}: expected a mapping.[/yellow]")
        return {}
    return loaded


@app.command()
def crawl(
    series: str = typer.Option(..., "--series", help="Short series id, e.g. 'jjk'."),
    start_url: str = typer.Option(..., "--start-url", help="Any page on the target wiki."),
    max_pages: int = typer.Option(0, "--max-pages", help="0 crawls the whole wiki."),
    refresh: bool = typer.Option(
        False, "--refresh", help="Refetch pages already on disk instead of resuming."
    ),
    verbose: bool = typer.Option(False, "--verbose", help="Show per-request logging."),
) -> None:
    """Crawl a Fandom wiki into `series/<name>/`."""
    import asyncio
    import logging

    from scriptengine.ingest.crawler import WikiCrawler

    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S",
    )

    settings = get_settings()
    paths = series_paths(series, settings)
    overrides = _load_overrides(paths)

    from scriptengine.ingest.crawler import CrawlStalled, EnumerationFailed

    async def run() -> dict:
        async with WikiCrawler(settings) as crawler:
            return await crawler.crawl(start_url, paths, max_pages, overrides, refresh)

    try:
        manifest = asyncio.run(run())
    except CrawlStalled as error:
        console.print(f"\n[magenta]Crawl stalled:[/magenta] {error}")
        console.print(
            "[yellow]Switch the egress IP (a different VPN server/country, or a "
            "different network), then re-run the same command — the crawl "
            "resumes from disk. Never blind-retry a stalled path on the same "
            "IP.[/yellow]"
        )
        raise typer.Exit(code=42) from error
    except EnumerationFailed as error:
        console.print(f"\n[red]Crawl aborted:[/red] {error}")
        raise typer.Exit(code=1) from error

    if manifest.get("status") == "already_running":
        console.print("[yellow]Another crawl is already running.[/yellow]")
        raise typer.Exit(code=1)

    console.print(
        f"\n[green]Fetched {manifest['pages_written']} pages this run[/green] "
        f"({manifest['pages_skipped']} skipped, {manifest['pages_failed']} failed), "
        f"{manifest['pages_on_disk']} of {manifest['pages_enumerated']} now on disk"
    )
    discovered = sorted(set(manifest["ontology"]["infobox_types"].values()))
    console.print(f"Discovered {len(discovered)} page types: {', '.join(discovered)}")
    console.print(f"\nNext: [bold]audit --series {series}[/bold]")


@app.command()
def audit(
    series: str = typer.Option(..., "--series"),
    sample: int = typer.Option(0, "--sample", help="Audit only the first N pages."),
    page: str = typer.Option("", "--page", help="Inspect one page in detail."),
) -> None:
    """Report what the extractor understood, before you trust it."""
    from scriptengine.ingest.audit import audit_series, compare_page, write_report
    from scriptengine.ingest.crawler import load_pages

    paths = series_paths(series)

    if page:
        for candidate in load_pages(paths):
            if candidate.title.lower() == page.lower():
                console.print_json(json.dumps(compare_page(candidate), ensure_ascii=False))
                return
        console.print(f"[red]No page titled {page!r} in series {series!r}.[/red]")
        raise typer.Exit(code=1)

    report = audit_series(paths, sample)
    if "error" in report:
        console.print(f"[red]{report['error']}[/red]")
        raise typer.Exit(code=1)

    coverage, graph = report["coverage"], report["graph"]
    sourcing = report["sourcing"]

    summary = Table(title=f"Extraction audit: {series} ({report['sampled']} pages)")
    summary.add_column("metric")
    summary.add_column("value", justify="right")
    summary.add_row("pages typed", f"{coverage['typed']:.1%}")
    summary.add_row("with infobox", f"{coverage['with_infobox']:.1%}")
    summary.add_row("sections / page", f"{coverage['mean_sections']}")
    summary.add_row("facts / page", f"{coverage['mean_facts']}")
    summary.add_row("words / page", f"{coverage['mean_words']}")
    summary.add_row("citations", f"{coverage['citations']}")
    summary.add_row("edges", f"{graph['edges']}")
    summary.add_row("edges resolved", f"{graph['resolved']:.1%}")
    # What a script can put a tag on. `cited directly` is where the wiki wrote a
    # reference; `sentences w/ chapter` is what those references cover once each
    # one is read as covering the sentences before it.
    summary.add_row("cited directly", f"{sourcing['cited_directly']:.1%}")
    summary.add_row("sentences w/ chapter", f"{sourcing['with_chapter']:.1%}")
    summary.add_row("sentences w/ episode", f"{sourcing['with_episode']:.1%}")
    summary.add_row("chapters mapped to episodes", f"{sourcing['chapter_episode_map']}")
    console.print(summary)

    types = Table(title="Discovered page types")
    types.add_column("type")
    types.add_column("pages", justify="right")
    for name, count in report["types"].items():
        types.add_row(name, str(count))
    console.print(types)

    console.print()
    for check in report["checks"]:
        if check.get("skipped"):
            console.print(f"  [dim]SKIP[/dim]  {check['name']}: {check['meaning']}")
            continue
        mark = "[green]PASS[/green]" if check["passed"] else "[red]FAIL[/red]"
        if check.get("accepted"):
            # Below its threshold, read by a person, declared in overrides.yaml.
            mark = "[yellow]KNOWN[/yellow]"
        console.print(
            f"  {mark}  {check['name']}: {check['value']} "
            f"(threshold {check['threshold']})"
        )
        if check.get("accepted"):
            console.print(f"        [dim]accepted in overrides.yaml (`audit_accept`): {check['accepted']}[/dim]")
        elif not check["passed"]:
            console.print(f"        [dim]{check['meaning']}[/dim]")
            console.print(
                "        [dim]If this is the wiki's own shape and not a reading fault, say so in overrides.yaml:"
                f" audit_accept: {{{check['name']}: <why>}}[/dim]"
            )

    console.print(f"\nFull report: {write_report(paths, report)}")
    if not report["passed"]:
        raise typer.Exit(code=1)


@app.command()
def prune(
    series: str = typer.Option(..., "--series"),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="List the pages that would be removed, write nothing."
    ),
) -> None:
    """Drop a series' low-quality pages, per `prune_types` in its overrides.yaml.

    Every wiki is crawled whole and filtered later, so a video game or
    soundtrack page the engine will never cite still costs a slot in the
    corpus and in the vector store. The blocklist lives in
    `series/<name>/overrides.yaml`, the only place a series-specific decision
    is allowed to live, and this command deletes the stored wikitext those
    pages produced. A page is matched by its type family, so pruning
    `song_box` also removes a subpage typed `song_box_other_versions`. Bring
    what was removed back with `crawl --refresh`.
    """
    from collections import Counter

    from scriptengine.ingest.crawler import load_extracted, sanitise_filename

    paths = series_paths(series)
    overrides = _load_overrides(paths)
    blocklist = {
        str(entry).strip().lower() for entry in (overrides.get("prune_types") or [])
    }
    if not blocklist:
        console.print(f"[yellow]{series} declares no prune_types; nothing to do.[/yellow]")
        return

    # Classify the way `audit` and `index` do. The type stored on disk at
    # crawl time can be stale: a crawl whose template enumeration was
    # rate-limited typed everything "unknown", and the types only appear once
    # re-extraction runs. Pruning on the stored field would remove nothing
    # from that corpus while the engine itself knows what the pages are.
    pages, _ = load_extracted(paths, overrides)

    matched: list[tuple[Path, str]] = []
    seen: set[Path] = set()
    for page in pages:
        kind = (page.page_type or "").lower()
        if kind in blocklist or any(kind.startswith(f"{entry}_") for entry in blocklist):
            destination = paths.wikitext / f"{sanitise_filename(page.title)}.json"
            if destination.exists() and destination not in seen:
                seen.add(destination)
                matched.append((destination, kind))

    by_type = Counter(kind for _, kind in matched)
    total = len(list(paths.wikitext.glob("*.json")))
    kept = total - len(matched)

    table = Table(
        title=f"Prune: {series} "
        f"({'dry run, ' if dry_run else ''}{len(matched)} of {total} pages)"
    )
    table.add_column("type")
    table.add_column("pages", justify="right")
    for kind, count in by_type.most_common():
        table.add_row(kind, str(count))
    console.print(table)

    if dry_run:
        console.print(
            f"[dim]{len(matched)} pages would be removed, {kept} kept. "
            "Re-run without --dry-run to delete.[/dim]"
        )
        return

    for path, _ in matched:
        path.unlink()
    console.print(
        f"[green]Removed {len(matched)} pages, kept {kept}.[/green] "
        f"Next: `audit --series {series}`, then `index --series {series}`."
    )


@app.command("render-fill")
def render_fill_cmd(series: str = typer.Option(..., "--series")) -> None:
    """Add the opening line an infobox template writes about its own page.

    Declared in `overrides.yaml: render_fill: {types: [chapter], blocks: 1}`;
    does nothing otherwise. See `scriptengine/ingest/render_fill.py`.
    """
    from scriptengine.ingest.render_fill import fill_series

    paths = series_paths(series)
    result = fill_series(paths, _load_overrides(paths))
    if result["status"] == "ok":
        console.print(
            f"[green]render fill:[/green] {result['filled']} of {result['pages']} pages"
            f" gained a rendered opening line ({result['already_held']} already held)."
        )
    else:
        console.print("render_fill is not declared for this series; nothing to do.")


@app.command("resolve-templates")
def resolve_templates(
    series: str = typer.Option(..., "--series"),
    refresh: bool = typer.Option(
        False, "--refresh", help="Re-fetch cached template expansions."
    ),
) -> None:
    """Splice declared list templates into stored wikitext, pre-index.

    The crawler skips the Template: namespace, so a page whose "list" section
    is a bare transclusion stores no links and the wiki's canonical curated
    list is invisible to the index. The allowlist lives in
    `series/<name>/overrides.yaml` under `template_lists:`; this command
    fetches each declared template's expansion via the MediaWiki
    `expandtemplates` action and splices it into the page's stored wikitext,
    so the next `index` parses the real list.
    """
    import asyncio
    import logging

    from scriptengine.ingest.templates import resolve_inline_series, resolve_series

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S",
    )

    paths = series_paths(series)
    overrides = _load_overrides(paths)
    # Inline calls first and reported on their own: a wiki may declare either
    # kind without the other, and "no template_lists" must not hide that the
    # inline pass ran.
    inline = asyncio.run(resolve_inline_series(paths, overrides, refresh=refresh))
    if inline["status"] == "ok":
        console.print(
            f"[green]inline templates:[/green] {inline['calls']} calls"
            f" ({inline['distinct_calls']} distinct, {inline['calls_fetched']} fetched)"
            f" spliced into {inline['pages_updated']} pages;"
            f" {inline['calls_unresolved']} left unresolved."
        )
    report = asyncio.run(resolve_series(paths, overrides, refresh=refresh))

    if report["status"] != "ok":
        if report["status"] == "no_template_lists":
            console.print(
                f"[yellow]{series} declares no template_lists; nothing to resolve.[/yellow]"
            )
        else:
            console.print(
                f"[yellow]Nothing resolved ({report['status']}). "
                "Is the corpus crawled?[/yellow]"
            )
        return

    console.print(
        f"[green]Resolved {report['templates_declared']} declared templates[/green] "
        f"({report['templates_fetched']} fetched), spliced into "
        f"{report['pages_updated']} of {report['pages_with_unresolved']} pages "
        f"carrying a transclusion."
    )
    console.print(f"\nNext: [bold]index --series {series}[/bold]")


_COUNT_WORDS = {
    "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
}


def _stated_count(name: str) -> int | None:
    """The size a set's own name claims, if it claims one.

    `Seven Warlords of the Sea`, `Gotei 13`, `Zodiac Twelve`. A name that counts
    itself is a free assertion to check the membership against, and the check
    is worth having even though most of what it finds turns out to be a naming
    convention rather than a defect.
    """
    import re as _re

    digits = _re.search(r"\b(\d{1,3})\b", name or "")
    if digits:
        return int(digits.group(1))
    for word, value in _COUNT_WORDS.items():
        if _re.search(rf"\b{word}\b", name or "", _re.IGNORECASE):
            return value
    return None


@app.command()
def abilities(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many characters."),
    refresh: bool = typer.Option(
        False, "--refresh", help="Re-extract even where a current answer is stored."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show whose prose would be read, call no model."
    ),
    workers: int = typer.Option(
        1, "--workers", help="Extract this many characters at once (opencode only)."
    ),
    bank_only: bool = typer.Option(
        False, "--bank-only",
        help="Only characters this series' question bank asks about."
    ),
) -> None:
    """Extract the abilities this wiki writes only as prose.

    Half of what a character-scoped question asks for is not an entity: Killua's
    Godspeed, Saitama's Serious Punch and Genos' Incinerate have no page, no
    category and no `users` field. They are named in a paragraph under
    `Abilities & Powers`, and the chunk text carries no markup, so nothing
    structural can pick them out.

    A local model reads those sections once and the answer is stored, so
    retrieval keeps reading a table rather than reasoning. Only the series that
    declare `ability_sections:` are touched; Dragon Ball records ownership as
    edges and needs none of this.

    Cached on the page's revision, so running it twice costs nothing.
    """
    import logging

    from scriptengine.ingest.abilities import extract_series, needs_extracting
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    # A wiki that names each ability in a heading of its own needs no model
    # for this at all: the page has already made the list.
    from scriptengine.ingest.abilities import named_by_headings, write_heading_abilities

    if named_by_headings(_load_overrides(paths)) and not dry_run:
        report = write_heading_abilities(paths)
        console.print(
            f"[green]{report['abilities']} abilities[/green] read from headings on"
            f" {report['with_abilities']} of {report['considered']} pages"
            " (`ability_named_by: headings`; no model called)."
        )
        return

    only: set[str] | None = None
    if bank_only:
        from scriptengine.eval import questions as _bank

        subjects = {q.subject.strip() for q in _bank.load_bank(series).questions
                    if q.subject and q.subject.strip()}
        if not subjects:
            console.print(f"[red]No question in {series!r} names a subject.[/red]")
            raise typer.Exit(code=1)
        only = subjects
        console.print(f"[dim]--bank-only: {len(only)} subjects in this bank[/dim]")

    if dry_run:
        with FactStore(paths.facts_db) as store:
            names = needs_extracting(store, _load_overrides(paths))
        if only:
            wanted = {n.lower() for n in only}
            names = [n for n in names if n.strip().lower() in wanted]
        console.print(f"[dim]{len(names)} characters would be read:[/dim]")
        for name in names[:40]:
            console.print(f"  {name}")
        if len(names) > 40:
            console.print(f"  [dim]… {len(names) - 40} more[/dim]")
        return

    def show(character: str, count: int) -> None:
        console.print(f"  [dim]{count:3} found[/dim]  {character}")

    try:
        report = extract_series(
            paths, limit=limit or None, refresh=refresh, progress=show,
            workers=max(1, workers), only=only,
        )
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    table = Table(title=f"Abilities extracted: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in ("considered", "extracted", "cached", "failed", "abilities"):
        table.add_row(key, str(report[key]))
    console.print(table)


@app.command("narrative-abilities")
def narrative_abilities(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many passages."),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show what would be read, call no model."
    ),
    workers: int = typer.Option(
        1, "--workers", help="Read this many passages at once."
    ),
) -> None:
    """Read the abilities a wiki only shows happening, in a chapter summary.

    `abilities` reads a character's own ability sections, which is where a wiki
    lists what someone has. It cannot see what the wiki records only as
    something that happened: Makima's contract with the Prime Minister of Japan
    is on `Chapter 216`, Power's blood weapons on `Chapter 90`, and neither is on
    either character's page in any form. Both were scored as items the corpus
    did not contain, and the corpus contained them the whole time.

    Pages are read once each and the model attributes the owner, because reading
    per character would re-read the same chapter for everyone it names: Denji
    alone appears in 664 chapter chunks of Chainsaw Man.

    Only series declaring `ability_narrative_types:` are touched, and rows are
    added without replacing what a character's own page already gave.
    """
    import logging

    from scriptengine.ingest import narrative_abilities as narrative
    from scriptengine.ingest.windows import CURRENT_GEN, build_windows
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    if dry_run:
        with FactStore(paths.facts_db) as store:
            found = narrative.passages(store, _load_overrides(paths))
        windows = sum(
            len(build_windows(p, s, t, gen=CURRENT_GEN)) for p, s, t in found
        )
        console.print(
            f"[dim]{len(found)} passages, {windows} windows would be read[/dim]")
        for page, section, _text in found[:20]:
            console.print(f"  {page}  [dim]{section}[/dim]")
        return

    try:
        report = narrative.extract_series(paths, limit=limit, workers=max(1, workers))
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    table = Table(title=f"Narrative abilities: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in ("passages", "windows", "added", "failed"):
        table.add_row(key, str(report[key]))
    console.print(table)


@app.command()
def relations(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many characters."),
    refresh: bool = typer.Option(
        False, "--refresh", help="Re-extract even where a current answer is stored."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show whose prose would be read, call no model."
    ),
    workers: int = typer.Option(
        1, "--workers", help="Extract this many characters at once."
    ),
    verify: bool = typer.Option(
        False, "--verify",
        help="Afterwards, ask of every stored row whether its quote states it, and store the answer in `verified`.",
    ),
) -> None:
    """Extract the relationships this wiki writes only as prose.

    The infobox gives family and faction: `relatives`, `affiliation`. It does
    not give what a script is built from: that Gojo and Geto were the strongest
    duo until Geto defected. That is a sentence under `Relationships`, reachable
    by no category and no edge.

    Every row keeps the clause it came from, checked against the passage word
    for word, and the other end must be somebody this wiki actually has.
    """
    import logging

    from scriptengine.ingest.relations import extract_series as extract_relations
    from scriptengine.ingest.relations import needs_relations
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    if dry_run:
        with FactStore(paths.facts_db) as store:
            names = needs_relations(store, _load_overrides(paths))
        console.print(f"[dim]{len(names)} characters would be read:[/dim]")
        for name in names[:40]:
            console.print(f"  {name}")
        if len(names) > 40:
            console.print(f"  [dim]… {len(names) - 40} more[/dim]")
        return

    def show(character: str, count: int) -> None:
        console.print(f"  [dim]{count:3} found[/dim]  {character}")

    try:
        report = extract_relations(
            paths, limit=limit or None, refresh=refresh, progress=show,
            workers=max(1, workers),
        )
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    table = Table(title=f"Relations extracted: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in ("considered", "extracted", "cached", "failed", "relations"):
        table.add_row(key, str(report[key]))
    if verify:
        from scriptengine.ingest.relations import verify_series

        checked = verify_series(paths, workers=max(1, workers))
        for key in ("checked", "stated", "not_stated", "no_answer"):
            table.add_row(f"verify: {key}", str(checked[key]))
    console.print(table)


@app.command()
def events(
    series: str = typer.Option(..., "--series"),
    arc: str = typer.Option("Shibuya Incident", "--arc"),
    seed_phase1: bool = typer.Option(
        False,
        "--seed-phase1",
        help="Gate and store the hand-written Phase-1 batch for this arc.",
    ),
) -> None:
    """Placed, time-ranked events an arc's article states as events.

    A relation says how two characters stand to each other; an event says what
    happened and where on the arc's time axis, which is what a script's beat
    order needs. Rows carry the clause they came from verbatim and both ends
    must resolve to nodes this wiki actually has. `--seed-phase1` stores the
    hand-written door-test batch; without it the command reports what is
    stored and under which prompt and revision.
    """
    from scriptengine.ingest.events import (
        PHASE1_ARC,
        PHASE1_ROWS,
        seed_phase1_rows,
        validate_phase1_rows,
    )
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    with FactStore(paths.facts_db) as store:
        if seed_phase1:
            if arc != PHASE1_ARC:
                console.print(
                    f"[red]The Phase-1 batch is hand-written for {PHASE1_ARC!r};"
                    f" --arc {arc!r} has no batch to seed.[/red]"
                )
                raise typer.Exit(code=1)
            stored, findings = seed_phase1_rows(store)
            if findings:
                console.print(f"[red]Phase-1 batch did not pass its gates:[/red]")
                for finding in findings:
                    console.print(f"  [red]{finding}[/red]")
                raise typer.Exit(code=1)
            console.print(
                f"[green]Stored {stored} of {len(PHASE1_ROWS)} Phase-1 events for"
                f" {arc!r} (model hand-written).[/green]"
            )
            return

        state = store.event_state(arc)
        if state is None:
            findings = validate_phase1_rows(store)
            console.print(f"No events stored for {arc!r} in {series}.")
            if findings:
                console.print(f"[yellow]Phase-1 batch fails its gates:[/yellow]")
                for finding in findings:
                    console.print(f"  [yellow]{finding}[/yellow]")
            else:
                console.print(
                    f"[dim]The Phase-1 batch ({len(PHASE1_ROWS)} rows) passes its"
                    " gates. Store it with --seed-phase1.[/dim]"
                )
            return

        table = Table(title=f"Events stored: {arc} ({series})")
        table.add_column("model")
        table.add_column("prompt")
        table.add_column("revid")
        table.add_row(
            state["model"], state["prompt_version"], str(state["revid"] if state["revid"] is not None else "-")
        )
        console.print(table)

        rows = store.events_of(arc)
        placed = [row for row in rows if row["temporal"]]
        console.print(
            f"[dim]{len(rows)} rows, {len(placed)} on the time axis"
            f" ({len(rows) - len(placed)} standing state).[/dim]"
        )
        for row in rows:
            when = (
                f"t={row['time_rank']:g}" if row["temporal"] else "state"
            )
            console.print(
                f"  [dim]{when:9}[/dim] {row['subject_name']} [bold]{row['verb']}[/bold]"
                f" {row['object_name']}"
            )


@app.command("events-verify")
def events_verify(
    series: str = typer.Option(..., "--series"),
    workers: int = typer.Option(8, "--workers", help="Rows checked at once."),
    limit: int = typer.Option(0, "--limit", help="Check at most this many rows."),
    redo: bool = typer.Option(False, "--redo", help="Re-check rows already verified."),
) -> None:
    """Set each event row's `verified` confidence flag: a second yes/no read
    of its quote in its passage (a tier, never a filter)."""
    from scriptengine.ingest.events import verify_events

    tally = verify_events(
        series_paths(series), workers=workers, limit=limit or None, redo=redo
    )
    console.print(tally)


@app.command()
def events_extract(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many pages."),
    refresh: bool = typer.Option(
        False, "--refresh", help="Re-extract even where a current answer is stored."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show which pages and sections would be read, call no model."
    ),
    workers: int = typer.Option(
        1, "--workers", help="Extract this many pages at once."
    ),
    scope: str = typer.Option(
        "placement",
        "--scope",
        help=(
            "placement = the arc/event/battle set; corpus = the narrative"
            " sections that name two or more of the wiki's characters (a"
            " character's own Synopsis/History, a chapter's Plot Details);"
            " all = the union of both, the complete-coverage path for a"
            " --refresh run (the rules can be disjoint)."
        ),
    ),
    read_effort: str = typer.Option(
        "",
        "--read-effort",
        help=(
            "Read with the annotation guideline as the system prompt, at"
            " this effort (`low` is the measured choice; `default` = the"
            " server's own depth). Point the model URL at the server itself,"
            " not at a proxy that rewrites the effort."
        ),
    ),
    screen_effort: str = typer.Option(
        "",
        "--screen-effort",
        help=(
            "With --read-effort: `off` (default) reads every window"
            " carefully; `none` puts a thinking-off screen in front, which"
            " is cheaper and lets some event windows go."
        ),
    ),
    pages_file: str = typer.Option(
        "",
        "--pages",
        help=(
            "Only extract the pages named in this file (one title per"
            " line, '#' lines ignored), intersected with the scope queue."
            " Absent leaves the native path untouched."
        ),
    ),
) -> None:
    """Extract the events this wiki's arc, event and battle pages state.

    A relation says how two characters stand to each other; an event says what
    happened and where on the arc's time axis. Every row keeps the clause it
    came from, checked against the passage word for word, and both ends must
    be entities this wiki actually has. Where on the axis an event sits is
    looked up from its section -- a heading's clock time, or article order --
    never inferred by the model.

    `--scope placement` (default) reads the arc/event/battle set. `--scope
    corpus` reaches the rest of the story: the narrative sections that name two
    or more of the wiki's characters, where most of what a wiki says about a
    character lives off that character's own page. `--scope all` is the union
    of both; the rules can be disjoint, so a `--refresh` run wants `all` or a
    corpus-only run silently stops reading the placement set.
    """
    import logging

    from scriptengine.ingest.events import (
        PROMPT_VERSION,
        extract_events_series,
        fact_key_census,
        scope_plan,
    )
    from scriptengine.ingest import timeaxis as t_axis
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    if read_effort:
        os.environ["SCRIPTENGINE_EVENTS_READ_EFFORT"] = read_effort
    if screen_effort:
        os.environ["SCRIPTENGINE_EVENTS_SCREEN_EFFORT"] = screen_effort
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    page_filter: list[str] | None = None
    if pages_file:
        list_path = Path(pages_file)
        if not list_path.exists():
            console.print(f"[red]{list_path} does not exist.[/red]")
            raise typer.Exit(code=1)
        page_filter = [
            line.strip()
            for line in list_path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]

    if dry_run:
        with FactStore(paths.facts_db) as store:
            store.ensure_events()
            pages, by_page = scope_plan(store, scope)
            # R9: census the declared narrative fact keys over the full
            # queue, before the filter/limit below narrows the listing.
            census = fact_key_census(store, set(pages))
            if page_filter is not None:
                allowed = set(page_filter)
                pages = [page for page in pages if page in allowed]

            if limit:
                pages = pages[:limit]
            total = sum(len(by_page[page]) for page in pages)
            note = f", filter {len(page_filter)}" if page_filter is not None else ""
            console.print(
                f"[dim]{len(pages)} pages / {total} sections would be read"
                f" (scope={scope}{note}, prompt {PROMPT_VERSION}):[/dim]"
            )
            if census:
                declared = [r for r in census if r.get("status") == "declared"]
                excluded = [r for r in census if r.get("status") == "excluded"]
                console.print(
                    "[dim]narrative fact keys (declared in overrides):[/dim]"
                )
                for row in declared:
                    # R10 100% check: a declared key whose prose is not fully
                    # in the queue is a gap the council can rule on.
                    marker = (
                        "" if row["queue"] >= row["prose"]
                        else "  <- not 100% in queue"
                    )
                    console.print(
                        f"  [dim]{row['key']:22}{row['total']:>8} store /"
                        f" {row['prose']:>8} prose / {row['queue']:>8} in queue"
                        f"{marker}[/dim]"
                    )
                if excluded:
                    console.print(
                        "[dim]fact keys excluded (counted, with reason):[/dim]"
                    )
                    for row in excluded:
                        console.print(
                            f"  [dim]{row['key']:22}{row['total']:>8} store /"
                            f" {row['prose']:>8} prose / {row['queue']:>8} in queue"
                            f"  [{row['reason']}][/dim]"
                        )
                if scope != "all":
                    console.print(
                        "[dim]fact values are read under --scope all only;"
                        f" this run is scope={scope}.[/dim]"
                    )
            for page in pages[:40]:
                sections = by_page[page]
                console.print(f"  {page}  [dim]({len(sections)} sections)[/dim]")
                for section in sections:
                    console.print(f"    [dim]{section['title']}[/dim]")
            if len(pages) > 40:
                console.print(f"  [dim]… {len(pages) - 40} more[/dim]")
        return

    def show(page: str, count: int) -> None:
        console.print(f"  [dim]{count:3} events[/dim]  {page}")

    try:
        report = extract_events_series(
            paths, limit=limit or None, refresh=refresh, progress=show,
            workers=max(1, workers), scope=scope, page_filter=page_filter,
        )
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    table = Table(title=f"Events extracted: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in ("considered", "extracted", "cached", "failed", "events"):
        table.add_row(key, str(report[key]))
    if report.get("reread") or report.get("screened_out"):
        table.add_row("windows screened out", str(report.get("screened_out", 0)))
        table.add_row("windows read again", str(report.get("reread", 0)))
        table.add_row("read again, no event after all", str(report.get("reread_empty", 0)))
        table.add_row("flagged by an earlier run's trace", str(report.get("screen_from_trace", 0)))
    for reason, count in (report.get("dropped") or {}).items():
        if count:
            table.add_row(f"dropped: {reason}", str(count))
    console.print(table)

    with FactStore(paths.facts_db) as store:
        alignment = t_axis.recompute_temporal(store)
    console.print(
        f"[dim]temporal alignment: {alignment['temporal_after']:,} of"
        f" {alignment['rows']:,} events sit on the time axis"
        f" ({alignment['temporal_unplaced']} off it).[/dim]"
    )


@app.command("time-axis")
def time_axis(
    series: str = typer.Option(..., "--series"),
    subject: str = typer.Option(
        "", "--subject", help="Show only this participant's events."
    ),
    limit: int = typer.Option(
        0, "--limit", help="Show at most this many events (0 = all)."
    ),
) -> None:
    """The story's time axis: every placed event, in canon order.

    An event's place on the axis is looked up, never inferred: the arc the wiki
    filed it under (its own page when it is an arc, or its `arc` fact), else the
    arc its `chapters` citation files it in. Only a page neither signal reaches
    is residue, and that is where inference goes. Reading the axis in order is
    what lets a script writer say a line reaches three arcs early.
    """
    from scriptengine.ingest import timeaxis as t_axis
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    with FactStore(paths.facts_db) as store:
        tally = t_axis.recompute_temporal(store)
        placed = sum(tally[key] for key in ("arc_page", "arc_fact", "chapters"))
        console.print(
            f"[dim]Time axis: {placed}/{tally['pages']} placement pages placed by the"
            f" cheap signals ({tally['arc_page']} arc-page, {tally['arc_fact']} arc-fact,"
            f" {tally['chapters']} citation); {tally.get('citations', 0)} event rows placed by"
            f" in-text citation (R4); {tally['rows']} events stored,"
            f" {tally['temporal_after']:,} of them on the axis"
            f" ({tally['temporal_unplaced']} off it).[/dim]"
        )
        axis = t_axis.placement_time_axis(store)
        residue = [page for page, placed_axis in axis.items() if placed_axis.signal == "residue"]
        if residue:
            console.print(f"[yellow]{len(residue)} residue page(s) need inference:[/yellow]")
            for page in residue:
                console.print(f"  [yellow]{page}[/yellow]")

        rows = t_axis.events_in_story_order(store, subject=subject or None)
        if limit:
            rows = rows[:limit]
        for row in rows:
            arc = row["arc_name"] or "[residue]"
            when = f"t={row['time_rank']:g}" if row["temporal"] else "state"
            console.print(
                f"  [dim]{arc:26} {when:9}[/dim] "
                f"{row['subject_name']} [bold]{row['verb']}[/bold] {row['object_name']}"
            )


@app.command()
def status(
    series: str = typer.Option(..., "--series"),
    write: bool = typer.Option(False, "--write", help="Also write reports/<series>/STATUS.md and status.json."),
) -> None:
    """Where a series stands, counted from its stores: every layer, numerator over denominator."""
    from scriptengine import status as status_module

    paths = series_paths(series)
    reports = Path(__file__).resolve().parents[1] / "reports"
    found = status_module.collect(paths, reports)
    page = status_module.render(found)
    console.print(page, markup=False)
    if write:
        target = reports / series
        target.mkdir(parents=True, exist_ok=True)
        (target / "STATUS.md").write_text(page, encoding="utf-8")
        (target / "status.json").write_text(json.dumps(found, indent=1, ensure_ascii=False), encoding="utf-8")


@app.command()
def pipeline(
    series: str = typer.Option(..., "--series"),
    start_url: str = typer.Option("", "--start-url", help="Any page of the wiki. Needed for the crawl; remembered after the first one."),
    start_from: str = typer.Option("", "--from", help="Run this step and everything after it again."),
    until: str = typer.Option("", "--until", help="Stop after this step."),
    only: list[str] = typer.Option(None, "--only", help="Run just this step (repeatable)."),
    skip: list[str] = typer.Option(None, "--skip", help="Leave this step out (repeatable)."),
    redo: bool = typer.Option(False, "--redo", help="Run every step, finished or not."),
    optional: bool = typer.Option(False, "--optional", help="Include the optional steps (embed, recall, anime-import)."),
    anime_root: str = typer.Option("", "--anime-root", help="Folder of the series' video files, for anime-import."),
    workers: int = typer.Option(8, "--workers", help="Pages or characters read at once; the server has 8 lanes."),
    in_flight: int = typer.Option(24, "--in-flight", help="Requests kept in flight, so no lane waits."),
    plan: bool = typer.Option(False, "--plan", help="Print the steps and their state; run nothing."),
) -> None:
    """Run a series end to end, or from any step, in the order that works.

    The order is section 1 of `franchise_kit/PLAYBOOK_V2.md`: the wiki's text
    (crawl to structure), survey and declare, images, read, axis, ledger, a
    first blind audit, check, the readers' packets, the final audit, then
    (asked for) embed and recall, the anime steps, status. A step that needs
    stronger readers or your reading stops the run. State is kept in
    `series/<name>/pipeline.json`, so a run picks up where the last one
    stopped. Steps that call the model need the extraction server up and
    `SCRIPTENGINE_LLM_BASE_URL` pointing at it.
    """
    from scriptengine import pipeline as pipe
    from scriptengine.ingest.crawler import load_manifest

    paths = series_paths(series)
    if not start_url:
        manifest = load_manifest(paths) if paths.manifest.exists() else {}
        titles = manifest.get("all_titles") or []
        if manifest.get("wiki") and titles:
            start_url = f"{manifest['wiki']}/wiki/{titles[0].replace(' ', '_')}"
    run = pipe.Run(paths=paths, series=series, start_url=start_url, anime_root=anime_root,
                   workers=max(1, workers), in_flight=max(1, in_flight))
    if plan:
        run.overrides = _load_overrides(paths)
        state = pipe.load_state(paths)
        # The order and the "Made in Abyss" column are section 1 of
        # franchise_kit/PLAYBOOK_V2.md; `#` is the row of that table.
        table = Table(title=f"Pipeline: {series} (the order of franchise_kit/PLAYBOOK_V2.md)")
        for column in ("#", "step", "state", "seconds", "who", "Made in Abyss", "what"):
            table.add_column(column)
        for step in pipe.steps_for(run):
            seen = state.get(step.name) or {}
            who = ("readers" if step.hands_over and step.name != "survey" else "you" if step.hands_over
                   else "model" if step.needs_model else "API, card" if step.needs_api else "")
            shown = seen.get("status") or ("on disk" if step.on_disk is not None and step.on_disk(run) else "-")
            table.add_row(str(step.playbook or ""), step.name + (" (optional)" if step.optional else ""),
                          shown, str(seen.get("seconds", "")), who, step.cost, step.what)
        console.print(table)
        console.print("[dim]A `readers` or `you` step builds what is needed, prints what to start, and stops the run;"
                      " run `pipeline` again to carry on. Optional steps need the card to themselves: ask by name.[/dim]")
        return
    try:
        state = pipe.run_pipeline(
            run, start_from=start_from, until=until, only=only or None, skip=skip or None,
            redo=redo, include_optional=optional, say=lambda line: console.print(line, markup=False),
        )
    except (ValueError, RuntimeError) as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error
    if any((entry or {}).get("status") == "failed" for entry in state.values()):
        raise typer.Exit(code=1)


@app.command("anime-import")
def anime_import(
    series: str = typer.Option(..., "--series"),
    root: str = typer.Option(..., "--root", help="Folder holding the series' video files."),
    workers: int = typer.Option(4, "--workers"),
) -> None:
    """Read subtitles and chapter marks out of local video files.

    Which file is which episode is declared in the series' overrides
    (`anime: works:`). Writes one transcript per file and rebuilds the
    dialogue store; a file no rule matches is listed, not guessed at.
    """
    from scriptengine.anime import import_videos

    paths = series_paths(series)
    folder = Path(root)
    if not folder.is_dir():
        console.print(f"[red]{folder} is not a folder.[/red]")
        raise typer.Exit(code=1)
    report = import_videos(paths, folder, _load_overrides(paths), workers=max(1, workers))
    if report.get("status") != "ok":
        console.print(f"[yellow]{series} declares no `anime: works:`; nothing imported.[/yellow]")
        return
    console.print(
        f"[green]{report['files']} files[/green], {report['hours']} hours:"
        f" {report['lines']} spoken lines, {report['signs']} signs."
    )
    for failure in report["failed"]:
        console.print(f"  [red]failed[/red] {failure['file']}: {failure['error']}")
    if report["unmatched"]:
        console.print(f"[dim]not matched by any rule ({len(report['unmatched'])}):[/dim]")
        for name in report["unmatched"]:
            console.print(f"  [dim]{name}[/dim]")


@app.command("anime-shots")
def anime_shots(
    series: str = typer.Option(..., "--series"),
    only: str = typer.Option("", "--only", help="One episode key, e.g. S1E01."),
    refresh: bool = typer.Option(False, "--refresh"),
    decoders: int = typer.Option(4, "--decoders", help="Videos decoded at once."),
) -> None:
    """Find every cut in every imported video (frame-accurate shot list)."""
    from scriptengine.anime_scenes import detect_all

    found = detect_all(series_paths(series), only=only, refresh=refresh, decoders=max(1, decoders))
    console.print(f"[green]{len(found)} videos[/green], {sum(found.values())} shots.")


@app.command("anime-sheets")
def anime_sheets(
    series: str = typer.Option(..., "--series"),
    workers: int = typer.Option(4, "--workers", help="Videos decoded at once."),
    only: str = typer.Option("", "--only"),
    refresh: bool = typer.Option(False, "--refresh"),
) -> None:
    """Lay each video's shots out on stamped frame sheets (CPU only)."""
    from scriptengine.anime_scenes import build_all_sheets

    report = build_all_sheets(series_paths(series), workers=max(1, workers), only=only, refresh=refresh)
    console.print(f"[green]{len(report['built'])} videos[/green], {sum(report['built'].values())} sheets.")
    for key, error in report["failed"].items():
        console.print(f"  [red]failed[/red] {key}: {error}")


@app.command("manga-import")
def manga_import(
    series: str = typer.Option(..., "--series"),
    root: Path = typer.Option(..., "--root", help="The folder holding the page files, any depth."),
) -> None:
    """Index a manga's page files: volume, chapter and page from each file name,
    and the wiki page of each chapter. No model."""
    import json as _json

    from scriptengine import manga

    console.print(_json.dumps(manga.import_series(series_paths(series), root)))


@app.command("manga-read")
def manga_read(
    series: str = typer.Option(..., "--series"),
    stage: str = typer.Option("read", "--stage", help=(
        "read (one call a page), zoom (one call a panel), digest (one call a chapter), flow (one call a page: "
        "panel-to-panel continuity and why) or ground (one call a page: against the wiki and the anime).")),
    effort: str = typer.Option("low", "--effort", help="none | low | medium | default (the server's own depth)."),
    only: str = typer.Option("", "--only", help="One volume, as the files name it (v03)."),
    limit: int = typer.Option(0, "--limit"),
    workers: int = typer.Option(8, "--workers"),
    build: bool = typer.Option(False, "--build", help="Only rebuild manga.db from what is read."),
    marked_only: bool = typer.Option(
        False, "--marked-only",
        help="Only pages whose panels the owner has marked (manga/owner_pages/<volume>/p<page>.json)."),
) -> None:
    """Read the manga's pages with the vision model: panels, who is in them,
    what they show, every balloon word for word. Run `--stage read`, then
    `--stage zoom`, `identify`, `digest`, `flow`, `ground`, then `--build`."""
    import json as _json

    from scriptengine import manga, manga_story

    paths = series_paths(series)
    if not build and stage in ("identify", "digest", "flow", "ground"):
        console.print(_json.dumps(manga_story.run(
            paths, stage, effort=effort, workers=workers, limit=limit, only=only, marked_only=marked_only)))
    elif not build:
        console.print(_json.dumps(manga.read_series(
            paths, stage=stage, effort=effort, workers=workers, limit=limit, only=only,
            marked_only=marked_only)))
    console.print(_json.dumps(manga.build_store(paths)))


@app.command("manga")
def manga_find(
    series: str = typer.Option(..., "--series"),
    query: str = typer.Argument(..., help="Words to look for in panels and dialogue."),
    limit: int = typer.Option(10, "--limit"),
) -> None:
    """Find panels and lines of the manga, each with its volume, chapter and page."""
    from scriptengine import manga

    for row in manga.find(series_paths(series), query, limit=limit):
        console.print(f"  {row['volume']} ch.{row['chapter']} p.{row['page']} [{row['kind']} {row['ref']}] {row['text'][:160]}")


@app.command("anime-check")
def anime_check_command(
    series: str = typer.Option(..., "--series"),
    look: int = typer.Option(
        0, "--look",
        help="2: look again at every flagged shot (full-size frames, its neighbours, default depth). "
             "3: a third look, alone, for shots whose second look differs from the first. "
             "Leave out to only run the checks."),
    reconcile: bool = typer.Option(
        False, "--reconcile",
        help="Write the corrections the looks on disk add up to; `anime-build` then reads them."),
    out: Path = typer.Option(None, "--out", help="Write the flags and the worklist here (JSON)."),
    workers: int = typer.Option(8, "--workers"),
    limit: int = typer.Option(0, "--limit", help="With --look: stop after this many shots."),
    effort: str = typer.Option("", "--effort", help="With --look or --speakers: none | low | medium; leave out for the server's own depth."),
    speakers: bool = typer.Option(
        False, "--speakers",
        help="Read who speaks every subtitle line from the words and the wiki alone: a second witness beside the frames."),
    unsettled: bool = typer.Option(
        False, "--unsettled",
        help="With --look: also look at every shot holding a line whose speaker no two witnesses agree on."),
) -> None:
    """Check the anime store without a model, and look again at what it flags.

    The checks read `anime.db` against itself and against the wiki: a speaker
    no shot of the scene shows, a line that calls out its own speaker, a
    character the wiki never mentions for the instalment, a subtitle label
    stored as a speaker, a shot with no description. Flagged shots are the
    worklist for `--look 2`, then `--look 3`, then `--reconcile`.
    """
    import json as _json

    from scriptengine import anime_check

    paths = series_paths(series)
    if reconcile:
        console.print(_json.dumps(anime_check.reconcile(paths)))
        console.print(_json.dumps(anime_check.speaker_state(paths)["counts"]))
        return
    if speakers:
        console.print(_json.dumps(anime_check.read_speakers(paths, workers=workers, effort=effort or "low", limit=limit)))
        console.print(_json.dumps(anime_check.speaker_state(paths)["counts"]))
        return
    result = anime_check.check(paths)
    console.print(
        f"{result['shots']} shots, {len(result['flags'])} flags ({result['settled']} answered by two later looks),"
        f" {len(result['worklist'])} shots to look at again")
    for reason, count in result["by_reason"].items():
        console.print(f"  {count:>6}  {reason}")
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(_json.dumps(result, ensure_ascii=False), encoding="utf-8")
    if look in (2, 3):
        worklist = list(result["worklist"])
        if unsettled:
            # A line is settled when two witnesses name the same speaker; a
            # shot is looked at while one of its lines is not.
            state = anime_check.speaker_state(paths)
            console.print(_json.dumps(state["counts"]))
            worklist += [item for item in state["worklist"] if item["look"] == look]
        console.print(_json.dumps(anime_check.look_again(
            paths, worklist, look=look, workers=workers, limit=limit, effort=effort, force=unsettled)))


@app.command("anime-scenes")
def anime_scenes(
    series: str = typer.Option(..., "--series"),
    workers: int = typer.Option(8, "--workers"),
    limit: int = typer.Option(0, "--limit"),
    only: str = typer.Option("", "--only", help="One episode key, e.g. S1E01."),
    refresh: bool = typer.Option(False, "--refresh"),
) -> None:
    """Describe every shot with the vision model: framing, place, who is there, what happens, who speaks."""
    from scriptengine.anime_scenes import describe_series

    report = describe_series(
        series_paths(series), workers=max(1, workers), limit=limit, only=only, refresh=refresh
    )
    console.print(
        f"[green]{report['sheets']} sheets[/green]: {report['shots']} shots described"
        f" ({report['credit_shots']} credits), {report['shots_missing']} shots the model skipped,"
        f" {report['speakers']} lines given a speaker;"
        f" {report['cached']} sheets already done, {report['failed']} failed."
    )
    if not limit:
        from scriptengine.anime_scenes import fill_missing

        filled = fill_missing(series_paths(series), workers=max(1, workers), only=only)
        if filled["sheets"]:
            console.print(
                f"[green]second ask[/green]: {filled['shots_filled']} of {filled['shots_asked']} skipped shots"
                f" described on {filled['sheets']} sheets ({filled['failed']} requests failed)."
            )


@app.command("anime-group")
def anime_group(
    series: str = typer.Option(..., "--series"),
    workers: int = typer.Option(4, "--workers", help="Episodes grouped at once."),
    only: str = typer.Option("", "--only"),
    refresh: bool = typer.Option(False, "--refresh"),
    empty: bool = typer.Option(False, "--empty", help="Ask again only for stored scenes that have no summary; the others stay as they are."),
) -> None:
    """Group each episode's described shots into scenes that start and end on a cut."""
    from scriptengine.anime_scenes import fill_empty_scenes, group_series

    if empty:
        console.print(json.dumps(fill_empty_scenes(series_paths(series), only=only)))
        return
    found = group_series(series_paths(series), workers=max(1, workers), only=only, refresh=refresh)
    console.print(f"[green]{len(found)} videos[/green], {sum(found.values())} scenes.")


@app.command("anime-build")
def anime_build(series: str = typer.Option(..., "--series")) -> None:
    """Rebuild `anime.db`: every shot, scene and subtitle line with its exact times."""
    from scriptengine.anime_scenes import build_store

    counts = build_store(series_paths(series))
    console.print(
        f"[green]{counts['videos']} videos[/green]: {counts['shots']} shots"
        f" ({counts['described']} described), {counts['scenes']} scenes,"
        f" {counts['lines']} lines ({counts['lines_with_speaker']} with a speaker)."
    )


@app.command("footage")
def footage(
    query: str = typer.Argument(..., help="What to look for: a place, a person, something said or done."),
    series: str = typer.Option(..., "--series"),
    episode: str = typer.Option("", "--episode", help="Only this video, e.g. S1E01."),
    kind: str = typer.Option("", "--kind", help="scene | shot | line"),
    limit: int = typer.Option(8, "--limit"),
) -> None:
    """Find footage: scenes, shots and spoken lines, each with file, time and frame range."""
    from scriptengine.anime_scenes import _clock, find

    for hit in find(series_paths(series), query, episode, kind, limit):
        where = f"{hit['episode']}  {_clock(hit['t0'])}-{_clock(hit['t1'])}"
        if hit["kind"] == "scene":
            console.print(f"[bold]scene {hit['scene']}[/bold]  {where}  frames {hit['f0']}-{hit['f1']}  shots {hit['s0']}-{hit['s1']}")
            console.print(f"  {hit['title']} [dim]({hit['location']})[/dim]\n  {hit['summary']}")
        elif hit["kind"] == "shot":
            console.print(f"[bold]shot {hit['shot']}[/bold]  {where}  frames {hit['f0']}-{hit['f1']}  [dim]{hit['framing'] or ''}[/dim]")
            console.print(f"  {hit['action']} [dim]({hit['location']})[/dim]")
        else:
            console.print(f"[bold]line[/bold]  {where}  shot {hit['shot']}  [dim]{hit['speaker'] or '?'}[/dim]: {hit['text']}")


@app.command("meaning-extract")
def meaning_extract(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many requests."),
    refresh: bool = typer.Option(False, "--refresh", help="Re-read lines that already carry a current row."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Count what would be read, call no model."),
    workers: int = typer.Option(8, "--workers", help="Requests in flight at once."),
    declared_names: bool = typer.Option(
        False, "--declared-names",
        help="Also re-read the lines that spell a word of the series' `name_aliases` (declared after the read)."),
) -> None:
    """Classify every sentence: event, standing state, trait or trivia, and who it is about.

    The events pass writes a row for the nine things it knows how to say
    happened. This writes one for every sentence it reads, so the store can
    say of any line what kind of statement it is. Class from a closed set,
    participants only from names the page already has, chapter from the
    citation that covers the sentence. Read back with `meaning`.
    """
    import logging

    from scriptengine.ingest import meaning as meaning_pass
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)
    if dry_run:
        with FactStore(paths.facts_db) as store:
            _, scope = meaning_pass.plan(store)
        console.print(
            f"[dim]{scope['requests']} requests over {scope['sentences']} sentences"
            f" in {scope['sections']} sections of {scope['pages']} pages"
            f" (prompt {meaning_pass.PROMPT_VERSION}).[/dim]"
        )
        console.print(f"[dim]of which {scope['lead_sentences']} sentences are page leads.[/dim]")
        return
    try:
        respell = None
        if declared_names:
            from scriptengine.config import load_overrides

            # Only the words that are not already the page's title: "Kabura" for Kabura Honda, not "Kabura Honda".
            respell = [str(word) for page, words in (load_overrides(paths).get("name_aliases") or {}).items()
                       for word in words or [] if str(word).lower() != str(page).lower()]
            console.print(f"[dim]re-reading the lines that spell any of {len(respell)} declared names[/dim]")
        report = meaning_pass.extract_series(
            paths, limit=limit or None, refresh=refresh, workers=max(1, workers), respell=respell
        )
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error
    table = Table(title=f"Meaning extracted: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in (
        "requests", "cached_requests", "failed_requests", "rows", "classified",
        "unclassified", "participants", "dropped_off_list",
        "dropped_not_in_window", "unresolved_kept", "respelled",
    ):
        table.add_row(key, str(report[key]))
    for label, count in sorted(report["by_class"].items()):
        table.add_row(f"class: {label}", str(count))
    console.print(table)
    # The class a section or a page type is declared to hold is set here,
    # before the claims pass reads which lines are events. On Made in Abyss
    # the declarations came last: the model had called a hundred quote, lyric
    # and caption lines events, the claims pass wrote 138 rows for them, the
    # check read those rows 171 times, and readers ruled on 50 of the lines
    # to put them back. Only whole sections and pages: each is a request of
    # its own, so no other line's request changes. A line declared by how it
    # opens sits inside a lead and waits for `ledger-apply`.
    from scriptengine import ledger

    declared = ledger.apply_declared_classes(paths, openings=False)
    if declared:
        console.print(f"[dim]{declared} lines took the class their section or page type is declared to hold (`line_classes`), before the claims pass.[/dim]")


@app.command("ledger-apply")
def ledger_apply(series: str = typer.Option(..., "--series")) -> None:
    """Apply the readers' verdicts in `series/<name>/ledger.jsonl` to the store.

    Keep, remove, correct or add, each found again by what the row says and
    where, so the fixes survive a re-extraction. No model. Run it after any
    pass that rewrites events, relations or abilities.
    """
    from scriptengine import ledger

    paths = series_paths(series)
    report = ledger.apply(paths)
    declared = ledger.apply_declared_classes(paths)
    if declared:
        console.print(f"[dim]{declared} lines took the class their section is declared to hold (`line_classes`).[/dim]")
    table = Table(title=f"Ledger applied: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in ("entries", "kept", "removed", "corrected", "merged", "added", "already", "not_found"):
        table.add_row(key, str(report[key]))
    table.add_row("refused by a guard", str(len(report["refused"])))
    console.print(table)
    for entry in report["refused"][:20]:
        console.print(f"[yellow]refused[/yellow] {entry.get('refused')}: {json.dumps({k: v for k, v in entry.items() if k != 'refused'}, ensure_ascii=False)[:200]}", markup=True, highlight=False)
    for entry in report["missing_rows"][:20]:
        console.print(f"[yellow]no such row now[/yellow] {json.dumps(entry, ensure_ascii=False)[:200]}", markup=True, highlight=False)
    if report["refused"] or report["missing_rows"]:
        raise typer.Exit(code=2)


@app.command("read-check")
def read_check(
    series: str = typer.Option(..., "--series"),
    layer: str = typer.Option(..., "--layer", help="claims | meaning | events | relations."),
    stance: str = typer.Option(
        "", "--stance",
        help="K (find the words that state the row), R (find a reason it is wrong), "
             "or J (rule on rows the two split on). Leave out with --report."),
    report: bool = typer.Option(False, "--report", help="Say what the stored readings add up to; call no model."),
    out: Path = typer.Option(None, "--out", help="With --report: write every row that is not confirmed here (JSON lines)."),
    limit: int = typer.Option(0, "--limit", help="Stop after this many requests."),
    workers: int = typer.Option(8, "--workers", help="Requests in flight at once."),
    facts: Path = typer.Option(None, "--facts", help="Read (and store readings in) this copy of the store."),
    only: Path = typer.Option(None, "--only", help="A file of row keys (JSON lines); read only those."),
    batch: int = typer.Option(0, "--batch", help="Rows a request carries; smaller for rows a first pass left unread."),
    effort: str = typer.Option(
        "", "--effort",
        help="none | low | medium: a cheaper reading, for a first screen. Leave out for the server's own depth."),
    needs: str = typer.Option(
        "", "--needs",
        help='Read only rows by what the other reading said: "K!=keep" (rows K wants changed), "K=keep" (rows K kept).'),
    to_ledger: Path = typer.Option(
        None, "--to-ledger",
        help="With --report (claims or meaning): write the settled changes here as ledger lines. "
             "Append them to the series' ledger.jsonl and run `ledger-apply`."),
    with_removals: bool = typer.Option(
        False, "--with-removals",
        help="With --to-ledger: also write the rows both readings would remove. Read them first."),
) -> None:
    """Read stored rows again against their whole section, at the model's full depth.

    Each row gets two readings with opposed tasks, K and R; rows they split
    on get a third, J, that sees both arguments. Nothing in the store's own
    tables is changed: the readings are kept in `readings` and `--report`
    says what they add up to.
    """
    import json as _json
    import logging

    from scriptengine.ingest import reader
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    target = facts or paths.facts_db
    if not Path(target).exists():
        console.print(f"[red]No store at {target}.[/red]")
        raise typer.Exit(code=1)
    if report:
        with FactStore(target) as store:
            result = reader.settle(store, layer)
        total = sum(result["counts"].values())
        for name, count in sorted(result["counts"].items(), key=lambda item: -item[1]):
            console.print(f"  {name:<10} {count:>6}  ({count / max(1, total):.1%})")
        if out:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(
                "".join(_json.dumps(row, ensure_ascii=False) + "\n" for row in result["rows"]),
                encoding="utf-8",
            )
            console.print(f"[dim]{len(result['rows'])} rows not confirmed -> {out}[/dim]")
        if to_ledger:
            from datetime import date as _date

            with FactStore(target) as store:
                lines = reader.ledger_entries(store, layer, _date.today().isoformat(), removals=with_removals)
            to_ledger.parent.mkdir(parents=True, exist_ok=True)
            to_ledger.write_text(
                "".join(_json.dumps(line, ensure_ascii=False) + "\n" for line in lines), encoding="utf-8",
            )
            console.print(f"[dim]{len(lines)} ledger lines -> {to_ledger}[/dim]")
        return
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    keys = None
    if only:
        keys = {
            _json.dumps(_json.loads(line), ensure_ascii=False)
            for line in only.read_text(encoding="utf-8").splitlines() if line.strip()
        }
    try:
        done = reader.read_series(
            paths, layer, stance, limit=limit or None, workers=workers, facts_db=facts, only=keys,
            batch=batch, effort=effort, needs=needs,
        )
    except (LLMUnavailable, ValueError) as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error
    console.print(_json.dumps(done, ensure_ascii=False))


@app.command("line-kinds")
def line_kinds_command(
    series: str = typer.Option(..., "--series"),
    build: bool = typer.Option(False, "--build", help="Store the tags in the line_kinds table (otherwise count only, writing nothing)."),
) -> None:
    """What kind of hard end each in-scope line holds (groups, possessives, family words, pointing words...), by code.

    The kinds decide which rule files of franchise_kit/resolve/ a reading gets
    (`claims-extract --by-kind`, `resolve`). No model is called.
    """
    import json as _json

    from scriptengine.ingest import line_kinds
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)
    with FactStore(paths.facts_db) as store:
        console.print(_json.dumps(line_kinds.build(store) if build else line_kinds.count(store)))


@app.command("resolve")
def resolve_command(
    series: str = typer.Option(..., "--series"),
    effort: str = typer.Option("low", "--effort", help="none | low | medium; empty for the server's own depth."),
    workers: int = typer.Option(8, "--workers"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many ends."),
    count: bool = typer.Option(False, "--count", help="Count the ends to settle, by kind, and call no model."),
    to_ledger: Path = typer.Option(None, "--to-ledger", help="Write the answers here as ledger lines, for a person to read before ledger-apply."),
) -> None:
    """Who or what a claim end the line does not name stands for ("they", "the team", "her arm"), one end at a time.

    Qwen gets the passage, the other pages' tellings of the same chapter, the
    rule file of that kind of end (franchise_kit/resolve/) and lookups of its
    own over the wiki and the anime store. Answers go to `readings`; with
    `--to-ledger` they are written as proposals. Nothing changes a claim here.
    """
    import json as _json
    from collections import Counter as _Counter
    from datetime import date as _date

    from scriptengine.ingest import line_kinds, resolve
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)
    if count:
        from scriptengine.ingest import scene as _scene
        with FactStore(paths.facts_db) as store:
            found = resolve.candidates(store)
            context = resolve.Context(store, _load_overrides(paths))
            cards = [context.card(c) for c in found]
            card = _scene.coverage(context.scenes, cards)
        console.print(_json.dumps({"ends": len(found), "by_kind": dict(_Counter(line_kinds.end_kind(c.words) for c in found)),
                                   "scene card": card}))
        return
    if to_ledger:
        with FactStore(paths.facts_db) as store:
            entries, left = resolve.ledger_entries(store, _date.today().isoformat())
        # Group ends go to a file of their own: on a fresh Made in Abyss sample they matched two blind readers about
        # 42% of the time (the readers agree on 67%) and crowd words ("the villagers") were listed where readers
        # keep them (resolve v3, 2026-11-25). They are not to be applied with the rest.
        # ... and so does any answer that names several ("her friends" as Reg, Faputa and Meinya): the same member
        # lists, under another kind of words (MIA full run, 2026-11-25).
        apart = lambda e: e.get("kind") in resolve.GROUP_KINDS or int(e.get("names") or 1) > 1  # noqa: E731
        groups = [e for e in entries if apart(e)]
        rest = [e for e in entries if not apart(e)]
        group_file = to_ledger.with_name(to_ledger.stem + ".groups" + to_ledger.suffix)
        to_ledger.parent.mkdir(parents=True, exist_ok=True)
        to_ledger.write_text("".join(_json.dumps(line, ensure_ascii=False) + "\n" for line in rest), encoding="utf-8")
        group_file.write_text("".join(_json.dumps(line, ensure_ascii=False) + "\n" for line in groups), encoding="utf-8")
        console.print(f"{len(rest)} ledger lines to {to_ledger}; {len(groups)} group lines apart in {group_file}; left: {_json.dumps(left)}")
        return
    try:
        console.print(_json.dumps(resolve.ask(paths, effort=effort, workers=workers, limit=limit)))
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error


@app.command("pronouns")
def pronouns_command(
    series: str = typer.Option(..., "--series"),
    reading: str = typer.Option("", "--reading", help="A or B: ask every claim with a pointing word on one side. Run both, at two depths."),
    effort: str = typer.Option("", "--effort", help="none | low | medium; leave out for the server's own depth."),
    workers: int = typer.Option(8, "--workers"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many requests."),
    to_ledger: Path = typer.Option(None, "--to-ledger", help="Write what both readings agree on here as ledger lines."),
) -> None:
    """Who a claim's "they", "it" or "him" is, asked twice and taken only where both agree.

    `--reading A --effort none`, then `--reading B --effort low`, then
    `--to-ledger`: read a sample of the file, append it to the series'
    ledger.jsonl and run `ledger-apply`. An answer counts when both readings
    name the same wiki entities and the passage writes them at or before the
    line. Rows left as they are stay true; they are only not linked to the
    one the word points at.
    """
    import json as _json
    from datetime import date as _date

    from scriptengine.ingest import pronouns
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    if reading:
        try:
            console.print(_json.dumps(pronouns.ask(paths, reading, effort=effort, workers=workers, limit=limit)))
        except LLMUnavailable as error:
            console.print(f"[red]{error}[/red]")
            raise typer.Exit(code=1) from error
        return
    with FactStore(paths.facts_db) as store:
        entries, left = pronouns.ledger_entries(store, _date.today().isoformat())
    console.print(f"{len(entries)} ledger lines; left as they are: {_json.dumps(left)}")
    if to_ledger:
        to_ledger.parent.mkdir(parents=True, exist_ok=True)
        to_ledger.write_text("".join(_json.dumps(line, ensure_ascii=False) + "\n" for line in entries), encoding="utf-8")


@app.command("flashback")
def flashback_command(
    series: str = typer.Option(..., "--series"),
    build: bool = typer.Option(False, "--build", help="Rebuild the table from the sections and their citations."),
    out: Path = typer.Option(None, "--out", help="Write the lines found by a word and not yet ruled on here, to read."),
) -> None:
    """Lines told later than they happened: when each is told, and what it comes before.

    Read from the wiki's own layout (`chronology_sections` in overrides.yaml:
    a History subsection that cites later chapters than the ones after it)
    and from headings that name backstory. Lines that only say "flashback" or
    "years ago" are candidates until ruled on in the ledger
    (`{"layer": "flashback", "page", "line", "verdict": "keep" | "remove"}`).
    No model. Run `--build`, then `ledger-apply`.
    """
    import json as _json

    from scriptengine.config import load_overrides
    from scriptengine.index.chunker import split_sentences
    from scriptengine.ingest import flashback
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    with FactStore(paths.facts_db) as store:
        if build:
            console.print(_json.dumps(flashback.build(store, load_overrides(paths))))
        console.print(_json.dumps(flashback.coverage(store)))
        if out:
            rows = []
            for row in store.connection.execute(
                "SELECT f.doc_title, s.breadcrumb, s.text, m.sentence_ordinal FROM flashbacks f"
                " JOIN meaning m ON m.doc_title = f.doc_title AND m.content_hash = f.content_hash"
                " AND m.section_id = f.section_id JOIN sections s ON s.id = f.section_id"
                " WHERE f.basis = 'words' AND f.checked IS NULL ORDER BY f.doc_title, f.section_id, m.sentence_ordinal"
            ):
                sentences = list(split_sentences(row["text"] or ""))
                if row["sentence_ordinal"] < len(sentences):
                    rows.append({"layer": "flashback", "page": row["doc_title"], "section": row["breadcrumb"],
                                 "line": sentences[row["sentence_ordinal"]], "verdict": "?"})
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("".join(_json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            console.print(f"[dim]{len(rows)} lines to rule on -> {out}[/dim]")


@app.command("states")
def states_command(
    series: str = typer.Option(..., "--series"),
    name: str = typer.Argument("", help="An entity: print its changes in story order."),
    build: bool = typer.Option(False, "--build", help="Rebuild the table from reviewed events and from claims."),
    settle: bool = typer.Option(False, "--settle", help="Apply the stored `read-check --layer states` readings."),
    unchecked: bool = typer.Option(False, "--unchecked", help="With a name: also show rows no reading has confirmed."),
) -> None:
    """The state timeline: who died, became what, came to hold what, joined or left whom, entered or left where.

    No model. `--build` derives the rows; the ones taken from claims enter
    unchecked and are read by `read-check --layer states --stance K`, then R,
    then J; `--settle` keeps what the readings confirm. Only checked rows
    are shown and served.
    """
    import json as _json

    from scriptengine.ingest import states
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    with FactStore(paths.facts_db) as store:
        if build:
            console.print(_json.dumps(states.build(store)))
        if settle:
            console.print(_json.dumps(states.settle(store)))
        if name:
            rows = states.timeline(store, name, checked_only=not unchecked)
            for row in rows:
                when = f"ch. {row['chapter']}" if row["chapter"] else (
                    f"#{row['arc_index']}" if row["arc_index"] is not None else "unplaced")
                what = row["change"] if row["dimension"] == "life" else f"{row['change']} {row['value']}"
                mark = "" if row["checked"] else "  [unchecked]"
                if "told_arc" in row:
                    # Told in a flashback: listed where it happened.
                    bound = f"before #{row['happened_before']}" if row.get("happened_before") is not None else "earlier"
                    when = f"{bound}, told {when}"
                pages = row.get("told_on") or [row["doc_title"]]
                told = pages[0] if len(pages) == 1 else f"{pages[0]} and {len(pages) - 1} more"
                console.print(f"  {when:<24} {row['dimension']:<8} {what}  ({told}){mark}")
            if not rows:
                console.print("[dim]No rows.[/dim]")
        if not (build or settle or name):
            console.print(_json.dumps(states.coverage(store)))


@app.command("claims-extract")
def claims_extract(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many requests."),
    refresh: bool = typer.Option(False, "--refresh", help="Re-read lines that already carry a current row."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Count what would be read, call no model."),
    workers: int = typer.Option(8, "--workers", help="Requests in flight at once."),
    fill_empty: bool = typer.Option(
        False, "--fill-empty",
        help="Only the lines still without a claim, each read with its whole section before it, at default depth."),
    fill_clauses: bool = typer.Option(
        False, "--fill-clauses",
        help="No model: a claim with no object takes the clause its line goes on with (\"points out | that ...\")."),
    by_kind: bool = typer.Option(
        False, "--by-kind",
        help="Give each request the notes of franchise_kit/resolve/ for the kinds of hard end its lines carry (groups, possessives, pointing words...). Opt-in: on Made in Abyss it tripled the predicate drops (2026-11-25). Not used by --fill-empty."),
) -> None:
    """Say what happens in every event line: subject, the line's own predicate, object.

    The events pass stores the twelve things it has a verb for. This stores
    everything else a line says happened, in the line's own words, for every
    line `meaning-extract` classed as an event. Run it after that pass. Read
    back with `claims`.
    """
    import logging

    from scriptengine.ingest import claims as claims_pass
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)
    if fill_clauses:
        import json as _json_rule

        from scriptengine.ingest import claims as claims_rule

        console.print(_json_rule.dumps(claims_rule.fill_clauses(series_paths(series))))
        return
    if fill_empty:
        import json as _json

        console.print(_json.dumps(claims_pass.fill_empty(paths, workers=workers)))
        return
    if dry_run:
        with FactStore(paths.facts_db) as store:
            _, scope = claims_pass.plan(store)
        console.print(
            f"[dim]{scope['requests']} requests over {scope['event_lines']} event lines"
            f" (prompt {claims_pass.PROMPT_VERSION}).[/dim]"
        )
        return
    try:
        report = claims_pass.extract_series(paths, limit=limit or None, refresh=refresh, workers=max(1, workers), by_kind=by_kind)
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error
    table = Table(title=f"Claims extracted: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in (
        "requests", "cached_requests", "failed_requests", "lines", "lines_with_claims",
        "lines_none_said", "lines_emptied", "lines_unanswered", "claims", "ends_resolved",
        "ends_in_words", "ends_linked_in_words", "objects_left_out",
        "dropped_predicate_not_in_line", "dropped_end_not_in_passage",
        "second_reading_requests", "second_reading_recovered",
    ):
        table.add_row(key, str(report.get(key, 0)))
    console.print(table)


@app.command("claims")
def claims_lookup(
    name: str = typer.Argument(..., help="A character, creature, place or thing the wiki has a page for."),
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(40, "--limit"),
) -> None:
    """Everything stored as happening to or by one entity, in story order."""
    from scriptengine.ingest import claims as claims_pass
    from scriptengine.stores.facts import FactStore

    with FactStore(series_paths(series).facts_db) as store:
        rows = claims_pass.of_entity(store, name, limit=limit)
    if not rows:
        console.print(f"[yellow]Nothing stored for {name!r}.[/yellow]")
        return
    for row in rows:
        when = f"ch {row['arc_index']}" if row["arc_index"] is not None else "unplaced"
        thing = f" | {row['object_name']}" if row["object_name"] else ""
        console.print(f"[dim]{when:>9}[/dim]  {row['subject_name']} | {row['predicate']}{thing}  [dim]({row['doc_title']})[/dim]", markup=True, highlight=False)


@app.command("meaning")
def meaning_lookup(
    line: str = typer.Argument(..., help="A line of the wiki's prose, or close to one."),
    series: str = typer.Option(..., "--series"),
    page: str = typer.Option("", "--page", help="Only look on this page."),
    limit: int = typer.Option(5, "--limit"),
) -> None:
    """What a line is: its class, who it is about, the chapter that cites it."""
    from scriptengine.retrieve import meaning as meaning_door
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    with FactStore(paths.facts_db) as store:
        store.ensure_meaning()
        found = meaning_door.lookup(store, line, page or None, limit)
    if not found:
        console.print("[yellow]No stored line matches.[/yellow]")
        return
    for row in found:
        who = ", ".join(
            p["name"] + (" (unresolved)" if p.get("unresolved") else "")
            for p in row["participants"]
        ) or "-"
        console.print(
            f"[bold]{row['class'] or 'unclassified'}[/bold]"
            f"  [dim]{row['page']} / {row['section']}"
            f"{'  Chapter ' + row['chapter'] if row['chapter'] else ''}"
            f"  match {row['match']}[/dim]"
        )
        console.print(f"  {row['line']}")
        console.print(f"  [dim]about:[/dim] {who}")


@app.command("comprehension-gate")
def comprehension_gate(
    series: str = typer.Option(..., "--series"),
    only_problems: bool = typer.Option(
        False,
        "--only-problems",
        help="Show only the disagreements flagged as a modelling problem.",
    ),
    limit: int = typer.Option(
        0, "--limit", help="Show at most this many disagreements (0 = all)."
    ),
    triage: bool = typer.Option(
        False,
        "--triage",
        help="Print the unplaced-event ledger: every row the axis cannot place, "
        "with the reason (R4 -- an unplaced event is legal only with a recorded reason).",
    ),
) -> None:
    """The comprehension gate: three mechanical checks, nothing to grade.

    1. arc placement -- a temporal event's page must sit on the time axis; a
       dangling one is recorded as a standing state (reported as a count).
    2. cross-page agreement -- the same event, stated on several pages by
       editors who did not write each other's pages, must carry one arc
       placement. Every disagreement is printed in full, not a summary count.
    3. coverage split -- the share of narrative beats carrying a surviving row,
       temporal versus atemporal.
    """
    from scriptengine.ingest import gate
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    with FactStore(paths.facts_db) as store:
        check3 = gate.enforce_arc_placement(store)
        agreement = gate.cross_page_agreement(store)
        coverage = gate.coverage_split(store)

        console.print("[bold]Comprehension gate[/bold]")
        console.print(
            f"  [dim]arc placement:[/dim] {check3['unplaced']} eventive row(s) the axis"
            " cannot place are recorded as standing states; the temporal set is"
            f" {check3['temporal_after']:,} (was {check3['temporal_before']:,} before"
            " this alignment)."
        )

        s = agreement["stats"]
        console.print(
            f"  [dim]cross-page:[/dim] {s['groups']} (verb, participant-pair) groups;"
            f" {s['multi_page_groups']} from 2+ pages; {s['agreeing']} agree on one arc;"
            f" [bold]{s['disagreeing']} disagree.[/bold]"
        )

        disagreements = agreement["disagreements"]
        if only_problems:
            disagreements = [d for d in disagreements if d["modeling_problem"]]
        if limit:
            disagreements = disagreements[:limit]
        for d in disagreements:
            flag = "  [red][modelling problem][/red]" if d["modeling_problem"] else ""
            console.print(
                f"\n  [bold]{d['verb']}[/bold] "
                f"{' '.join(d['participants'])}{flag}"
                f"[dim]  (span {d['arc_span']}, majority {d['majority_share']:.0%})[/dim]"
            )
            for row in d["rows"]:
                arc = row["arc"] or "[unplaced]"
                when = f"t={row['time_rank']:g}" if row["temporal"] else "state"
                console.print(
                    f"     [dim]{row['arc_key']:32} {arc:26} {when:9}[/dim] "
                    f"{row['direction']}"
                )
                console.print(f"     [dim]       quote: {row['quote']!r}[/dim]")

        c = coverage
        console.print(
            f"\n  [dim]coverage:[/dim] {c['beats']} narrative beats;"
            f" {c['any']:.1%} carry a surviving row"
            f" ({c['temporal']:.1%} temporal, {c['atemporal']:.1%} atemporal)."
        )

        if triage:
            from collections import Counter
            from scriptengine.ingest import timeaxis as t_axis

            ledger = t_axis.triage_unplaced(store)
            by_reason = Counter(entry["reason"] for entry in ledger)
            console.print(f"\n[bold]Unplaced-event ledger ({len(ledger)})[/bold]")
            for reason, count in sorted(by_reason.items(), key=lambda kv: -kv[1]):
                console.print(f"  [dim]{reason:28}[/dim] {count}")
            for entry in ledger:
                detail = f"  [dim]({entry['detail']})[/dim]" if entry["detail"] else ""
                console.print(
                    f"  [dim]{entry['page']} / {entry['section']}[/dim] "
                    f"{entry['subject']} [bold]{entry['verb']}[/bold] {entry['object']}"
                    f" — [yellow]{entry['reason']}[/yellow]{detail}"
                )


@app.command("continuity")
def continuity(
    series: str = typer.Option(..., "--series"),
    subject: str = typer.Option("", "--subject", help="Knowledge-frontier subject."),
    upto: int = typer.Option(
        -1, "--upto", help="Frontier: show events the subject took part in at or before this arc index."
    ),
    show_triage: bool = typer.Option(
        False, "--triage", help="Print the cross-arc triage (classes + gap histogram)."
    ),
    run_gold: bool = typer.Option(
        True, "--gold/--no-gold", help="Run the frozen continuity gold set (default)."
    ),
    limit: int = typer.Option(0, "--limit", help="Show at most N rows (0 = all)."),
) -> None:
    """The continuity-check scaffold: the D6-consumer, validation layer.

    A gap is a flag, not a verdict: it names a beat that references an event
    out of order -- three arcs early, or a filing two arcs off the wiki's own
    cross-page majority -- and leaves the flashback/recap call to the writer.
    Model-free. Design record: reports/comprehension/COUNCIL_continuity-check.md.
    """
    import json
    import pathlib

    from scriptengine.ingest import continuity as continuity_mod
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    with FactStore(paths.facts_db) as store:
        if subject:
            if upto < 0:
                console.print("[red]--subject needs --upto N.[/red]")
                raise typer.Exit(code=1)
            frontier = continuity_mod.knowledge_frontier(store, subject, upto)
            console.print(f"[bold]Knowledge frontier: {subject}, at or before arc {upto}[/bold]")
            console.print(
                f"  [dim]{len(frontier)} event(s) the subject took part in on or before that arc.[/dim]"
            )
            for row in (frontier[:limit] if limit else frontier):
                console.print(
                    f"  [dim]arc {row['arc_index']}[/dim] {row['subject_name']} "
                    f"[bold]{row['verb']}[/bold] {row['object_name']}"
                )

        if show_triage:
            triage = continuity_mod.triage_filings(store)
            classes = triage["classes"]
            console.print("\n[bold]Cross-arc triage[/bold]")
            console.print(
                f"  [dim]{triage['total']} filings:[/dim] {classes['adjacent']} adjacent"
                f" (boundary straddle), {classes['state_verb']} state-verb (coarse keying),"
                f" [bold]{classes['interaction_verb']} interaction-verb.[/bold]"
            )
            console.print(
                f"  [dim]anachronism core (gap>=2): {triage['anachronism_core']}"
                f" ([bold]{len(triage['premature'])} premature[/bold] + "
                f"{len(triage['delayed'])} delayed); "
                f"the 'what-X-knew' subset is the {len(triage['premature'])} premature.[/dim]"
            )
            console.print(f"  [dim]span histogram:[/dim] {triage['span_histogram']}")

        if run_gold:
            gold_path = pathlib.Path(__file__).with_name("eval") / "gold_continuity.json"
            gold = json.loads(gold_path.read_text(encoding="utf-8"))
            result = continuity_mod.run_gold(store, gold["cases"])
            console.print("\n[bold]Continuity gold set[/bold]")
            console.print(
                f"  [dim]{result['held']}/{result['total']} frozen cases still hold against the"
                f" live store ({result['broken']} broken).[/dim]"
            )
            for row in (result["cases"][:limit] if limit else result["cases"]):
                mark = "[green]ok[/green]" if row["held"] else "[red]BROKEN[/red]"
                console.print(
                    f"  {mark} [bold]{row['verb']}[/bold] {' '.join(row['participants'])}"
                    f" [dim]({row['direction']}; expected arc {row['expected_actual']})[/dim]"
                )


@app.command()
def link(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Read only the first N pages."),
) -> None:
    """Write the ownership a wiki states in prose rather than in a field.

    `owned_by` walks `user`/`owner` infobox edges. Bleach puts no such field on
    a technique page and says it in the first line instead -- "is a technique of
    Rukia Kuchiki's Zanpakutō, Sode no Shirayuki". 196 of its 488 technique
    pages name their owner that way and belonged to nobody.

    Rule-based, not a model: the sentence is formulaic. Run after `index`, which
    rebuilds the graph.
    """
    import logging

    from scriptengine.ingest.ownership import derive

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    report = derive(paths, limit)
    table = Table(title=f"Stated ownership: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in ("considered", "stated", "written", "unknown_owner"):
        table.add_row(key, str(report[key]))
    console.print(table)


@app.command()
def category_relations(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(
        0, "--limit", help="Consider at most N matching category rows."
    ),
    audit_sample: int = typer.Option(
        200,
        "--audit",
        help="Sample N category edges against the infobox field they can contradict (0 = derive only).",
    ),
) -> None:
    """Write the relations a wiki files as categories. (L5, plan §C2)

    The `category_relations:` override grammar declares, per series, which
    category names state a relation and what it states: `X/Members` files
    `member_of X`, `Stan Lee/Creator` files `created_by Stan Lee`,
    `2009 Character Debuts` files `debuted_year 2009`. Targets resolve
    against the store's nodes and aliases (exact = 1.0, alias = 0.9,
    unresolved = skipped, never invented), and each edge is written under
    provenance `category:<name>` so what the wiki filed stays
    distinguishable from what a field declared.

    Idempotent: one edge per (subject, relation, target), so a second run
    is a counting no-op. Rule-based, not a model. Run after `index`, which
    rebuilds the graph. The `--audit` gate samples the edges against the
    infobox field the rule declares in `contradicts:`; an edge the page's
    own field denies is a finding, not a keep.
    """
    import logging

    from scriptengine.ingest.category_relations import audit, derive

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    report = derive(paths, limit)
    table = Table(title=f"Category relations: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in (
        "rules",
        "considered",
        "matched",
        "edges_written",
        "facts_written",
        "already",
        "unresolved",
        "no_subject",
    ):
        table.add_row(key, str(report[key]))
    console.print(table)

    if audit_sample:
        findings = audit(paths, sample=audit_sample)
        table = Table(title=f"Contradiction audit (sample {findings['sampled']}): {series}")
        table.add_column("outcome")
        table.add_column("count", justify="right")
        for key in ("auditable", "unauditable", "consistent", "contradictions"):
            value = findings[key]
            table.add_row(key, str(len(value) if isinstance(value, list) else value))
        console.print(table)
        for item in findings["contradictions"][:5]:
            console.print(
                f"[yellow]finding[/yellow] {item['provenance']} -> "
                f"{item['relation']} {item['category']!r}, but the infobox says "
                f"{item['field'][:60]!r}"
            )


@app.command(name="alias-align")
def alias_align(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(
        0, "--limit", help="Consider at most N disambiguation pages."
    ),
) -> None:
    """Align the names a wiki's disambiguation pages file to canonical nodes. (plan §C3)

    A disambiguation page is the wiki's own statement of what a bare term
    refers to: its list fields file the entries, and each entry is the wiki's
    pointer to the canonical entity. The `disambig_list_keys:` override
    declares the field names (a wiki convention, not an engine fact); the
    entries resolve against the store's nodes then aliases (exact = 1.0,
    alias = 0.9) and the resolved names are promoted into the `aliases`
    table. Unresolved names are counted and written to a `disambig_unresolved`
    fact under `disambig:<page>` provenance -- flagged, never invented.
    Idempotent: a second run is a counting no-op. Deterministic, no model.
    """
    from scriptengine.ingest.alias_align import align

    paths = series_paths(series)
    report = align(paths, limit=limit)
    table = Table(title=f"Alias alignment: {series}")
    table.add_column("outcome")
    table.add_column("count", justify="right")
    for key in (
        "pages",
        "entries",
        "image_only",
        "resolved_exact",
        "resolved_alias",
        "already",
        "unresolved",
    ):
        table.add_row(key, str(report[key]))
    console.print(table)
    if report["unresolved_names"]:
        shown = ", ".join(report["unresolved_names"][:10])
        console.print(
            f"[yellow]{report['unresolved']} unresolved entry names "
            f"(flagged, not invented): {shown}"
            + (" ..." if report["unresolved"] > 10 else "")
        )


@app.command()
def classify(
    series: str = typer.Option(..., "--series"),
    limit: int = typer.Option(0, "--limit", help="Stop after this many pages."),
    refresh: bool = typer.Option(
        False, "--refresh", help="Reclassify even where a current answer is stored."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show what would be classified, call no model."
    ),
) -> None:
    """Classify the ability pages the wiki's own fields cannot settle.

    `Class = Transformation` and a `Saiyans` category describe Spirit Bomb Super
    Saiyan and Great Ape identically, and only one is a form a Saiyan body
    reaches. A local model decides that once and the answer is stored, so
    retrieval keeps reading a table rather than reasoning.

    Cached on the page's revision, so running it twice costs nothing and a
    re-crawl only pays for what changed.
    """
    import logging

    from scriptengine.ingest.classify import classify_series, needs_classifying
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    if dry_run:
        with FactStore(paths.facts_db) as store:
            titles = needs_classifying(store, _load_overrides(paths))
        console.print(f"[dim]{len(titles)} pages would be classified:[/dim]")
        for title in titles[:40]:
            console.print(f"  {title}")
        if len(titles) > 40:
            console.print(f"  [dim]… {len(titles) - 40} more[/dim]")
        return

    def show(title: str, result) -> None:
        console.print(f"  [dim]{result.semantic_type:16}[/dim] {title}")

    try:
        report = classify_series(
            paths, limit=limit or None, refresh=refresh, progress=show
        )
    except LLMUnavailable as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    table = Table(title=f"Classified: {series}")
    table.add_column("outcome")
    table.add_column("pages", justify="right")
    for key in ("considered", "classified", "cached", "failed"):
        table.add_row(key, str(report[key]))
    console.print(table)
    if report["types"]:
        console.print(
            "[dim]types:[/dim] "
            + ", ".join(f"{k} {v}" for k, v in sorted(report["types"].items()))
        )


@app.command()
def index(
    series: str = typer.Option(..., "--series"),
    no_embed: bool = typer.Option(
        False, "--no-embed", help="Skip vectors. Facts, graph and BM25 still work."
    ),
force: bool = typer.Option(
        False, "--force",
        help="Rebuild even though the derived model layers (events, meaning) "
              "are non-empty. Their rows are remapped onto the rebuilt graph, "
              "not wiped; stale, orphaned or unverified rows are dropped, "
              "each counted and reported.",
    ),
) -> None:
    """Build the fact store, graph, BM25 index and vectors."""
    import logging

    from rich.progress import Progress as RichProgress
    from rich.progress import TaskID

    from scriptengine.index.build import build_index, write_status
    from scriptengine.stores.facts import ResetRefusedError

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S",
    )

    paths = series_paths(series)

    with RichProgress(transient=True) as bar:
        tasks: dict[str, TaskID] = {}

        def on_progress(stage: str, done: int, total: int) -> None:
            if stage not in tasks:
                tasks[stage] = bar.add_task(stage, total=total)
            bar.update(tasks[stage], completed=done, total=total)

        try:
            report = build_index(
                paths, embed=not no_embed, force=force, progress=on_progress
            )
        except ResetRefusedError as error:
            console.print(f"[red]{error}[/red]")
            console.print(
                "[yellow]Pass --force to rebuild; the derived rows are remapped"
                " onto the new graph, not wiped.[/yellow]"
            )
            raise typer.Exit(code=1)

    if "error" in report:
        console.print(f"[red]{report['error']}[/red]")
        raise typer.Exit(code=1)

    stats = report["stats"]
    table = Table(title=f"Index built: {series}")
    table.add_column("store")
    table.add_column("rows", justify="right")
    for name in ("documents", "sections", "nodes", "edges", "facts", "chunks"):
        table.add_row(name, f"{stats[name]:,}")
    table.add_row("nodes with a page", f"{stats['resolved_nodes']:,}")
    table.add_row("vectors", f"{report['embedded']:,}")
    console.print(table)

    console.print(f"\nStatus: {write_status(paths, report)}")
    remap = report.get("remap") or {}
    lost = sum(
        (remap.get(name) or {}).get(key, 0)
        for name in ("events", "meaning")
        for key in ("stale", "orphaned", "unverified")
    )
    for name in ("events", "meaning"):
        stats_r = remap.get(name)
        if not stats_r:
            continue
        dropped = (stats_r.get("stale") or 0) \
            + (stats_r.get("orphaned") or 0) \
            + (stats_r.get("unverified") or 0)
        if dropped:
            console.print(
                f"[yellow]{name}: {stats_r['remapped']:,} of "
                f"{stats_r['before']:,} rows re-keyed onto the rebuilt graph;"
                f" {stats_r['stale']:,} stale + {stats_r['orphaned']:,}"
                f" orphaned + {stats_r['unverified']:,} unverified rows"
                " dropped (an unverified row no longer matches its section's"
                " text and is re-extracted, never misattributed).[/yellow]"
            )
    if lost:
        console.print(
            f"[yellow]{lost} extracted rows could not be re-keyed onto the"
            " rebuilt graph. Re-run the extraction pass (e.g."
            " `events-extract --scope all`) to repopulate.[/yellow]"
        )
    if no_embed:
        console.print(
            "[yellow]No vectors built. Lexical and graph retrieval work; "
            "semantic search needs `index` without --no-embed.[/yellow]"
        )


@app.command()
def catalogue(
    output: str = typer.Option(
        "docs/CATALOGUE.md", "--output", help="Where to write the catalogue."
    ),
    show: bool = typer.Option(False, "--show", help="Print it instead of writing."),
) -> None:
    """Write what is in the engine to a document, from the engine.

    Every series brings its own wiki, citation grammar, roster registry and
    sourcing rate, and nothing said so in one place. Generated rather than
    hand-written so it cannot quietly go stale.
    """
    from scriptengine.eval.catalogue import collect, render

    records = collect()
    if not records:
        console.print("[yellow]No indexed series found.[/yellow]")
        raise typer.Exit(code=1)

    text = render(records)
    if show:
        console.print(text)
        return

    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8")

    table = Table(title="Catalogue")
    table.add_column("series")
    table.add_column("pages", justify="right")
    table.add_column("prose → chapter", justify="right")
    table.add_column("rosters", justify="right")
    for record in sorted(records, key=lambda r: -r["documents"]):
        chapter = record.get("with_chapter")
        table.add_row(
            record["series"], f"{record['documents']:,}",
            "n/a" if chapter is None else f"{chapter * 100:.0f}%",
            str(len(record["rosters"])),
        )
    console.print(table)
    console.print(f"\nWrote {destination}")


@app.command()
def cite(
    script: str = typer.Argument(..., help="Path to a finished script."),
    series: str = typer.Option(..., "--series"),
    top_k: int = typer.Option(6, "--top-k", help="Passages weighed per block."),
    agreement: int = typer.Option(
        2, "--agreement", help="Hits that must name a locator before it is used."
    ),
    min_score: float = typer.Option(
        None, "--min-score", help="Ignore passages the reranker scored below this."
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Report without writing."),
) -> None:
    """Source a script that already exists, without changing a word of it.

    Each block of prose is used as a query against the index; the passages that
    come back carry the wiki's own references, and the locators on those become
    the block's tag. A block whose hits disagree is left exactly as it was,
    because an untagged line is honest where a guessed chapter is not.

    The original is never opened for writing. The result goes to
    `<name> (cited).md` beside it, so a bad run cannot damage a script.
    """
    from scriptengine.eval.verify import verify_script
    from scriptengine.retrieve.annotate import annotate, unannotate

    path = Path(script)
    if not path.exists():
        console.print(f"[red]No such script: {script}[/red]")
        raise typer.Exit(code=1)

    paths = series_paths(series)
    original = path.read_text(encoding="utf-8")
    result = annotate(
        original, paths, top_k=top_k, min_agreement=agreement, min_score=min_score
    )

    # The guarantee, checked on every run rather than trusted: strip the tags
    # back off and the input must be there, byte for byte.
    if unannotate(result.text) != original:
        console.print(
            "[red]Refusing to write: the cited text does not reduce back to the "
            "original. This is a bug in annotate, not in your script.[/red]"
        )
        raise typer.Exit(code=1)

    summary = result.summary()
    console.print(
        f"[dim]{summary['prose_blocks']} blocks of prose, "
        f"{summary['tagged']} tagged, {summary['untagged']} left alone[/dim]"
    )

    report = verify_script(result.text, paths)
    if report["findings"]:
        console.print(f"[red]{len(report['findings'])} tag(s) failed verification:[/red]")
        for finding in report["findings"][:10]:
            console.print(f"   {finding['tag']}: {finding['issues'][0]}")
    else:
        console.print(
            f"[green]All {report['distinct']} distinct tags check out against "
            f"the raw wiki pages.[/green]"
        )

    if dry_run:
        console.print("[dim]--dry-run: nothing written.[/dim]")
        return

    destination = path.with_name(f"{path.stem} (cited){path.suffix}")
    destination.write_text(result.text, encoding="utf-8")
    console.print(f"\nWrote {destination}")


@app.command()
def rosters(
    series: str = typer.Option(..., "--series"),
    audit: bool = typer.Option(
        False,
        "--audit",
        help="List declarations that can swallow a narrower topic.",
    ),
) -> None:
    """The enumeration sets this series declares.

    Without this the registry is invisible to whoever writes the next script,
    and they would go back to guessing which topics the engine answers well.
    """
    from scriptengine.config import load_overrides
    from scriptengine.retrieve.roster import _declared_members, load_rosters
    from scriptengine.stores.facts import FactStore

    paths = series_paths(series)
    declared = load_rosters(load_overrides(paths))
    if not declared:
        console.print(f"[yellow]{series} declares no rosters.[/yellow]")
        return

    if audit:
        # A one-word phrase claims the whole topic, so anything narrower that
        # contains the word answers with the parent set: `Deities` declared
        # `kai`, and "Every Kai" came back as 169 deities with nothing left over
        # for the validator to notice. The bigger the set, the worse the
        # swallow, so they are listed largest first.
        table = Table(title=f"Swallow surface: {series}")
        table.add_column("word")
        table.add_column("claims", overflow="fold")
        table.add_column("members", justify="right")
        rows: list[tuple[str, str, int]] = []
        with FactStore(paths.facts_db) as store:
            for definition in declared:
                size = (
                    len(definition.groups)
                    if definition.groups
                    else len(_declared_members(store, definition))
                )
                for phrase in definition.match:
                    if " " not in phrase:
                        rows.append((phrase, definition.name, size))
        for phrase, name, size in sorted(rows, key=lambda row: -row[2]):
            style = "yellow" if size >= 40 else ""
            table.add_row(f"[{style}]{phrase}[/{style}]" if style else phrase, name, str(size))
        console.print(table)

        # A set whose *name* states a size, against what it actually holds.
        # Reported, never corrected: of the seven found across the corpus, only
        # some are defects. `Gotei 13` holds 127 because the 13 counts divisions
        # and the category is the whole organisation; `Seven Warlords` holds 12
        # because twelve people held seven seats over time. Both are correct
        # data and a misleading name, and a tool that "fixed" them would be
        # wrong. Which is which is a judgement for a person.
        counted = Table(title=f"Sets whose name states a count: {series}")
        counted.add_column("set")
        counted.add_column("name says", justify="right")
        counted.add_column("holds", justify="right")
        counted.add_column("for review")
        found = 0
        with FactStore(paths.facts_db) as store:
            for definition in declared:
                stated = _stated_count(definition.name)
                if stated is None:
                    continue
                size = (
                    len(definition.groups)
                    if definition.groups
                    else len(_declared_members(store, definition))
                )
                if size == stated:
                    continue
                found += 1
                counted.add_row(
                    definition.name,
                    str(stated),
                    str(size),
                    "seats vs holders, a broader category, or duplicate pages",
                )
        if found:
            console.print(counted)
        return
        console.print(
            f"[dim]{sum(1 for r in rows if r[2] >= 40)} of {len(rows)} single-word "
            "phrases claim a set of 40+ members. Each is a topic that cannot be "
            "narrowed, because the phrase consumes the whole question.[/dim]"
        )
        return

    table = Table(title=f"Declared rosters: {series}")
    table.add_column("set")
    table.add_column("members", justify="right")
    table.add_column("grouped by")
    table.add_column("asked for by")

    with FactStore(paths.facts_db) as store:
        for definition in declared:
            if definition.groups:
                size = sum(
                    1 for c in definition.groups.values()
                    if store.documents_in_category(c, limit=1)
                )
                count, grouped = f"{size} groups", "itself"
            else:
                from scriptengine.retrieve.roster import _declared_members

                found = len(_declared_members(store, definition))
                count = str(found)
                grouped = definition.group_by or ""
                if not found:
                    count = "[red]0[/red]"
            table.add_row(
                definition.name, count, grouped, ", ".join(definition.match[:4])
            )
    console.print(table)


@app.command()
def verify(
    script: str = typer.Argument(..., help="Path to the finished script."),
    series: str = typer.Option(..., "--series"),
) -> None:
    """Check a script's chapter and episode tags against the crawled wiki.

    The engine offers locators; the writer picks which one goes on a line, and a
    writer with ten thousand words of context in front of it is exactly the kind
    of thing that produces a confident wrong number. Checked against the raw
    crawl, not the index, so an indexing bug cannot make a bad tag look fine.
    """
    from scriptengine.eval.verify import verify_script

    path = Path(script)
    if not path.exists():
        console.print(f"[red]No such script: {script}[/red]")
        raise typer.Exit(code=1)

    paths = series_paths(series)
    report = verify_script(path.read_text(encoding="utf-8"), paths)

    console.print(
        f"[dim]{report['tags']} tags, {report['distinct']} distinct, "
        f"checked against {series}[/dim]\n"
    )
    for finding in report["findings"]:
        console.print(f"  [red]FAIL[/red]  {finding['tag']}")
        for issue in finding["issues"]:
            console.print(f"          [dim]{issue}[/dim]")

    if report["passed"]:
        console.print("[green]Every tag checks out against the raw wiki pages.[/green]")
    else:
        console.print(
            f"\n[red]{len(report['findings'])} tag(s) failed verification.[/red]"
        )
        raise typer.Exit(code=1)


@app.command()
def script_path(
    title: str = typer.Argument(..., help="The script's title line, without the ** **."),
    create: bool = typer.Option(
        False, "--create", help="Create the folder as well as printing the path."
    ),
) -> None:
    """Where a finished script should be saved.

    Finished scripts live in the production tree, one numbered folder per video,
    beside that video's audio, images and storyboard. Asking rather than guessing
    keeps a rewrite from landing in a second folder for the same script.
    """
    destination = script_destination(title)
    if create:
        destination.parent.mkdir(parents=True, exist_ok=True)
    console.print(str(destination))


@app.command()
def script_gen(
    subject: str = typer.Argument(..., help="The arc, character or set the script is about."),
    series: str = typer.Option("jjk", "--series"),
    words: int = typer.Option(6000, "--words", help="Target script length in words."),
    intro: bool = typer.Option(True, "--intro/--no-intro"),
    mode: str = typer.Option(
        "auto", "--mode", help="auto | narrative | roster | qa: the shape of the context."
    ),
    budget: int = typer.Option(
        0, "--budget", help="Context token budget; 0 = words * 8, clamped 6000-60000."
    ),
    max_attempts: int = typer.Option(3, "--max-attempts", help="Repair passes after the first draft."),
    title: str = typer.Option(
        None, "--title", help="Save under this title; default is the subject, so a regenerate reuses the video's folder."
    ),
    write: bool = typer.Option(True, "--write/--no-write"),
) -> None:
    """Write a script for a topic and verify its tags against the wiki.

    Fetches the context bundle, asks the writer model for the script, checks
    every chapter/episode tag against the raw crawl, and when a tag fails
    sends only the findings back for a repair pass. The script is expanded
    and trimmed until it lands within 500 words of the target. Saves under
    `scripts output/Video N - <Title>/Script/`.
    """
    from scriptengine.llm.client import LLMUnavailable
    from scriptengine.script.writer import generate_script

    try:
        result = generate_script(
            subject,
            series=series,
            words=words,
            intro=intro,
            mode=mode,
            token_budget=budget,
            max_attempts=max_attempts,
            write=write,
            title=title,
        )
    except ValueError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1)
    except LLMUnavailable as error:
        console.print(
            f"[red]The writer model could not answer:[/red] {error}\n"
            "[dim]Start LM Studio and load the writer model (default "
            "qwen/qwen3.8-27b), or set SCRIPTENGINE_WRITER_BACKEND=opencode.[/dim]"
        )
        raise typer.Exit(code=1)

    bundle = result["bundle"]
    report = result["report"]
    routed = bundle.get("routed")
    route_note = f" [dim](routed: {routed['mode']} - {routed.get('why', '')})[/dim]" if routed else ""
    console.print(
        f"[dim]mode:[/dim] {bundle.get('mode')}   [dim]subject:[/dim] "
        f"{bundle['subject']}{route_note}"
    )
    beats = len(bundle.get("beats") or [])
    members = len(bundle.get("members") or [])
    console.print(
        f"[dim]context: {bundle.get('tokens_used', 0)} tokens, "
        f"{beats} beats, {members} members, "
        f"{len(bundle.get('facts') or [])} facts[/dim]"
    )
    if result["attempts"] > 1:
        console.print(
            f"[yellow]{result['attempts'] - 1} repair pass(es) after the first draft.[/yellow]"
        )
    length_note = ""
    if result["target_words"]:
        length_note = (
            f"   [dim]words:[/dim] {result['words']}/{result['target_words']}"
            f" [dim]({result['length_passes']} length passes)[/dim]"
            f"{' [yellow](expanded)[/yellow]' if result['expanded'] else ''}"
            f"{' [yellow](trimmed)[/yellow]' if result['trimmed'] else ''}"
        )
    console.print(
        f"[dim]{report['tags']} tags, {report['distinct']} distinct, "
        f"checked against {series}[/dim]{length_note}\n"
    )
    for finding in report["findings"]:
        console.print(f"  [red]FAIL[/red]  {finding['tag']}")
        for issue in finding["issues"]:
            console.print(f"          [dim]{issue}[/dim]")

    if report["passed"]:
        console.print("[green]Every tag checks out against the raw wiki pages.[/green]")
        if result["path"]:
            console.print(f"[green]Saved:[/green] {result['path']}")
    else:
        console.print(
            f"\n[red]{len(report['findings'])} tag(s) failed verification. "
            "The script was still written; fix the tags or raise --max-attempts.[/red]"
        )
        if not write:
            raise typer.Exit(code=1)


@app.command()
def export(
    series: str = typer.Option(..., "--series"),
    min_confidence: float = typer.Option(
        0.4, "--min-confidence", help="Drop edges below this confidence. 0.95 = infobox only."
    ),
    out: str = typer.Option(
        "", "--out", help="Vault directory; defaults to series/<name>/obsidian/."
    ),
    no_documents: bool = typer.Option(
        False, "--no-documents", help="Write node files only, skip readable pages."
    ),
) -> None:
    """Export the series' graph to an Obsidian vault."""
    from scriptengine.export import export_obsidian

    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    report = export_obsidian(
        paths,
        out_dir=out or None,
        min_confidence=min_confidence,
        include_documents=not no_documents,
    )
    console.print(
        f"[green]Wrote {report['nodes']:,} node files[/green] "
        f"({report['stubs']:,} unresolved stubs), "
        f"{report['documents']:,} document files, "
        f"{report['edges']:,} edges at >= {min_confidence:g} confidence"
    )
    console.print(f"Vault: {report['vault']}")
    console.print("Open it in Obsidian: Open folder as vault.")


@app.command()
def query(
    question: str = typer.Argument(...),
    series: str = typer.Option(..., "--series"),
    top_k: int = typer.Option(0, "--top-k", help="Passages to return."),
    no_rerank: bool = typer.Option(False, "--no-rerank", help="Skip the cross-encoder."),
    show_facts: bool = typer.Option(True, "--facts/--no-facts"),
    mode: str = typer.Option(
        "qa",
        "--mode",
        help="qa | narrative | roster | auto: the shape of the answer, as on /context.",
    ),
) -> None:
    """Retrieve context for a question."""
    import logging

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    # A script topic is answered in whichever shape it needs, and checking that
    # from the CLI has to mean the same thing it means over HTTP.
    if mode != "qa":
        _show_bundle(paths, question, mode, top_k)
        return

    from scriptengine.index.embedder import CardFull
    from scriptengine.retrieve.hybrid import HybridRetriever

    try:
        with HybridRetriever(paths) as retriever:
            result = retriever.search(
                question, top_k=top_k or None, rerank=not no_rerank
            )
            retriever.release_models()
    except CardFull as error:
        # The message says what holds the card and which doors still work.
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    if result.entities:
        console.print(f"[dim]Entities:[/dim] {', '.join(result.entities[:6])}")
    if result.related:
        console.print(f"[dim]Related:[/dim]  {', '.join(result.related[:8])}")

    if show_facts and result.facts:
        facts = Table(title="Facts")
        facts.add_column("entity")
        facts.add_column("field")
        facts.add_column("value")
        for fact in result.facts[:12]:
            facts.add_row(fact["entity"], fact["label"], fact["value"][:60])
        console.print(facts)

    if not result.passages:
        console.print("\n[yellow]Nothing retrieved.[/yellow]")
        return

    console.print()
    for rank, passage in enumerate(result.passages, start=1):
        console.print(
            f"[bold]{rank}. {passage.doc_title}[/bold] "
            f"[dim]- {passage.breadcrumb} "
            f"(score {passage.score:.3f}, via {'+'.join(passage.sources)})[/dim]"
        )
        console.print(f"   {passage.text[:400]}\n")


def _show_bundle(paths, question: str, mode: str, top_k: int) -> None:
    """Print a narrative or roster bundle the way `/context` assembles it."""
    from scriptengine.api.context import build_context
    from scriptengine.retrieve.router import route

    if mode == "auto":
        chosen = route(paths, question)
        mode = chosen.mode
        console.print(f"[dim]routed to[/dim] {mode} [dim]({chosen.why})[/dim]")

    bundle = build_context(
        paths, question, mode=mode, token_budget=24000, top_k=top_k or None
    )
    if mode == "roster" and not bundle["members"]:
        console.print("[yellow]No such set on this wiki; falling back to narrative.[/yellow]")
        bundle = build_context(paths, question, mode="narrative", token_budget=24000)
    # A relations bundle with no rows is not an answer (a pair the wiki never
    # recorded): fall back to the qa passage search. Unconditional, matching
    # the local roster block - an explicit --mode relations still gets the
    # qa prose instead of an empty bundle (council_r5 amendment A4).
    if mode == "relations" and not bundle.get("relations"):
        console.print("[yellow]No documented relationships; falling back to qa.[/yellow]")
        bundle = build_context(
            paths, question, mode="qa", token_budget=24000, top_k=top_k or None
        )

    console.print(f"[dim]mode:[/dim] {bundle['mode']}   [dim]subject:[/dim] {bundle['subject']}")
    if bundle.get("basis"):
        console.print(f"[dim]set:[/dim] {bundle['basis']}")
    if bundle.get("warning"):
        console.print(f"[yellow]{bundle['warning']}[/yellow]")
    rejected = bundle.get("rejected") or []
    if rejected:
        kept = len(bundle.get("members") or [])
        console.print(
            f"[dim]validated:[/dim] {kept} of {bundle.get('candidates', kept)} "
            f"({bundle.get('scope', 'canon')} scope)"
        )
        for entry in rejected[:5]:
            console.print(f"  [dim]-[/dim] {entry['name']}: [dim]{entry['reason']}[/dim]")
        if len(rejected) > 5:
            console.print(f"  [dim]… {len(rejected) - 5} more[/dim]")
    console.print(f"[dim]tokens:[/dim] {bundle['tokens_used']}\n")

    if bundle.get("members"):
        table = Table(title=f"Members ({len(bundle['members'])})")
        table.add_column("group")
        table.add_column("member")
        table.add_column("debut")
        table.add_column("sourced")
        for member in bundle["members"]:
            table.add_row(
                member.get("group", ""), member["name"],
                member.get("debut", ""), member.get("source_span", ""),
            )
        console.print(table)
        return

    if not bundle["beats"]:
        console.print("[yellow]Nothing retrieved.[/yellow]")
        return

    for beat in bundle["beats"]:
        console.print(
            f"[bold]{beat['title']}[/bold] [dim]- {beat['doc_title']}"
            f"{'  sourced: ' + beat['source_span'] if beat.get('source_span') else ''}[/dim]"
        )
        console.print(f"   {beat['text'][:300]}\n")


@app.command()
def timeline(
    subject: str = typer.Argument(..., help="An arc, event or battle."),
    series: str = typer.Option(..., "--series"),
    max_beats: int = typer.Option(20, "--max-beats"),
) -> None:
    """Retrieve an event as ordered beats, for writing a script."""
    import logging

    from scriptengine.retrieve.narrative import NarrativeRetriever

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    with NarrativeRetriever(paths) as retriever:
        narrative = retriever.timeline(subject, max_beats=max_beats)

    if not narrative.beats:
        console.print(f"[yellow]No narrative found for {subject!r}.[/yellow]")
        raise typer.Exit(code=1)

    console.print(f"[bold]{narrative.subject}[/bold]: {len(narrative.beats)} beats")
    if narrative.participants:
        console.print(f"[dim]Participants:[/dim] {', '.join(narrative.participants[:12])}")
    console.print()

    for beat in narrative.beats:
        heading = f"[bold]{beat.order}. {beat.title}[/bold]"
        if beat.time:
            heading += f" [cyan]({beat.time})[/cyan]"
        console.print(heading)
        console.print(f"   [dim]{beat.breadcrumb}[/dim]")
        console.print(f"   {beat.text[:280]}\n")


@app.command()
def chronicle(
    subject: str = typer.Argument(..., help="A character, or an arc with --cast."),
    series: str = typer.Option(..., "--series"),
    cast_of: bool = typer.Option(
        False, "--cast", help="Treat the subject as an arc and list who is in it."
    ),
    full: bool = typer.Option(False, "--full", help="Print the prose, not a summary."),
    arc: str = typer.Option(
        "", "--arc", help="One arc, cut into cited beats: a section to write from."
    ),
) -> None:
    """A character's story arc by arc, in the shape a life script is written.

    `The Entire Life of Garou` runs one section per arc, each headed with the
    chapters and episodes it covers. This is that spine: the arcs the wiki files
    this character's history under, in the order its own `previous`/`next` chain
    puts them, with the heading already rendered.

    Reads the store and nothing else: no model, so the chronology is the same
    every time it is asked.
    """
    import logging

    from scriptengine.retrieve import chronology
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    with FactStore(paths.facts_db) as store:
        if cast_of:
            who = chronology.cast(store, subject, _load_overrides(paths))
            if not who:
                console.print(f"[yellow]No character's history is filed under "
                              f"{subject!r}.[/yellow]")
                raise typer.Exit(code=1)
            console.print(f"[bold]{chronology.heading(store, subject)}[/bold]")
            console.print(f"[dim]{len(who)} characters, most-written first[/dim]\n")
            for name in who:
                console.print(f"  {name}")
            return

        if arc:
            section = chronology.scaffold(store, subject, arc, _load_overrides(paths))
            if section is None:
                console.print(f"[yellow]{subject!r} has no history filed under "
                              f"{arc!r}.[/yellow]")
                raise typer.Exit(code=1)
            console.print(f"[bold]{section.heading}[/bold]")
            console.print(f"[dim]{len(section.beats)} beats, "
                          f"{section.words} words[/dim]\n")
            for order, beat in enumerate(section.beats, 1):
                console.print(f"[bold]{order}.[/bold] [cyan]{beat.locator or 'n/a'}[/cyan]")
                console.print(f"   {beat.text}\n")
            if section.abilities:
                console.print(f"[dim]abilities on hand ({len(section.abilities)}):[/dim]"
                              f" {', '.join(section.abilities[:14])}")
            if section.relations:
                console.print(f"\n[dim]relations in scope "
                              f"({len(section.relations)}):[/dim]")
                for tie in section.relations[:14]:
                    console.print(f"   {tie}")
            return

        found = chronology.appearances(store, subject)
        if not found:
            console.print(f"[yellow]No arc files any history for "
                          f"{subject!r}.[/yellow]")
            raise typer.Exit(code=1)
        total = sum(appearance.words for appearance in found)
        console.print(f"[bold]{subject}[/bold]: {len(found)} arcs, {total} words\n")
        for appearance in found:
            console.print(f"[bold]{appearance.heading}[/bold]")
            if full:
                for passage in appearance.passages:
                    console.print(f"   {passage}\n")
            else:
                console.print(f"   [dim]{len(appearance.passages)} passages, "
                              f"{appearance.words} words[/dim]")
                console.print(f"   {appearance.passages[0][:200]}…\n")


@app.command("eval")
def run_eval(
    series: str = typer.Option(..., "--series"),
    top_k: int = typer.Option(8, "--top-k"),
    verbose: bool = typer.Option(False, "--verbose", help="Show every question."),
) -> None:
    """Score retrieval against the gold question set."""
    import logging

    from scriptengine.eval.harness import evaluate, write_report

    logging.disable(logging.INFO)
    paths = series_paths(series)
    if not paths.facts_db.exists():
        console.print(f"[red]Series {series!r} is not indexed. Run `index` first.[/red]")
        raise typer.Exit(code=1)

    try:
        report = evaluate(paths, top_k=top_k)
    except FileNotFoundError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    table = Table(title=f"Retrieval eval: {series}")
    table.add_column("kind")
    table.add_column("passed", justify="right")
    table.add_column("score", justify="right")
    for kind, scores in report["by_kind"].items():
        colour = "green" if scores["score"] == 1.0 else "yellow" if scores["score"] >= 0.6 else "red"
        table.add_row(
            kind,
            f"{scores['passed']}/{scores['total']}",
            f"[{colour}]{scores['score']:.0%}[/{colour}]",
        )
    console.print(table)

    failures = [outcome for outcome in report["results"] if not outcome["passed"]]
    if verbose or failures:
        console.print()
        for outcome in (report["results"] if verbose else failures):
            mark = "[green]PASS[/green]" if outcome["passed"] else "[red]FAIL[/red]"
            console.print(f"  {mark}  [{outcome['id']}] {outcome['question']}")
            if not outcome["passed"]:
                detail = {
                    key: value for key, value in outcome.items()
                    if key not in {"id", "kind", "question", "passed", "seconds"}
                }
                console.print(f"        [dim]{detail}[/dim]")

    console.print(
        f"\n[bold]{report['passed']}/{report['questions']}[/bold] "
        f"({report['score']:.0%})   report: {write_report(paths, report)}"
    )
    if report["score"] < 1.0:
        raise typer.Exit(code=1)


@app.command("canon-run")
def canon_run(
    series: list[str] = typer.Option(
        None, "--series",
        help="Limit to these series. Repeat the flag or comma-separate. "
             "Default: every series in questions/."),
    skip_eval: bool = typer.Option(
        False, "--skip-eval",
        help="Skip the in-process gold suite. Use this while the server is "
             "hot: it loads an embedder and a reranker here while the server "
             "may still hold its own, which double-allocates on one GPU."),
    dry_run: bool = typer.Option(
        False, "--dry-run",
        help="Validate the question bank and print what would be asked. "
             "Calls nothing."),
    out: Path = typer.Option(
        None, "--out", help="Write the run folder here instead of reports/."),
) -> None:
    """Measure the engine against `questions/` and write a report.

    Never exits non-zero on a bad score. A low number is the finding, and a
    measurement command that fails the build is one nobody runs. Exit 1 is
    reserved for the run being untrustworthy: no server, a server running
    superseded code, or a bank that does not validate.
    """
    import logging

    from scriptengine.eval.canon_run import CanonRunError
    from scriptengine.eval.canon_run import run as canon_run_impl

    logging.disable(logging.INFO)

    wanted = [s.strip() for entry in (series or []) for s in entry.split(",") if s.strip()]

    try:
        result = canon_run_impl(
            series=wanted or None, skip_eval=skip_eval, dry_run=dry_run,
            out=out, log=console.print,
        )
    except CanonRunError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    if dry_run:
        return

    summary = result["summary"]
    table = Table(title=f"Canon run: {result['meta']['run_id']}")
    table.add_column("")
    table.add_column("", justify="right")
    # First row, because it is the one that says whether the questions were
    # answered. The other two can both look healthy while it does not move.
    table.add_row("answered exactly right",
                  f"{summary.get('exact_answers', 0)}/{summary.get('exact_of', 0)} "
                  f"({summary.get('exact_rate', 0):.1%})")
    table.add_row("canon items recovered",
                  f"{summary['canon_found']}/{summary['canon_total']} "
                  f"({summary['canon_recall']:.1%})")
    table.add_row("precision, closed sets",
                  f"{summary['precision_closed']:.1%} over {summary['precision_over']}")
    table.add_row("questions at recall 0",
                  f"{summary['at_recall_zero']}/{summary['questions']}")
    table.add_row("confident and wrong", str(len(summary["confident_and_wrong"])))
    if summary["fact_questions"]:
        table.add_row("fact answers present in the bundle",
                      f"{summary['fact_present']}/{summary['fact_questions']}")
    console.print(table)
    console.print(f"\n[bold]{result['folder'] / 'REPORT.md'}[/bold]")


def _sweep_stamps() -> dict[str, str]:
    """Provenance stamps for sweep-ledger rows (council CSM-3b R-CSM3B-2):
    which device served the probes, and which commit was running. Both fall
    back to "unknown" rather than blocking the sweep -- a missing stamp is
    a provenance gap, not a reason to stop measuring."""
    import subprocess
    import urllib.request

    from scriptengine.eval.span_recall import BASE

    device = "unknown"
    try:
        with urllib.request.urlopen(f"{BASE}/health", timeout=10) as response:
            device = json.loads(response.read()).get("device", "unknown")
    except Exception:
        pass  # the sweep's first probe will surface a dead server

    commit = "unknown"
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, timeout=10)
        commit = (out.stdout or "").strip() or "unknown"
    except Exception:
        pass

    return {"device": device, "commit": commit}


@app.command("chunk-containment")
@app.command("span-recall")
def span_recall(
    series: str = typer.Option(..., "--series", help="The series to sweep."),
    probe: int = typer.Option(
        0, "--probe",
        help="Also probe the live server with this many sampled sentences "
             "(tier 1). Omit for the offline coverage check alone, which is "
             "the cheap exhaustive one and needs no server."),
    mode: str = typer.Option(
        "verbatim", "--mode",
        help="Tier 1 query shape: verbatim (reachability floor), scoped "
             "(prefixes the page title, controlling for a wiki that narrates "
             "one event on four pages), or terms (stopwords stripped)."),
    door: str = typer.Option(
        "qa", "--door",
        help="The retrieval door to measure (the /context mode param, forced "
             "per probe): qa | roster | narrative, or auto (router picks). "
             "The D5 sweep runs once per door, each with its own results "
             "file, so a dead passage leg cannot be averaged away."),
    panel_path: Path = typer.Option(
        None, "--panel",
        help="Sweep this pinned panel JSON (written by --make-panel) "
             "instead of sampling: exhaustive, deterministic order, wired "
             "resume, hit_rate over the full panel. Implies a live-server "
             "sweep; --probe is ignored when a panel is given."),
    make_panel: Path = typer.Option(
        None, "--make-panel",
        help="Write the pinned tier-1 panel for this series (+ a held-out "
             "side file the executing agent never opens), print its hash, "
             "and exit without probing. Offline, no server."),
    sanity: int = typer.Option(
        0, "--sanity",
        help="With --panel: first probe only the first N unprobed panel "
             "entries on this door; a zero-hit sanity subset halts (exit 3) "
             "so a dead door never burns the exhaustive sweep."),
    min_words: int = typer.Option(
        6, "--min-words", help="Ignore sentences shorter than this."),
    include_boilerplate: bool = typer.Option(
        False, "--include-boilerplate",
        help="Also audit Navigation/See Also/External Links sections, which "
             "are excluded by default because the indexer drops them on "
             "purpose."),
    out: Path = typer.Option(
        None, "--out", help="Write the run folder here instead of reports/."),
    workers: int = typer.Option(
        1, "--workers",
        help="With --panel: probes in flight at once. Only the HTTP call "
             "fans out; verdicts and the ledger write stay serial, so the "
             "rows are the same at any width."),
) -> None:
    """Check every sentence in a series is reachable, not just the sampled ones.

    Tier 0 (the offline check, renamed from `span-recall` -- the old name
    stayed the tautology's alias: a chunker that emits every sentence
    passes tier 0 *by construction*, so its rc=0 proves containment, not D5
    reachability; `span-recall` remains an alias for old docs) proves each
    sentence sits whole inside some chunk, sub-second, no server. `--probe`
    samples the live server (tier 1); `--panel` sweeps a pinned panel
    exhaustively with wired resume.

    Exit 2 when tier 0 finds unreachable lines -- that is a defect, and the
    whole point is for a re-index that drops content to fail loudly. A tier 1
    score never fails the command: a low number is the finding, and a
    measurement that breaks the build is one nobody runs. Exit 1 is reserved
    for a run that cannot be trusted at all; exit 3 is a dead-door halt
    (`--sanity` found zero hits on the door's sanity subset).
    """
    from scriptengine.eval import span_recall as impl

    settings = get_settings()
    reports_root = Path(out) if out else Path(settings.reports_root)
    folder = reports_root / "span-recall" / series
    folder.mkdir(parents=True, exist_ok=True)

    try:
        tier0 = impl.index_coverage(
            series, settings, min_words=min_words,
            include_boilerplate=include_boilerplate)
    except impl.SpanRecallError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    _write_jsonl(folder / "index_misses.jsonl", tier0["misses"])

    table = Table(title=f"Chunk containment: {series}")
    table.add_column("")
    table.add_column("", justify="right")
    table.add_row("sections", str(tier0["sections"]))
    table.add_row("sentences", str(tier0["sentences"]))
    table.add_row("present in a chunk", str(tier0["covered"]))
    table.add_row("unreachable", str(tier0["missing"]))
    table.add_row("coverage", f"{tier0['coverage']:.4%}")
    console.print(table)
    if tier0["boilerplate_skipped"]:
        console.print(
            f"[dim]{tier0['boilerplate_skipped']} sentences in link-list "
            f"boilerplate excluded; --include-boilerplate to audit them.[/dim]")

    if tier0["missing"]:
        worst: dict[str, int] = {}
        for row in tier0["misses"]:
            worst[row["title"]] = worst.get(row["title"], 0) + 1
        console.print("\n[bold]documents with unreachable lines[/bold]")
        for title, count in sorted(worst.items(), key=lambda kv: -kv[1])[:20]:
            console.print(f"  {count:>5}  {title}")
        console.print(f"\n[bold]{folder / 'index_misses.jsonl'}[/bold]")

    if make_panel:
        pin = impl.build_panel(series, settings, min_words=min_words)
        make_panel.parent.mkdir(parents=True, exist_ok=True)
        make_panel.write_text(
            json.dumps(pin, ensure_ascii=False, indent=1), encoding="utf-8")
        held = make_panel.with_name(make_panel.name + ".heldout.json")
        held.write_text(
            json.dumps(pin["held_out"], ensure_ascii=False, indent=1),
            encoding="utf-8")
        console.print(
            f"[bold]pinned panel[/bold] {make_panel} hash={pin['hash'][:16]}… "
            f"size={pin['panel_size']} held_out={pin['held_out_size']} "
            f"(min_words={min_words}; sub-floor lines excluded by the "
            f"declared floor, recorded in the series audit)")
        console.print(
            f"[dim]{held} — the held-out split; the executing agent never "
            f"opens it (§9a).[/dim]")
        raise typer.Exit()

    if panel_path is not None:
        data = json.loads(panel_path.read_text(encoding="utf-8"))
        # The pin is {"panel": [...], "hash": ...}; the held-out side file is
        # a bare row array (COUNCIL_csm-3 Ruling 7) -- both load.
        if isinstance(data, list):
            rows, stored_hash = data, None
        else:
            rows = data.get("panel") or []
            stored_hash = data.get("hash")
        probes = [tuple(r) for r in rows]
        # Recompute the hash from the rows actually probed: the pin's stored
        # hash is only checked against them, so a pin edited after stamping
        # cannot report the stale hash (COUNCIL_csm-3 Ruling 7).
        panel_hash = impl._panel_hash([list(r) for r in rows])
        if stored_hash and stored_hash != panel_hash:
            console.print(
                f"[red]panel hash mismatch: the pin stamps "
                f"{stored_hash[:16]}… but the rows load as "
                f"{panel_hash[:16]}… -- the panel was edited after stamping; "
                f"re-pin before sweeping.[/red]")
            raise typer.Exit(code=1)
        rows_path = impl.sweep_ledger_path(folder, door, panel_hash)

        def on_progress(i: int, total: int, counts: dict) -> None:
            console.print(f"  [dim]{i}/{total}  {counts}[/dim]")

        try:
            run = impl.recall(
                series, settings, mode=mode, panel=probes,
                panel_hash=panel_hash, results_path=rows_path, door=door,
                limit=sanity or None, stamps=_sweep_stamps(),
                on_progress=on_progress, workers=workers)
        except impl.SpanRecallError as error:
            # a tampered/corrupted ledger refuses the resume (Ruling 7)
            console.print(f"[red]{error}[/red]", err=True)
            raise typer.Exit(code=2) from error

        if sanity and run["counts"]["HIT"] == 0:
            console.print(
                f"[red]dead-door halt: {sanity} sanity probes on the {door} "
                f"door returned zero hits. Do not run the full sweep "
                f"against a door that serves nothing (council addendum: "
                f"per-door sanity floor).[/red]")
            raise typer.Exit(code=3)

        counts = run["counts"]
        t1 = Table(title=(f"D5 sweep: {series} — {door} door, panel "
                          f"{(run['panel_hash'] or 'unpinned')[:16]}…"))
        t1.add_column("")
        t1.add_column("", justify="right")
        t1.add_row("panel size (denominator)", str(run["panel_size"]))
        t1.add_row("probes done", str(run["probes"]))
        t1.add_row("served the line", f"{counts['HIT']} ({run['hit_rate']:.1%})")
        t1.add_row("page not retrieved", str(counts["MISS_DOC"]))
        t1.add_row("page retrieved, line absent", str(counts["MISS_SPAN"]))
        t1.add_row("bundle truncated", str(counts["TRUNCATED"]))
        t1.add_row("errors", str(counts["ERROR"]))
        console.print(t1)
        if run["probes"] < run["panel_size"]:
            console.print(
                f"[dim]{run['panel_size'] - run['probes']} probes remain — "
                f"re-run the same command to resume (idempotent).[/dim]")
        console.print(f"[bold]{rows_path}[/bold]")
    elif probe:
        rows_path = folder / f"recall_{mode}.jsonl"
        handle = rows_path.open("a", encoding="utf-8")

        def on_row(row: dict) -> None:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            handle.flush()

        def on_progress(i: int, total: int, counts: dict) -> None:
            console.print(f"  [dim]{i}/{total}  {counts}[/dim]")

        try:
            tier1 = impl.recall(
                series, settings, mode=mode, sample=probe, every=100,
                min_words=min_words, on_row=on_row, on_progress=on_progress)
        finally:
            handle.close()

        counts = tier1["counts"]
        t1 = Table(title=f"Live probe: {series} ({mode})")
        t1.add_column("")
        t1.add_column("", justify="right")
        t1.add_row("probes", str(tier1["probes"]))
        t1.add_row("served the line", f"{counts['HIT']} ({tier1['hit_rate']:.1%})")
        t1.add_row("page not retrieved", str(counts["MISS_DOC"]))
        t1.add_row("page retrieved, line absent", str(counts["MISS_SPAN"]))
        t1.add_row("bundle truncated", str(counts["TRUNCATED"]))
        t1.add_row("errors", str(counts["ERROR"]))
        console.print(t1)
        console.print(f"[bold]{rows_path}[/bold]")

    if tier0["missing"]:
        raise typer.Exit(code=2)


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    """Plain utf-8, no BOM: a BOM corrupts the first record of a JSONL stream."""
    payload = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    # Per-process temp name: two span-recall runs starting together (the D3
    # qa + narrative supervisors) both rewrite index_misses.jsonl, and a shared
    # ".tmp" let one rename the other's file away (FileNotFoundError, rc=1).
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    try:
        tmp.write_text(payload, encoding="utf-8")
        assert tmp.read_text(encoding="utf-8") == payload
        tmp.replace(path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


@app.command("page-run")
def page_run(
    series: str = typer.Option(..., "--series", help="The series the batch belongs to."),
    slug: str = typer.Option(
        ..., "--batch",
        help="The page cluster's slug; loads questions/_<series>_page_<slug>.json "
             "(e.g. --batch yuji_itadori)."),
    dry_run: bool = typer.Option(
        False, "--dry-run",
        help="Validate the batch and print what would be asked. Calls nothing."),
    out: Path = typer.Option(
        None, "--out",
        help="Write the run folder here instead of reports/page-campaign/."),
) -> None:
    """Score one page campaign's question batch against the live server.

    The page-driven accuracy loop: author ~100 questions about one wiki page
    and its siblings in `questions/_<series>_page_<slug>.json`, run this, triage
    every failure (gold error vs engine gap), fix or declare, re-run until 100%.
    Batches are excluded from the official bank by their `_` prefix.

    Exit codes: 0 at 100%, 2 while questions still fail (the loop scripts on
    this), 1 when the run is untrustworthy -- no server, a stale server, or a
    batch that does not validate. A bad score never crashes the command.
    """
    import logging

    from scriptengine.eval.canon_run import CanonRunError
    from scriptengine.eval.page_campaign import run as page_run_impl

    logging.disable(logging.INFO)

    try:
        result = page_run_impl(series=series, slug=slug, dry_run=dry_run,
                               out=out, log=console.print)
    except CanonRunError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    if result.get("dry_run"):
        return

    summary = result["summary"]
    table = Table(title=f"Page run: {result['meta']['run_id']}")
    table.add_column("")
    table.add_column("", justify="right")
    passed = sum(1 for r in result["results"] if r["passed"])
    total = len(result["results"])
    colour = "green" if result["complete"] else "red"
    table.add_row("questions passed", f"[{colour}]{passed}/{total}[/{colour}]")
    table.add_row("set questions exact",
                  f"{summary.get('exact_answers', 0)}/{summary.get('exact_of', 0)} "
                  f"({summary.get('exact_rate', 0):.1%})")
    if summary["fact_questions"]:
        table.add_row("fact answers present in the bundle",
                      f"{summary['fact_present']}/{summary['fact_questions']}")
    console.print(table)
    console.print(f"\n[bold]{result['folder'] / 'REPORT.md'}[/bold]")
    if not result["complete"]:
        raise typer.Exit(code=2)


@app.command("page-gen")
def page_gen(
    series: str = typer.Option(..., "--series", help="The series the page belongs to."),
    page: str = typer.Option(..., "--page", help="The wiki page title, e.g. 'Angel'."),
    out: Path = typer.Option(
        None, "--out",
        help="Write the batch there instead of questions/_<series>_page_<slug>.json."),
    verify_sheet: Path = typer.Option(
        None, "--verify-sheet",
        help="Write the verify sheet there instead of alongside the batch."),
    no_prose_scaffold: bool = typer.Option(
        False, "--no-prose-scaffold",
        help="Skip the coverage.json + verify.json scaffolds; keep the batch and decl."),
) -> None:
    """Generate the structured half of a page-campaign batch from `facts.db`.

    The regular questions (infobox identity, the per-battle block, roster sets)
    are a deterministic function of the store, so they are generated, numbered
    into the campaign batch without touching a hand-authored question, and
    paired with a decl fragment plus the prose pass's scaffolds:

      questions/_<series>_page_<slug>.json        the reconciled batch
      questions/_<series>_page_<slug>.decl.yaml   the roster declarations
      questions/_<series>_page_<slug>.coverage.json  the section-coverage ledger
      questions/_<series>_page_<slug>.verify.json    the verify sheet

    Exit 0 on success, 1 when the page cannot be generated or the batch fails
    validation.
    """
    import logging

    from scriptengine.config import load_overrides
    from scriptengine.eval import questions as Q
    from scriptengine.eval.page_gen import (
        PageGenError, run_page_gen, slug_of)

    logging.disable(logging.INFO)

    settings = get_settings()
    paths = series_paths(series, settings)
    overrides = load_overrides(paths)
    slug = slug_of(page)
    questions_root = settings.questions_root
    questions_root.mkdir(parents=True, exist_ok=True)
    base = f"_{series}_page_{slug}"
    batch_path = Path(out) if out else questions_root / f"{base}.json"
    decl_path = questions_root / f"{base}.decl.yaml"
    coverage_path = questions_root / f"{base}.coverage.json"
    verify_path = Path(verify_sheet) if verify_sheet else questions_root / f"{base}.verify.json"

    try:
        status = run_page_gen(
            paths, page, overrides, batch_path, decl_path, coverage_path,
            verify_path, no_prose_scaffold)
    except (PageGenError, Q.QuestionsError) as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error

    by_class = status["by_class"]

    table = Table(title=f"page-gen: {series} / {page}")
    table.add_column("")
    table.add_column("", justify="right")
    for cls in sorted(by_class):
        table.add_row(f"{cls} questions", str(by_class[cls]))
    table.add_row("structured questions", str(status["structured"]))
    table.add_row("rosters declared", str(status["rosters"]))
    table.add_row("auto-retires", str(status["auto_retires"]))
    table.add_row("hand-authored kept", str(status["hand_kept"]))
    table.add_row("collisions superseded", str(status["superseded"]))
    if not no_prose_scaffold:
        table.add_row("uncovered sections", str(len(status["uncovered"])))
    console.print(table)
    for retire in status["retires"]:
        console.print(f"  [dim]retired: {retire['question']} -- {retire['reason']}[/dim]")
    console.print(f"[bold]batch[/bold]: {batch_path}")
    console.print(f"[bold]decl[/bold]: {decl_path}")
    if not no_prose_scaffold:
        console.print(f"[bold]coverage[/bold]: {coverage_path}")
        console.print(f"[bold]verify[/bold]: {verify_path}")


def _flush_report(report_path: Path, report: dict) -> None:
    """Atomically persist the sweep report (tmp + rename).

    The sweep is resumable via the report's `pages` (no-error rows are
    skipped); a mid-run reboot otherwise loses every in-memory row. Flushing
    every 50 pages (and after every error) bounds the re-sweep cost of a
    crash to ~50 idempotent pages instead of the whole run."""
    from datetime import date

    tmp = report_path.with_suffix(report_path.suffix + ".tmp")
    report["updated"] = date.today().isoformat()
    tmp.write_text(json.dumps(report, indent=2, ensure_ascii=False),
                   encoding="utf-8")
    tmp.replace(report_path)


@app.command("page-sweep")
def page_sweep(
    series: str = typer.Option(..., "--series", help="The series to sweep."),
    tier: str = typer.Option(
        "b", "--tier", help="a = characters, b = character-centric non-characters."),
    include: str = typer.Option(
        "", "--include",
        help="Comma-separated extra titles (e.g. the redos the store types unknown)."),
    force: bool = typer.Option(
        False, "--force", help="Re-sweep pages already in the report."),
    limit: int = typer.Option(
        0, "--limit", help="Sweep at most N pages this run (0 = all that remain)."),
    out: Path = typer.Option(
        None, "--out", help="Write the report there instead of alongside the batches."),
    shard: int = typer.Option(
        0, "--shard",
        help="Shard index (0-based). With --shards N, sweep only the pages whose "
             "stable hash lands on this shard; N such processes (each into its own "
             "--out report) then cover the whole tier concurrently."),
    shards: int = typer.Option(
        1, "--shards",
        help="Total shard count for a concurrent sweep; see --shard."),
) -> None:
    """Run `page-gen` across a whole page tier, writing each page's artifacts
    plus a per-page status report. Resumable: pages already swept (no error) are
    skipped unless `--force`. A page that fails is recorded with its error and
    the sweep continues, so one bad page never aborts the tier. For the
    concurrent split, `--shard K --shards N --out <report-K>` per process: the
    shards are disjoint and stable, so merge the reports afterwards
    (tools/marvel/merge_sweep_shards.py)."""
    import logging
    from datetime import date

    from scriptengine.config import load_overrides
    from scriptengine.eval.page_gen import (
        PageGenError, page_set, run_page_gen, shard_of, slug_of)
    from scriptengine.stores.facts import FactStore

    logging.disable(logging.INFO)

    settings = get_settings()
    paths = series_paths(series, settings)
    overrides = load_overrides(paths)
    store = FactStore(paths.facts_db)
    try:
        include_list = [t for t in (include or "").split(",") if t.strip()]
        titles = page_set(store, tier, include_list)
    except PageGenError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error
    finally:
        store.close()

    if shards > 1:
        if not 0 <= shard < shards:
            console.print(
                f"[red]--shard {shard} is out of range for --shards {shards} "
                f"(expected 0..{shards - 1})[/red]")
            raise typer.Exit(code=1)
        titles = [t for t in titles if shard_of(t, shards) == shard]

    questions_root = settings.questions_root
    questions_root.mkdir(parents=True, exist_ok=True)
    report_path = (out if out
                   else questions_root / f"_{series}_page_sweep_{tier}.report.json")
    report = (json.loads(report_path.read_text(encoding="utf-8"))
              if report_path.exists()
              else {"series": series, "tier": tier, "pages": []})
    done = {p["page"] for p in report["pages"] if not p.get("error")}

    swept = 0
    errors = 0
    for title in titles:
        if limit and swept >= limit:
            break
        if title in done and not force:
            continue
        slug = slug_of(title)
        base = f"_{series}_page_{slug}"
        batch_path = questions_root / f"{base}.json"
        decl_path = questions_root / f"{base}.decl.yaml"
        coverage_path = questions_root / f"{base}.coverage.json"
        verify_path = questions_root / f"{base}.verify.json"
        try:
            status = run_page_gen(
                paths, title, overrides, batch_path, decl_path,
                coverage_path, verify_path)
        except Exception as error:  # record and continue; the sweep is resilient
            status = {"page": title, "error": f"{type(error).__name__}: {error}"}
        row = {k: v for k, v in status.items() if k != "retires"}
        index = next(
            (i for i, p in enumerate(report["pages"]) if p["page"] == title), None)
        if index is None:
            report["pages"].append(row)
        else:
            report["pages"][index] = row
        swept += 1
        if row.get("error"):
            errors += 1
            console.print(f"[red]  {title}: {row['error']}[/red]")
            _flush_report(report_path, report)  # never lose a failed page
        else:
            console.print(f"[dim]  {title}: {row['structured']} structured, "
                          f"{len(row['uncovered'])} uncovered[/dim]")
            if swept % 50 == 0:
                _flush_report(report_path, report)

    report["updated"] = date.today().isoformat()
    _flush_report(report_path, report)
    total_structured = sum(
        p.get("structured", 0) for p in report["pages"] if not p.get("error"))
    console.print(
        f"swept {swept} page(s) this run ({errors} errors); "
        f"report holds {len(report['pages'])} pages, {total_structured} structured Qs")
    console.print(f"[bold]report[/bold]: {report_path}")


@app.command("page-merge")
def page_merge(
    series: str = typer.Option(..., "--series", help="The series the decl belongs to."),
    batch: str = typer.Option(
        ..., "--batch",
        help="The page cluster's slug; merges questions/_<series>_page_<slug>.decl.yaml "
             "(e.g. --batch angel)."),
    decl: Path = typer.Option(
        None, "--decl",
        help="Merge this decl file instead of the cluster's default."),
) -> None:
    """Merge a page-gen decl fragment into `series/<series>/overrides.yaml`.

    Text-insert only: the house comments in `overrides.yaml` survive, duplicate
    roster names are skipped, and the result is re-parsed before it is written.
    Exit 0 on success, 1 when the merge or its validation fails.
    """
    from datetime import date

    from scriptengine.eval.page_gen import PageGenError, _decl_rosters, merge_decl

    settings = get_settings()
    paths = series_paths(series, settings)
    decl_path = (Path(decl) if decl
                 else settings.questions_root / f"_{series}_page_{batch}.decl.yaml")
    if not decl_path.exists():
        console.print(f"[red]no decl at {decl_path}[/red]")
        raise typer.Exit(code=1)
    try:
        inserted = merge_decl(
            decl_path, paths.overrides,
            f"# ── page-gen: {batch} ({date.today().isoformat()}) ──")
    except PageGenError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from error
    total = len(_decl_rosters(decl_path))
    console.print(
        f"merged {inserted}/{total} roster(s) from {decl_path.name} into {paths.overrides}")
    if total - inserted:
        console.print(f"[dim]{total - inserted} skipped (already declared)[/dim]")
    console.print(
        "[dim]overrides.yaml reloads per request -- no server restart needed.[/dim]")


@app.command("list")
def list_series() -> None:
    """Show every series present on disk and what has been built for it."""
    settings = get_settings()
    root = settings.series_root

    table = Table(title="Series")
    for column in ("name", "pages", "facts.db", "vectors"):
        table.add_column(column)

    found = False
    if root.exists():
        for entry in sorted(p for p in root.iterdir() if p.is_dir()):
            found = True
            paths = series_paths(entry.name, settings)
            pages = (
                len(list(paths.wikitext.glob("*.json"))) if paths.wikitext.exists() else 0
            )
            table.add_row(
                entry.name,
                str(pages),
                "yes" if paths.facts_db.exists() else "no",
                "yes" if paths.vectors.exists() else "no",
            )

    if not found:
        console.print("[dim]No series yet. Start with `crawl`.[/dim]")
        return
    console.print(table)


@app.command()
def config() -> None:
    """Print effective settings, after env and `.env` overrides."""
    settings = get_settings()
    dumped = settings.model_dump()
    dumped["device (resolved)"] = settings.resolved_device()
    console.print_json(json.dumps(dumped, default=str))


@app.command("transcripts-import")
def transcripts_import(
    series: str = typer.Option(..., "--series"),
    refresh: bool = typer.Option(
        False, "--refresh", help="Re-download even when the local raw export's hash matches."
    ),
) -> None:
    """Import the anime's closed captions (SubArchivist) into the dialogue store.

    Phase 1 of plan/JJK_TRANSCRIPTS_PLAN.md: campaign-neutral, no GPU, no gates.
    Idempotent: unchanged exports are reused by hash; --refresh forces a download.
    """
    from scriptengine.transcripts import import_series

    paths = series_paths(series)
    summary = import_series(paths, refresh=refresh)
    console.print(
        f"[green]{summary['episodes']} episodes imported: {summary['lines']} dialogue lines, "
        f"{summary['signs']} sign lines.[/green]"
    )
    console.print(f"Store: {summary['db']}")
    console.print(
        "[dim]Speaker labels are the archive's best effort; re-import when the anime adds "
        "episodes (hash-compare skips unchanged seasons).[/dim]"
    )


@app.command()
def transcript(
    series: str = typer.Option(..., "--series"),
    episode: int = typer.Option(None, "--episode", help="Episode number (1-47)."),
    movie: bool = typer.Option(False, "--movie", help="The JJK0 movie transcript."),
    from_t: str = typer.Option(None, "--from", help="Start at MM:SS."),
    to_t: str = typer.Option(None, "--to", help="Stop at MM:SS."),
) -> None:
    """Print an episode's closed captions as [ts] speaker: text."""
    from scriptengine.transcripts import transcript_text

    if movie:
        target = "M1"
    elif episode is not None:
        target = str(episode)
    else:
        console.print("[red]Give --episode N or --movie.[/red]")
        raise typer.Exit(code=1)
    text = transcript_text(series_paths(series), target, from_t, to_t)
    if not text:
        console.print(f"[red]No transcript for {target}. Run `transcripts-import` first.[/red]")
        raise typer.Exit(code=1)
    console.print(text)


@app.command()
def dialogue(
    series: str = typer.Option(..., "--series"),
    character: str = typer.Option(..., "--character", help="Character name (aliases like Itadori->Yuji are applied)."),
    episode: int = typer.Option(None, "--episode", help="Restrict to one episode."),
    limit: int = typer.Option(0, "--limit", help="Cap the number of lines (0 = all)."),
) -> None:
    """A character's lines from the anime's closed captions, alias-aware."""
    from scriptengine.transcripts import dialogue_lines

    rows = dialogue_lines(series_paths(series), character, None if episode is None else str(episode), limit)
    console.print(
        f"[dim]{character}: {len(rows)} line(s). Labels are the archive's best effort "
        "(generic labels like Student/Woman are kept as-is).[/dim]"
    )
    for ep, ts, speaker, text in rows:
        console.print(f"[{ep} {ts}] {speaker}: {text}")


@app.command("transcripts-embed")
def transcripts_embed(
    series: str = typer.Option(..., "--series"),
    force: bool = typer.Option(
        False, "--force", help="Re-embed even when the manifest is unchanged."
    ),
) -> None:
    """Embed the dialogue lines into a separate Qdrant directory (Phase 2).

    GPU job under the one-copy rule: stop the :8000 service (or run it on CPU)
    first, restart it after. Idempotent - unchanged manifests skip the embed.
    """
    from scriptengine.transcripts import embed_series

    summary = embed_series(series_paths(series), force=force)
    if summary.get("skipped"):
        console.print(
            f"[green]Unchanged since the last embed ({summary['points']} points) - skipped. "
            "Use --force to re-embed.[/green]"
        )
    else:
        console.print(
            f"[green]{summary['embedded']} lines embedded on {summary['device']} "
            f"with {summary['model']} -> {summary['dir']}[/green]"
        )


@app.command("transcript-search")
def transcript_search(
    series: str = typer.Option(..., "--series"),
    query: str = typer.Argument(..., help="What the line says or is about."),
    limit: int = typer.Option(10, "--limit"),
    episode: str = typer.Option(
        None, "--episode", help="Restrict to one episode (1-47, or M1 for the movie)."
    ),
) -> None:
    """Semantic search over the anime's dialogue (separate transcript collection).

    GPU job under the one-copy rule, same as transcripts-embed.
    """
    from scriptengine.transcripts import search_series

    hits, warnings = search_series(series_paths(series), query, limit=limit, episode=episode)
    for warning in warnings:
        console.print(f"[yellow]STALE: {warning} - re-run transcripts-embed[/yellow]")
    for hit in hits:
        speaker = hit["speaker"] or "[sign]"
        console.print(f"{hit['episode']} [{hit['ts']}] {speaker} ({hit['score']}): {hit['text']}")


def main() -> None:
    app()


if __name__ == "__main__":
    # canon_gold's scorer prints raw CJK (kanji identity answers) to stdout; on a
    # Windows cp1252 console that raises UnicodeEncodeError unless stdout is
    # UTF-8. canon_gold.main() reconfigures itself, but the CLI entry never runs
    # that path, so force it here (page-run, canon-run, etc.).
    for _stream in (sys.stdout, sys.stderr):
        _reconfigure = getattr(_stream, "reconfigure", None)
        if _reconfigure is not None:
            _reconfigure(encoding="utf-8", errors="replace")
    sys.exit(app())
