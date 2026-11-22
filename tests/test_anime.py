"""The anime as a source: subtitles, shots and the guards on what the vision
model may say. No video, no model: the parsing and the checks."""

from __future__ import annotations

from scriptengine import anime
from scriptengine import anime_scenes as scenes

ASS = """[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:03.56,0:00:05.11,Default,,0,0,0,,Come on, Nat!
Dialogue: 0,0:08:18.35,0:08:22.35,Title TS,,0,0,0,,{\\an8\\pos(960,80)}The City on the Great Pit
Dialogue: 1,0:08:18.35,0:08:22.35,Title TS,,0,0,0,,{\\an8\\blur3}The City on the Great Pit
Dialogue: 0,0:22:00.80,0:23:30.30,OP,,0,0,0,,{\\p1}m 18 18 l 18 180 1920 180{\\p0}
Dialogue: 0,0:00:17.69,0:00:21.04,Default,Riko,0,0,0,,Well, at least help me carry\\Nthe relics, okay?
"""


class TestSubtitles:
    def test_lines_come_out_in_time_order_as_plain_text(self):
        events = anime.parse_ass(ASS)
        assert [e["text"] for e in events] == [
            "Come on, Nat!",
            "Well, at least help me carry the relics, okay?",
            "The City on the Great Pit",
        ]
        assert events[0]["t0"] == 3.56 and events[0]["t1"] == 5.11

    def test_a_comma_in_the_text_is_not_a_field(self):
        assert anime.parse_ass(ASS)[1]["text"].endswith("relics, okay?")

    def test_a_typeset_sign_is_one_line_and_a_drawing_is_none(self):
        """A sign is stacked as several identical events; a `\\p1` event draws a shape."""
        texts = [e["text"] for e in anime.parse_ass(ASS)]
        assert texts.count("The City on the Great Pit") == 1
        assert not any(t.startswith("m 18") for t in texts)

    def test_an_actor_field_is_kept_as_the_speaker(self):
        assert anime.parse_ass(ASS)[1]["name"] == "Riko"


class TestWorks:
    WORKS = [
        {"match": r"Made in Abyss_-_(\d+)_", "key": "S1E{n:02d}", "season": "S1", "page": "Made in Abyss Episode {n:02d}"},
        {"match": "Movie - 03", "key": "M3", "season": "M", "page": "Made in Abyss Movie 3: Dawn of the Deep Soul"},
    ]

    def test_a_numbered_rule_covers_a_season(self):
        work = anime.match_work("[DB]Made in Abyss_-_07_(Dual Audio).mkv", self.WORKS)
        assert (work["key"], work["page"]) == ("S1E07", "Made in Abyss Episode 07")

    def test_a_file_no_rule_matches_is_nobodys(self):
        assert anime.match_work("[DB]Made in Abyss_-_NCOPv01_(10bit).mkv", self.WORKS) is None


def shot(number, f0, f1, fps=24.0):
    return {"shot": number, "f0": f0, "f1": f1, "t0": f0 / fps, "t1": (f1 + 1) / fps}


class TestSheets:
    def test_a_longer_shot_gets_more_frames_and_never_its_edges(self):
        short, long = shot(1, 0, 23), shot(2, 24, 24 + 24 * 20 - 1)
        assert len(scenes.tiles_for(short)) == 1
        frames = scenes.tiles_for(long)
        assert len(frames) == 4
        assert long["f0"] < frames[0] and frames[-1] < long["f1"]

    def test_a_shot_is_never_split_across_sheets(self):
        shots = [shot(n, n * 240, n * 240 + 239) for n in range(1, 12)]   # ten seconds each: 3 tiles
        plan = scenes.plan_sheets(shots)
        assert all(len(sheet) <= scenes.PER_SHEET for sheet in plan)
        for number in range(1, 12):
            assert sum(any(s == number for s, _ in sheet) for sheet in plan) == 1


class TestGuards:
    SHOTS = [shot(150, 0, 47), shot(151, 48, 95)]
    CAST = [("Riko", ""), ("Nat", ""), ("Shiggy", "")]

    def test_only_shots_on_the_sheet_and_names_on_the_list_are_kept(self):
        answer = scenes.parse_answer(
            '{"shots": [{"shot": 150, "framing": "close-up", "location": "a yard", "characters": ["Riko", "Ozen"], "action": "Riko looks up."},'
            ' {"shot": 999, "framing": "wide", "location": "x", "characters": [], "action": "y"}], "speakers": {"1": "Nat", "2": "Bondrewd", "9": "Riko"}}'
        )
        settled = scenes.settle(answer, self.SHOTS, self.CAST, [40, 41])
        assert [s["shot"] for s in settled["shots"]] == [150]
        assert settled["shots"][0]["characters"] == ["Riko"]
        assert settled["shots"][0]["unlisted"] == ["Ozen"]
        assert settled["missing"] == [151]
        assert settled["speakers"] == {"40": "Nat"}

    def test_times_come_from_the_cut_list_not_the_model(self):
        answer = scenes.parse_answer('{"shots": [{"shot": 151, "t0": 5, "framing": "sideways", "action": "x"}]}')
        settled = scenes.settle(answer, self.SHOTS, self.CAST, [])
        assert settled["shots"][0]["t0"] == 2.0 and settled["shots"][0]["f1"] == 95
        assert settled["shots"][0]["framing"] == ""

    def test_scenes_cover_every_shot_once(self):
        text = '{"scenes": [{"shots": "12-20", "title": "A", "location": "l", "summary": "s"}, {"shots": "24-30", "title": "B", "location": "l", "summary": "s"}]}'
        found = scenes.parse_scenes(text, 10, 33)
        assert [(s["s0"], s["s1"]) for s in found] == [(10, 23), (24, 33)]

    def test_credits_are_known_from_the_chapter_marks(self):
        chapters = [{"start": 0, "end": 388.9, "title": "Avant"}, {"start": 388.9, "end": 499.0, "title": "OP"}]
        assert scenes.credit_kind(chapters, 400.0, 404.0) == "opening"
        assert scenes.credit_kind(chapters, 380.0, 392.0) == ""
