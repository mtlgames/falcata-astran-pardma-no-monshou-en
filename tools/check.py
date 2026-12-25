"""The one-command check (the pre-commit hook runs it): every test in tests/. Exit 1 on any failure.

    python -X utf8 tools/check.py

Phase 6 adds `batches.py check` here once there is a script to lint."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]

STEPS = [
    PY + ["-m", "unittest", "discover", "-s", "tests", "-t", "."],
]


def main():
    for cmd in STEPS:
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode:
            sys.exit(f"check failed: {' '.join(cmd[3:])}")
    print("check ok")


if __name__ == "__main__":
    main()
