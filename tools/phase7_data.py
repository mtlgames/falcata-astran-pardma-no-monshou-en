"""Build Phase 7 data tables and direct EXE data patches from script/, gfx/font_cells.tsv, tbl/."""
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import font_en  # noqa: E402
import gfx  # noqa: E402

BASE = 0x8000F800

# Movie index order in PSX.EXE 0x800EC06C (stride 0x44, 21 entries)
MOVIE_ORDER = [
    "LOGO", "OPEN",
    "MAP1", "MAP2", "MAP3", "MAP4", "MAP5",
    "LNK1", "LNK2", "LNK3", "LNK4", "LNK5",
    "END1", "END2", "END3", "END4", "END5", "END6", "END7",
    "IVN1", "IVN2",
]

# Fixed sentence ID order for sentences_data.bin (indices 0..47)
SENTENCE_IDS = (
    [f"notice_{i:02d}" for i in range(23)]
    + [
        "goodbye_0", "goodbye_1", "fallen",
        "raid_trapped", "raid_must", "raid_ask",
        "trade_ask", "spend_ask", "recruit_ask",
    ]
    + [f"mc_err_1_{i:02d}" for i in range(7)]
    + [f"mc_err_2_{i:02d}" for i in range(4)]
    + [f"mc_err_3_{i:02d}" for i in range(2)]
)

# Panel IDs for ApplyLabels (order must match PANEL_* constants in asm/phase7.asm)
PANEL_ORDER = [
    "confirm_box",
    "menu_system",
    "menu_plot",
    "menu_party",
    "menu_talk",
    "choice_visit",
    "choice_capture",
    "feast_silver",
    "plot_silver",
    "silver_small",
    "item_panel1",
    "item_panel2",
    "status_panel",
    "trade_panel",
    "trade_yn",
    "spend_max",
    "invite_silver",
    "recruit_yn",
    "raid_labels",
]


def load_font_cells():
    """Return {id: (px, [(u, v) or None, ...])} from gfx/font_cells.tsv (row 0)."""
    out = {}
    for line in (ROOT / "gfx/font_cells.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        eid, row, px, cells_s = line.split("\t")
        if int(row) != 0:
            continue
        cells = []
        for tok in cells_s.split():
            if tok == "-":
                cells.append(None)
            else:
                u, v = tok.split(",")
                cells.append((int(u), int(v)))
        out[eid] = (int(px), cells)
    return out


def label_uvpx(fcells, eid):
    px, cells = fcells[eid]
    u, v = cells[0]
    return u, v, px


def build_direct_exe_patches(orig_exe):
    """Return list of (ram_addr, data_bytes, tag) for data tables overwritten directly in PSX.EXE."""
    fcells = load_font_cells()
    patches = []

    # 1. u16 cell lists from script/exe_cells.json
    cells_doc = json.loads((ROOT / "script/exe_cells.json").read_text(encoding="utf-8"))
    cell_tables = {
        "tactics_prompt", "tactics_opts", "ok_yn",
        "title_main", "title_opts1", "title_opts2", "confirm",
        "name_kbd_buttons",
    }
    for e in cells_doc["entries"]:
        if e["table"] not in cell_tables:
            continue
        _, strip_cells = fcells[e["id"]]
        n = e["cells"]
        assert len(strip_cells) <= n, f"{e['id']}: {len(strip_cells)} cells > {n}"
        padded = [c if c is not None else (0, 0) for c in strip_cells] + [(0, 0)] * (n - len(strip_cells))
        raw = b"".join(struct.pack("<HH", u, v) for u, v in padded)
        assert len(raw) == e["bytes"]
        patches.append((int(e["addr"], 16), raw, e["id"]))

    # 2. 20x12 name-entry keyboard cell grid at 0x800131F4 (rows 0..11; skip row 11 cols 9..19 buttons)
    # Rows 0..10 draw directly from the white VWF ASCII sheet (y=84..119) with packed (u, pad, v, w) bytes
    # consumed by HookKbdCellSize; row 11 cols 2..4 = Space (0x20), cols 6..7 = Del (0x08).
    kbd_rows = gfx.keyboard()
    _, spc_cells = fcells["kbd_btn_space"]
    _, del_cells = fcells["kbd_btn_del"]
    assert len(spc_cells) == 3 and len(del_cells) == 2
    kbd_cells = bytearray()
    kbd_out = bytearray()
    for r, row_s in enumerate(kbd_rows):
        for c, ch in enumerate(row_s):
            if r == 11 and c >= 9:
                # Output table for footer button positions is 0 (handled by coordinate check in code)
                kbd_out.extend(struct.pack("<H", 0))
                continue
            if r == 11 and 2 <= c <= 4:
                u, v = spc_cells[c - 2]
                kbd_cells.extend(struct.pack("<HH", u, v))
                kbd_out.extend(struct.pack("<H", 0x0020))
            elif r == 11 and 6 <= c <= 7:
                u, v = del_cells[c - 6]
                kbd_cells.extend(struct.pack("<HH", u, v))
                # Only col 6 is selectable (Del is 14px wide; col 7 holds only the right 2px of 'l')
                kbd_out.extend(struct.pack("<H", 0x0008 if c == 6 else 0x0000))
            elif ch == " ":
                kbd_cells.extend(struct.pack("<HH", 0, 0))
                kbd_out.extend(struct.pack("<H", 0))
            else:
                idx = ord(ch) - 0x20
                u = (idx & 31) * 8
                v = 84 + (idx >> 5) * 12
                w = font_en.glyph_width(ch)
                pad = (12 - w + 1) // 2
                kbd_cells.extend(struct.pack("<BBBB", u, pad, v, w))
                kbd_out.extend(struct.pack("<H", ord(ch)))
    # 229 cells (rows 0..10 + row 11 cols 0..8) = 916 bytes at 0x800131F4..0x80013588
    assert len(kbd_cells) == 229 * 4
    patches.append((0x800131F4, bytes(kbd_cells), "kbd_cells"))
    # Clear the 3 gap cells between the 4 footer buttons (row 11 cols 11, 14, 17)
    for col in (11, 14, 17):
        patches.append((0x800131F4 + (11 * 20 + col) * 4, struct.pack("<HH", 0, 0), f"kbd_gap_{col}"))
    # Output table: 240 u16 at 0x800135B4 (480 bytes)
    assert len(kbd_out) == 240 * 2
    patches.append((0x800135B4, bytes(kbd_out), "kbd_ascii_out"))

    # 3. label_name_done ("Done", 2 cells) at 0x8010CE5C (4 bytes: u0,v0,u1,v1)
    _, done_cells = fcells["label_name_done"]
    assert len(done_cells) == 2
    patches.append((0x8010CE5C, bytes([done_cells[0][0], done_cells[0][1], done_cells[1][0], done_cells[1][1]]), "label_name_done"))

    # 4. advice name slot headers at 0x800EEE1C (stride 0x50, 9 x s16)
    slots_doc = json.loads((ROOT / "tbl/name_slots.json").read_text(encoding="utf-8"))["slots"]
    for eid, mapping in sorted(slots_doc.items()):
        if not eid.startswith("advice_"):
            continue
        idx = int(eid.split("_")[1])
        addr = 0x800EEE1C + idx * 0x50
        off = addr - BASE
        hdr = list(struct.unpack_from("<9h", orig_exe, off))
        for kind, col_i, row_i in (("force", 3, 4), ("char", 5, 6), ("item", 7, 8)):
            if kind in mapping:
                x_px, row = mapping[kind]
                assert x_px % 12 == 0, f"{eid} {kind}: x={x_px} not multiple of 12"
                hdr[col_i] = x_px // 12
                hdr[row_i] = row
        patches.append((addr, struct.pack("<9h", *hdr), f"{eid}_hdr"))

    # 5. mc_err dialog box width table at 0x80012CE0 (21 x s16, in 12px cells)
    mc_by_id = {e["id"]: e["en"] for e in cells_doc["entries"] if e["table"].startswith("mc_err_")}
    mc_widths = [0] * 21
    for i in range(7):
        w = font_en.text_width(mc_by_id[f"mc_err_1_{i:02d}"])
        mc_widths[i] = max(6, min(16, (w + 11) // 12))
    for i in range(4):
        w = font_en.text_width(mc_by_id[f"mc_err_2_{i:02d}"])
        mc_widths[7 + i] = max(6, min(16, (w + 11) // 12))
    for i in range(2):
        w = font_en.text_width(mc_by_id[f"mc_err_3_{i:02d}"])
        mc_widths[14 + i] = max(6, min(16, (w + 11) // 12))
    patches.append((0x80012CE0, struct.pack("<21h", *mc_widths), "mc_err_box_widths"))

    # 6. name_entry_prompts ASCII strings at 0x80013794 (84 bytes: 3 x 28B NUL-terminated)
    nep = [e for e in cells_doc["entries"] if e["table"] == "name_entry_prompts"]
    assert len(nep) == 3
    for e in nep:
        raw = e["en"].encode("ascii")
        assert len(raw) <= 27, f"{e['id']}: {len(raw)}B > 27B"
        raw = raw + b"\x00" * (28 - len(raw))
        patches.append((int(e["addr"], 16), raw, e["id"]))

    return patches


def build_labels_bin():
    """Build labels_data.bin (<= 808B, placed at 0x80012D0C)."""
    fcells = load_font_cells()

    def uv4(eid):
        if eid is None:
            return b"\x00\x00\x00\x00"
        u, v, px = label_uvpx(fcells, eid)
        return struct.pack("<BBBB", u, v, px, 0)

    buf = bytearray()
    # +0x000: cmd_title_tbl (7 x 4B = 28B)
    for i in range(7):
        buf.extend(uv4(f"label_head_cmd_{i}"))
    # +0x01C: cmd_ask_tbl (16 x 4B = 64B; case 11 unused)
    for i in range(16):
        buf.extend(uv4(None if i == 11 else f"label_head_ask_{i:02d}"))
    # +0x05C: party_setup_tbl (6 x 4B = 24B)
    for nm in ("name", "class", "sex", "str", "int", "cha"):
        buf.extend(uv4(f"label_stat_{nm}"))
    # +0x074: item_stat_tbl (3 x 4B = 12B)
    for nm in ("str", "int", "cha"):
        buf.extend(uv4(f"label_stat_{nm}"))
    # +0x080: item_yn_tbl (2 x 4B = 8B: 0=No, 1=Yes)
    buf.extend(uv4("label_item_no"))
    buf.extend(uv4("label_item_yes"))
    assert len(buf) == 0x88

    # Define each panel's ApplyLabels list: (sprt_base_off, label_id_or_tuple, orig_count, dx, dy)
    # When label_id is None: clear orig_count sprites (w=0, h=0).
    # When label_id is a 3-tuple (u, v, px): literal UV + width (e.g. VWF '/' slash).
    panels = {
        "confirm_box": [
            (0x34, "label_confirm_ask", 1, -3, 0),
            (0x48, "label_yes", 1, 4, 0),
            (0x5C, "label_no", 1, 12, 0),
        ],
        "menu_system": [
            (0x34, "label_menu_system_0", 5, 9, 0),
            (0x98, "label_menu_system_1", 5, 7, 0),
        ],
        "menu_plot": [
            (0x34, "label_menu_plot_0", 2, -6, 0),
            (0x5C, "label_menu_plot_1", 2, 0, 0),
            (0x84, "label_menu_plot_2", 2, 2, 0),
            (0xAC, "label_menu_plot_3", 2, -2, 0),
        ],
        "menu_party": [
            (0x34, "label_menu_party_0", 2, -1, 0),
            (0x5C, "label_menu_party_1", 2, -9, 0),
            (0x84, "label_menu_party_2", 2, -9, 0),
            (0xAC, "label_menu_party_3", 2, -4, 0),
        ],
        "menu_talk": [
            (0x34, "label_menu_talk_0", 2, -1, 0),
            (0x5C, "label_menu_talk_1", 2, -1, 0),
        ],
        "choice_visit": [
            (0xE8, "label_choice_recruit", 3, 0, 0),
            (0x124, "label_choice_refuse", 3, 0, 0),
        ],
        "choice_capture": [
            (0xE8, "label_choice_recruit", 3, 0, 0),
            (0x124, "label_choice_release", 3, 0, 0),
            (0x160, "label_choice_execute", 3, 0, 0),
        ],
        "feast_silver": [
            (0x34, "label_deal_silver", 2, 0, 0),
            (0x5C, "label_deal_max", 2, 0, 0),
        ],
        "plot_silver": [
            (0x34, "label_deal_ribbon", 3, 0, 0),
            (0x70, "label_deal_max", 2, 0, 0),
        ],
        "silver_small": [
            (0x2E8, "label_deal_ribbon", 3, 0, 0),
        ],
        "item_panel1": [
            (0x2AC, "label_item_value", 2, 0, 0),
            (0x2FC, "label_item_effect", 2, 0, 0),
        ],
        "item_panel2": [
            (0x2AC, "label_item_owned", 2, 0, 0),
            (0x2FC, "label_item_value", 2, 0, 0),
            (0x34C, "label_item_effect", 2, 0, 0),
        ],
        "status_panel": [
            (0x100, "label_stat_action", 2, 0, 0),
            (0x128, "label_stat_loyalty", 2, -7, 0),
            (0x150, "label_stat_name", 2, 0, 0),
            (0x178, "label_stat_class", 2, 0, 0),
            (0x1A0, "label_stat_hp", 2, 0, 0),
            (0x1C8, "label_stat_str", 2, 0, 0),
            (0x1F0, "label_stat_int", 2, 0, 0),
            (0x218, "label_stat_cha", 2, 0, 0),
            (0x240, "label_stat_gear", 2, 0, 0),
            (0x268, "label_stat_trait", 2, 0, 0),
            # '/' glyph in VWF ASCII sheet (0x2F - 0x20 = 15 -> u=120, v=84, w=8)
            (0x290, (120, 84, 8), 1, 2, 0),
        ],
        "trade_panel": [
            (0x140, "label_deal_wanted", 3, 0, 0),
            (0x17C, "label_deal_terms1", 3, 0, 0),
            (0x1B8, "label_deal_terms2", 3, 0, 0),
            (0x1F4, "label_deal_ribbon", 3, 0, 0),
            (0x230, "label_deal_silver", 2, 0, 0),
        ],
        "trade_yn": [
            (0x368, "label_yes", 2, 4, 0),
            (0x390, "label_no", 3, 10, 0),
        ],
        "spend_max": [
            (0x704, "label_deal_max", 2, 0, 0),
        ],
        "invite_silver": [
            (0x428, "label_deal_ribbon", 3, 0, 0),
            (0x48C, "label_deal_silver", 2, 0, 0),
        ],
        "recruit_yn": [
            (0x4E0, "label_yes", 2, 4, 0),
            (0x508, "label_no", 3, 10, 0),
        ],
        "raid_labels": [
            # 3 sides (stride 0x28): Troops, clear '人' suffix, Power
            (0x2A8, "label_raid_troops", 2, 0, 0),
            (0x2D0, "label_raid_troops", 2, 0, 0),
            (0x2F8, "label_raid_troops", 2, 0, 0),
            (0x334, None, 1, 0, 0),
            (0x35C, None, 1, 0, 0),
            (0x384, None, 1, 0, 0),
            (0x398, "label_raid_power", 2, 0, 0),
            (0x3C0, "label_raid_power", 2, 0, 0),
            (0x3E8, "label_raid_power", 2, 0, 0),
            (0x5A0, "label_raid_fight", 2, 0, 0),
            (0x5C8, "label_raid_retreat", 2, 0, 0),
        ],
    }

    assert set(panels) == set(PANEL_ORDER)
    # Reserve 19 u16 offsets + 2B alignment -> 40 bytes (0x88..0xB0)
    off_table_pos = len(buf)
    buf.extend(b"\x00" * 40)
    assert len(buf) == 0xB0

    for idx, pname in enumerate(PANEL_ORDER):
        struct.pack_into("<H", buf, off_table_pos + idx * 2, len(buf))
        for sprt_off, spec, orig_cnt, dx, dy in panels[pname]:
            if spec is None:
                u, v, px = 0, 0, 0
            elif isinstance(spec, tuple):
                u, v, px = spec
            else:
                u, v, px = label_uvpx(fcells, spec)
            buf.extend(struct.pack("<HBBBBbb", sprt_off, u, v, px, orig_cnt, dx, dy))
        buf.extend(struct.pack("<H", 0xFFFF))

    assert len(buf) <= 808, f"labels_data.bin {len(buf)}B > 808B"
    return bytes(buf)


def build_sentences_bin():
    """Build sentences_data.bin (<= 1312B, placed at 0x800A97A0)."""
    labels_by_id = {
        e["id"]: e["en"]
        for e in json.loads((ROOT / "script/labels.json").read_text(encoding="utf-8"))["entries"]
    }
    cells_by_id = {
        e["id"]: e["en"]
        for e in json.loads((ROOT / "script/exe_cells.json").read_text(encoding="utf-8"))["entries"]
    }
    all_en = {**labels_by_id, **cells_by_id}

    # 45 main sentences + 3 short tokens ("Yes", "/", "No") for mc_err_3_01 independent highlighting
    strings = [all_en[sid] for sid in SENTENCE_IDS] + ["Yes", "/", "No"]
    n_str = len(strings)  # 48

    # Header:
    # +0x00: u16 str_offs[48] (96 bytes)
    # +0x60: u8 mc_x[16] (16 bytes: centered X for mc_err 0..12, plus Yes/slash/No X at 13..15)
    # +0x70: NUL-terminated ASCII strings
    hdr_size = n_str * 2 + 16
    assert hdr_size == 0x70
    buf = bytearray(hdr_size)

    # Precompute centered X inside 180px box starting at x=70 (70 + (180 - w) // 2)
    mc_ids = (
        [f"mc_err_1_{i:02d}" for i in range(7)]
        + [f"mc_err_2_{i:02d}" for i in range(4)]
        + [f"mc_err_3_{i:02d}" for i in range(2)]
    )
    for i, sid in enumerate(mc_ids):
        w = font_en.text_width(all_en[sid])
        x = max(70, 70 + (180 - w) // 2)
        buf[n_str * 2 + i] = x
    # mc_err_3_01 = "Yes / No": compute exact X of "Yes", "/", "No"
    yn_str = all_en["mc_err_3_01"]
    yn_x0 = 70 + (180 - font_en.text_width(yn_str)) // 2
    buf[n_str * 2 + 13] = yn_x0
    buf[n_str * 2 + 14] = yn_x0 + font_en.text_width("Yes ")
    buf[n_str * 2 + 15] = yn_x0 + font_en.text_width("Yes / ")

    for i, s in enumerate(strings):
        struct.pack_into("<H", buf, i * 2, len(buf))
        buf.extend(s.encode("ascii") + b"\x00")

    assert len(buf) <= 1224, f"sentences_data.bin {len(buf)}B > 1224B"
    return bytes(buf)


def build_movies_bins():
    """Build (movies_hdr.bin, movies_str.bin) from script/movies.json using batches.caption_until (D12).

    movies_hdr.bin (<= 900B):
      +0x00: 21 x (u8 first_idx, u8 count) = 42 bytes
      +0x2A: 2B padding -> +0x2C
      +0x2C: N x 12-byte caption records:
        u16 start, u16 until, u16 str_off,
        u8 box_x_div2, u8 box_y, u8 box_w_div2, u8 box_h,
        u8 r0_x_div2, u8 r1_x_div2
    movies_str.bin (<= 3772B): NUL-terminated ASCII strings (2 lines separated by 0x0A).
    """
    entries = json.loads((ROOT / "script/movies.json").read_text(encoding="utf-8"))["entries"]
    by_movie = {}
    for e in entries:
        by_movie.setdefault(e["movie"], []).append(e)

    idx_tbl = bytearray(len(MOVIE_ORDER) * 2)
    caps = bytearray()
    strs = bytearray()
    cap_i = 0

    for m_idx, m_name in enumerate(MOVIE_ORDER):
        mlist = by_movie.get(m_name, [])
        idx_tbl[m_idx * 2] = cap_i
        idx_tbl[m_idx * 2 + 1] = len(mlist)
        for e in mlist:
            start = e["start"]
            until = batches.caption_until(e)
            rx, ry, rw, rh = e["rect"]
            # END1..END4 STR frames are 320x176 drawn at framebuffer y_off=32
            y_off = 32 if m_name in ("END1", "END2", "END3", "END4") else 0
            en = e["en"]
            en_lines = en.split("\n")
            assert 1 <= len(en_lines) <= 2, f"{e['id']}: {len(en_lines)} lines"
            w0 = font_en.text_width(en_lines[0])
            w1 = font_en.text_width(en_lines[1]) if len(en_lines) > 1 else 0
            text_w = max(w0, w1)
            text_h = len(en_lines) * 12

            # Cover the burned-in Japanese rect AND accommodate the English text cleanly, clamped to 320x240
            cx = rx + rw // 2
            cy = (ry + y_off) + rh // 2
            pad_x, pad_y = 6, 3
            bw = max(rw + 4, text_w + pad_x * 2)
            bw = min(312, (bw + 1) & ~1)
            bh = max(rh + 4, text_h + pad_y * 2)
            bh = min(232, bh)
            bx = max(4, min(316 - bw, cx - bw // 2)) & ~1
            by = max(4, min(236 - bh, cy - bh // 2))

            # Center each English row inside the caption box
            r0_x = max(0, min(318, bx + (bw - w0) // 2)) & ~1
            r1_x = max(0, min(318, bx + (bw - w1) // 2)) & ~1

            str_off = len(strs)
            strs.extend(en.encode("ascii") + b"\x00")
            caps.extend(struct.pack(
                "<HHHBBBBBB",
                start, until, str_off,
                bx // 2, by, bw // 2, bh,
                r0_x // 2, r1_x // 2,
            ))
            cap_i += 1

    hdr = bytes(idx_tbl) + b"\x00\x00" + bytes(caps)
    assert len(hdr) <= 920, f"movies_hdr.bin {len(hdr)}B > 920B"
    assert len(strs) <= 3772, f"movies_str.bin {len(strs)}B > 3772B"
    return hdr, bytes(strs)


if __name__ == "__main__":
    orig = (ROOT / "work/disc/tree/PSX.EXE").read_bytes()
    dp = build_direct_exe_patches(orig)
    lb = build_labels_bin()
    sb = build_sentences_bin()
    mh, ms = build_movies_bins()
    print(f"direct patches: {len(dp)} ({sum(len(d) for _, d, _ in dp)}B)")
    print(f"labels_data.bin: {len(lb)}B / 808B")
    print(f"sentences_data.bin: {len(sb)}B / 1312B")
    print(f"movies_hdr.bin: {len(mh)}B / 920B")
    print(f"movies_str.bin: {len(ms)}B / 3772B")
