"""Phase 4 extraction tests: table codecs, byte-exact roundtrip, full-EXE coverage, and MESS story inventory."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import extract  # noqa: E402
import text_tables  # noqa: E402

TREE = ROOT / "work/disc/tree"
SCRIPT = ROOT / "script"
HEX_ESC = re.compile(r"\[[0-9A-Fa-f]{2}\]")


class ScriptFormat(unittest.TestCase):
    def test_script_jsons_use_lf_and_unique_keys(self):
        files = sorted(SCRIPT.glob("*.json"))
        self.assertEqual(
            [p.name for p in files],
            [
                "exe_battle.json",
                "exe_cells.json",
                "exe_diplomacy.json",
                "exe_map.json",
                "exe_names.json",
                "exe_ui.json",
                "labels.json",
                "movies.json",
                "story_messages.json",
            ],
        )
        seen_keys = set()
        total = 0
        for p in files:
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw, f"{p.name} has CRLF line endings")
            doc = json.loads(raw.decode("utf-8"))
            self.assertIn("entries", doc, p.name)
            for e in doc["entries"]:
                total += 1
                for req in ("id", "jp", "en", "box", "status"):
                    self.assertIn(req, e, f"{p.name}: missing {req} in {e.get('id')}")
                key = f"{e['id']}@{e['addr']}" if "addr" in e else e["id"]
                self.assertNotIn(key, seen_keys, f"duplicate key {key}")
                seen_keys.add(key)
        # EXE strings, cell lists, story pictures; then movie captions and words the code draws cell by cell
        self.assertEqual(total, 1094 + 38 + 159 + 68 + 100)


@unittest.skipUnless(TREE.exists() and extract.EXE_PATH.is_file(), "disc not unpacked in work/disc/tree")
class ExtractRoundtripAndCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe = extract.EXE_PATH.read_bytes()
        cls.tables = extract.load_tables()

    def test_exe_sjis_records_roundtrip_exact(self):
        count = 0
        hex_escape_ids = []
        for fname in extract.EXE_GROUPS:
            doc = json.loads((SCRIPT / fname).read_text(encoding="utf-8"))
            for e in doc["entries"]:
                count += 1
                a = int(e["addr"], 16)
                raw = self.exe[a - extract.BASE:a - extract.BASE + e["bytes"]]
                t = self.tables[e["encoding"]]
                # Direct tbl.py decode -> encode roundtrip on raw field bytes
                dec_raw, used = t.decode(raw, 0, length=len(raw))
                self.assertEqual(used, len(raw), e["id"])
                self.assertEqual(t.encode(dec_raw), raw, f"raw tbl roundtrip failed for {e['id']}")
                # Extractor record roundtrip (with trailing 8197 re-padding)
                reenc = extract.encode_sjis_record(e["jp"], e["bytes"], t, e["encoding"])
                self.assertEqual(reenc, raw, f"record roundtrip failed for {e['id']}")
                if HEX_ESC.search(e["jp"]):
                    hex_escape_ids.append(e["id"])
        self.assertEqual(count, 1094)
        # Only personality_005 has raw ASCII spaces (0x20 0x20) in the original EXE
        self.assertEqual(hex_escape_ids, ["personality_005"])

    def test_exe_cell_lists_roundtrip_exact(self):
        doc = json.loads((SCRIPT / "exe_cells.json").read_text(encoding="utf-8"))
        entries = doc["entries"]
        self.assertEqual(len(entries), 38)
        for e in entries:
            a = int(e["addr"], 16)
            raw = self.exe[a - extract.BASE:a - extract.BASE + e["bytes"]]
            reenc = extract.encode_cell_record(e, self.tables)
            self.assertEqual(reenc, raw, f"cell roundtrip failed for {e['id']}")

    def test_full_exe_coverage_and_mess_inventory(self):
        errors, sjis_n, cell_n, mess_n = extract.verify_all(self.exe)
        self.assertEqual(errors, [])
        self.assertEqual(sjis_n, 1094)
        self.assertEqual(cell_n, 38)
        self.assertEqual(mess_n, 52)
        # Also verify text_tables.py stays in lockstep
        bad, records = text_tables.check(self.exe)
        self.assertEqual(bad, [])
        self.assertEqual(records, 1094)

    def test_dump_refuses_to_clobber_existing_script(self):
        r = subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "tools/extract.py"), "dump"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("refusing to overwrite", r.stderr + r.stdout)


if __name__ == "__main__":
    unittest.main()
