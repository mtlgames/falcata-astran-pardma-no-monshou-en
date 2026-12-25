"""List the GPU packets in a RAM dump that draw from FONT.TIM: which cells each screen's labels use, and where.

  python -X utf8 tools/debug/fontprims.py ram.bin..

FONT.TIM sits at VRAM (320,0), CLUTs (144,496) + n rows, so a packet's clut halfword is 0x7C09 + n*0x40.
Text drawn by DrawText uses 12x12 SPRTs in the buffers at 8010d7c4 / 80116dc4; those are counted, not listed.
Finds SPRT (0x64-0x67) and POLY_FT4 (0x2c-0x2f). Stale packets from earlier frames can show up too.
"""
import struct
import sys

TEXT = (0x10D7C4, 0x120400)
PAGE = None     # --page N: also list POLY_FT4s on texture page N (7 = the MESSn story pictures)


def font_clut(c):
    return (c - 0x7C09) % 0x40 == 0 and 0 <= (c - 0x7C09) // 0x40 < 16


def scan(ram):
    out, text = [], 0
    for o in range(0, len(ram) - 40, 4):
        code = ram[o + 7]
        if code & 0xFC == 0x64:
            x, y, u, v, clut, w, h = struct.unpack_from('<hhBBHHH', ram, o + 8)
            if font_clut(clut) and 0 < w <= 256 and 0 < h <= 64:
                if TEXT[0] <= o < TEXT[1]:
                    text += 1
                else:
                    out.append((o, 'SPRT', x, y, u, v, w, h, (clut - 0x7C09) // 0x40))
        elif code & 0xFC == 0x2C:
            x, y, u, v, clut = struct.unpack_from('<hhBBH', ram, o + 8)
            x3, y3, u3, v3 = struct.unpack_from('<hhBB', ram, o + 32)
            tpage = struct.unpack_from('<H', ram, o + 22)[0]
            if PAGE is not None and tpage & 0x1F == PAGE:
                out.append((o, 'FT4', x, y, u, v, x3 - x, y3 - y, clut))
            elif font_clut(clut) and tpage & 0x1F == 5:
                out.append((o, 'FT4', x, y, u, v, u3 - u, v3 - v, (clut - 0x7C09) // 0x40))
    return out, text


def main():
    global PAGE
    args = sys.argv[1:]
    if '--page' in args:
        i = args.index('--page')
        PAGE = int(args[i + 1])
        del args[i:i + 2]
    for p in args:
        prims, text = scan(open(p, 'rb').read())
        print('== %s: %d label packets, %d text-buffer sprites' % (p, len(prims), text))
        seen = set()
        for o, kind, x, y, u, v, w, h, pal in prims:
            key = (x, y, u, v, w, h)
            if key in seen:
                continue
            seen.add(key)
            print('  %08x %-4s xy=(%d,%d) uv=(%d,%d) %dx%d cell=(%d,%d) pal=%d' % (
                0x80000000 + o, kind, x, y, u, v, w, h, u // 12, v // 12, pal))


if __name__ == '__main__':
    main()
