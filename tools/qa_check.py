"""One-command Phase 8 QA gate for Falcata (PS1). Exits 0 only when every Phase 8 check passes.

    python -X utf8 tools/qa_check.py

Checks:
  1. tools/check.py --story (all unit tests, romdiff, lint, gfx, all 9 story-pass verdicts, polish.md)
  2. Boot smoke (emu.py build/falcata_en.cue --route tools/routes/boot.txt --smoke)
  3. Text coverage (textcover.py work/qa/cover build/strings.tsv --waive docs/text_unshown.tsv)
  4. Residual Shift-JIS scan (jp_left.py work/build/PSX.EXE --orig work/disc/tree/PSX.EXE --sjis)
  5. Centred choice/menu box checks (inkbox.py on title_sound, map_system, stratagem_menu, mc_dialogs_01/03)
  6. Visual-QA verdict gate (qa_gate.py check work/qa/manifest.tsv work/qa/verdicts --polish docs/polish.md)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
S = Path(SCRIPTS)

CHECKS = [
    ("check --story", PY + ["tools/check.py", "--story"]),
    (
        "boot smoke",
        PY + [str(S / "emu.py"), "build/falcata_en.cue", "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt", "--smoke"],
    ),
    (
        "textcover",
        PY + [str(S / "textcover.py"), "work/qa/cover", "build/strings.tsv", "--waive", "docs/text_unshown.tsv"],
    ),
    (
        "jp_left --sjis",
        PY + [str(S / "jp_left.py"), "work/build/PSX.EXE", "--orig", "work/disc/tree/PSX.EXE", "--sjis"],
    ),
    (
        "inkbox title_sound",
        PY + [str(S / "inkbox.py"), "--ink", "255,255,255", "--diff", "150", "work/qa/tour/scenes/title_sound.png", "96,100,128,13", "96,114,128,12"],
    ),
    (
        "inkbox map_system",
        PY + [str(S / "inkbox.py"), "--ink", "255,255,255", "--diff", "150", "work/qa/tour/scenes/map_system.png", "4,58,120,12", "4,74,120,12"],
    ),
    (
        "inkbox stratagem_menu",
        PY + [str(S / "inkbox.py"), "--ink", "255,255,255", "--diff", "150", "work/qa/tour/scenes/stratagem_menu.png", "4,54,120,12", "4,70,120,12", "4,86,120,12", "4,102,120,12"],
    ),
    (
        "inkbox mc_dialogs_01",
        PY + [str(S / "inkbox.py"), "--ink", "255,255,255", "--diff", "90", "work/qa/tour/mc/mc_dialogs_01.png", "80,106,160,14", "80,120,160,14"],
    ),
    (
        "inkbox mc_dialogs_03",
        PY + [str(S / "inkbox.py"), "--ink", "255,255,255", "--diff", "150", "work/qa/tour/mc/mc_dialogs_03.png", "110,100,100,14", "110,114,100,14", "110,128,100,14"],
    ),
    (
        "qa_gate visual QA",
        PY + [str(S / "qa_gate.py"), "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"],
    ),
]


def main():
    for name, cmd in CHECKS:
        print(f"=== {name} ===", flush=True)
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode != 0:
            sys.exit(f"qa_check failed at {name} (exit {r.returncode})")
    print("qa_check ok")


if __name__ == "__main__":
    main()
