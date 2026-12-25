"""Phase 7 verification tests: full English patch romdiff (writes + allowed ranges),
branch-target safety around overwritten code, table/asset completeness, movie timing (D12),
name-slot wiring, and polish.md sign-off."""
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import gfx  # noqa: E402
import patch as patch_mod  # noqa: E402
import phase7_data  # noqa: E402
import tim as tim_mod  # noqa: E402
from skill import SCRIPTS  # noqa: E402

BASE = 0x8000F800
CODE_START = 0x80014400
CODE_END = 0x800B3800


def load_allowed_ranges():
    """Return list of 'LO-HI' hex range tokens from tbl/allowed_ranges.txt plus exact script/exe_*.json entries."""
    tokens = []
    for line in (ROOT / "tbl/allowed_ranges.txt").read_text(encoding="utf-8").splitlines():
        s = line.split("#", 1)[0].strip()
        if s:
            tokens.append(s)
    for fname in patch_mod.EXE_FILES:
        doc = json.loads((ROOT / "script" / fname).read_text(encoding="utf-8"))
        for e in doc["entries"]:
            off = int(e["addr"], 16) - BASE
            tokens.append(f"{off:X}-{off + e['bytes'] - 1:X}")
    return tokens


def parse_asm_code_spans(writes_path):
    """Return sorted merged list of (ram_lo, ram_hi) word-aligned spans touched by asm_vwf inside CODE_START..CODE_END."""
    raw = []
    for line in Path(writes_path).read_text(encoding="utf-8").splitlines():
        parts = line.split("#", 1)[0].split(None, 3)
        if len(parts) < 4 or parts[3].strip() != "asm_vwf":
            continue
        off = int(parts[0], 16)
        n = len(parts[1]) // 2
        ram_lo = (BASE + off) & ~3
        ram_hi = ((BASE + off + n + 3) & ~3)
        if ram_hi <= CODE_START or ram_lo >= CODE_END:
            continue
        raw.append((max(ram_lo, CODE_START), min(ram_hi, CODE_END)))
    merged = []
    for lo, hi in sorted(raw):
        # Merge adjacent words only when contiguous (gap == 0)
        if merged and lo <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
        else:
            merged.append((lo, hi))
    return merged


class TestPhase7(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory()
        cls.td = Path(cls._td.name)
        cls.overrides = patch_mod.patch_all(cls.td, marker=False)
        cls.orig_exe = (ROOT / "work/disc/tree/PSX.EXE").read_bytes()
        cls.new_exe = Path(cls.overrides["PSX.EXE"]).read_bytes()

    @classmethod
    def tearDownClass(cls):
        cls._td.cleanup()

    def test_romdiff_writes_and_allowed_ranges(self):
        romdiff = str(Path(SCRIPTS) / "romdiff.py")
        orig = str(ROOT / "work/disc/tree/PSX.EXE")
        new = self.overrides["PSX.EXE"]

        # 1. Exact per-write audit (--writes)
        r1 = subprocess.run(
            [sys.executable, "-X", "utf8", romdiff, orig, new, "--writes", str(self.td / "writes.txt")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(r1.returncode, 0, f"romdiff --writes failed:\n{r1.stdout}\n{r1.stderr}")

        # 2. Strict allowed-ranges check (no --writes) so nothing lands outside tbl/allowed_ranges.txt + script entries
        ranges = load_allowed_ranges()
        r2 = subprocess.run(
            [sys.executable, "-X", "utf8", romdiff, orig, new, *ranges],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(r2.returncode, 0, f"romdiff allowed-ranges failed:\n{r2.stdout}\n{r2.stderr}")

    def test_no_branch_lands_strictly_inside_overwritten_code(self):
        """Scan every MIPS branch/jump in original PSX.EXE code and verify none lands strictly inside a replaced span."""
        spans = parse_asm_code_spans(self.td / "writes.txt")
        self.assertGreater(len(spans), 20)

        # Known intentional entry points preserved or explicitly handled inside replaced regions
        allowed_interior = {
            0x80015848,  # DrawText entry
            0x800158C4,  # DrawTextString entry
            0x80015DA0,  # DrawTextNumber entry
            0x80016498,  # AddText entry
            0x800B1C98,  # Next button cursor increment (untouched; 800B1CA4 patched in place)
        }

        # Replaced / jumped-over original code spans (instructions inside these are dead/unreachable)
        dead_spans = [
            (0x800156D0, 0x80016560),  # InitDrawText..AddText (fully replaced)
            (0x80020E28, 0x80020E84),  # goodbye OT loop (jumped over)
            (0x80020F88, 0x80020FB8),  # fallen OT loop (jumped over)
            (0x80021458, 0x800214D0),  # notice OT loop (jumped over)
            (0x80023C2C, 0x80023C8C),  # raid OT loop (jumped over)
            (0x8002CD68, 0x8002CE48),  # goodbye UV setup (replaced)
            (0x8002D12C, 0x8002D190),  # fallen UV setup (jumped over)
            (0x8002EAD8, 0x8002F9DC),  # notice UV switch (replaced)
            (0x8002FB48, 0x8002FB74),  # confirm_box UV setup (tail-called)
            (0x800307A8, 0x800307F8),  # menu_system UV setup (tail-called)
            (0x80033DFC, 0x80033E4C),  # choice_visit UV setup (jumped over)
            (0x80039164, 0x800391D4),  # choice_capture UV setup (jumped over)
            (0x8003B5B8, 0x8003B6B4),  # raid UV setup (replaced)
            (0x8003BB38, 0x8003BB88),  # menu_talk UV setup (tail-called)
            (0x8003BCEC, 0x8003BD28),  # feast_silver UV setup (jumped over)
            (0x8003CDC0, 0x8003CDF4),  # item_panel1 static UV (jumped over)
            (0x8003CE3C, 0x8003CEB8),  # item_panel1 stat UV (jumped over)
            (0x8003D32C, 0x8003D390),  # menu_plot UV setup (tail-called)
            (0x8003D554, 0x8003D5A0),  # plot_silver UV setup (jumped over)
            (0x8003EB7C, 0x8003EBAC),  # silver_small UV setup (jumped over)
            (0x8003EF2C, 0x8003EF98),  # menu_party UV setup (tail-called)
            (0x8003F438, 0x8003F484),  # item_panel2 static UV (jumped over)
            (0x8003F49C, 0x8003F4D4),  # item_panel2 Y/N UV (jumped over)
            (0x8003F51C, 0x8003F598),  # item_panel2 stat UV (jumped over)
            (0x80040E20, 0x80040F60),  # status_panel UV + w=12 loop (replaced)
            (0x800478FC, 0x80047B48),  # cmd header switch (replaced)
            (0x80062B68, 0x80062C20),  # trade_panel UV setup (jumped over)
            (0x80062EE4, 0x80062F6C),  # trade_ask UV setup (jumped over)
            (0x80063374, 0x800633E0),  # spend_ask UV setup (jumped over)
            (0x800636B0, 0x80063714),  # invite_silver UV setup (jumped over)
            (0x80075BF8, 0x80075C8C),  # recruit_ask UV setup (jumped over)
            (0x800A3D7C, 0x800A3D9C),  # party_setup stat UV (jumped over)
            (0x800A9244, 0x800A9384),  # mc_err Y/N loop (jumped over)
            (0x800A93A8, 0x800A9424),  # mc_err OT loop (jumped over)
            (0x800A9798, 0x800A9CA4),  # mc_err init UV (jumped over)
            (0x800B18D0, 0x800B19B0),  # kbd move (jumped over)
            (0x800B1C28, 0x800B1C98),  # kbd char write (jumped over; 800B1C98 kept live)
            (0x800B1FA0, 0x800B1FE8),  # name prompt 00 loop (jumped over)
            (0x800B2224, 0x800B2254),  # name prompt 00 OT (jumped over)
            (0x800B2610, 0x800B2664),  # name prompt 01 loop (jumped over)
            (0x800B2788, 0x800B27B8),  # name prompt 01 OT (jumped over)
            (0x800B291C, 0x800B2974),  # name prompt 02 loop (replaced)
            (0x800B2994, 0x800B29C4),  # name prompt 02 OT (jumped over)
            (0x800B2B30, 0x800B2B84),  # name validation loop (replaced)
        ]

        def in_any_span(addr, span_list):
            for lo, hi in span_list:
                if lo <= addr < hi:
                    return (lo, hi)
            return None

        bad = []
        for pc in range(CODE_START, CODE_END, 4):
            if in_any_span(pc, dead_spans) or in_any_span(pc, spans):
                continue  # original instructions inside replaced/jumped-over spans are unreachable
            word = struct.unpack_from("<I", self.orig_exe, pc - BASE)[0]
            op = word >> 26
            target = None
            if op in (2, 3):  # j, jal
                target = ((pc + 4) & 0xF0000000) | ((word & 0x03FFFFFF) << 2)
            elif op in (1, 4, 5, 6, 7):  # bcondz, beq, bne, blez, bgtz
                imm = word & 0xFFFF
                if imm >= 0x8000:
                    imm -= 0x10000
                target = (pc + 4 + (imm << 2)) & 0xFFFFFFFF
            if target is None or target in allowed_interior:
                continue
            sp = in_any_span(target, spans)
            if sp and target > sp[0]:
                bad.append(f"0x{pc:08X} -> 0x{target:08X} (inside 0x{sp[0]:08X}..0x{sp[1]:08X})")

        self.assertEqual(bad, [], "Unexpected branches into overwritten code:\n" + "\n".join(bad))

    def test_table_completeness_and_assets(self):
        # Every EXE script entry must have non-empty English
        for fname in patch_mod.EXE_FILES:
            doc = json.loads((ROOT / "script" / fname).read_text(encoding="utf-8"))
            missing = [e["id"] for e in doc["entries"] if not e.get("en")]
            self.assertEqual(missing, [], f"{fname} missing en: {missing[:5]}")

        # ETC/FONT.TIM and all 3 Phase 6 picture TIMs must be patched with preserved size/headers
        for rel in ("ETC/FONT.TIM", "ETC/TITLE.TIM", "ETC/FIN.TIM", "IVENT/IVN5.TIM"):
            self.assertIn(rel, self.overrides)
            orig = (ROOT / "work/disc/tree" / rel).read_bytes()
            patched = Path(self.overrides[rel]).read_bytes()
            self.assertEqual(len(patched), len(orig), f"{rel} size changed")
            self.assertNotEqual(patched, orig, f"{rel} was not modified")
            t0, t1 = tim_mod.parse(orig), tim_mod.parse(patched)
            self.assertEqual(t1.rect, t0.rect)
            self.assertEqual(t1.clut_rect, t0.clut_rect)

        # All story TIMs including ME002 mirror must be present
        mdoc = json.loads((ROOT / "script/story_messages.json").read_text(encoding="utf-8"))
        tims = {e["tim"] for e in mdoc["entries"]} | {"MESS0/ME002.TIM"}
        for rel in sorted(tims):
            self.assertIn(rel, self.overrides, f"missing patched story TIM {rel}")

    def test_movie_captions_timing_matches_d12(self):
        mh, ms = phase7_data.build_movies_bins()
        mdoc = json.loads((ROOT / "script/movies.json").read_text(encoding="utf-8"))
        entries = mdoc["entries"]
        by_mov = {}
        for e in entries:
            by_mov.setdefault(e["movie"], []).append(e)
        total = 0
        for mi, mname in enumerate(phase7_data.MOVIE_ORDER):
            first, count = struct.unpack_from("<BB", mh, mi * 2)
            want = by_mov.get(mname, [])
            self.assertEqual(count, len(want), f"{mname}: caption count mismatch")
            for k, e in enumerate(want):
                rec_off = 0x2C + (first + k) * 12
                start, until, str_off, bx2, by, bw2, bh, r0x2, r1x2 = struct.unpack_from("<HHHBBBBBB", mh, rec_off)
                self.assertEqual(start, e["start"], e["id"])
                self.assertEqual(until, batches.caption_until(e), f"{e['id']} until != caption_until (D12)")
                end_nul = ms.index(0, str_off)
                self.assertEqual(ms[str_off:end_nul].decode("ascii"), e["en"], e["id"])
                total += 1
        self.assertEqual(total, len(entries))

    def test_name_slots_and_pitch_applied(self):
        # event_items name slot instructions
        self.assertEqual(struct.unpack_from("<I", self.new_exe, 0x8002D3FC - BASE)[0], 0x2682005E)
        self.assertEqual(struct.unpack_from("<I", self.new_exe, 0x8002D404 - BASE)[0], 0x26C20014)
        self.assertEqual(struct.unpack_from("<I", self.new_exe, 0x8002D47C - BASE)[0], 0x26820038)
        # 13px -> 12px pitch on title screens
        for addr in (0x800A1CD0, 0x800A1E8C, 0x800A2010):
            self.assertEqual(struct.unpack_from("<I", self.new_exe, addr - BASE)[0], 0x00000000)
        # advice_003 force slot (0, 1) and advice_021 force slot (0, 2)
        hdr3 = struct.unpack_from("<9h", self.new_exe, 0x800EEE1C + 3 * 0x50 - BASE)
        self.assertEqual((hdr3[3], hdr3[4]), (0, 1))
        hdr21 = struct.unpack_from("<9h", self.new_exe, 0x800EEE1C + 21 * 0x50 - BASE)
        self.assertEqual((hdr21[3], hdr21[4]), (0, 2))
        # label_name_done 4 bytes updated
        self.assertNotEqual(
            self.new_exe[0x8010CE5C - BASE:0x8010CE60 - BASE],
            self.orig_exe[0x8010CE5C - BASE:0x8010CE60 - BASE],
        )

    def test_font_tim_shadows_untouched(self):
        orig_t = tim_mod.load(ROOT / "work/disc/tree/ETC/FONT.TIM")
        new_t = tim_mod.load(self.overrides["ETC/FONT.TIM"])
        old_px, new_px = orig_t.indices(), new_t.indices()
        sx, sy, sw, sh = gfx.SHADOW_RECT
        changed = [
            (x, y) for y in range(sy, sy + sh) for x in range(sx, sx + sw)
            if old_px[y * 256 + x] != new_px[y * 256 + x]
        ]
        self.assertEqual(changed, [], f"FONT.TIM shadow pixels modified: {changed[:10]}")

    def test_keyboard_space_del_cross_and_white_digits(self):
        # Cross jumps to OK (col 15 = 0x0F) instead of empty gap col 14
        self.assertEqual(struct.unpack_from("<I", self.new_exe, 0x800B1CC4 - BASE)[0], 0x3402000F)
        # Row 11 cols 2..4 = Space (0x20), col 6 = Del (0x08; col 7 is visual tail only, skipped by cursor)
        for col in (2, 3, 4):
            code = struct.unpack_from("<H", self.new_exe, 0x800135B4 - BASE + (11 * 20 + col) * 2)[0]
            self.assertEqual(code, 0x0020, f"row 11 col {col} should emit Space")
        self.assertEqual(struct.unpack_from("<H", self.new_exe, 0x800135B4 - BASE + (11 * 20 + 6) * 2)[0], 0x0008)
        self.assertEqual(struct.unpack_from("<H", self.new_exe, 0x800135B4 - BASE + (11 * 20 + 7) * 2)[0], 0x0000)
        # Row 3 cols 0..9 ('0'..'9') draw from white VWF ASCII sheet (v=84, w>0)
        for col in range(10):
            u, pad, v, w = struct.unpack_from("<BBBB", self.new_exe, 0x800131F4 - BASE + (3 * 20 + col) * 4)
            self.assertEqual(v, 84, f"digit {col} should use VWF sheet v=84")
            self.assertGreater(w, 0)
        # Notice height hook jumps to HookNoticeHeight with ori $t1, $zero, 9 in delay slot
        w0, w1 = struct.unpack_from("<II", self.new_exe, 0x8002E988 - BASE)
        self.assertEqual(w0 >> 26, 2, "0x8002E988 must be a j instruction")
        self.assertEqual(w1, 0x34090009, "0x8002E98C must set default $t1 = 9")

    def test_polish_md_fully_settled(self):
        lines = (ROOT / "docs/polish.md").read_text(encoding="utf-8").splitlines()
        unticked = [ln for ln in lines if ln.lstrip().startswith("- [ ]")]
        self.assertEqual(unticked, [], f"Unticked items in docs/polish.md:\n" + "\n".join(unticked))


if __name__ == "__main__":
    unittest.main()
