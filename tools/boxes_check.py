"""Export all script entries to work/qa/boxes_text.tsv and run the Phase 5 width gate (boxes.py + VWF pixel lint).

    python -X utf8 tools/boxes_check.py
    python -X utf8 tools/boxes_check.py --widest 3

Exits 0 only when:
- Every text group across script/*.json has a measured row and existing shot in docs/boxes.tsv.
- $SKILL/scripts/boxes.py exits 0.
- Every translated English line fits its group's measured pixel width (and row/byte limits for EXE strings).
"""
import argparse
import glob
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import font_en  # noqa: E402
from skill import SCRIPTS  # noqa: E402

SCRIPT_DIR = ROOT / "script"
BOXES_TSV = ROOT / "docs/boxes.tsv"
TEXT_TSV = ROOT / "work/qa/boxes_text.tsv"


def export_text_tsv(dst=TEXT_TSV):
    rows = []
    entries = []
    for p in sorted(glob.glob(str(SCRIPT_DIR / "*.json"))):
        doc = json.loads(Path(p).read_text(encoding="utf-8"))
        for e in doc["entries"]:
            jp = (e.get("jp") or "").replace("\r\n", "\n").replace("\n", "\\n").replace("\t", " ")
            en = (e.get("en") or "").replace("\r\n", "\n").replace("\n", "\\n").replace("\t", " ")
            rows.append(f"{e['id']}\t{e['box']}\t{jp}\t{en}")
            entries.append(e)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    return entries


def load_boxes():
    boxes = {}
    for line in BOXES_TSV.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        boxes[cols[0]] = (cols[1], int(cols[2]), cols[3])
    return boxes


def check_pixels(entries, boxes):
    errs = []
    for e in entries:
        en = e.get("en") or ""
        if not en:
            continue
        g = e["box"]
        if g not in boxes:
            continue
        wrap, lim, _shot = boxes[g]
        if g == "music_titles":
            if len(en) > 16:
                errs.append(f"{e['id']}: music_title len {len(en)} > 16 chars (256px)")
            continue
        if wrap != "px":
            continue
        lines = en.split("\n")
        # Row count check
        if e.get("grid") and "x" in e["grid"]:
            max_rows = int(e["grid"].split("x")[1])
            if len(lines) > max_rows:
                errs.append(f"{e['id']} ({g}): {len(lines)} rows > max {max_rows}")
        elif e.get("max_rows") and len(lines) > e["max_rows"]:
            errs.append(f"{e['id']} ({g}): {len(lines)} rows > max {e['max_rows']}")
        # Byte cap check for DrawText EXE strings
        if e.get("encoding") == "drawtext" and e.get("bytes"):
            raw = en.encode("ascii", errors="replace")
            if len(raw) > e["bytes"] - 1:
                errs.append(f"{e['id']} ({g}): {len(raw)}B > max {e['bytes'] - 1}B")
        # Pixel width check per line
        for li, line in enumerate(lines):
            w = font_en.text_width(line)
            line_lim = 236 if (g == "mess_page" and li == 4) or (g == "mess_page_last" and li == 3) else lim
            if w > line_lim:
                errs.append(f"{e['id']} ({g}) line {li + 1}: {w}px > {line_lim}px ({line!r})")
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--widest", type=int, metavar="N", help="print N widest entries per group")
    a = ap.parse_args(argv)

    entries = export_text_tsv()
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "boxes.py"), str(TEXT_TSV), str(BOXES_TSV), "--root", str(ROOT)]
    if a.widest:
        cmd += ["--widest", str(a.widest), "--widths", str(ROOT / "fonts/widths.tsv")]
        return subprocess.run(cmd, cwd=ROOT).returncode

    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode:
        return r.returncode

    boxes = load_boxes()
    px_errs = check_pixels(entries, boxes)
    for err in px_errs[:30]:
        print("PX ERROR:", err)
    if px_errs:
        print(f"pixel lint: {len(px_errs)} problems")
        return 1
    print(f"boxes_check ok: {len(entries)} entries across {len(boxes)} measured groups")
    return 0


if __name__ == "__main__":
    sys.exit(main())
