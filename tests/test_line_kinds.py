"""The line sort, the end sort, the rule files and the resolve builders (resolve lab, 2026-11-25). No model."""

import inspect

from scriptengine.ingest import claims, line_kinds, resolve


def test_kinds_of_reads_the_words():
    assert line_kinds.kinds_of("Both groups move forward.")[0] == "two_groups"
    assert "possessive" in line_kinds.kinds_of("Mira breaks her arm.")
    assert "family" in line_kinds.kinds_of("The villagers deceived her mother.")
    assert "one_member" in line_kinds.kinds_of("One of the knights attacks.")
    assert line_kinds.kinds_of("Kade leaves the city.") == ("plain",)


def test_kinds_of_ignores_citations():
    assert line_kinds.kinds_of("Kade leaves the city.(Chapter 12)") == ("plain",)


def test_end_kind():
    cases = {
        "both groups": "two_groups", "the two teams": "two_groups", "the rest of the group": "subset",
        "one of the guards": "one_member", "the team": "group", "her mother": "family",
        "her arm": "possessive", "the boy's embarrassment": "possessive", "it": "pointer", "they": "pointer",
        "the creature": "description",
    }
    for words, kind in cases.items():
        assert line_kinds.end_kind(words) == kind, words


def test_is_unnamed_leaves_plain_things():
    assert line_kinds.is_unnamed("they")
    assert line_kinds.is_unnamed("the creature")
    assert line_kinds.is_unnamed("a flock of them")
    assert line_kinds.is_unnamed("her arm")
    assert not line_kinds.is_unnamed("a cliff")
    assert not line_kinds.is_unnamed("the elevator")
    assert not line_kinds.is_unnamed("that they should talk now")
    assert not line_kinds.is_unnamed("Kade")


def test_every_kind_has_a_rule_file_with_both_parts():
    files = set(line_kinds.RULE_FILE.values()) | set(line_kinds.END_FILE.values())
    for name in files:
        assert line_kinds.rule_part(name, "When resolving"), name
    assert line_kinds.rule_part("group", "When extracting")
    assert line_kinds.rule_part("no_such_file", "When extracting") == ""


def test_extracting_rules_gives_each_file_once():
    notes = line_kinds.extracting_rules({"two_groups", "subset", "group"})
    assert notes == line_kinds.rule_part("group", "When extracting")
    assert line_kinds.extracting_rules({"plain"}) == ""


def test_by_kind_is_off_by_default():
    assert inspect.signature(claims.extract_series).parameters["by_kind"].default is False


def test_build_follows_the_rulings():
    # a whole body is the person; a part keeps the owner's name (owner ruling 2026-11-25)
    assert resolve.build("possessive", {"owner": "Kade", "means": "owner"}, "his body") == ["Kade"]
    assert resolve.build("possessive", {"owner": "Mira", "means": "thing"}, "her arm") == ["Mira's arm"]
    assert resolve.build("possessive", {"owner": "Mira", "means": "people", "people": ["Kade", "Sela"]}, "her friends") == ["Kade", "Sela"]
    # a relative is named when the facts say who
    assert resolve.build("family", {"owner": "Mira", "person": "Hoke"}, "her father") == ["Hoke"]
    assert resolve.build("family", {"owner": "Mira", "person": ""}, "her father") == ["Mira's father"]
    # a group is the characters it means in that sentence
    assert resolve.build("two_groups", {"is": ["Mira", "Kade", "Sela"]}, "both groups") == ["Mira", "Kade", "Sela"]
    assert resolve.build("group", {"is": [], "phrase": "a troupe of pilgrims"}, "the group") == ["a troupe of pilgrims"]
    assert resolve.build("one_member", {"is": [], "one": "an arm", "owner": "Mira"}, "one of her arms") == ["one of Mira's arms"]
    assert resolve.build("pointer", {"kind": "thing", "phrase": "the end of the tunnel"}, "it") == ["the end of the tunnel"]
    assert resolve.build("description", {"kind": "named thing", "is": ["Grey Wraith"]}, "the beast") == ["Grey Wraith"]


def test_a_whole_body_is_the_owner_whatever_means_says():
    # Qwen answered "thing" for "ravaged her body" (v3 run, 2026-11-25); the ruling holds in code
    assert resolve.build("possessive", {"owner": "Mira", "means": "thing"}, "her body") == ["Mira"]
    assert resolve.build("possessive", {"owner": "Kade", "means": "thing"}, "his own self") == ["Kade"]
    assert resolve.build("possessive", {"owner": "Mira", "means": "thing"}, "her body armor") == ["Mira's body armor"]


class _Pool:
    def node_of(self, name):
        return (1, name) if name in ("The Wardens", "Kade", "Sela", "Hoke") else None


class _Scenes:
    members = {"The Wardens": ["Kade", "Sela", "Hoke"]}


class _Context:
    pool, scenes = _Pool(), _Scenes()


def test_a_group_page_for_people_becomes_its_members():
    card = resolve.scene.Card(chapters=["Ch 1"], present=["Kade", "Sela", "Mira"])
    got = resolve.members_of(["The Wardens"], "pointer", {"kind": "named thing"}, "they", card, _Context())
    assert got == ["Kade", "Sela"]           # the members in the chapter
    none_here = resolve.scene.Card(chapters=["Ch 1"], present=["Mira"])
    assert resolve.members_of(["The Wardens"], "group", {}, "the team", none_here, _Context()) == ["Kade", "Sela", "Hoke"]
    # "the name The Wardens" means the name, not the people
    assert resolve.members_of(["The Wardens"], "description", {"kind": "named thing"}, "the name", card, _Context()) == ["The Wardens"]
