"""The one-command check (the pre-commit hook runs it): every test, the text lint and the English art. Exit 1 on any failure.

    python -X utf8 tools/check.py
    python -X utf8 tools/check.py --story    also the story pass: every chapter needs a current ok/fixed verdict. Kept out
                                             of the hook: its files are in work/ (not in git)"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

PY = [sys.executable, "-X", "utf8"]

STEPS = [
    PY + ["-m", "unittest", "discover", "-s", "tests", "-t", "."],
    PY + ["tools/batches.py", "lint"],
    PY + ["tools/gfx.py", "check"],
]
STORY = [
    PY + ["tools/batches.py", "chapters"],  # a line changed since the review changes its chapter file, so its verdict lapses
    PY + [str(Path(SKILL) / "scripts/qa_gate.py"), "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts", "--polish", "docs/polish.md"],
]


def main():
    for cmd in STEPS + (STORY if "--story" in sys.argv[1:] else []):
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode:
            sys.exit(f"check failed: {' '.join(cmd[3:])}")
    print("check ok")


if __name__ == "__main__":
    main()
