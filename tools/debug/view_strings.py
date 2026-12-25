"""Show any EXE string(s) from tbl/text_tables.tsv inside Falcata's own speech box.

    python -X utf8 tools/debug/view_strings.py --id story_lines:0,duel_talk:0,trade_talk:0 --out work/qa/sv_sample --sheet
    python -X utf8 tools/debug/view_strings.py --table advice --ids 0-9 --out work/qa/sv_advice --sheet
    python -X utf8 tools/debug/view_strings.py --all --out work/qa/sv_all --jobs 4

Skips music_titles (drawn with BIOS KanjiFntPrint) and save_title (console BIOS memory-card title).
Uses tools/debug/string_viewer.lua with emu.py --debugger; logs TEXT <hex_addr> for textcover.py.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import skill  # noqa: E402
import text_tables  # noqa: E402

NON_DRAWTEXT = {"music_titles", "save_title"}
# Top advisor speech box in 320x240 frame (for zoomed contact sheets)
ADVISOR_CROP = "144,10,168,64"


def parse_grid(g):
    c, r = g.split("x")
    return int(c), int(r)


def select_strings(tables, ids_arg=None, id_list=None, all_tables=False):
    by_name = {r["name"]: r for r in text_tables.rows()}
    out = []
    if id_list:
        for spec in id_list.split(","):
            tname, idx_s = spec.strip().split(":")
            r = by_name[tname]
            idx = int(idx_s)
            if not (0 <= idx < r["count"]):
                raise ValueError(f"{spec}: out of range 0..{r['count']-1}")
            c, rows = parse_grid(r["grid"])
            out.append((f"{tname}:{idx}", r["addr"] + idx * r["stride"], c, rows))
        return out

    chosen = [r for r in text_tables.rows() if r["name"] not in NON_DRAWTEXT] if all_tables else [by_name[t] for t in tables]
    for r in chosen:
        c, rows = parse_grid(r["grid"])
        if ids_arg and not all_tables:
            indices = []
            for part in ids_arg.split(","):
                if "-" in part:
                    lo, hi = (int(x) for x in part.split("-", 1))
                    indices.extend(range(lo, hi + 1))
                else:
                    indices.append(int(part))
        else:
            indices = range(r["count"])
        for idx in indices:
            if not (0 <= idx < r["count"]):
                raise ValueError(f"{r['name']}:{idx}: out of range 0..{r['count']-1}")
            out.append((f"{r['name']}:{idx}", r["addr"] + idx * r["stride"], c, rows))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default="build/falcata_en.cue")
    ap.add_argument("--out", required=True)
    ap.add_argument("--table", action="append", help="table name from tbl/text_tables.tsv (repeatable)")
    ap.add_argument("--ids", help="index range for --table, e.g. 0-9 or 0,5,10")
    ap.add_argument("--id", help="comma-separated table:index list, e.g. story_lines:0,duel_talk:0")
    ap.add_argument("--all", action="store_true", help="all DrawText tables in tbl/text_tables.tsv")
    ap.add_argument("--state-in", help="optional ch1_cmd.sstate to skip cold boot")
    ap.add_argument("--sheet", action="store_true", help="build a 2x zoomed contact sheet of the speech box")
    ap.add_argument("--crop", default=ADVISOR_CROP, help=f"crop rect for --sheet (default {ADVISOR_CROP})")
    args = ap.parse_args(argv)

    if not (args.table or args.id or args.all):
        ap.error("pass --table, --id, or --all")
    items = select_strings(args.table or [], args.ids, args.id, args.all)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    list_path = out / "list.tsv"
    list_path.write_text(
        "\n".join(f"{sid}\t{addr:08X}\t{cols}\t{rows}" for sid, addr, cols, rows in items) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    frames = (200 if args.state_in else 3400) + len(items) * 6 + 60
    emu_py = str(Path(skill.SKILL) / "scripts" / "emu.py")
    cmd = [
        sys.executable, "-X", "utf8", emu_py, args.rom,
        "--debugger",
        "--out", str(out),
        "--script", str(ROOT / "tools" / "debug" / "string_viewer.lua"),
        "--var", f"STR_FILE='{list_path.resolve().as_posix()}'",
        "--frames", str(frames),
        "--smoke",
    ]
    if args.state_in:
        cmd += ["--state-in", args.state_in]
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode:
        return r.returncode
    if args.sheet:
        sheet_py = str(Path(skill.SKILL) / "scripts" / "sheet.py")
        scmd = [
            sys.executable, "-X", "utf8", sheet_py, str(out),
            "--crop", args.crop, "--zoom", "2", "--cols", "3",
            "--out", str(out / "sheet.png"),
        ]
        r2 = subprocess.run(scmd, cwd=ROOT)
        if r2.returncode:
            return r2.returncode
    print(f"viewed {len(items)} strings -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
