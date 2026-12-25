import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402

CUE = '''FILE "Falcata - Astran Pardma no Monshou (Japan) (Track 01).bin" BINARY
  TRACK 01 MODE2/2352
    INDEX 01 00:00:00
FILE "Falcata - Astran Pardma no Monshou (Japan) (Track 02).bin" BINARY
  TRACK 02 AUDIO
    INDEX 00 00:00:00
    INDEX 01 00:02:00
'''


class Cue(unittest.TestCase):
    def test_only_track_1_is_ours(self):
        files = re.findall(r'FILE "([^"]+)"', build.cue_text(CUE))
        self.assertEqual(files, ["falcata_en.bin",
                                 "../rom/Falcata - Astran Pardma no Monshou (Japan) (Track 02).bin"])

    def test_track_layout_is_kept(self):
        self.assertEqual(re.sub(r'FILE "[^"]+"', "", build.cue_text(CUE)), re.sub(r'FILE "[^"]+"', "", CUE))


if __name__ == "__main__":
    unittest.main()
