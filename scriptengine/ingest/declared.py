"""Lines whose class the wiki's own declarations give, so no model is asked.

Three declarations in overrides.yaml say "every line here is this class,
whatever the line says" (`ledger.apply_declared_classes` has the history):

    line_classes:              {trivia: [Quotes, Lyrics]}             a heading
    line_classes_by_page_type: {trivia: [character_image_gallery]}    a page type
    line_classes_by_opening:   {trivia: ["“ |"]}                      how a line starts

On Made in Abyss they were declared at the END of the campaign, after the
model had classed those lines four ways, written claims for the ones it
called events, and read each of them two or three times more in the check.
This is the one definition of which lines they cover, read by the class pass
BEFORE it asks the model (`meaning.extract_series`) and by the ledger after
it, so the two can never disagree about a line.

Without a declaration nothing here selects anything.
"""

from __future__ import annotations

from typing import Any

from scriptengine.stores.facts import MEANING_CLASSES, FactStore


def quote_alone(line: str) -> bool:
    """False for a lead line that runs the opening quote and the article's
    first sentence together ("“ | ... | ” / —Reg / Nishagora is a member
    of..."): that line is the article's, and only a line that is the quote
    alone takes the declared class."""
    parts = [part.strip() for part in line.split(" / ")]
    credit = next((at for at, part in enumerate(parts) if part.startswith("—")), None)
    return not (credit is not None and any(len(part.split()) >= 4 for part in parts[credit + 1:]))


class DeclaredClasses:
    """Which class, if any, a line's place or opening declares."""

    def __init__(self, store: FactStore, overrides: dict[str, Any] | None) -> None:
        overrides = overrides or {}
        by_heading = overrides.get("line_classes") or {}
        by_type = overrides.get("line_classes_by_page_type") or {}
        self.by_opening: dict[str, list[str]] = {
            str(wanted): [str(opening) for opening in openings or []]
            for wanted, openings in (overrides.get("line_classes_by_opening") or {}).items()
        }
        for wanted in {*by_heading, *by_type, *self.by_opening}:
            if wanted not in MEANING_CLASSES:
                raise ValueError(f"line_classes: {wanted!r} is not one of {MEANING_CLASSES}")
        connection = store.connection
        self.sections: dict[int, str] = {}
        for wanted, titles in by_heading.items():
            for title in titles or []:
                # The heading itself, and what sits under it ("Lyrics / English").
                for row in connection.execute(
                    "SELECT id FROM sections WHERE title = ? COLLATE NOCASE OR breadcrumb LIKE ? OR breadcrumb LIKE ?",
                    (str(title), f"{title} / %", f"% / {title} / %"),
                ):
                    self.sections.setdefault(int(row[0]), str(wanted))
        self.pages: dict[str, str] = {}
        for wanted, page_types in by_type.items():
            for page_type in page_types or []:
                for row in connection.execute("SELECT title FROM documents WHERE page_type = ?", (str(page_type),)):
                    self.pages.setdefault(row[0], str(wanted))

    def __bool__(self) -> bool:
        return bool(self.sections or self.pages or self.by_opening)

    def of_place(self, section_id: int, doc_title: str) -> str | None:
        """The class every line of this section holds, or None."""
        return self.sections.get(section_id) or self.pages.get(doc_title)

    def of_opening(self, line: str) -> str | None:
        line = line.lstrip()
        for wanted, openings in self.by_opening.items():
            if any(line.startswith(opening) for opening in openings) and quote_alone(line):
                return wanted
        return None

    def of_line(self, section_id: int, doc_title: str, line: str) -> str | None:
        return self.of_place(section_id, doc_title) or self.of_opening(line)
