"""Render English story message text onto 4bpp MESS0..MESS5 TIMs (256x256).

Each MESS1..MESS5 TIM has up to 4 pages:
  page 0: (0,   0, 256, 65)  5 rows x 13 px pitch
  page 1: (0,  65, 256, 65)  5 rows x 13 px pitch
  page 2: (0, 130, 256, 65)  5 rows x 13 px pitch
  page 3: (0, 195, 256, 61)  4 rows x 13 px pitch

MESS0/ME001.TIM (and identical ME002.TIM) holds 6 tribe descriptions in 2 columns x 3 rows:
  slot i: col, row = divmod(i, 3), rect (col*128, row*84, 128, 84)

Preserves the original TIM header, VRAM rect, and CLUT byte-exact; replaces only the 4bpp pixel indices.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import font_en  # noqa: E402
import tim as tim_mod  # noqa: E402


def wrap_px(text, max_px, max_rows):
    """Word-wrap ASCII text to fit max_px pixels per line; explicit '\\n' forces a new line."""
    out = []
    for para in text.split("\n"):
        if not para or font_en.text_width(para) <= max_px:
            out.append(para)
            continue
        words = para.split(" ")
        cur = ""
        for w in words:
            cand = w if not cur else (cur + " " + w)
            if font_en.text_width(cand) <= max_px:
                cur = cand
            else:
                if cur:
                    out.append(cur)
                # If a single word exceeds max_px, split by character
                if font_en.text_width(w) > max_px:
                    piece = ""
                    for ch in w:
                        if font_en.text_width(piece + ch) > max_px and piece:
                            out.append(piece)
                            piece = ch
                        else:
                            piece += ch
                    cur = piece
                else:
                    cur = w
        if cur or not words:
            out.append(cur)
    return out[:max_rows]


def render_mess_tim(orig_bytes, entries, text_fn):
    """Render entries for one MESSn TIM onto a copy of orig_bytes.

    entries: list of dicts from script/story_messages.json belonging to this TIM.
    text_fn(entry) -> string to draw (may contain '\\n').
    Returns new TIM bytes.
    """
    t = tim_mod.parse(orig_bytes)
    w, h = t.size
    assert (w, h) == (256, 256) and t.bpp == 4, f"unexpected MESS TIM format {t.size} {t.bpp}bpp"
    buf = bytearray(w * h)  # start clean (transparent index 0)

    for e in entries:
        x0, y0, rw, rh = e["rect_px"]
        max_rows = e.get("max_rows", rh // 13)
        txt = text_fn(e)
        if not txt:
            continue
        # Leave 2 px right margin inside rect_px so subtle 1-px shadow never clips at 255
        lines = wrap_px(txt, rw - 2, max_rows)
        # Render clipped to this entry's rect
        sub = bytearray(rw * rh)
        font_en.render_text_to_indices(sub, rw, rh, 0, 0, lines, row_pitch=13, outline_idx=6)
        for dy in range(rh):
            py = y0 + dy
            if py >= h:
                break
            src_off = dy * rw
            dst_off = py * w + x0
            buf[dst_off:dst_off + rw] = sub[src_off:src_off + rw]

    t.set_indices(buf)
    return t.tobytes()
