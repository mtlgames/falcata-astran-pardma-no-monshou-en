"""List the code sites in PSX.EXE that draw a fixed FONT.TIM rectangle: `pc  u v  w h  text`.

    python -X utf8 tools/debug/label_sites.py [--all] [--vmin 120]

Walks the code once with constant propagation (registers reset at a function's `jr ra`, caller-saved ones after a call)
and pairs each constant `sb v, 0xD(p)` with the nearest constant `sb u, 0xC(p)`, `sh w, 0x10(p)` and `sh h, 0x12(p)` on
the same base register. `text` is the cells of tbl/font_cells.txt under the rectangle. `--all` also prints sites with an
unknown u, w or h (`?`). A u or v computed at run time is not found: those sites draw from lists or per-row offsets."""
import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import text_tables  # noqa: E402

EXE = ROOT / "work/disc/tree/PSX.EXE"
CELLS = (ROOT / "tbl/font_cells.txt").read_text(encoding="utf-8").split("\n")
CALL_CLOBBERS = [1, *range(2, 16), 24, 25, 31]


def signed(v):
    return v - 0x10000 if v & 0x8000 else v


def text_at(u, v, w, h):
    out = []
    for y in range(v, v + max(h or 12, 1), 12):
        row = CELLS[y // 12] if y // 12 < len(CELLS) else ""
        out.append("".join(row[x // 12] if x // 12 < len(row) else "." for x in range(u, u + max(w or 12, 1), 12)))
    return "/".join(out)


def scan(data, base):
    """Constant byte and halfword stores: [(pc, base register, its epoch, offset, value or None)]."""
    regs, epoch = {0: 0}, [0] * 32
    sums = {}  # register -> (unknown register, its epoch, constant, own epoch) for `constant + unknown`
    stores = []

    def put(r, value):
        if r:
            epoch[r] += 1
            if value is None:
                regs.pop(r, None)
            else:
                regs[r] = value & 0xFFFFFFFF

    pending = None  # effect of a jump, applied after its delay slot
    for off in range(0x800, len(data) - 3, 4):
        w = struct.unpack_from("<I", data, off)[0]
        pc = base + off
        op, rs, rt, rd, imm, fn = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w & 0xFFFF, w & 63
        effect, pending = pending, None
        if op == 0x0F:
            put(rt, imm << 16)
        elif op in (8, 9):
            put(rt, regs[rs] + signed(imm) if rs in regs else None)
        elif op == 0x0D:
            put(rt, regs[rs] | imm if rs in regs else None)
        elif op == 0x0C:
            put(rt, regs[rs] & imm if rs in regs else None)
        elif op in (0x0A, 0x0B, 0x0E) or 0x20 <= op <= 0x26:
            put(rt, None)
        elif op in (0x28, 0x29):
            if rs in regs:  # a fixed address
                stores.append((pc, 0, 0, regs[rs] + signed(imm), regs.get(rt)))
            elif sums.get(rs, (0, 0, 0, -1))[3] == epoch[rs]:  # table + index, rebuilt in $at for every store
                other, other_epoch, const, _ = sums[rs]
                stores.append((pc, other, other_epoch, const + signed(imm), regs.get(rt)))
            else:
                stores.append((pc, rs, epoch[rs], signed(imm), regs.get(rt)))
        elif op == 0:
            if fn == 0x21 and rs in regs and rt in regs:
                put(rd, regs[rs] + regs[rt])
            elif fn == 0x21 and (rs in regs) != (rt in regs):
                var, known = (rt, rs) if rs in regs else (rs, rt)
                made = (var, epoch[var], regs[known])
                put(rd, None)
                sums[rd] = (*made, epoch[rd])
            elif fn == 0x25 and rs in regs and rt in regs:
                put(rd, regs[rs] | regs[rt])
            elif fn == 0 and rt in regs:
                put(rd, regs[rt] << (w >> 6 & 31))
            elif fn == 8:
                pending = "return" if rs == 31 else None
            elif fn == 9:
                pending = "call"
            else:
                put(rd, None)
        elif op == 3:
            pending = "call"
        if effect == "call":
            for r in CALL_CLOBBERS:
                put(r, None)
        elif effect == "return":
            for r in range(1, 32):
                put(r, None)
    return stores


def sites(vmin=120):
    data = EXE.read_bytes()
    stores = scan(data, text_tables.BASE)
    out = []
    for i, (pc, reg, ep, off, v) in enumerate(stores):
        if v is None or not vmin <= v < 256:
            continue
        near = [s for s in stores[max(0, i - 40):i + 40] if s[1] == reg and s[2] == ep and abs(s[0] - pc) < 0x140]

        def field(delta):
            hits = [s for s in near if s[3] == off + delta]
            return min(hits, key=lambda s: abs(s[0] - pc))[4] if hits else None

        if not any(s[3] == off - 1 for s in near):
            continue
        out.append((pc, field(-1), v, field(3), field(5)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--vmin", type=int, default=120)
    a = ap.parse_args()
    n = 0
    for pc, u, v, w, h in sites(a.vmin):
        if not a.all and (u is None or w is None or h is None):
            continue
        n += 1
        print(f"{pc:08X}", *("?" if x is None else x for x in (u, v, w, h)), text_at(u, v, w, h) if u is not None else "?")
    print(f"{n} sites")


if __name__ == "__main__":
    main()
