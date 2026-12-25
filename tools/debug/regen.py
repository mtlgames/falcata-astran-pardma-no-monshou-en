"""Phase 2 check & state-library generator: regenerate all 39 scene states and verify edited saves.

    python -X utf8 tools/debug/regen.py
    python -X utf8 tools/debug/regen.py --only title_load_err --jobs 1

Works from any shell (resolves the skill folder via tools/skill.py). If work/saves/base_ch1.mcd exists,
regenerates the edited save fixtures (ch1_low, ch3_max, ch5_stress) with tools/debug/save.py before
running scene_states.py regen with --sav-cases.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

SAV_ROUTE = "2700 -;6 circle;900 -;6 circle;600 -;6 circle;1200 -"
SAV_FLAG = "8012F424=FF"


def ensure_saves():
    base = ROOT / "work/saves/base_ch1.mcd"
    if not base.exists():
        return
    py = [sys.executable, "-X", "utf8", str(ROOT / "tools/debug/save.py")]
    cases = [
        (ROOT / "work/saves/ch1_low.mcd", ["--turn", "0", "--ruby", "0", "--silver", "0", "--char-hp", "0:1"]),
        (ROOT / "work/saves/ch3_max.mcd", ["--chapter", "2", "--turn", "99", "--ruby", "999", "--silver", "999", "--max-stats", "--all-items"]),
        (ROOT / "work/saves/ch5_stress.mcd", ["--chapter", "4", "--turn", "25", "--ruby", "500", "--silver", "500", "--max-stats", "--all-items", "--char-name", "0:WWWWWWWW", "--force-name", "0:WWWWWWWW"]),
    ]
    for out, flags in cases:
        if not out.exists():
            r = subprocess.run(py + [str(base), "-o", str(out)] + flags, cwd=ROOT)
            if r.returncode:
                sys.exit(r.returncode)


def main():
    ensure_saves()
    extra = sys.argv[1:]
    cmd = [
        sys.executable, "-X", "utf8", f"{SCRIPTS}/scene_states.py", "regen",
        "tools/debug/scenes.tsv",
        "--rom", "build/falcata_en.cue",
        "--warp", "tools/debug/warp.lua",
        "--out", "work/states",
        "--sav-cases", "work/saves/*.mcd",
        "--sav-route", SAV_ROUTE,
        "--sav-flag", SAV_FLAG,
    ]
    if "--jobs" not in extra:
        cmd += ["--jobs", "4"]
    cmd += extra
    r = subprocess.run(cmd, cwd=ROOT)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
