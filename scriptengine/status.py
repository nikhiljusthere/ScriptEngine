"""Where a series stands, counted from what is on disk. No model, no server.

    python -m scriptengine.cli status --series mia

A campaign's claims drift from its stores: a pass is re-run, a page is
re-crawled, and the number in a report is the number from last Tuesday. This
reads the stores and says what is true now, layer by layer, with the
denominator beside every numerator. It is what a "100%" claim has to be read
off, and what `reports/<series>/STATUS.md` is written from.

It reports what was *read* and *stored*. It cannot say a stored row is right;
that takes a person reading rows against their source, and the sample audits
that did so are listed from `reports/<series>/audits/` when there are any.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from scriptengine.config import SeriesPaths


def _count(connection: sqlite3.Connection, sql: str, arguments: tuple = ()) -> int:
    try:
        return int(connection.execute(sql, arguments).fetchone()[0] or 0)
    except sqlite3.OperationalError:
        return 0


def _share(part: int, whole: int) -> str:
    return f"{100 * part / whole:.2f}%" if whole else "n/a"


def collect(paths: SeriesPaths, reports_root: Path) -> dict[str, Any]:
    from scriptengine.ingest import events
    from scriptengine.ingest import meaning as meaning_pass
    from scriptengine.stores.facts import FactStore

    out: dict[str, Any] = {"series": paths.name}
    manifest = json.loads(paths.manifest.read_text(encoding="utf-8")) if paths.manifest.exists() else {}
    reasons: dict[str, int] = {}
    for skipped in manifest.get("skipped") or []:
        reasons[skipped.get("reason", "?")] = reasons.get(skipped.get("reason", "?"), 0) + 1
    out["pages"] = {
        "on_wiki": manifest.get("pages_enumerated"), "on_disk": manifest.get("pages_on_disk"),
        "skipped": manifest.get("pages_skipped"), "skipped_by_reason": reasons,
        "failed": manifest.get("pages_failed"), "crawled_at": manifest.get("crawled_at"),
    }
    with FactStore(paths.facts_db) as store:
        c = store.connection
        store.ensure_events()
        store.ensure_meaning()
        pages, by_page = events.scope_plan(store, "all")
        units, scope = meaning_pass.plan(store)
        sentences = scope["sentences"]
        section_ids = {u.section_id for u in units}
        typed = _count(c, "SELECT COUNT(*) FROM documents WHERE page_type IS NOT NULL AND page_type != 'unknown'")
        documents = _count(c, "SELECT COUNT(*) FROM documents")
        out["structure"] = {
            "documents": documents, "typed": typed,
            "sections": _count(c, "SELECT COUNT(*) FROM sections"),
            "facts": _count(c, "SELECT COUNT(*) FROM facts"),
            "edges": _count(c, "SELECT COUNT(*) FROM edges"),
            "edges_typed": _count(c, "SELECT COUNT(*) FROM edges WHERE relation != 'mentions'"),
            "category_edges": _count(c, "SELECT COUNT(*) FROM edges WHERE provenance LIKE 'category:%'"),
            "aliases": _count(c, "SELECT COUNT(*) FROM aliases"),
            "chunks": _count(c, "SELECT COUNT(*) FROM chunks"),
        }
        read_pages = {
            row[0] for row in c.execute(
                # With or without a second reading: the suffix says how it was read.
                "SELECT arc_key FROM events_read WHERE prompt_version LIKE ?", (events.PROMPT_VERSION + "%",)
            )
        } if _count(c, "SELECT COUNT(*) FROM sqlite_master WHERE name = 'events_read'") else set()
        event_rows = _count(c, "SELECT COUNT(*) FROM events")
        out["events"] = {
            "pages_in_scope": len(pages), "pages_read": len(read_pages & set(pages)),
            "rows": event_rows,
            "on_time_axis": _count(c, "SELECT COUNT(*) FROM events WHERE arc_index IS NOT NULL"),
            "ambiguous_participant": _count(c, "SELECT COUNT(*) FROM events WHERE subject_node IS NULL OR object_node IS NULL"),
            "by_verb": {row[0]: row[1] for row in c.execute("SELECT verb, COUNT(*) FROM events GROUP BY verb ORDER BY 2 DESC")},
        }
        # Counted the way the pass decides what is owed: a sentence is read
        # when its row is the one today's request would give.
        stored, pool = meaning_pass.stored_keys(store), meaning_pass.NamePool(store)
        meaning_rows = sum(len(u.sentences) for u in units if meaning_pass.unit_is_read(u, stored, pool))
        out["meaning"] = {
            "sentences_in_scope": sentences, "of_which_leads": scope.get("lead_sentences", 0),
            "rows": meaning_rows,
            "stored": _count(c, "SELECT COUNT(*) FROM meaning"),
            "classified": _count(c, "SELECT COUNT(*) FROM meaning WHERE class IS NOT NULL"),
            "by_class": {(row[0] or "unclassified"): row[1] for row in c.execute("SELECT class, COUNT(*) FROM meaning GROUP BY class ORDER BY 2 DESC")},
            "with_participants": _count(c, "SELECT COUNT(*) FROM meaning WHERE participants IS NOT NULL"),
            "with_chapter": _count(c, "SELECT COUNT(*) FROM meaning WHERE chapter IS NOT NULL"),
            "on_time_axis": _count(c, "SELECT COUNT(*) FROM meaning WHERE arc_index IS NOT NULL"),
            "event_lines": _count(c, "SELECT COUNT(*) FROM meaning WHERE class = 'event'"),
            "event_lines_placed": _count(c, "SELECT COUNT(*) FROM meaning WHERE class = 'event' AND arc_index IS NOT NULL"),
            # Why an event line has no place: it cites a work that is not on
            # the axis (a side story has no number among the chapters), or it
            # cites nothing and its page is not on the axis either.
            "unplaced_by_cited_work": {
                (row[0] or "no citation"): row[1] for row in c.execute(
                    "SELECT CASE WHEN chapter IS NULL THEN NULL"
                    " WHEN chapter GLOB '[0-9]*' THEN 'a numbered chapter the axis has no page for'"
                    " ELSE 'cites ' || RTRIM(RTRIM(chapter, '0123456789.'), ' ') END AS cause, COUNT(*)"
                    " FROM meaning WHERE class = 'event' AND arc_index IS NULL GROUP BY cause ORDER BY 2 DESC"
                )
            },
            "units": len(units), "sections": len([i for i in section_ids if i > 0]),
        }
        from scriptengine.ingest import claims as claims_pass

        out["claims"] = claims_pass.coverage(store)
        # Who wrote each claim as it stands: the extraction model, a reader's
        # verdict from the ledger, or the rule that puts a clause back.
        out["claims"]["by_reader"] = _count(c, "SELECT COUNT(*) FROM claims WHERE model = 'reader' AND none_reason IS NULL")
        out["claims"]["by_rule"] = _count(c, "SELECT COUNT(*) FROM claims WHERE model = 'rule' AND none_reason IS NULL")
        out["abilities"] = {
            "rows": _count(c, "SELECT COUNT(*) FROM abilities"),
            "characters": _count(c, "SELECT COUNT(DISTINCT character) FROM abilities"),
            "from_headings": _count(c, "SELECT COUNT(*) FROM abilities WHERE model = 'headings'"),
        }
        from scriptengine import ledger

        out["reviewed"] = ledger.reviewed_counts(store)
        tables = {row[0] for row in store.connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if "readings" in tables:
            from scriptengine.ingest import reader

            out["readings"] = {}
            for layer in ("claims", "meaning", "states"):
                if layer == "states" and "states" not in tables:
                    continue
                # A row corrected since has a new key: what is counted is the
                # readings on rows as they stand, so the applied ones show as unread.
                counts = reader.settle(store, layer)["counts"]
                if layer == "claims":
                    # A row a reader corrected or added has no model reading
                    # of its own: it is ruled on, not unread.
                    by_reader = _count(c, "SELECT COUNT(*) FROM claims WHERE model IN ('reader', 'rule') AND none_reason IS NULL")
                    counts["by a reader"] = min(by_reader, counts.get("unread", 0))
                    counts["unread"] = counts.get("unread", 0) - counts["by a reader"]
                if any(name != "unread" for name in counts):
                    out["readings"][layer] = counts
        if "flashbacks" in tables:
            from scriptengine.ingest import flashback

            out["flashbacks"] = flashback.coverage(store)
        if "states" in tables:
            from scriptengine.ingest import states

            out["states"] = states.coverage(store)
        relation_columns = {row[1] for row in c.execute("PRAGMA table_info(relations)")}
        out["verified"] = {
            "events_yes": _count(c, "SELECT COUNT(*) FROM events WHERE verified = 1"),
            "events_no": _count(c, "SELECT COUNT(*) FROM events WHERE verified = 0"),
            "relations_yes": _count(c, "SELECT COUNT(*) FROM relations WHERE verified = 1") if "verified" in relation_columns else 0,
            "relations_no": _count(c, "SELECT COUNT(*) FROM relations WHERE verified = 0") if "verified" in relation_columns else 0,
        }
        out["relations"] = {
            "rows": _count(c, "SELECT COUNT(*) FROM relations"),
            "characters": _count(c, "SELECT COUNT(DISTINCT character) FROM relations"),
        }
    audit = paths.root / "audit" / "report.json"
    if audit.exists():
        try:
            data = json.loads(audit.read_text(encoding="utf-8"))
            out["audit"] = {k: data[k] for k in data if isinstance(data[k], (int, float, str))}
        except ValueError:
            pass
    fidelity = reports_root / paths.name / "render_diff.json"
    if fidelity.exists():
        out["fidelity"] = json.loads(fidelity.read_text(encoding="utf-8"))
    misses = reports_root / "span-recall" / paths.name / "index_misses.jsonl"
    if misses.exists():
        out["tier0_unreachable"] = sum(1 for line in misses.read_text(encoding="utf-8").splitlines() if line.strip())
    anime = paths.root / "anime.db"
    if anime.exists():
        db = sqlite3.connect(anime)
        out["anime"] = {
            "videos": _count(db, "SELECT COUNT(*) FROM videos"),
            "hours": round(_count(db, "SELECT SUM(duration) FROM videos") / 3600, 2),
            "shots": _count(db, "SELECT COUNT(*) FROM shots"),
            "shots_described": _count(db, "SELECT COUNT(*) FROM shots WHERE action IS NOT NULL AND action != ''"),
            "shots_in_a_scene": _count(db, "SELECT COUNT(*) FROM shots WHERE scene IS NOT NULL"),
            "scenes": _count(db, "SELECT COUNT(*) FROM scenes"),
            "spoken_lines": _count(db, "SELECT COUNT(*) FROM lines WHERE kind = 'line'"),
            "lines_with_speaker": _count(db, "SELECT COUNT(*) FROM lines WHERE kind = 'line' AND speaker IS NOT NULL AND speaker != ''"),
        }
        db.close()
        try:
            from scriptengine import anime_check

            state = anime_check.speaker_state(paths)["counts"]
            out["anime"]["lines_two_witnesses"] = state.get("words and a look", 0)
            out["anime"]["lines_looks_only"] = state.get("looks, words silent", 0)
            out["anime"]["lines_looks_against_words"] = state.get("looks against the words", 0)
            flags = anime_check.check(paths)
            out["anime"]["shots_flagged"] = len(flags["worklist"])
            out["anime"]["flags_answered"] = flags["settled"]
        except Exception:  # noqa: BLE001 - the transcripts or the looks are not on this machine
            pass
    pipeline = paths.root / "pipeline.json"
    if pipeline.exists():
        state = json.loads(pipeline.read_text(encoding="utf-8"))
        out["pipeline"] = {name: {"status": s.get("status"), "seconds": s.get("seconds")} for name, s in state.items()}
    audits = reports_root / paths.name / "audits"
    out["row_audits"] = sorted(p.name for p in audits.glob("*.md")) if audits.exists() else []
    return out


def render(status: dict[str, Any]) -> str:
    """The status as a page: every layer, numerator over denominator."""
    p, st = status["pages"], status["structure"]
    ev, me = status["events"], status["meaning"]
    lines = [
        f"# Status: `{status['series']}`", "",
        "Counted from the stores by `cli status`. A number here says what was read and stored, not that a stored row is right; the row audits at the end are where that was checked.", "",
        "| layer | have | of | share |", "|---|---:|---:|---:|",
        f"| pages on disk | {p['on_disk']} | {p['on_wiki']} on the wiki | {_share(p['on_disk'] or 0, p['on_wiki'] or 0)} |",
        f"| pages typed | {st['typed']} | {st['documents']} | {_share(st['typed'], st['documents'])} |",
    ]
    if "fidelity" in status:
        art = status["fidelity"]["article"]
        whole = sum(art.values())
        lines.append(f"| rendered article sentences held word for word | {art.get('held', 0)} | {whole} | {_share(art.get('held', 0), whole)} |")
    if "tier0_unreachable" in status:
        lines.append(f"| sentences outside every chunk (tier 0) | {status['tier0_unreachable']} | | must be 0 |")
    lines += [
        f"| pages read by the events pass | {ev['pages_read']} | {ev['pages_in_scope']} | {_share(ev['pages_read'], ev['pages_in_scope'])} |",
        f"| sentences with a meaning row | {me['rows']} | {me['sentences_in_scope']} ({me['of_which_leads']} in leads) | {_share(me['rows'], me['sentences_in_scope'])} |",
        f"| meaning rows given a class | {me['classified']} | {me['stored']} stored | {_share(me['classified'], me['stored'])} |",
        f"| events on the time axis | {ev['on_time_axis']} | {ev['rows']} | {_share(ev['on_time_axis'], ev['rows'])} |",
        f"| event lines on the time axis | {me['event_lines_placed']} | {me['event_lines']} | {_share(me['event_lines_placed'], me['event_lines'])} |",
    ]
    cl = status.get("claims") or {}
    if cl.get("distinct_lines"):
        lines += [
            f"| event lines read for what happens | {cl['read']} | {cl['distinct_lines']} | {_share(cl['read'], cl['distinct_lines'])} |",
            f"| event lines with at least one claim | {cl['with_claims']} | {cl['read']} read | {_share(cl['with_claims'], cl['read'])} |",
        ]
    if "audit" in status:
        a = status["audit"]
        for key, label in (("sentences_with_chapter", "sentences with a chapter"), ("sentences_with_episode", "sentences with an episode")):
            if key in a:
                lines.append(f"| {label} (audit) | | | {100 * float(a[key]):.1f}% |")
    lines += ["", "## Rows", "",
              f"- structure: {st['facts']} infobox facts, {st['edges']} edges ({st['edges_typed']} typed, {st['category_edges']} from categories), {st['aliases']} aliases, {st['chunks']} chunks",
              f"- events: {ev['rows']} ({', '.join(f'{v} {n}' for v, n in ev['by_verb'].items())}); {ev['ambiguous_participant']} with an unresolved participant",
              f"- meaning: {', '.join(f'{k} {v}' for k, v in me['by_class'].items())}; {me['with_participants']} with participants, {me['with_chapter']} with a chapter",
              f"- abilities: {status['abilities']['rows']} on {status['abilities']['characters']} characters ({status['abilities']['from_headings']} read from headings)",
              f"- relations: {status['relations']['rows']} on {status['relations']['characters']} characters"]
    if cl.get("claims"):
        lines.append(
            f"- claims: {cl['claims']} ({cl['both_ends_resolved']} with both ends a wiki page,"
            f" {cl['one_end_resolved']} with one, {cl['no_end_resolved']} with neither);"
            f" {cl.get('by_reader', 0)} stand as a reader corrected or added them,"
            f" {cl.get('by_rule', 0)} took their clause from the line by rule"
        )
    ver = status.get("verified") or {}
    if ver.get("events_yes") or ver.get("relations_yes"):
        lines.append(
            f"- second reading (`verified`): events {ver['events_yes']} yes, {ver['events_no']} no;"
            f" relations {ver['relations_yes']} yes, {ver['relations_no']} no."
            " A yes is a higher-confidence tier; a no is not a verdict, and no row is deleted on it"
        )
    reviewed = status.get("reviewed") or {}
    if reviewed:
        lines += ["", "## Rows a reader has ruled on", "",
                  "A row counts here when a verdict in the series' `ledger.jsonl` was applied to it."
                  " `unread` rows are as the model wrote them.", "",
                  "| table | kept | corrected | added | unread |", "|---|---:|---:|---:|---:|"]
        lines += [
            f"| {table} | {counts.get('kept', 0)} | {counts.get('corrected', 0)} | {counts.get('added', 0)} | {counts.get('unread', 0)} |"
            for table, counts in reviewed.items()
        ]
    readings = status.get("readings") or {}
    if readings:
        lines += ["", "## Second readings (`read-check`)", "",
                  "Rows read again against their whole section, with opposed tasks. `confirmed`: both readings"
                  " kept the row. `screened`: the first kept it and the second was not asked (it goes only to"
                  " rows the first would change). `by a reader`: corrected or added by a reader who outranks the"
                  " model's own second reading. `corrected` and `removed`: the readings reached that, and"
                  " the count is of rows still standing as they were, because the ledger's guards passed the"
                  " change over or a person ruled otherwise. `split`: they disagree. What was applied is in the ledger.", "",
                  "| layer | confirmed | screened | by a reader | corrected | removed | split | unread |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"]
        lines += [
            f"| {layer} | {c.get('confirmed', 0)} | {c.get('screened', 0)} | {c.get('by a reader', 0)} |"
            f" {c.get('corrected', 0)} | {c.get('removed', 0)} | {c.get('split', 0)} | {c.get('unread', 0)} |"
            for layer, c in readings.items()
        ]
    told_late = status.get("flashbacks") or {}
    if told_late:
        lines += ["", "## Told later than it happened", "",
                  "Lines with two times: the chapter that tells them, and the arc they come before. `order`: a"
                  " subsection of a chronology that cites later chapters than the ones after it. `heading`: a"
                  " subsection named as backstory. `words`: the line says \"flashback\" or \"years ago\";"
                  " counted only once ruled on in the ledger.", "",
                  "| found by | lines | counted | with a bound |", "|---|---:|---:|---:|"]
        lines += [
            f"| {basis} | {c['lines']} | {c['counted']} | {c['with_a_bound']} |" for basis, c in sorted(told_late.items())
        ]
    timeline = status.get("states") or {}
    if timeline.get("rows"):
        lines += ["", "## State timeline", "",
                  "| change | rows | checked |", "|---|---:|---:|"]
        lines += [
            f"| {name} | {c['rows']} | {c['checked']} |" for name, c in sorted(timeline["by_dimension"].items())
        ]
        lines += [f"| all | {timeline['rows']} | {timeline['checked']} |"]
    if me.get("unplaced_by_cited_work"):
        lines += ["", "## Event lines with no place on the time axis", ""]
        lines += [f"- {cause}: {count}" for cause, count in me["unplaced_by_cited_work"].items()]
    if p.get("skipped_by_reason"):
        lines += ["", "## Pages not on disk", ""] + [f"- {reason}: {count}" for reason, count in sorted(p["skipped_by_reason"].items(), key=lambda kv: -kv[1])]
    if "anime" in status:
        a = status["anime"]
        lines += ["", "## Anime", "",
                  "| | have | of | share |", "|---|---:|---:|---:|",
                  f"| shots described | {a['shots_described']} | {a['shots']} | {_share(a['shots_described'], a['shots'])} |",
                  f"| shots in a scene | {a['shots_in_a_scene']} | {a['shots']} | {_share(a['shots_in_a_scene'], a['shots'])} |",
                  f"| spoken lines with a speaker | {a['lines_with_speaker']} | {a['spoken_lines']} | {_share(a['lines_with_speaker'], a['spoken_lines'])} |",
                  *([f"| spoken lines where the words alone and a look at the frames name the same speaker | {a['lines_two_witnesses']} | {a['spoken_lines']} |"
                     f" {_share(a['lines_two_witnesses'], a['spoken_lines'])} |",
                     f"| spoken lines where two looks agree and the words gave no name | {a.get('lines_looks_only', 0)} | {a['spoken_lines']} |"
                     f" {_share(a.get('lines_looks_only', 0), a['spoken_lines'])} |",
                     f"| spoken lines where two looks agree against the words (left as they were) | {a.get('lines_looks_against_words', 0)} | {a['spoken_lines']} |"
                     f" {_share(a.get('lines_looks_against_words', 0), a['spoken_lines'])} |",
                     f"| shots a check still flags (answered by two later looks: {a['flags_answered']} flags) |"
                     f" {a['shots_flagged']} | {a['shots']} | {_share(a['shots_flagged'], a['shots'])} |"]
                    if "lines_two_witnesses" in a else []),
                  "", f"{a['videos']} videos, {a['hours']} hours, {a['scenes']} scenes."
                  " The looks at the frames are one kind of witness (the same model, the same frames);"
                  " the reading of the words alone is the other."]
    if "pipeline" in status:
        lines += ["", "## Pipeline", "", "| step | state | seconds |", "|---|---|---:|"]
        lines += [f"| {name} | {s['status']} | {s['seconds']} |" for name, s in status["pipeline"].items()]
    lines += ["", "## Row audits", ""]
    lines += [f"- `audits/{name}`" for name in status["row_audits"]] or ["None recorded. Until rows have been read against their source, the shares above are coverage, not correctness."]
    return "\n".join(lines) + "\n"
