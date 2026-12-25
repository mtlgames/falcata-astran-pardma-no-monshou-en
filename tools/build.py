"""Build the English disc: unpack Track 01 with dumpsxiso, apply patches, repack with mkpsxiso.

    python -X utf8 tools/build.py              -> build/falcata_en.bin, build/falcata_en.cue
    python -X utf8 tools/build.py --marker     -> Phase 5 marker build (VWF + [id] markers)
    python -X utf8 tools/build.py --identity   -> unmodified Track 01 (byte-identical to rom/)

Checks the dump against rom.sha1 first. Only track 01 (data) is written; tracks 02-12 are CD audio and the
.cue points at the originals in rom/."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402

BASE = "Falcata - Astran Pardma no Monshou (Japan)"
ORIG = ROOT / "rom" / f"{BASE} (Track 01).bin"
ORIG_CUE = ROOT / "rom" / f"{BASE}.cue"
DISC_DIR = ROOT / "work" / "disc"
OUT = ROOT / "build" / "falcata_en.bin"
SECTOR_SIZE = 2352


def find_tool(name):
    """Locate dumpsxiso or mkpsxiso under tools/mkpsxiso/ (pinned local install) or PATH."""
    base = ROOT / "tools" / "mkpsxiso"
    for suffix in (".exe", ""):
        hits = sorted(base.rglob(f"{name}{suffix}")) if base.is_dir() else []
        for p in hits:
            if p.is_file():
                return str(p)
    found = shutil.which(name)
    if not found:
        sys.exit(f"missing {name}: run fetch_emu.py mkpsxiso")
    return found


def cue_text(cue, track1="falcata_en.bin", audio_dir="../rom/"):
    """The original cue sheet with track 01 pointing at our image and the audio tracks at audio_dir."""
    def name(m):
        return f'FILE "{track1 if "(Track 01)" in m[1] else audio_dir + m[1]}"'
    return re.sub(r'FILE "([^"]+)"', name, cue)


def track1_bytes(cue_str):
    """Byte length of Track 01 from mkpsxiso's generated CUE sheet (Track 02's INDEX 00)."""
    m = re.search(r"TRACK\s+02\s+AUDIO\b.*?INDEX\s+00\s+(\d+):(\d+):(\d+)", cue_str, re.S)
    if not m:
        raise ValueError("TRACK 02 INDEX 00 not found in mkpsxiso cue sheet")
    mm, ss, ff = (int(x) for x in m.groups())
    return ((mm * 60 + ss) * 75 + ff) * SECTOR_SIZE


def unpack(cue=ORIG_CUE, dest=DISC_DIR):
    """Unpack the original disc into dest/tree and dest/layout.xml (with relative paths in the XML)."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    cmd = [find_tool("dumpsxiso"), "-q", "-x", "tree", "-s", "layout.xml", str(Path(cue).resolve())]
    r = subprocess.run(cmd, cwd=dest, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"dumpsxiso failed ({r.returncode}): {r.stderr or r.stdout}")
    return dest / "layout.xml"


def ensure_unpacked(disc_dir=DISC_DIR):
    """Unpack the original disc into disc_dir if not already unpacked."""
    disc_dir = Path(disc_dir)
    layout = disc_dir / "layout.xml"
    if not (layout.is_file() and (disc_dir / "tree" / "PSX.EXE").is_file()
            and (disc_dir / "tree" / "license_data.dat").is_file()):
        unpack(ORIG_CUE, disc_dir)
    return layout


def _stage_xml(layout_xml, dst_xml, overrides=None):
    """Write a copy of layout_xml pointing at the pristine tree, applying any per-file overrides."""
    layout_xml = Path(layout_xml).resolve()
    base = layout_xml.parent
    tree = ET.parse(layout_xml)
    root = tree.getroot()

    norm_overrides = {
        k.replace("\\", "/").lstrip("/").upper(): str(Path(v).resolve())
        for k, v in (overrides or {}).items()
    }
    matched = set()

    for lic in root.iter("license"):
        if "file" in lic.attrib:
            lic.set("file", str((base / lic.attrib["file"]).resolve()))
    for tr in root.iter("track"):
        if tr.attrib.get("type") == "audio" and "source" in tr.attrib:
            tr.set("source", str((base / tr.attrib["source"]).resolve()))

    def walk(elem, prefix=""):
        for child in elem:
            if child.tag == "dir":
                if "source" in child.attrib:
                    child.set("source", str((base / child.attrib["source"]).resolve()))
                walk(child, prefix + child.attrib["name"].upper() + "/")
            elif child.tag == "file":
                if "source" in child.attrib:
                    child.set("source", str((base / child.attrib["source"]).resolve()))
                rel = prefix + child.attrib["name"].upper()
                if rel in norm_overrides:
                    child.set("source", norm_overrides[rel])
                    matched.add(rel)

    for dt in root.iter("directory_tree"):
        if "source" in dt.attrib:
            dt.set("source", str((base / dt.attrib["source"]).resolve()))
        walk(dt)

    missing = sorted(set(norm_overrides) - matched)
    if missing:
        raise ValueError(f"override paths not found in {layout_xml.name}: {', '.join(missing)}")

    tree.write(dst_xml, encoding="utf-8")


def pack_track1(layout_xml, out_bin, overrides=None):
    """Repack Track 01 from layout_xml (with optional {disc_path: local_file} overrides) into out_bin."""
    out_bin = Path(out_bin).resolve()
    out_bin.parent.mkdir(parents=True, exist_ok=True)
    tmp_bin = out_bin.with_suffix(".tmp")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        staged_xml = td / "layout.xml"
        tmp_cue = td / "out.cue"
        _stage_xml(layout_xml, staged_xml, overrides=overrides)
        cmd = [find_tool("mkpsxiso"), "-q", "-y", "-o", str(tmp_bin), "-c", str(tmp_cue), str(staged_xml)]
        try:
            r = subprocess.run(cmd, cwd=td, capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError(f"mkpsxiso failed ({r.returncode}): {r.stderr or r.stdout}")
            size = track1_bytes(tmp_cue.read_text(encoding="utf-8"))
            with open(tmp_bin, "r+b") as f:
                f.truncate(size)
            os.replace(tmp_bin, out_bin)
        except BaseException:
            if tmp_bin.exists():
                tmp_bin.unlink()
            raise
    return out_bin


def _audio_dir_for(out_dir):
    try:
        rel = os.path.relpath(ORIG_CUE.parent, out_dir).replace("\\", "/")
    except ValueError:
        rel = ORIG_CUE.parent.as_posix()
    return rel.rstrip("/") + "/"


def build(out=OUT, overrides=None, identity=False, marker=False, qa=None):
    check_rom.check()
    layout = ensure_unpacked()
    out = Path(out)
    if identity:
        patch_map = None
    elif overrides is not None:
        patch_map = overrides
    else:
        import boxes_check
        import patch as patch_mod
        patch_map = patch_mod.patch_all(ROOT / "work" / "build", marker=marker, qa_overrides=qa)
        if not marker and not qa:
            shutil.copy2(ROOT / "work" / "build" / "strings.tsv", out.parent / "strings.tsv")
            boxes_check.export_text_tsv(out.parent / "text.tsv")
    pack_track1(layout, out, overrides=patch_map)
    cue = cue_text(ORIG_CUE.read_text(encoding="utf-8"), track1=out.name, audio_dir=_audio_dir_for(out.parent))
    out.with_suffix(".cue").write_text(cue, encoding="utf-8", newline="\n")
    try:
        shown = out.resolve().relative_to(ROOT)
    except ValueError:
        shown = out
    print(f"built {shown}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT, help="output Track 01 .bin path")
    ap.add_argument("--identity", action="store_true", help="repack with no edits (byte-identical to Track 01)")
    ap.add_argument("--marker", action="store_true", help="build Phase 5 marker disc ([id] markers for untranslated)")
    ap.add_argument("--qa", action="append", default=[], metavar="ID=TEXT",
                    help="override a single string id for measuring/torture shots (repeatable)")
    a = ap.parse_args(argv)
    qa_map = {}
    for item in a.qa:
        k, eq, v = item.partition("=")
        if not eq:
            sys.exit(f"bad --qa {item!r}: expected ID=TEXT")
        qa_map[k] = v
    build(out=a.out, identity=a.identity, marker=a.marker, qa=qa_map)


if __name__ == "__main__":
    main()
