"""Recon facts that later code depends on, re-checked against the unpacked disc (skipped when it isn't unpacked)."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import text_tables  # noqa: E402
import tim  # noqa: E402

TREE = ROOT / "work/disc/tree"
CELLS = (ROOT / "tbl/font_cells.txt").read_text(encoding="utf-8").splitlines()
# Shift-JIS ranges DrawText (80015848) accepts: first code, table address, entries
RANGES = [(0x8140, 0x800CB748, 10), (0x824F, 0x800CB770, 10), (0x8260, 0x800CB798, 26), (0x829F, 0x800CB800, 83),
          (0x8340, 0x800CB94C, 87)]
# Kana the script never uses; their cells hold extra kanji. 0x8147 (;) draws as an ellipsis.
REUSED = {"；": "…", "ゎ": "滅", "ゐ": "亡", "ゑ": "格", "ヮ": "盗", "ヰ": "試", "ヱ": "合"}


@unittest.skipUnless(TREE.exists(), "disc not unpacked in work/disc/tree")
class Recon(unittest.TestCase):
    def test_every_tim_round_trips(self):
        files = sorted(TREE.rglob("*.TIM"))
        self.assertEqual(len(files), 128)
        for p in files:
            data = p.read_bytes()
            t = tim.parse(data)
            self.assertEqual(t.tobytes(), data, p.name)
            if t.bpp < 16:
                t.set_indices(t.indices())
                self.assertEqual(t.tobytes(), data, p.name)

    def test_font_cells_match_the_exe_table(self):
        exe = text_tables.EXE.read_bytes()
        for first, addr, count in RANGES:
            for i in range(count):
                try:
                    want = struct.pack(">H", first + i).decode("cp932")
                except UnicodeDecodeError:
                    continue
                u, v = struct.unpack_from("<HH", exe, addr - text_tables.BASE + 4 * i)
                if want in "ヵヶ":
                    continue
                got = CELLS[v // 12][u // 12]
                full = chr(ord(got) + 0xFEE0) if "0" <= got <= "Z" else got
                self.assertEqual(full, REUSED.get(want, want), "%04x" % (first + i))

    def test_text_tables_cover_every_string(self):
        bad, records = text_tables.check(text_tables.EXE.read_bytes())
        self.assertEqual(bad, [])
        self.assertEqual(records, 1094)


if __name__ == "__main__":
    unittest.main()
