"""The anime store's checks that need no frame, and the two-of-three rule."""

from __future__ import annotations

from scriptengine import anime_check


def test_a_name_called_out_is_not_the_speaker():
    assert anime_check._called_out("Riko", "Riko!")
    assert anime_check._called_out("Reg", "Wait, Reg!")
    assert anime_check._called_out("Reg", "Reg, come here.")
    # Speaking of oneself in a sentence is not calling out.
    assert not anime_check._called_out("Riko", "I am Riko of the Belchero Orphanage.")
    assert not anime_check._called_out("Reg", "Regardless, we go.")


def test_a_second_look_differs_on_people_or_on_a_speaker():
    first = {"shot": 5, "characters": ["Riko", "Reg"], "action": "They walk."}
    same = {"described": {"characters": ["Reg", "Riko"], "action": "Two children walk."}, "speakers": {"7": "Riko"}}
    assert not anime_check._differs(first, {"7": "Riko"}, same)
    assert anime_check._differs(first, {"7": "Reg"}, same)
    other = {"described": {"characters": ["Riko", "Nat"], "action": "x"}, "speakers": {}}
    assert anime_check._differs(first, {}, other)
    # A shot the first pass never described always differs.
    assert anime_check._differs({"shot": 5, "characters": [], "action": ""}, {}, same)
