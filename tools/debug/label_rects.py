"""Every FONT.TIM rectangle the game has built a sprite for, read from the savestates in work/states.

    python -X utf8 tools/debug/label_rects.py [--vmin 120] [STATE ..]     text  u v w h  scenes (drawn = linked on screen)

The game keeps its SPRT packets in static buffers, so one state holds the packets of its scene and of most scenes before
it. A packet counts when its code byte is SPRT (0x64-0x67), its CLUT is one FONT.TIM uses and u+w, v+h stay in the page.
Primitives reach other pages too: rects whose text makes no sense belong to another TIM that shares the CLUT row."""
import argparse
import struct
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/debug"))
import text_tables  # noqa: E402
from label_sites import EXE, text_at  # noqa: E402

FONT_CLUT = 0x7C09  # FONT.TIM's 16 palettes: x 144, y 496..511 (file record of \ETC\FONT.TIM)


def ram(path):
    """The 2 MB of main RAM inside an (uncompressed) PCSX-Redux state, found by the EXE's own code."""
    blob = path.read_bytes()
    exe = EXE.read_bytes()
    probe_addr = 0x80014660
    probe = exe[probe_addr - text_tables.BASE:][:64]
    at = blob.find(probe)
    if at < 0:
        return None
    start = at - (probe_addr & 0x1FFFFF)
    return blob[start:start + 0x200000]


def packets(mem, vmin):
    for at in range(0, len(mem) - 20, 4):
        size = {0x64: None, 0x74: 8, 0x7C: 16}.get(mem[at + 7] & 0xFC, 0)
        if size == 0 or mem[at + 3] not in (3, 4):
            continue
        x, y, u, v, clut, w, h = struct.unpack_from("<hhBBHhh", mem, at + 8)
        w, h = (size, size) if size else (w, h)
        if clut & 0x7C3F == FONT_CLUT and v >= vmin and 0 < w <= 256 - u and 0 < h <= 256 - v:
            yield u, v, w, h, x, y


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vmin", type=int, default=120)
    ap.add_argument("states", nargs="*")
    a = ap.parse_args()
    paths = [Path(p) for p in a.states] or sorted((ROOT / "work/states").glob("*.sstate"))
    rects = defaultdict(lambda: defaultdict(set))
    for path in paths:
        mem = ram(path)
        if mem is None:
            print(f"# {path.stem}: no RAM found")
            continue
        for u, v, w, h, x, y in packets(mem, a.vmin):
            rects[(v, u, w, h)][path.stem].add((x, y))
    print(f"# {len(rects)} rects")
    for (v, u, w, h), seen in sorted(rects.items()):
        print(u, v, w, h, text_at(u, v, w, h), " ".join(f"{s}@{sorted(p)[0][0]},{sorted(p)[0][1]}" for s, p in list(seen.items())[:3]),
              f"+{len(seen) - 3}" if len(seen) > 3 else "", sep="\t")


if __name__ == "__main__":
    main()
