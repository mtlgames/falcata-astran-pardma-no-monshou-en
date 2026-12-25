"""Proportional 8x12 English pixel font for Falcata (MIT, drawn for this project).

- Covers all 95 printable ASCII characters 0x20..0x7E (+ 0x7F blank).
- Packed onto a 256x36 sheet (32 columns x 3 rows of 8x12 cells) for ETC/FONT.TIM at y=84..119.
- Also renders crisp proportional text onto 4bpp MESSn story TIMs (256x256, pal 0).

Usage:
  python -X utf8 tools/font_en.py export     # writes fonts/vwf_8x12.png and fonts/widths.tsv
  python -X utf8 tools/font_en.py preview    # writes work/re/font_preview.png (blue & white bg)
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT_V_BASE = 84  # y=84..119 in ETC/FONT.TIM (rows 7-9, 256x36 px)
CELL_W = 8
CELL_H = 12
SPACE_W = 3

# 12-row bitmap patterns (each row <= 7 px wide; advance = max_ink_width + 1, min 2, max 8).
# Baseline is row 9 (0-indexed); caps occupy rows 2..9 (8 px), x-height rows 4..9 (6 px), descenders 4..11.
RAW_GLYPHS = {
    " ": (SPACE_W, []),
    "!": (3, [
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        "...",
        ".#.",
    ]),
    '"': (5, [
        "#.#",
        "#.#",
        "#.#",
    ]),
    "#": (7, [
        ".#..#.",
        ".#..#.",
        "######",
        ".#..#.",
        "######",
        ".#..#.",
        ".#..#.",
    ]),
    "$": (6, [
        "..#..",
        ".####",
        "#.#..",
        ".###.",
        "..#.#",
        "####.",
        "..#..",
    ]),
    "%": (7, [
        "##...#",
        "##..#.",
        "...#..",
        "..#...",
        ".#..##",
        "#...##",
    ]),
    "&": (7, [
        ".###..",
        "#...#.",
        "#..#..",
        ".##...",
        "#..#.#",
        "#...#.",
        ".###.#",
    ]),
    "'": (3, [
        "#",
        "#",
        "#",
    ]),
    "(": (4, [
        "..#",
        ".#.",
        "#..",
        "#..",
        "#..",
        "#..",
        ".#.",
        "..#",
    ]),
    ")": (4, [
        "#..",
        ".#.",
        "..#",
        "..#",
        "..#",
        "..#",
        ".#.",
        "#..",
    ]),
    "*": (6, [
        "..#..",
        "#.#.#",
        ".###.",
        "#.#.#",
        "..#..",
    ]),
    "+": (6, [
        ".....",
        "..#..",
        "..#..",
        "#####",
        "..#..",
        "..#..",
    ]),
    ",": (3, [
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        ".#",
        ".#",
        "#.",
    ]),
    "-": (5, [
        "....",
        "....",
        "....",
        "####",
    ]),
    ".": (3, [
        "..",
        "..",
        "..",
        "..",
        "..",
        "..",
        "##",
        "##",
    ]),
    "/": (5, [
        "...#",
        "...#",
        "..#.",
        "..#.",
        ".#..",
        ".#..",
        "#...",
        "#...",
    ]),
    "0": (6, [
        ".###.",
        "#...#",
        "#..##",
        "#.#.#",
        "##..#",
        "#...#",
        "#...#",
        ".###.",
    ]),
    "1": (6, [
        "..#..",
        ".##..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ]),
    "2": (6, [
        ".###.",
        "#...#",
        "....#",
        "...#.",
        "..#..",
        ".#...",
        "#....",
        "#####",
    ]),
    "3": (6, [
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ]),
    "4": (6, [
        "...#.",
        "..##.",
        ".#.#.",
        "#..#.",
        "#..#.",
        "#####",
        "...#.",
        "...#.",
    ]),
    "5": (6, [
        "#####",
        "#....",
        "#....",
        "####.",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ]),
    "6": (6, [
        ".###.",
        "#...#",
        "#....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ]),
    "7": (6, [
        "#####",
        "....#",
        "...#.",
        "...#.",
        "..#..",
        "..#..",
        ".#...",
        ".#...",
    ]),
    "8": (6, [
        ".###.",
        "#...#",
        "#...#",
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ]),
    "9": (6, [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        ".####",
        "....#",
        "#...#",
        ".###.",
    ]),
    ":": (3, [
        "..",
        "..",
        "##",
        "##",
        "..",
        "..",
        "##",
        "##",
    ]),
    ";": (3, [
        "..",
        "..",
        ".#",
        ".#",
        "..",
        "..",
        ".#",
        ".#",
        "#.",
    ]),
    "<": (5, [
        "....",
        "...#",
        "..#.",
        ".#..",
        "#...",
        ".#..",
        "..#.",
        "...#",
    ]),
    "=": (6, [
        ".....",
        ".....",
        "#####",
        ".....",
        "#####",
    ]),
    ">": (5, [
        "....",
        "#...",
        ".#..",
        "..#.",
        "...#",
        "..#.",
        ".#..",
        "#...",
    ]),
    "?": (6, [
        ".###.",
        "#...#",
        "....#",
        "...#.",
        "..#..",
        "..#..",
        ".....",
        "..#..",
    ]),
    "@": (7, [
        ".####.",
        "#....#",
        "#.###.",
        "#.#.#.",
        "#.###.",
        "#.....",
        ".####.",
    ]),
    "A": (6, [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
    ]),
    "B": (6, [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ]),
    "C": (6, [
        ".###.",
        "#...#",
        "#....",
        "#....",
        "#....",
        "#....",
        "#...#",
        ".###.",
    ]),
    "D": (6, [
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ]),
    "E": (6, [
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#....",
        "#####",
    ]),
    "F": (6, [
        "#####",
        "#....",
        "#....",
        "####.",
        "#....",
        "#....",
        "#....",
        "#....",
    ]),
    "G": (6, [
        ".###.",
        "#...#",
        "#....",
        "#....",
        "#..##",
        "#...#",
        "#...#",
        ".####",
    ]),
    "H": (6, [
        "#...#",
        "#...#",
        "#...#",
        "#####",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
    ]),
    "I": (4, [
        "###",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        "###",
    ]),
    "J": (6, [
        "..###",
        "...#.",
        "...#.",
        "...#.",
        "...#.",
        "#..#.",
        "#..#.",
        ".##..",
    ]),
    "K": (6, [
        "#...#",
        "#..#.",
        "#.#..",
        "##...",
        "#.#..",
        "#..#.",
        "#...#",
        "#...#",
    ]),
    "L": (6, [
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#....",
        "#####",
    ]),
    "M": (8, [
        "#.....#",
        "##...##",
        "#.#.#.#",
        "#..#..#",
        "#.....#",
        "#.....#",
        "#.....#",
        "#.....#",
    ]),
    "N": (6, [
        "#...#",
        "##..#",
        "##..#",
        "#.#.#",
        "#..##",
        "#..##",
        "#...#",
        "#...#",
    ]),
    "O": (6, [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ]),
    "P": (6, [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#....",
        "#....",
        "#....",
        "#....",
    ]),
    "Q": (6, [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#.#.#",
        "#..#.",
        ".##.#",
    ]),
    "R": (6, [
        "####.",
        "#...#",
        "#...#",
        "####.",
        "#.#..",
        "#..#.",
        "#...#",
        "#...#",
    ]),
    "S": (6, [
        ".###.",
        "#...#",
        "#....",
        ".###.",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ]),
    "T": (6, [
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ]),
    "U": (6, [
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ]),
    "V": (6, [
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        ".#.#.",
        "..#..",
    ]),
    "W": (8, [
        "#.....#",
        "#.....#",
        "#.....#",
        "#.....#",
        "#..#..#",
        "#.#.#.#",
        "##...##",
        "#.....#",
    ]),
    "X": (6, [
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        "..#..",
        ".#.#.",
        "#...#",
        "#...#",
    ]),
    "Y": (6, [
        "#...#",
        "#...#",
        ".#.#.",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ]),
    "Z": (6, [
        "#####",
        "....#",
        "...#.",
        "..#..",
        "..#..",
        ".#...",
        "#....",
        "#####",
    ]),
    "[": (4, [
        "###",
        "#..",
        "#..",
        "#..",
        "#..",
        "#..",
        "#..",
        "###",
    ]),
    "\\": (5, [
        "#...",
        "#...",
        ".#..",
        ".#..",
        "..#.",
        "..#.",
        "...#",
        "...#",
    ]),
    "]": (4, [
        "###",
        "..#",
        "..#",
        "..#",
        "..#",
        "..#",
        "..#",
        "###",
    ]),
    "^": (6, [
        "..#..",
        ".#.#.",
        "#...#",
    ]),
    "_": (6, [
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        ".....",
        "#####",
    ]),
    "`": (4, [
        "#..",
        ".#.",
    ]),
    "a": (6, [
        ".....",
        ".....",
        ".###.",
        "....#",
        ".####",
        "#...#",
        "#...#",
        ".####",
    ]),
    "b": (6, [
        "#....",
        "#....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ]),
    "c": (5, [
        "....",
        "....",
        ".###",
        "#...",
        "#...",
        "#...",
        "#...",
        ".###",
    ]),
    "d": (6, [
        "....#",
        "....#",
        ".####",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".####",
    ]),
    "e": (6, [
        ".....",
        ".....",
        ".###.",
        "#...#",
        "#####",
        "#....",
        "#...#",
        ".###.",
    ]),
    "f": (4, [
        ".##",
        "#..",
        "###",
        "#..",
        "#..",
        "#..",
        "#..",
        "#..",
    ]),
    "g": (6, [
        ".....",
        ".....",
        ".####",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".####",
        "....#",
        ".###.",
    ]),
    "h": (6, [
        "#....",
        "#....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
    ]),
    "i": (2, [
        "#",
        ".",
        "#",
        "#",
        "#",
        "#",
        "#",
        "#",
    ]),
    "j": (3, [
        ".#",
        "..",
        ".#",
        ".#",
        ".#",
        ".#",
        ".#",
        ".#",
        ".#",
        "#.",
    ]),
    "k": (5, [
        "#...",
        "#...",
        "#..#",
        "#.#.",
        "##..",
        "#.#.",
        "#..#",
        "#..#",
    ]),
    "l": (3, [
        "#.",
        "#.",
        "#.",
        "#.",
        "#.",
        "#.",
        "#.",
        ".#",
    ]),
    "m": (8, [
        ".......",
        ".......",
        ".##.##.",
        "#..#..#",
        "#..#..#",
        "#..#..#",
        "#..#..#",
        "#..#..#",
    ]),
    "n": (6, [
        ".....",
        ".....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
    ]),
    "o": (6, [
        ".....",
        ".....",
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ]),
    "p": (6, [
        ".....",
        ".....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "####.",
        "#....",
        "#....",
    ]),
    "q": (6, [
        ".....",
        ".....",
        ".####",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".####",
        "....#",
        "....#",
    ]),
    "r": (4, [
        "...",
        "...",
        "#.#",
        "##.",
        "#..",
        "#..",
        "#..",
        "#..",
    ]),
    "s": (5, [
        "....",
        "....",
        ".###",
        "#...",
        ".##.",
        "...#",
        "...#",
        "###.",
    ]),
    "t": (4, [
        ".#.",
        ".#.",
        "###",
        ".#.",
        ".#.",
        ".#.",
        ".#.",
        "..#",
    ]),
    "u": (6, [
        ".....",
        ".....",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".####",
    ]),
    "v": (6, [
        ".....",
        ".....",
        "#...#",
        "#...#",
        "#...#",
        ".#.#.",
        ".#.#.",
        "..#..",
    ]),
    "w": (8, [
        ".......",
        ".......",
        "#.....#",
        "#.....#",
        "#..#..#",
        "#..#..#",
        "#.#.#.#",
        ".#...#.",
    ]),
    "x": (6, [
        ".....",
        ".....",
        "#...#",
        ".#.#.",
        "..#..",
        "..#..",
        ".#.#.",
        "#...#",
    ]),
    "y": (6, [
        ".....",
        ".....",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        "#...#",
        ".####",
        "....#",
        ".###.",
    ]),
    "z": (5, [
        "....",
        "....",
        "####",
        "...#",
        "..#.",
        ".#..",
        "#...",
        "####",
    ]),
    "{": (5, [
        "..##",
        ".#..",
        ".#..",
        "#...",
        ".#..",
        ".#..",
        ".#..",
        "..##",
    ]),
    "|": (2, [
        "#",
        "#",
        "#",
        "#",
        "#",
        "#",
        "#",
        "#",
    ]),
    "}": (5, [
        "##..",
        "..#.",
        "..#.",
        "...#",
        "..#.",
        "..#.",
        "..#.",
        "##..",
    ]),
    "~": (6, [
        ".....",
        ".##.#",
        "#..#.",
    ]),
}

# Validate all 95 printable ASCII glyphs at import time
for _code in range(0x20, 0x7F):
    _ch = chr(_code)
    assert _ch in RAW_GLYPHS, f"missing glyph {_ch!r}"
    _w, _rows = RAW_GLYPHS[_ch]
    assert 1 <= _w <= CELL_W, f"bad width {_w} for {_ch!r}"
    assert len(_rows) <= CELL_H - 2, f"too tall ({len(_rows)}) for {_ch!r}"
    for _r in _rows:
        assert len(_r) <= CELL_W, f"row too wide for {_ch!r}"


def glyph_width(ch):
    """Advance width in pixels for an ASCII character (0x20..0x7E)."""
    if ch in RAW_GLYPHS:
        return RAW_GLYPHS[ch][0]
    return 6


def text_width(text):
    """Pixel width of a single line of ASCII text."""
    return sum(glyph_width(c) for c in text)


def width_table_bytes():
    """96-byte advance width table for ASCII 0x20..0x7F (0x7F = 0)."""
    out = bytearray(96)
    for code in range(0x20, 0x7F):
        out[code - 0x20] = RAW_GLYPHS[chr(code)][0]
    return bytes(out)


def glyph_grid(ch, top_y=2):
    """Return 12x8 list of 4bpp palette indices (0=transparent, 1=ink) for ch."""
    w, rows = RAW_GLYPHS[ch]
    grid = [[0] * CELL_W for _ in range(CELL_H)]
    for dy, row in enumerate(rows):
        y = top_y + dy
        if y >= CELL_H:
            break
        for dx, px in enumerate(row):
            if px == "#" and dx < CELL_W:
                grid[y][dx] = 1
    return grid


def build_sheet_indices():
    """Build 256x36 4bpp index buffer (32 cols x 3 rows of 8x12 cells) for ASCII 0x20..0x7F."""
    buf = bytearray(256 * 36)
    for code in range(0x20, 0x7F):
        idx = code - 0x20
        col = idx & 31
        row = idx >> 5
        ox = col * CELL_W
        oy = row * CELL_H
        g = glyph_grid(chr(code))
        for y in range(CELL_H):
            for x in range(CELL_W):
                buf[(oy + y) * 256 + (ox + x)] = g[y][x]
    return bytes(buf)


def patch_font_tim(tim_obj):
    """Copy the 256x36 ASCII VWF sheet into ETC/FONT.TIM at y=FONT_V_BASE..FONT_V_BASE+35."""
    px = bytearray(tim_obj.indices())
    sheet = build_sheet_indices()
    off = FONT_V_BASE * 256
    px[off:off + len(sheet)] = sheet
    tim_obj.set_indices(px)
    return tim_obj


def render_text_to_indices(buf, width, height, x0, y0, lines, row_pitch=13, outline_idx=6):
    """Draw proportional ASCII lines onto a 4bpp index buffer with optional subtle right/bottom AA shadow."""
    for li, line in enumerate(lines):
        cy = y0 + li * row_pitch
        cx = x0
        for ch in line:
            if ch not in RAW_GLYPHS:
                ch = "?"
            w = RAW_GLYPHS[ch][0]
            g = glyph_grid(ch)
            for dy in range(CELL_H):
                py = cy + dy
                if not (0 <= py < height):
                    continue
                for dx in range(CELL_W):
                    if g[dy][dx] == 1:
                        px_x = cx + dx
                        if 0 <= px_x < width:
                            buf[py * width + px_x] = 1
                            if outline_idx and px_x + 1 < width and buf[py * width + px_x + 1] == 0:
                                buf[py * width + px_x + 1] = outline_idx
                            if outline_idx and py + 1 < height and buf[(py + 1) * width + px_x] == 0:
                                buf[(py + 1) * width + px_x] = outline_idx
            cx += w


def export_assets():
    from PIL import Image
    (ROOT / "fonts").mkdir(parents=True, exist_ok=True)
    sheet = build_sheet_indices()
    img = Image.new("L", (256, 36), 0)
    img.putdata([255 if b else 0 for b in sheet])
    img.save(ROOT / "fonts/vwf_8x12.png")

    wlines = [f"{chr(c)}\t{RAW_GLYPHS[chr(c)][0]}" for c in range(0x20, 0x7F)]
    (ROOT / "fonts/widths.tsv").write_text("\n".join(wlines) + "\n", encoding="utf-8", newline="\n")
    print("wrote fonts/vwf_8x12.png and fonts/widths.tsv")


def preview():
    from PIL import Image
    sys.path.insert(0, str(ROOT / "tools"))
    import tim as tim_mod
    ft = tim_mod.load(ROOT / "work/disc/tree/ETC/FONT.TIM")
    pal0 = ft.palette(0)
    pal9 = ft.palette(9)

    w, h = 256, 128
    buf = bytearray(w * h)
    samples = [
        " !\"#$%&'()*+,-./0123456789:;<=>?",
        "@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_",
        "`abcdefghijklmnopqrstuvwxyz{|}~",
        "The quick brown fox jumps over",
        "the lazy dog!  Double  spaces.",
        "[adv_000] 120px box test line!",
        "Millimeter WWWiii... 'Quote'?",
    ]
    render_text_to_indices(buf, w, h, 4, 4, samples, row_pitch=14, outline_idx=0)

    def colorize(pal, bg):
        img = Image.new("RGB", (w, h), bg)
        px = img.load()
        for y in range(h):
            for x in range(w):
                idx = buf[y * w + x]
                if idx:
                    px[x, y] = pal[idx][:3]
        return img

    img_blue = colorize(pal0, (16, 24, 112))
    img_white = colorize(pal9, (240, 240, 248))
    out = Image.new("RGB", (w, h * 2))
    out.paste(img_blue, (0, 0))
    out.paste(img_white, (0, h))
    out = out.resize((w * 2, h * 4), Image.NEAREST)
    dst = ROOT / "work/re/font_preview.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst)
    print(f"wrote {dst}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["export", "preview"])
    a = ap.parse_args(argv)
    if a.cmd == "export":
        export_assets()
    else:
        preview()


if __name__ == "__main__":
    main()
