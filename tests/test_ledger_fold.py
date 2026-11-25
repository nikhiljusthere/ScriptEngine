"""A reader's name with macrons finds the page titled without them, and an ambiguous fold finds nothing (2026-11-26)."""

import sqlite3

from scriptengine import ledger


class _Store:
    def __init__(self, names, aliases=()):
        self.connection = sqlite3.connect(":memory:")
        self.connection.execute("CREATE TABLE nodes (id INTEGER PRIMARY KEY, name TEXT, is_resolved INTEGER)")
        self.connection.execute("CREATE TABLE aliases (alias TEXT, node_id INTEGER)")
        for i, n in enumerate(names, 1):
            self.connection.execute("INSERT INTO nodes VALUES (?, ?, 1)", (i, n))
        for alias, i in aliases:
            self.connection.execute("INSERT INTO aliases VALUES (?, ?)", (alias, i))


def test_macrons_fold_to_the_page():
    store = _Store(["Jotaro", "Sekishūsai Yagyu"], [("Sekishūsai", 2)])
    assert ledger._node(store, "Jōtarō") == (1, "Jotaro")
    assert ledger._node(store, "Sekishusai") == (2, "Sekishūsai Yagyu")
    assert ledger._node(store, "jotaro") == (1, "Jotaro")


def test_an_ambiguous_fold_finds_nothing():
    store = _Store(["Ōno", "Ono"])
    assert ledger._node(store, "Óno") is None
    assert ledger._node(store, "Nobody") is None
