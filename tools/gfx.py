"""English versions of the text the game draws as graphics (docs/re/graphics.md, "To redraw").

    python -X utf8 tools/gfx.py draw     script/*.json -> gfx/ (font atlas, its cell map, text masks); needs Pillow 13 + FreeType
    python -X utf8 tools/gfx.py check    exit 1 unless gfx/ is current, covers every row and stays inside its rooms;
                                         writes before/after previews to work/gfx/
    from gfx import patch_font, patch_picture     used by the build: they read only gfx/ and the original TIM

ETC/FONT.TIM. Every label is a strip 12 px high. gfx/font_cells.tsv says where each strip went:
    id, row (0-based), px (width of the ink), cells ("u,v" per 12 px cell; "-" = blank)
Labels the code draws as one rectangle (box `label`) always sit in one unbroken run of cells: u,v of the first cell and
px as the width. Other strips are drawn cell by cell and share cells with one another. Whole sentences (box `notice`,
memory-card messages, name-entry prompts) get no strip: see SENTENCES.
"""
import json
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import font_en  # noqa: E402
import tim  # noqa: E402

GFX = ROOT / "gfx"
TREE = ROOT / "work/disc/tree"
C, COLS = 12, 21
INK = 1  # white in the font palette
# Cells the English may use: A-Z (only the name keyboard and "OK? Y/N" drew them), kana and kanji. Kept: punctuation and
# digits (row 0, columns 0-19), the VWF sheet (rows 7-9), live unit/window shadow sprites (rows 18-19, columns 0-15;
# y=216..255, x=0..191), and all outside the 21x20 grid (window shadows, PAUSE).
FREE = [(c, r) for r in (*range(0, 7), *range(10, 20)) for c in range(COLS)
        if (r, c) >= (0, 20) and not (r >= 18 and c < 16)]
SHADOW_RECT = (0, 216, 192, 40)  # live shadow sprites in ETC/FONT.TIM (must remain untouched)

# Pictures: rect of the Japanese text, how its background comes back, and the English lines.
PICTURES = OrderedDict(
    title={"file": "ETC/TITLE.TIM", "rect": (96, 160, 76, 18), "fill": "rows", "lines": ["FALCATA"], "size": 14, "bold": 2,
           "ink": (255, 255, 255), "edge": None, "align": "centre", "jp": "ファルカタ"},
    fin={"file": "ETC/FIN.TIM", "rect": (120, 172, 136, 22), "fill": "clear", "lines": ["To be continued"], "size": 17, "bold": 0,
         "ink": (255, 255, 255), "edge": (24, 24, 24), "align": "right", "jp": "つづく"},
    ivn5={"file": "IVENT/IVN5.TIM", "rect": (12, 146, 234, 36), "fill": "paper",
          "lines": ["Well done!", "Enjoy the rest in the full version."], "size": 14, "bold": 0,
          "ink": (16, 16, 16), "edge": None, "align": "left", "jp": "お疲れさま！続きは製品版でお楽しみ下さい。"})


# ---------------------------------------------------------------- font strips

def strip(text, width=None):
    """12 rows of 0/1 for one line of text, padded to whole cells."""
    w = max(font_en.text_width(text), width or 0)
    w = -(-w // C) * C
    rows = [[0] * w for _ in range(C)]
    x = 0
    for ch in text:
        for y, line in enumerate(font_en.glyph_grid(ch)):
            for dx, on in enumerate(line):
                if on and x + dx < w:
                    rows[y][x + dx] = 1
        x += font_en.glyph_width(ch)
    return rows


def at_positions(parts):
    """A strip with each (x, text) part at its own place: choices whose cursor the code puts at fixed columns."""
    end = max(x + font_en.text_width(t) for x, t in parts)
    rows = [[0] * (-(-end // C) * C) for _ in range(C)]
    for x, t in parts:
        for y, line in enumerate(strip(t)):
            for dx, on in enumerate(line):
                if on:
                    rows[y][x + dx] = 1
    return rows


# The code lights up parts of these rows by cell number (or draws ok_yn as 2x3 cells), so their words keep the right cells.
PLACED = {"title_main_00": [(24, "Continue")],
          "title_main_01": [(20, "New Game")],
          "title_opts1_00": [(10, "Save:"), (54, "On"), (74, "/"), (84, "Off")],
          "title_opts1_01": [(11, "How many players?")],
          "title_opts1_02": [(16, "1"), (40, "2"), (64, "3"), (88, "4")],
          "title_opts2_00": [(18, "Sound System")],
          "title_opts2_01": [(36, "Stereo")],
          "title_opts2_02": [(39, "Mono")],
          "confirm_02": [(60, "Yes"), (96, "No")],
          "ok_yn_00": [(8, "OK?"), (38, "Y"), (51, "/"), (62, "N")]}


def keyboard():
    """The 20 x 12 name-entry grid: characters, with the four buttons on the last row."""
    doc = json.loads((ROOT / "tbl/keyboard.json").read_text(encoding="utf-8"))
    return doc["rows"]


def key_strip(ch):
    """One key, centred in its cell."""
    pad = (C - font_en.glyph_width(ch) + 1) // 2
    return at_positions([(pad, ch)])


def font_entries():
    for name in ("labels", "exe_cells"):
        yield from json.loads((ROOT / f"script/{name}.json").read_text(encoding="utf-8"))["entries"]


# Sentences: too many different cells for the page (560 against 312), so the game draws them as running text with the
# VWF sheet that is already in FONT.TIM. Words in menus and panels stay graphics.
SENTENCES = ("notice", "mc_err_", "name_entry_prompts")


def is_sentence(e):
    return e["box"].removeprefix("cell_").startswith(SENTENCES)


def strips():
    """OrderedDict (id, row) -> (ink px, 12 pixel rows, must stay in one run)."""
    out = OrderedDict()
    for e in font_entries():
        if not is_sentence(e):
            for i, line in enumerate(e["en"].split("\n")):
                rows = at_positions(PLACED[e["id"]]) if e["id"] in PLACED else strip(line)
                px = max((x + 1 for r in rows for x, on in enumerate(r) if on), default=0)
                out[e["id"], i] = (px, rows, e.get("box") == "label")
    # Name-entry footer Space and Del buttons (rows 0-10 keys draw directly from the VWF ASCII sheet at y=84..119)
    for bid, text in (("kbd_btn_space", "Space"), ("kbd_btn_del", "Del")):
        rows = strip(text)
        px = max((x + 1 for r in rows for x, on in enumerate(r) if on), default=0)
        out[bid, 0] = (px, rows, False)
    return out


def cell(rows, i):
    return tuple(tuple(r[i * C:(i + 1) * C]) for r in rows)


def pack(items):
    """Give every strip its cells. Returns {(id, row): [(u, v) or None]}, and {cell pixels: (u, v)}."""
    empty = cell(strip(" ", C), 0)
    free = [[] for _ in range(20)]
    for c, r in FREE:
        free[r].append(c)
    art, where = {}, {}

    def run(n):
        """First place with n free cells side by side; the tightest gap wins."""
        best = None
        for r, cols in enumerate(free):
            start = 0
            for k in range(1, len(cols) + 1):
                if k == len(cols) or cols[k] != cols[k - 1] + 1:
                    if k - start >= n and (best is None or k - start < best[0]):
                        best = (k - start, r, cols[start])
                    start = k
        if best is None:
            raise SystemExit(f"FONT.TIM is full: no run of {n} cells left")
        _, r, c = best
        free[r] = [x for x in free[r] if not c <= x < c + n]
        return [((c + i) * C, r * C) for i in range(n)]

    done = {}
    for key, (_, rows, whole) in sorted(items.items(), key=lambda kv: (not kv[1][2], -len(kv[1][1][0]))):
        cells = [cell(rows, i) for i in range(len(rows[0]) // C)]
        if whole:
            tag = tuple(cells)
            if tag not in done:
                done[tag] = run(len(cells))
                for pos, px in zip(done[tag], cells):
                    art[pos] = px
                    where.setdefault(px, pos)
            out = done[tag]
        else:
            out = []
            for px in cells:
                if px == empty:
                    out.append(None)
                    continue
                if px not in where:
                    where[px] = run(1)[0]
                    art[where[px]] = px
                out.append(where[px])
        items[key] = (*items[key][:2], out)
    return art, sum(map(len, free))


def draw_font():
    from PIL import Image
    items = strips()
    art, left = pack(items)
    img = Image.new("P", (256, 240), 0)
    img.putpalette([64, 64, 96, 255, 255, 255])
    for (u, v), px in art.items():
        for y, row in enumerate(px):
            for x, on in enumerate(row):
                if on:
                    img.putpixel((u + x, v + y), INK)
    lines = ["id\trow\tpx\tcells"]
    for (i, row), (px, _, cells) in items.items():
        lines.append(f"{i}\t{row}\t{px}\t" + " ".join(f"{p[0]},{p[1]}" if p else "-" for p in cells))
    return img, "\n".join(lines) + "\n", len(art), left


def read_atlas():
    from PIL import Image
    img = Image.open(GFX / "font_labels.png")
    assert img.size == (256, 240) and img.mode == "P", "gfx/font_labels.png must stay a 256x240 palette image"
    return img


def patch_font(t):
    """Draw the English over the kana and kanji cells of a parsed ETC/FONT.TIM."""
    px, img = bytearray(t.indices()), read_atlas()
    ink = img.load()
    for c, r in FREE:
        for y in range(r * C, r * C + C):
            for x in range(c * C, c * C + C):
                px[y * 256 + x] = ink[x, y]
    t.set_indices(px)
    return t


# ---------------------------------------------------------------- pictures

def draw_mask(p):
    """Coverage (0-255) of the lettering and, in green, of its edge, the size of the picture's rect."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=p["size"])  # Aileron, CC0, bundled with Pillow
    w, h = p["rect"][2:]
    ink, edge = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
    n = len(p["lines"])
    for i, line in enumerate(p["lines"]):
        x0, y0, x1, y1 = font.getbbox(line, anchor="ls", stroke_width=p["bold"] * 0.4)
        pad = 1 if p["edge"] else 0
        x = {"centre": (w - (x1 - x0)) // 2, "left": 2, "right": w - (x1 - x0) - 1 - pad}[p["align"]] - x0
        base = round(h * (i + 0.5) / n + p["size"] * 0.36)
        ImageDraw.Draw(ink).text((x, base), line, 255, font, "ls", stroke_width=p["bold"] * 0.4)
        if p["edge"]:
            ImageDraw.Draw(edge).text((x, base), line, 255, font, "ls", stroke_width=1)
    return Image.merge("RGB", (ink, edge, Image.new("L", (w, h), 0)))


def nearest(palette, usable, rgb):
    return min(usable, key=lambda i: sum((a - b) ** 2 for a, b in zip(palette[i], rgb)))


def patch_picture(name, t):
    """Replace the Japanese lettering of one parsed 8bpp TIM. Pixels outside its rect stay as they were."""
    from PIL import Image
    p = PICTURES[name]
    x0, y0, w, h = p["rect"]
    raw = list(t.palette(0))
    pal = [tuple(tim.rgba(v)[:3]) if isinstance(v, int) else tuple(v[:3]) for v in raw]
    mask = Image.open(GFX / f"{name}_text.png").convert("RGB").load()
    px, width = bytearray(t.indices()), t.size[0]
    clear = p["fill"] == "clear"
    corner = px[(y0 + h - 1) * width + x0]
    usable = [i for i in sorted(set(px)) if not (clear and i == corner)]
    for y in range(h):
        row = (y0 + y) * width
        if p["fill"] == "rows":  # flat cloth: carry the pixels on both sides of the word across, dithered as they are
            side = [px[row + x0 - 1 - k] for k in range(8)] + [px[row + x0 + w + k] for k in range(8)]
            back = [side[(x * 5 + y * 3) % 8 + (8 if (x * 7 + y * 11) % w < x else 0)] for x in range(w)]
        elif p["fill"] == "paper":
            back = [nearest(pal, usable, (255, 255, 255))] * w
        else:
            back = [corner] * w
        for x in range(w):
            ink, edge, _ = mask[x, y]
            out = back[x]
            if clear:  # colour 0 is see-through here: no blending with the background
                if ink > 110:
                    out = nearest(pal, usable, tuple(e + (i - e) * ink // 255 for i, e in zip(p["ink"], p["edge"])))
                elif edge > 110:
                    out = nearest(pal, usable, p["edge"])
            elif ink > 12:
                out = nearest(pal, usable, tuple(b + (i - b) * ink // 255 for i, b in zip(p["ink"], pal[back[x]])))
            px[row + x0 + x] = out
    t.set_indices(px)
    return t


# ---------------------------------------------------------------- commands

def draw():
    GFX.mkdir(exist_ok=True)
    img, table, used, left = draw_font()
    img.save(GFX / "font_labels.png", optimize=True)
    (GFX / "font_cells.tsv").write_text(table, encoding="utf-8", newline="\n")
    for name, p in PICTURES.items():
        draw_mask(p).save(GFX / f"{name}_text.png", optimize=True)
    print(f"gfx: {used} font cells used, {left} free; {len(PICTURES)} pictures")


def check():
    """List of problems. The picture masks are art: only their presence and size are checked."""
    from PIL import Image
    bad = []
    img, table, used, left = draw_font()
    if not (GFX / "font_cells.tsv").exists() or (GFX / "font_cells.tsv").read_text(encoding="utf-8") != table \
            or read_atlas().tobytes() != img.tobytes():
        bad.append("gfx/font_labels.png or font_cells.tsv is out of date: run tools/gfx.py draw")
    for e in font_entries():
        lost = set(e["en"]) - set(font_en.RAW_GLYPHS) - {"\n"}
        if lost or not e["en"].strip():
            bad.append(f"{e['id']}: no English, or letters the font lacks: {sorted(lost)}")
    if not TREE.exists():
        print("gfx: no unpacked disc in work/disc/tree, so the art was not tried on the original pictures")
        return bad, used, left
    out = ROOT / "work/gfx"
    out.mkdir(parents=True, exist_ok=True)
    for name, p in [("font", {"file": "ETC/FONT.TIM"}), *PICTURES.items()]:
        t = tim.load(str(TREE / p["file"]))
        old, before = bytes(t.indices()), t.image().convert("RGB")
        if name == "font":
            patch_font(t)
            room = {((c * C) + x, (r * C) + y) for c, r in FREE for x in range(C) for y in range(C)}
        else:
            mask = GFX / f"{name}_text.png"
            if not mask.exists():
                bad.append(f"{mask.relative_to(ROOT)} is missing: run tools/gfx.py draw")
                continue
            m = Image.open(mask).convert("RGB")
            if m.size != p["rect"][2:]:
                bad.append(f"{mask.relative_to(ROOT)} is not {p['rect'][2:]}: run tools/gfx.py draw")
                continue
            edge = [m.getpixel((x, y))[0] for x in range(m.width) for y in (0, m.height - 1)] \
                + [m.getpixel((x, y))[0] for y in range(m.height) for x in (0, m.width - 1)]
            if max(edge) > 40:
                bad.append(f"{name}: lettering touches the edge of its rect")
            patch_picture(name, t)
            x0, y0, w, h = p["rect"]
            room = {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        new = t.indices()
        stray = [i for i in range(len(old)) if old[i] != new[i] and (i % 256, i // 256) not in room]
        if stray:
            bad.append(f"{name}: {len(stray)} pixels changed outside its room")
        if name == "font":
            sx, sy, sw, sh = SHADOW_RECT
            shadow_hit = [
                (x, y) for y in range(sy, sy + sh) for x in range(sx, sx + sw)
                if old[y * 256 + x] != new[y * 256 + x]
            ]
            if shadow_hit:
                bad.append(f"font: {len(shadow_hit)} pixels changed inside shadow rect {SHADOW_RECT}")
        after = t.image().convert("RGB")
        both = Image.new("RGB", (512, 256))
        both.paste(before, (0, 0))
        both.paste(after, (256, 0))
        both.resize((1536, 768), 0).save(out / f"{name}.png")
    return bad, used, left


def main():
    if sys.argv[1:] == ["draw"]:
        draw()
    elif sys.argv[1:] == ["check"]:
        bad, used, left = check()
        print("\n".join(bad) or f"gfx ok: {used} font cells used, {left} free; {len(PICTURES)} pictures; previews in work/gfx")
        sys.exit(1 if bad else 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
