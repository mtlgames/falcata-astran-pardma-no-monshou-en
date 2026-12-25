"""Decode the EXE's (u16 u, u16 v) FONT.TIM cell lists: title menu, prompts and other labels drawn cell by cell.

  python -X utf8 tools/debug/celllists.py [work/disc/tree/PSX.EXE] [--min 3] [--range 80010000 80014400]
  python -X utf8 tools/debug/celllists.py --sjis-table     check the Shift-JIS -> cell table at 800cb748

A run is a stretch of 4-byte pairs whose u and v are both multiples of 12 inside the 21x20 grid of
tbl/font_cells.txt. Prints address, cell count and text.
"""
import argparse
import struct

BASE = 0x8000F800
CELLS = [line.rstrip('\n') for line in open('tbl/font_cells.txt', encoding='utf-8')]
assert all(len(r) == 21 for r in CELLS) and len(CELLS) == 20, [len(r) for r in CELLS]


def cell(u, v):
    if u % 12 or v % 12 or u >= 252 or v >= 240:
        return None
    c = CELLS[v // 12][u // 12]
    return None if c == '□' else c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('exe', nargs='?', default='work/disc/tree/PSX.EXE')
    ap.add_argument('--min', type=int, default=3)
    ap.add_argument('--range', nargs=2, default=['80010000', '80014400'])
    ap.add_argument('--sjis-table', action='store_true')
    a = ap.parse_args()
    d = open(a.exe, 'rb').read()
    if a.sjis_table:
        for name, first, addr, n in (('sym', 0x8140, 0x800CB748, 10), ('digit', 0x824F, 0x800CB770, 10),
                                     ('latin', 0x8260, 0x800CB798, 26), ('hira', 0x829F, 0x800CB800, 83),
                                     ('kata', 0x8340, 0x800CB94C, 87)):
            out = []
            for i in range(n):
                u, v = struct.unpack_from('<HH', d, addr - BASE + 4 * i)
                try:
                    want = struct.pack('>H', first + i).decode('cp932')
                except UnicodeDecodeError:
                    want = '-'
                got = cell(u, v)
                out.append(want if got == want or got and ord(want) - ord(got) == 0xFEE0 else '%s>%s' % (want, got))
            print(name, ' '.join(out))
        return
    lo, hi = (int(x, 16) for x in a.range)
    p = lo
    while p < hi:
        s, q = '', p
        while q < hi:
            c = cell(*struct.unpack_from('<HH', d, q - BASE))
            if c is None:
                break
            s, q = s + c, q + 4
        if len(s) >= a.min and len(set(s.strip('　'))) >= 2:
            print('%08x %3d %s' % (p, len(s), s))
            p = q
        else:
            p += 4 if not s else 2 if q == p else 4


if __name__ == '__main__':
    main()
