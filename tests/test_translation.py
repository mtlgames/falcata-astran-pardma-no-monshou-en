"""Phase 6 tests: English art in gfx/, movie caption times, and names the game draws over finished lines."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import font_en  # noqa: E402
import gfx  # noqa: E402

ROOM = {"advice": (118, 3), "event_items": (178, 2), "informant": (118, 3)}


def entries(name):
    return json.loads((ROOT / f"script/{name}.json").read_text(encoding="utf-8"))["entries"]


class TestTranslation(unittest.TestCase):
    def test_art_is_current(self):
        bad, _, _ = gfx.check()
        self.assertEqual(bad, [])

    def test_keyboard_is_a_full_grid(self):
        rows = gfx.keyboard()
        self.assertEqual([len(r) for r in rows], [20] * 12)
        self.assertEqual(rows[11][9:].strip(), "", "the four buttons sit there")
        keys = [c for c in "".join(rows) if c != " "]
        self.assertEqual(len(keys), len(set(keys)))

    def test_every_name_can_be_typed(self):
        keys = set("".join(gfx.keyboard()))
        for e in entries("exe_names"):
            if e["table"] == "char_names":
                self.assertLessEqual(set(e["en"]), keys, e["id"])

    def test_caption_time(self):
        movies = {e["id"]: e for e in entries("movies")}
        self.assertEqual(batches.caption_until(movies["END7_08"]), movies["END7_09"]["start"], "runs to the next caption")
        self.assertEqual(batches.caption_until(movies["END7_18"]), movies["END7_18"]["end"] + 1 + batches.CAPTION_HOLD)
        self.assertEqual(batches.caption_until(movies["OPEN_01"]), movies["OPEN_01"]["end"] + 1, "overlaps the next one")
        self.assertEqual(batches.caption_until(movies["END7_19"]), movies["END7_19"]["end"] + 1, "last of its movie")

    def test_long_caption_fails(self):
        entry = next(e for e in entries("movies") if e["id"] == "END7_08")
        long = "Children died before they were grown.\nIt was a society of only the weak."  # fits the box, not the time
        self.assertTrue(any("readable" in p for p in batches.width_problems(entry, long)))
        self.assertEqual(batches.width_problems(entry, entry["en"]), [])

    def test_names_clear_the_text_around_them(self):
        names = {}
        for e in entries("exe_names"):
            kind = {"char_names": "char", "force_names": "force", "item_names": "item"}.get(e["table"])
            if kind:
                names[kind] = max(names.get(kind, 0), font_en.text_width(e["en"]))
        text = {e["id"]: e["en"].split("\n") for e in entries("exe_map")}
        slots = json.loads((ROOT / "tbl/name_slots.json").read_text(encoding="utf-8"))["slots"]
        for i, found in slots.items():
            width, rows = ROOM[i.rsplit("_", 1)[0]]
            for kind, (x, row) in found.items():
                line = text[i][row] if row < len(text[i]) else ""
                with self.subTest(i, name=kind):
                    self.assertLess(row, rows)
                    self.assertLessEqual(font_en.text_width(line) + (2 if line else 0), x, "text runs into the name")
                    self.assertLessEqual(x + names[kind], width, "longest name leaves the box")


if __name__ == "__main__":
    unittest.main()
