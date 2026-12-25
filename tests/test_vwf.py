"""Phase 5 tests: VWF font, MESS TIM renderer, armips VWF hook + romdiff audit, and boxes.py width gate."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import boxes_check  # noqa: E402
import font_en  # noqa: E402
import mess_render  # noqa: E402
import patch as patch_mod  # noqa: E402
import tim as tim_mod  # noqa: E402
from skill import SCRIPTS  # noqa: E402


class TestVwfPhase5(unittest.TestCase):
    def test_font_covers_all_printable_ascii(self):
        wt = font_en.width_table_bytes()
        self.assertEqual(len(wt), 96)
        for code in range(0x20, 0x7F):
            w = wt[code - 0x20]
            self.assertGreaterEqual(w, 2)
            self.assertLessEqual(w, 8)
            g = font_en.glyph_grid(chr(code))
            self.assertEqual(len(g), 12)
            # No ink pixel outside [0, w)
            for row in g:
                for x in range(w, 8):
                    self.assertEqual(row[x], 0, f"glyph {chr(code)!r} has ink at x={x} >= width {w}")
        sheet = font_en.build_sheet_indices()
        self.assertEqual(len(sheet), 256 * 36)

    def test_mess_renderer_preserves_header_and_clut(self):
        orig = (ROOT / "work/disc/tree/MESS1/ME101.TIM").read_bytes()
        t0 = tim_mod.parse(orig)
        entry = {"id": "ME101_p0", "rect_px": [0, 0, 256, 65], "max_rows": 5, "box": "mess_page"}
        out = mess_render.render_mess_tim(orig, [entry], lambda _: "Hello  World!\nLine 2 test.")
        t1 = tim_mod.parse(out)
        self.assertEqual(len(out), len(orig))
        self.assertEqual(t1.rect, t0.rect)
        self.assertEqual(t1.clut_rect, t0.clut_rect)
        self.assertEqual(t1.clut, t0.clut)
        self.assertNotEqual(t1.pixels, t0.pixels)

    def test_marker_patch_assembles_and_passes_romdiff(self):
        with tempfile.TemporaryDirectory() as td:
            overrides = patch_mod.patch_all(td, marker=True)
            self.assertIn("PSX.EXE", overrides)
            self.assertIn("ETC/FONT.TIM", overrides)
            self.assertIn("MESS1/ME101.TIM", overrides)
            # romdiff must verify every changed byte in PSX.EXE against writes.txt
            r = subprocess.run(
                [
                    sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "romdiff.py"),
                    str(ROOT / "work/disc/tree/PSX.EXE"),
                    overrides["PSX.EXE"],
                    "--writes", str(Path(td) / "writes.txt"),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 0, f"romdiff failed:\n{r.stdout}\n{r.stderr}")

    def test_boxes_width_gate(self):
        rc = boxes_check.main([])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
