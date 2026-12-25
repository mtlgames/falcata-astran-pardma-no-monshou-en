"""Phase 3 identity build test: fresh dumpsxiso unpack -> mkpsxiso repack with no edits is byte-identical
to Track 01 in rom/, and per-file overrides land in the rebuilt Track 01 without mutating the unpacked tree."""
import hashlib
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402


def sha1_file(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


@unittest.skipUnless(build.ORIG.is_file() and build.ORIG_CUE.is_file(), "original disc not in rom/")
class IdentityBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._tmp.name)
        cls.layout = build.unpack(build.ORIG_CUE, cls.tmp / "disc")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_layout_uses_relative_tree_path(self):
        root = ET.parse(self.layout).getroot()
        dt = root.find(".//directory_tree")
        self.assertIsNotNone(dt)
        self.assertEqual(dt.attrib.get("source"), "tree")

    def test_unpack_and_repack_is_byte_identical(self):
        out_bin = self.tmp / "identity.bin"
        build.pack_track1(self.layout, out_bin)
        self.assertEqual(out_bin.stat().st_size, build.ORIG.stat().st_size)
        self.assertEqual(sha1_file(out_bin), sha1_file(build.ORIG))

    def test_overrides_land_in_rebuilt_track1_without_mutating_tree(self):
        tree = self.layout.parent / "tree"
        orig_exe = tree / "PSX.EXE"
        orig_font = tree / "ETC" / "FONT.TIM"

        exe_marker = b"FALCATA_ID_EXE_MARKER_01"
        font_marker = b"FALCATA_ID_FONT_MARKER_02"

        patched_exe = self.tmp / "PSX.EXE"
        exe_data = bytearray(orig_exe.read_bytes())
        exe_data[0x800:0x800 + len(exe_marker)] = exe_marker
        patched_exe.write_bytes(exe_data)

        patched_font = self.tmp / "FONT.TIM"
        font_data = bytearray(orig_font.read_bytes())
        font_data[0x100:0x100 + len(font_marker)] = font_marker
        patched_font.write_bytes(font_data)

        out_bin = self.tmp / "patched.bin"
        build.pack_track1(self.layout, out_bin, overrides={
            "PSX.EXE": patched_exe,
            "ETC/FONT.TIM": patched_font,
        })
        built = out_bin.read_bytes()
        self.assertEqual(len(built), build.ORIG.stat().st_size)
        self.assertIn(exe_marker, built)
        self.assertIn(font_marker, built)
        self.assertNotIn(exe_marker, orig_exe.read_bytes())
        self.assertNotIn(font_marker, orig_font.read_bytes())

    def test_unknown_override_path_raises(self):
        with self.assertRaises(ValueError):
            build.pack_track1(self.layout, self.tmp / "bad.bin", overrides={
                "NO/SUCH/FILE.TIM": self.layout.parent / "tree" / "PSX.EXE",
            })


if __name__ == "__main__":
    unittest.main()
