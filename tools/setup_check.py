"""Phase 0's check: build, then the skill's doctor.py with the guard canary and a smoke boot. Works from any shell.

    python -X utf8 tools/setup_check.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

SMOKE = ('python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/falcata_en.cue --out work/qa/smoke '
         '--route tools/routes/boot.txt --smoke')  # doctor.py runs it through git's sh


def main():
    py = [sys.executable, "-X", "utf8"]
    for cmd in (py + ["tools/build.py"], py + [f"{SCRIPTS}/doctor.py", ".", "--guard", "--smoke", SMOKE]):
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode:
            sys.exit(r.returncode)


if __name__ == "__main__":
    main()
