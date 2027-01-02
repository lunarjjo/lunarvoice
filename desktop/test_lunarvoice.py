"""Unit tests for the Lunarvoice Desktop helpers (no network, no models)."""

import json
import unittest

import lunarvoice as lv


class GroupingTests(unittest.TestCase):
    def test_groups_words_by_length_and_pause(self):
        raw = "\n".join([
            json.dumps([{"start": 0.0, "end": 0.4, "text": "hello"}, {"start": 0.4, "end": 0.9, "text": "world"}]),
            json.dumps([{"start": 0.9, "end": 1.2, "text": "again"}]),
            json.dumps([{"start": 2.5, "end": 3.0, "text": "later"}]),
        ])
        cues = lv.group_cues(raw, "en", 20)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0][2], "hello world again")
        self.assertEqual(cues[1][2], "later")
        self.assertAlmostEqual(cues[0][1], 1.2)

    def test_breaks_at_max_chars(self):
        raw = json.dumps([
            {"start": 0.0, "end": 0.5, "text": "alpha"},
            {"start": 0.5, "end": 1.0, "text": "bravo"},
            {"start": 1.0, "end": 1.5, "text": "charlie"},
        ])
        cues = lv.group_cues(raw, "en", 10)
        self.assertEqual([c[2] for c in cues], ["alpha", "bravo", "charlie"])

    def test_breaks_at_sentence_end(self):
        raw = json.dumps([
            {"start": 0.0, "end": 0.5, "text": "Done."},
            {"start": 0.5, "end": 1.0, "text": "Next"},
        ])
        cues = lv.group_cues(raw, "en", 80)
        self.assertEqual([c[2] for c in cues], ["Done.", "Next"])

    def test_no_space_for_cjk(self):
        raw = json.dumps([
            {"start": 0.0, "end": 0.3, "text": "你好"},
            {"start": 0.3, "end": 0.6, "text": "世界"},
        ])
        cues = lv.group_cues(raw, "zh-CN", 80)
        self.assertEqual(cues[0][2], "你好世界")

    def test_skips_blank_and_invalid_lines(self):
        raw = "\n".join(["", "[{\"start\": 0, \"end\": 1, \"text\": \"ok\"}]", "not json", "[]"])
        self.assertEqual(len(lv.group_cues(raw, "en", 42)), 1)

    def test_empty_output(self):
        self.assertEqual(lv.group_cues("", "en", 42), [])


class FormatTests(unittest.TestCase):
    cues = [(0.0, 1.5, "Hello"), (3661.25, 3662.0, "World")]

    def test_timestamp(self):
        self.assertEqual(lv.ts(0.0, ","), "00:00:00,000")
        self.assertEqual(lv.ts(3661.25, ","), "01:01:01,250")
        self.assertEqual(lv.ts(1.5, "."), "00:00:01.500")

    def test_srt(self):
        text = lv.to_srt(self.cues)
        self.assertIn("1\n00:00:00,000 --> 00:00:01,500\nHello\n", text)
        self.assertIn("2\n01:01:01,250 --> 01:01:02,000\nWorld\n", text)

    def test_vtt(self):
        text = lv.to_vtt(self.cues)
        self.assertTrue(text.startswith("WEBVTT\n\n"))
        self.assertIn("00:00:00.000 --> 00:00:01.500\nHello", text)

    def test_txt(self):
        self.assertEqual(lv.to_txt(self.cues), "Hello\nWorld\n")

    def test_ass_style(self):
        style = {
            "size": 5.0, "pos": 8.0, "color": "#FF1F3D", "font": "Inter",
            "bold": True, "outline": True, "box": False, "caps": True,
        }
        text = lv.to_ass(self.cues, style)
        # #FF1F3D -> BGR 3D1FFF inside &H00BBGGRR
        self.assertIn("Style: D,Inter,64,&H003D1FFF,&H00000000,-1,1,3,2,57", text)
        self.assertIn("Dialogue: 0,0:00:00.00,0:00:01.50,D,HELLO", text)
        self.assertIn("0:00:00.00", text)

    def test_ass_box(self):
        style = {
            "size": 4.0, "pos": 10.0, "color": "#FFFFFF", "font": "Arial",
            "bold": False, "outline": False, "box": True, "caps": False,
        }
        text = lv.to_ass([(0.0, 1.0, "a,b")], style)
        self.assertIn("Style: D,Arial,51,&H00FFFFFF,&H60000000,0,3,3,2,72", text)
        self.assertIn("D,a,b", text)

    def test_ass_escapes_braces(self):
        style = dict(size=5.0, pos=8.0, color="#FFFFFF", font="Arial",
                     bold=True, outline=True, box=False, caps=False)
        text = lv.to_ass([(0.0, 1.0, "a{b}")], style)
        self.assertIn("D,a\\{b\\}", text)

    def test_hex_color(self):
        self.assertEqual(lv.hex_color("#fff"), (255, 255, 255))
        self.assertEqual(lv.hex_color("0a0b0c"), (10, 11, 12))
        with self.assertRaises(lv.LunarError):
            lv.hex_color("#12345")
        with self.assertRaises(lv.LunarError):
            lv.hex_color("#zzzzzz")


class ResolveTests(unittest.TestCase):
    entries = [
        {"languages": ["en", "ru"], "model": "old.tzf.gz", "version": 9},
        {"languages": ["en", "uk"], "model": "new.tzf.gz", "version": 10},
        {"languages": ["uk"], "model": "future.tzf.gz", "version": 11},
        {"languages": ["silero-vad"], "model": "silero_vad.onnx.gz", "version": 10},
        {"languages": ["id_MS"], "model": "id-ms.tzf.gz", "version": 10},
    ]

    def test_picks_per_code_highest_allowed_version(self):
        best = lv.resolve(self.entries, 10)
        self.assertEqual(best["en"]["model"], "new.tzf.gz")
        self.assertEqual(best["ru"]["model"], "old.tzf.gz")
        self.assertEqual(best["uk"]["model"], "new.tzf.gz")

    def test_ignores_newer_versions(self):
        best = lv.resolve(self.entries, 10)
        self.assertNotIn("future.tzf.gz", [e["model"] for e in best.values()])

    def test_underscore_language_code(self):
        best = lv.resolve(self.entries, 10)
        self.assertIn(lv.key("id-ms"), best)

    def test_library_too_old(self):
        best = lv.resolve(self.entries, 8)
        self.assertEqual(best, {})


class ParserTests(unittest.TestCase):
    def test_lang_is_optional_for_auto_detect(self):
        parser = lv.build_parser()
        args = parser.parse_args(["transcribe", "video.mp4"])
        self.assertIsNone(args.lang)

    def test_transcribe_defaults(self):
        parser = lv.build_parser()
        args = parser.parse_args(["transcribe", "video.mp4", "--lang", "id"])
        self.assertEqual(args.max_chars, 42)
        self.assertEqual(args.size, 5.0)
        self.assertEqual(args.color, "#FFFFFF")
        self.assertIsNone(args.output)

    def test_detection_candidates_one_per_base(self):
        entries = [
            {"languages": ["silero-vad", "tinylid"], "model": "x.gz", "version": 10},
            {"languages": ["en", "ru", "uk"], "model": "a.gz", "version": 10},
            {"languages": ["uz-Latn", "uz-Cyrl"], "model": "b.gz", "version": 10},
            {"languages": ["id", "ms"], "model": "c.gz", "version": 10},
        ]
        best = lv.resolve(entries, 10)
        cands = lv.detection_candidates(best)
        self.assertEqual(cands, ["en", "ru", "uk", "uz-latn", "id", "ms"])


if __name__ == "__main__":
    unittest.main()
