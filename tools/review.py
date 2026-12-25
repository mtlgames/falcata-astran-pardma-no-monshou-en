"""Send text reviews to the review agent (docs/decisions.md), four at a time.

    python -X utf8 tools/review.py pairs b001 b002 ..   work/review/<b>.txt        -> work/review/<b>.report.md
    python -X utf8 tools/review.py story 01 03 ..       work/qa/story/chapters/NN* -> work/qa/story/reports/<chapter>.md

The reviewer has only Read, Grep and Glob, and cannot be relied on to read every page of a long file, so the prompt
carries the brief, glossary, style reference and the whole file under review. Exit 1 if any review failed."""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

SPEC = "claude:claude-opus-5-6:high"
PARALLEL = 4


def section(path):
    return f"\n\n===== {path.relative_to(ROOT).as_posix()} =====\n{path.read_text(encoding='utf-8')}"


def jobs(kind, names):
    """(file under review, report path, reference files) per name."""
    docs = ROOT / "docs"
    if kind == "pairs":
        refs = [docs / "reviewer-brief.md", ROOT / "glossary.md", docs / "style-reference.md"]
        return [(ROOT / f"work/review/{n}.txt", ROOT / f"work/review/{n}.report.md", refs) for n in names]
    refs = [docs / "story-reviewer-brief.md", docs / "synopsis.md", ROOT / "glossary.md", docs / "style-reference.md"]
    out = []
    for n in names:
        for path in sorted((ROOT / "work/qa/story/chapters").glob(f"{n}*.txt")):
            out.append((path, ROOT / f"work/qa/story/reports/{path.stem}.md", refs))
    return out


def review(job):
    path, report, refs = job
    prompt = ("Review the file at the end of this prompt, following the first document, your brief. Everything you need is "
              "in this prompt: do not open files. Return only the report the brief asks for.")
    prompt += "".join(section(p) for p in [*refs, path])
    report.parent.mkdir(parents=True, exist_ok=True)
    start = time.time()
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), SPEC, "--out", str(report)],
                       input=prompt, text=True, encoding="utf-8", capture_output=True, cwd=ROOT)
    note = "" if r.returncode == 0 else f" FAILED: {(r.stderr or r.stdout).strip()[-300:]}"
    print(f"{path.stem}: {time.time() - start:.0f}s{note}", flush=True)
    return r.returncode


def main():
    args = sys.argv[1:]
    global SPEC
    if len(args) >= 2 and args[0] == "--spec":
        SPEC = args[1]
        args = args[2:]
    if len(args) < 2:
        sys.exit(__doc__)
    kind, names = args[0], args[1:]
    todo = jobs(kind, names)
    if kind not in ("pairs", "story") or not todo:
        sys.exit(__doc__)
    with ThreadPoolExecutor(PARALLEL) as pool:
        sys.exit(1 if any(pool.map(review, todo)) else 0)


if __name__ == "__main__":
    main()
