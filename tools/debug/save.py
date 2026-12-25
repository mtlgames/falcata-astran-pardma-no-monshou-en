"""Edit a game-written Falcata PS1 memory card (.mcd) and verify/fix MC directory XORs.

    python -X utf8 tools/debug/save.py work/saves/base_ch1.mcd --info
    python -X utf8 tools/debug/save.py work/saves/base_ch1.mcd -o work/saves/ch3.mcd --chapter 2 --silver 999 --max-stats

Start every edit from a game-written base .mcd (never zeros). See tools/debug/save_layout.md for offsets.
"""
import argparse
import struct
import sys
from pathlib import Path

CARD_SIZE = 131072
BLOCK_SIZE = 8192
SAVE_NAME = b"BISLPS-00010FALCATA0"
DATA_OFF = 0x0100
CHARS_OFF = DATA_OFF
CHARS_COUNT = 243
CHAR_STRIDE = 0x44
FORCES_OFF = CHARS_OFF + CHARS_COUNT * CHAR_STRIDE  # 0x418C
FORCES_COUNT = 100
FORCE_STRIDE = 0x4C
HDR_OFF = FORCES_OFF + FORCES_COUNT * FORCE_STRIDE  # 0x5F3C
HDR_SIZE = 0x04BC


def frame_xor(frame):
    x = 0
    for b in frame[:127]:
        x ^= b
    return x


def find_save_blocks(mcd):
    """Return the list of 1-based block numbers belonging to BISLPS-00010FALCATA0."""
    if len(mcd) != CARD_SIZE:
        raise ValueError(f"Expected {CARD_SIZE}-byte PS1 .mcd, got {len(mcd)} bytes")
    for slot in range(1, 16):
        f = mcd[slot * 128 : (slot + 1) * 128]
        if f[0] == 0x51 and f[10 : 10 + len(SAVE_NAME)] == SAVE_NAME:
            blocks = [slot]
            nxt = struct.unpack_from("<H", f, 8)[0]
            while nxt != 0xFFFF:
                b = nxt + 1
                if not (1 <= b <= 15) or b in blocks:
                    raise ValueError(f"Corrupt MC block chain at slot {slot}")
                blocks.append(b)
                nf = mcd[b * 128 : (b + 1) * 128]
                nxt = struct.unpack_from("<H", nf, 8)[0]
            if len(blocks) != 4:
                raise ValueError(f"Expected 4 save blocks, found {len(blocks)}: {blocks}")
            return blocks
    raise ValueError(f"Save {SAVE_NAME.decode('ascii')} not found in memory card")


def read_payload(mcd, blocks):
    return bytearray().join(mcd[b * BLOCK_SIZE : (b + 1) * BLOCK_SIZE] for b in blocks)


def write_payload(mcd, blocks, payload):
    out = bytearray(mcd)
    for i, b in enumerate(blocks):
        out[b * BLOCK_SIZE : (b + 1) * BLOCK_SIZE] = payload[i * BLOCK_SIZE : (i + 1) * BLOCK_SIZE]
    # Recompute directory frame XORs in Block 0 (frames 0..15)
    for slot in range(16):
        off = slot * 128
        out[off + 127] = frame_xor(out[off : off + 128])
    return bytes(out)


def encode_name(text, width=16, ascii_mode=False):
    """Encode a name: ASCII NUL-padded when ascii_mode=True, else Shift-JIS full-width space padded."""
    if ascii_mode:
        raw = text.encode("ascii")[: width - 1]
        return raw + b"\x00" * (width - len(raw))
    out = bytearray()
    for ch in text:
        if "0" <= ch <= "9" or "A" <= ch <= "Z":
            ch = chr(ord(ch) + 0xFEE0)
        elif "a" <= ch <= "z":
            ch = chr(ord(ch.upper()) + 0xFEE0)
        elif ch == " ":
            ch = "\u3000"
        b = ch.encode("cp932")
        if len(out) + len(b) > width:
            break
        out.extend(b)
    while len(out) + 2 <= width:
        out.extend(b"\x81\x40")
    while len(out) < width:
        out.append(0)
    return bytes(out[:width])


def show_info(mcd):
    blocks = find_save_blocks(mcd)
    p = read_payload(mcd, blocks)
    ch, turn = struct.unpack_from("<hh", p, HDR_OFF + 6)
    p_forces = struct.unpack_from("<4h", p, HDR_OFF + 0x52)
    print(f"Save {SAVE_NAME.decode('ascii')} in blocks {blocks}")
    print(f"  Chapter: {ch + 1} (raw {ch}), Turn: {turn}, Player forces: {p_forces}")
    for fid in range(6):
        o = FORCES_OFF + fid * FORCE_STRIDE
        name = p[o : o + 16].split(b"\0")[0].decode("cp932", "replace").strip("\u3000")
        x, y, n = struct.unpack_from("<3h", p, o + 0x16)
        rb, sl, tr = struct.unpack_from("<3h", p, o + 0x2A)
        mems = struct.unpack_from("<6h", p, o + 0x1E)
        print(f"  Force[{fid}] {name:8s} pos=({x},{y}) members={n} {list(mems[:n])} RB={rb} SL={sl} TR={tr}")
    for cid in (0, 48, 49, 1):
        o = CHARS_OFF + cid * CHAR_STRIDE
        name = p[o + 2 : o + 18].split(b"\0")[0].decode("cp932", "replace").strip("\u3000")
        hp, mhp, str_, int_, cha, loy = struct.unpack_from("<6h", p, o + 0x24)
        items = struct.unpack_from("<3h", p, o + 0x36)
        print(f"  Char[{cid:2d}] {name:8s} HP={hp}/{mhp} STR={str_} INT={int_} CHA={cha} LOY={loy} items={list(items)}")


def edit_save(mcd, args):
    blocks = find_save_blocks(mcd)
    p = read_payload(mcd, blocks)
    if args.chapter is not None:
        if not (0 <= args.chapter <= 4):
            raise ValueError("--chapter must be 0..4 (chapters 1..5)")
        struct.pack_into("<h", p, HDR_OFF + 6, args.chapter)
    if args.turn is not None:
        struct.pack_into("<h", p, HDR_OFF + 8, args.turn)
    if getattr(args, "members", None):
        fo = FORCES_OFF + args.force * FORCE_STRIDE
        mids = [int(x) for x in args.members.split(",") if x.strip()]
        assert 1 <= len(mids) <= 6
        struct.pack_into("<h", p, fo + 0x1A, len(mids))
        padded = mids + [-1] * (6 - len(mids))
        struct.pack_into("<6h", p, fo + 0x1E, *padded)
    if args.max_stats:
        fo = FORCES_OFF + args.force * FORCE_STRIDE
        struct.pack_into("<hh", p, fo + 0x2A, 99, 99)
        mems = struct.unpack_from("<6h", p, fo + 0x1E)
        for cid in mems:
            if 0 <= cid < CHARS_COUNT:
                co = CHARS_OFF + cid * CHAR_STRIDE
                struct.pack_into("<6h", p, co + 0x24, 99, 99, 9, 9, 9, 99)
    if args.ruby is not None:
        struct.pack_into("<h", p, FORCES_OFF + args.force * FORCE_STRIDE + 0x2A, args.ruby)
    if args.silver is not None:
        struct.pack_into("<h", p, FORCES_OFF + args.force * FORCE_STRIDE + 0x2C, args.silver)
    if args.all_items or getattr(args, "items", None):
        fo = FORCES_OFF + args.force * FORCE_STRIDE
        mems = [c for c in struct.unpack_from("<6h", p, fo + 0x1E) if 0 <= c < CHARS_COUNT]
        item_seq = [int(x) for x in args.items.split(",")] if getattr(args, "items", None) else None
        item_id = 0
        for cid in mems:
            co = CHARS_OFF + cid * CHAR_STRIDE
            for slot in range(3):
                val = item_seq[item_id % len(item_seq)] if item_seq else (item_id % 15)
                struct.pack_into("<h", p, co + 0x36 + slot * 2, val)
                item_id += 1
        struct.pack_into("<h", p, fo + 0x2E, len(mems) * 3)
    ascii_mode = bool(getattr(args, "ascii", False))
    for spec in args.char_name or []:
        cid_s, name = spec.split(":", 1)
        co = CHARS_OFF + int(cid_s) * CHAR_STRIDE
        p[co + 2 : co + 18] = encode_name(name, 16, ascii_mode=ascii_mode)
    for spec in args.force_name or []:
        fid_s, name = spec.split(":", 1)
        fo = FORCES_OFF + int(fid_s) * FORCE_STRIDE
        p[fo : fo + 16] = encode_name(name, 16, ascii_mode=ascii_mode)
    for spec in args.char_hp or []:
        cid_s, hp_s = spec.split(":", 1)
        co = CHARS_OFF + int(cid_s) * CHAR_STRIDE
        hp = int(hp_s)
        struct.pack_into("<hh", p, co + 0x24, hp, hp)
    for spec in args.force_pos or []:
        fid_s, xy = spec.split(":", 1)
        x_s, y_s = xy.split(",", 1)
        fo = FORCES_OFF + int(fid_s) * FORCE_STRIDE
        struct.pack_into("<hh", p, fo + 0x16, int(x_s), int(y_s))
    return write_payload(mcd, blocks, p)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", help="game-written base .mcd file")
    ap.add_argument("-o", "--out", help="output .mcd path")
    ap.add_argument("--info", action="store_true", help="print decoded save fields")
    ap.add_argument("--force", type=int, default=0, help="target force index for --silver/--ruby/--max-stats/--all-items (default 0)")
    ap.add_argument("--chapter", type=int, help="chapter 0..4 (chapters 1..5)")
    ap.add_argument("--turn", type=int, help="turn number")
    ap.add_argument("--ruby", type=int, help="force RB (rubies/supplies)")
    ap.add_argument("--silver", type=int, help="force SL (silver)")
    ap.add_argument("--max-stats", action="store_true", help="max HP/stats/RB/SL for target force")
    ap.add_argument("--all-items", action="store_true", help="fill target force members' item slots")
    ap.add_argument("--char-name", action="append", help="ID:NAME (e.g. 0:WWWWWWWW)")
    ap.add_argument("--force-name", action="append", help="ID:NAME (e.g. 0:TEST)")
    ap.add_argument("--char-hp", action="append", help="ID:HP")
    ap.add_argument("--force-pos", action="append", help="ID:X,Y")
    ap.add_argument("--ascii", action="store_true", help="encode --char-name/--force-name as 1-byte ASCII (English build)")
    ap.add_argument("--members", help="comma-separated character IDs for target force (up to 6)")
    ap.add_argument("--items", help="comma-separated item IDs to assign across target force members (up to 18)")
    args = ap.parse_args(argv)
    mcd = Path(args.base).read_bytes()
    if args.info:
        show_info(mcd)
        if not args.out:
            return 0
    if not args.out:
        ap.error("--out is required unless --info is used alone")
    out = edit_save(mcd, args)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_bytes(out)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
