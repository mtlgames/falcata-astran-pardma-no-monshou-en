"""Build the English disc: a patched copy of track 01 plus a .cue that uses the original audio tracks.

    python -X utf8 tools/build.py            -> build/falcata_en.bin, build/falcata_en.cue

Checks the dump against rom.sha1 first. Only track 01 (data) is ever written; tracks 02-12 are CD audio and the
.cue points at the originals in rom/."""
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402

BASE = "Falcata - Astran Pardma no Monshou (Japan)"
ORIG = ROOT / "rom" / f"{BASE} (Track 01).bin"
ORIG_CUE = ROOT / "rom" / f"{BASE}.cue"
OUT = ROOT / "build" / "falcata_en.bin"


def cue_text(cue, track1="falcata_en.bin", audio_dir="../rom/"):
    """The original cue sheet with track 01 pointing at our image and the audio tracks at audio_dir."""
    def name(m):
        return f'FILE "{track1 if "(Track 01)" in m[1] else audio_dir + m[1]}"'
    return re.sub(r'FILE "([^"]+)"', name, cue)


def build():
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    shutil.copyfile(ORIG, tmp)
    os.replace(tmp, OUT)
    OUT.with_suffix(".cue").write_text(cue_text(ORIG_CUE.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print(f"built {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
