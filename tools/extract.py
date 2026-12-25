"""Phase 4 extractor: generate/check .tbl codecs, extract all EXE text + cell lists + story message inventory to script/.

  python -X utf8 tools/extract.py tables            write tbl/jp.tbl, tbl/jp_bios.tbl, tbl/cell_u16.tbl, tbl/cell_u8.tbl
  python -X utf8 tools/extract.py dump [--force]    extract EXE tables, cell lists, and MESS inventory into script/
  python -X utf8 tools/extract.py verify            roundtrip + full-EXE coverage + MESS inventory check

Never clobbers existing script/*.json files unless --force is given (existing en/jp in story_messages.json can be
preserved with --preserve).
"""
import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import tbl as tbl_mod  # noqa: E402
import text_tables  # noqa: E402
import tim  # noqa: E402

TREE = ROOT / "work/disc/tree"
EXE_PATH = TREE / "PSX.EXE"
TBL_DIR = ROOT / "tbl"
SCRIPT_DIR = ROOT / "script"
CELL_TSV = TBL_DIR / "cell_lists.tsv"
FONT_CELLS = TBL_DIR / "font_cells.txt"
BASE = text_tables.BASE  # 0x8000F800

# DrawText Shift-JIS ranges (first code, EXE table addr, count) + single 0x815B
DRAWTEXT_RANGES = [
    (0x8140, 0x800CB748, 10),
    (0x824F, 0x800CB770, 10),
    (0x8260, 0x800CB798, 26),
    (0x829F, 0x800CB800, 83),
    (0x8340, 0x800CB94C, 87),
]
REUSED_GLYPHS = {
    0x8147: "…",  # Shift-JIS '；' draws as ellipsis in FONT.TIM
    0x82EE: "滅",  # ゎ
    0x82EF: "亡",  # ゐ
    0x82F0: "格",  # ゑ
    0x838E: "盗",  # ヮ
    0x8390: "試",  # ヰ
    0x8391: "合",  # ヱ
}

# Grouping of the 58 EXE Shift-JIS tables into script/exe_*.json files
EXE_GROUPS = {
    "exe_names.json": [
        "char_names", "force_names", "type_names", "item_names", "class_names", "member_label",
    ],
    "exe_ui.json": [
        "music_titles", "save_title", "help_cancel_a", "help_ok_a", "help_ok_b", "help_refuse",
        "setup_classes", "setup_buttons", "setup_players", "money_labels", "name_entry", "personality",
    ],
    "exe_map.json": [
        "advice", "story_lines", "event_items", "event_notes", "item_gain", "item_loss",
        "search_talk", "oldman_tips", "informant", "informant_deals",
    ],
    "exe_diplomacy.json": [
        "deal_mood", "invite_mood", "farewell", "leader_offer", "ally_mood", "ally_talk",
        "ally_answer", "recruit_offer", "captive", "captive_mood", "invite_talk", "trade_talk",
        "trick_talk", "trick_mood", "steal_mood", "move_mood",
    ],
    "exe_battle.json": [
        "attack_mood", "defend_mood", "duel_mood", "duel_talk",
        "tactic_full", "tactic_charge", "tactic_counter", "tactic_rest",
        "tactic_retreat", "tactic_reinf", "tactic_morale_dn", "tactic_morale_up",
        "battle_talk", "battle_timeout",
    ],
}

# Verified non-text Shift-JIS look-alikes in PSX.EXE (SDK tables / binary constants)
KNOWN_NON_TEXT_SJIS = {
    0x80013A24: "PS1 SDK KanjiFntPrint fullwidth hex digit table (0-9, A-F)",
    0x800F93D1: "PS1 SDK libgpu ascii-to-Shift-JIS punctuation conversion table",
    0x800FA0C4: "PS1 SDK binary data bytes (8a7d9295) matching rare Shift-JIS kanji",
}

# Verified non-dialogue cell-coordinate structures in PSX.EXE
KNOWN_NON_DIALOGUE_CELLS = [
    (0x80013144, 0x800135B4, "name-entry keyboard display grid (44 pad + 240 u16 cells; 4 footer buttons extracted)"),
    (0x800CB748, 0x800CBAA0, "DrawText Shift-JIS -> (u16 u, u16 v) lookup tables"),
]


def load_font_cells():
    rows = FONT_CELLS.read_text(encoding="utf-8").splitlines()
    assert len(rows) == 20 and all(len(r) == 21 for r in rows), "tbl/font_cells.txt must be 20x21"
    return rows


def cell_rows():
    lines = CELL_TSV.read_text(encoding="utf-8").splitlines()
    head = lines[0].split("\t")
    out = []
    for n, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        f = line.split("\t")
        assert len(f) == len(head), f"{CELL_TSV.name} line {n}: expected {len(head)} cols, got {len(f)}"
        r = dict(zip(head, f))
        r["addr"] = int(r["addr"], 16)
        r["stride"] = int(r["stride"], 16)
        r["count"] = int(r["count"])
        r["cells"] = int(r["cells"])
        out.append(r)
    return out


def generate_tables(exe_data):
    """Build the 4 .tbl files from PSX.EXE and tbl/font_cells.txt."""
    # 1. tbl/jp.tbl (DrawText Shift-JIS + control codes)
    jp_lines = [
        "# Falcata DrawText Shift-JIS table (verified against 800CB748..800CBAA0 + 8010CD18 and tbl/font_cells.txt)",
        "# 8147 (SJIS '；') draws as '…'; ゎゐゑヮヰヱ hold kanji 滅亡格盗試合; 8197 terminates strings; 81AB = newline.",
        "8197={end}",
        "81AB={nl}",
        "815B=ー",
    ]
    for first, _addr, count in DRAWTEXT_RANGES:
        for i in range(count):
            code = first + i
            raw = struct.pack(">H", code)
            try:
                ch = raw.decode("cp932")
            except UnicodeDecodeError:
                continue
            glyph = REUSED_GLYPHS.get(code, ch)
            jp_lines.append(f"{code:04X}={glyph}")
    (TBL_DIR / "jp.tbl").write_text("\n".join(jp_lines) + "\n", encoding="utf-8", newline="\n")

    # 2. tbl/jp_bios.tbl (PS1 BIOS KanjiFntPrint Shift-JIS table for music_titles)
    bios_map = {}
    # Standard fullwidth ASCII, symbols, hiragana, katakana
    for lo, hi in (
        (0x8140, 0x817E), (0x8180, 0x81AC),
        (0x824F, 0x8258), (0x8260, 0x8279), (0x8281, 0x829A),
        (0x829F, 0x82F1), (0x8340, 0x837E), (0x8380, 0x8396),
    ):
        for code in range(lo, hi + 1):
            try:
                ch = struct.pack(">H", code).decode("cp932")
            except UnicodeDecodeError:
                continue
            bios_map[code] = ch
    # Add every 2-byte Shift-JIS code present in music_titles
    r_mt = next(r for r in text_tables.rows() if r["name"] == "music_titles")
    for i in range(r_mt["count"]):
        a = r_mt["addr"] + i * r_mt["stride"]
        raw = exe_data[a - BASE:a - BASE + r_mt["bytes"]]
        for p in range(0, len(raw), 2):
            code = (raw[p] << 8) | raw[p + 1]
            bios_map[code] = raw[p:p + 2].decode("cp932")
    bios_lines = [
        "# Falcata PS1 BIOS KanjiFntPrint Shift-JIS table (used by music_titles at 800100A8)",
    ]
    for code in sorted(bios_map):
        bios_lines.append(f"{code:04X}={bios_map[code]}")
    (TBL_DIR / "jp_bios.tbl").write_text("\n".join(bios_lines) + "\n", encoding="utf-8", newline="\n")

    # 3. tbl/cell_u16.tbl & tbl/cell_u8.tbl from tbl/font_cells.txt (row-major; first occurrence is canonical)
    cells = load_font_cells()
    u16_lines = ["# FONT.TIM (u16 u, u16 v) little-endian 4-byte cell table (row-major from tbl/font_cells.txt)"]
    u8_lines = ["# FONT.TIM (u8 u, u8 v) 2-byte cell table (row-major from tbl/font_cells.txt)"]
    for r, row in enumerate(cells):
        for c, ch in enumerate(row):
            if ch == "□":
                continue
            u, v = c * 12, r * 12
            u16_lines.append(f"{u:02X}00{v:02X}00={ch}")
            u8_lines.append(f"{u:02X}{v:02X}={ch}")
    (TBL_DIR / "cell_u16.tbl").write_text("\n".join(u16_lines) + "\n", encoding="utf-8", newline="\n")
    (TBL_DIR / "cell_u8.tbl").write_text("\n".join(u8_lines) + "\n", encoding="utf-8", newline="\n")


def load_tables():
    return {
        "drawtext": tbl_mod.Table.load(TBL_DIR / "jp.tbl"),
        "bios": tbl_mod.Table.load(TBL_DIR / "jp_bios.tbl"),
        "cell_u16": tbl_mod.Table.load(TBL_DIR / "cell_u16.tbl"),
        "cell_u8": tbl_mod.Table.load(TBL_DIR / "cell_u8.tbl"),
    }


def decode_sjis_record(raw, table, encoding):
    """Decode fixed-length Shift-JIS record via tbl.py; strip trailing {end} padding for clean jp."""
    decoded, used = table.decode(raw, 0, length=len(raw))
    assert used == len(raw)
    if encoding == "drawtext":
        jp = decoded
        while jp.endswith("{end}"):
            jp = jp[:-5]
        assert "{end}" not in jp, f"unexpected mid-string {{end}} in {decoded!r}"
        return jp
    return decoded


def encode_sjis_record(jp, length, table, encoding):
    """Re-encode jp back to the exact fixed-length EXE byte record."""
    out = bytearray(table.encode(jp))
    if encoding == "drawtext":
        assert len(out) <= length and (length - len(out)) % 2 == 0, (
            f"encoded length {len(out)} incompatible with field length {length} for {jp!r}"
        )
        while len(out) < length:
            out += b"\x81\x97"
    assert len(out) == length, f"encoded length {len(out)} != {length} for {jp!r}"
    return bytes(out)


def decode_cell_record(exe_data, addr, fmt, cells, tables):
    """Decode one EXE cell-list record; returns (jp, xoff_or_None)."""
    off = addr - BASE
    if fmt == "xoff_u16":
        xoff = struct.unpack_from("<H", exe_data, off)[0]
        raw = exe_data[off + 2:off + 2 + cells * 4]
        jp, used = tables["cell_u16"].decode(raw, 0, length=len(raw))
        assert used == len(raw)
        return jp, xoff
    if fmt == "u16":
        raw = exe_data[off:off + cells * 4]
        jp, used = tables["cell_u16"].decode(raw, 0, length=len(raw))
        assert used == len(raw)
        return jp, None
    if fmt == "u8":
        raw = exe_data[off:off + cells * 2]
        jp, used = tables["cell_u8"].decode(raw, 0, length=len(raw))
        assert used == len(raw)
        return jp, None
    raise ValueError(f"unknown cell format {fmt!r}")


def encode_cell_record(entry, tables):
    """Re-encode one cell-list entry back to its exact EXE bytes."""
    fmt = entry["encoding"]
    if fmt == "xoff_u16":
        raw = struct.pack("<H", entry["xoff"]) + tables["cell_u16"].encode(entry["jp"])
    elif fmt == "u16":
        raw = tables["cell_u16"].encode(entry["jp"])
    elif fmt == "u8":
        raw = tables["cell_u8"].encode(entry["jp"])
    else:
        raise ValueError(f"unknown cell format {fmt!r}")
    assert len(raw) == entry["bytes"], f"{entry['id']}: encoded {len(raw)} bytes != {entry['bytes']}"
    return raw


def build_exe_docs(exe_data, tables):
    """Build dict of filename -> JSON document for all 58 EXE Shift-JIS tables and 12 cell-list tables."""
    all_rows = {r["name"]: r for r in text_tables.rows()}
    grouped_names = [n for names in EXE_GROUPS.values() for n in names]
    assert set(grouped_names) == set(all_rows) and len(grouped_names) == len(all_rows), (
        f"EXE_GROUPS mismatch with tbl/text_tables.tsv: "
        f"missing={set(all_rows) - set(grouped_names)} extra={set(grouped_names) - set(all_rows)}"
    )

    docs = {}
    for fname, tnames in EXE_GROUPS.items():
        entries = []
        for tname in tnames:
            r = all_rows[tname]
            enc = "bios" if tname == "music_titles" else "drawtext"
            table = tables[enc]
            for i in range(r["count"]):
                a = r["addr"] + i * r["stride"]
                raw = exe_data[a - BASE:a - BASE + r["bytes"]]
                jp = decode_sjis_record(raw, table, enc)
                # Verify byte-exact roundtrip immediately
                assert encode_sjis_record(jp, r["bytes"], table, enc) == raw, f"roundtrip failed for {tname}[{i}]"
                e = {
                    "id": f"{tname}_{i:03d}",
                    "table": tname,
                    "index": i,
                    "addr": f"{a:08X}",
                    "bytes": r["bytes"],
                    "stride": r["stride"],
                    "grid": r["grid"],
                    "box": tname,
                    "encoding": enc,
                    "jp": jp,
                    "en": "",
                    "status": "untranslated",
                }
                if tname == "name_entry":
                    e["notes"] = "blank name placeholder dots on name-entry screen"
                elif tname == "personality" and i == 5:
                    e["notes"] = "contains two raw ASCII 0x20 bytes ([20][20]) in original EXE"
                entries.append(e)
        docs[fname] = {
            "source": "PSX.EXE",
            "tables": tnames,
            "entries": entries,
        }

    # Cell lists
    cell_entries = []
    for r in cell_rows():
        for i in range(r["count"]):
            a = r["addr"] + i * r["stride"]
            jp, xoff = decode_cell_record(exe_data, a, r["fmt"], r["cells"], tables)
            byte_len = (2 + r["cells"] * 4) if r["fmt"] == "xoff_u16" else (r["cells"] * (4 if r["fmt"] == "u16" else 2))
            e = {
                "id": f"{r['name']}_{i:02d}",
                "table": r["name"],
                "index": i,
                "addr": f"{a:08X}",
                "bytes": byte_len,
                "stride": r["stride"],
                "cells": r["cells"],
                "box": f"cell_{r['name']}",
                "encoding": r["fmt"],
                "jp": jp,
                "en": "",
                "status": "untranslated",
            }
            if xoff is not None:
                e["xoff"] = xoff
            raw = exe_data[a - BASE:a - BASE + byte_len]
            assert encode_cell_record(e, tables) == raw, f"cell roundtrip failed for {e['id']}"
            cell_entries.append(e)
    docs["exe_cells.json"] = {
        "source": "PSX.EXE",
        "format": "font_cell_lists",
        "tables": [r["name"] for r in cell_rows()],
        "entries": cell_entries,
    }
    return docs


def build_story_messages_doc(exe_data, existing_doc=None):
    """Inventory all 52 MESS0..MESS5 TIMs from PSX.EXE tables (80012B90, 800DD9AA, 800E8B6C) and disc files."""
    prev_entries = {}
    if existing_doc:
        for e in existing_doc.get("entries", []):
            prev_entries[e["id"]] = e

    # Character names for speaker lookup
    char_names = []
    for i in range(243):
        a = 0x800DF982 + i * 0x44
        char_names.append(exe_data[a - BASE:a - BASE + 16].decode("cp932").rstrip("　＠"))

    def spk_label(pid):
        if pid == -99:
            return ""
        if pid == -1:
            return "Party Leader"
        if pid == -2:
            return "Party Member 2"
        if 0 <= pid < len(char_names):
            return f"{char_names[pid]} (#{pid})"
        return f"#{pid}"

    tims_meta = []
    entries = []
    seen_sha = {}

    # MESS0: ME001 & ME002 (6 tribe descriptions, 2 cols x 3 rows)
    for name in ("ME001.TIM", "ME002.TIM"):
        rel = f"MESS0/{name}"
        data = (TREE / rel).read_bytes()
        sha = hashlib.sha1(data).hexdigest()
        t = tim.parse(data)
        dup = seen_sha.get(sha)
        seen_sha.setdefault(sha, rel)
        tims_meta.append({
            "tim": rel,
            "chapter": 0,
            "event": int(name[2:5]),
            "bpp": t.bpp,
            "size": list(t.size),
            "vram_rect": list(t.rect),
            "clut_rect": list(t.clut_rect) if t.clut_rect else None,
            "sha1": sha,
            "duplicate_of": dup,
            "leftover": False,
        })
    # 6 tribe description slots in ME001 (col 0: tribes 0-2, col 1: tribes 3-5)
    tribe_names = [
        exe_data[0x800CBAB4 + i * 0x11 - BASE:0x800CBAB4 + i * 0x11 - BASE + 16].decode("cp932").rstrip("＠　")
        for i in range(6)
    ]
    for i in range(6):
        eid = f"ME001_{i}"
        prev = prev_entries.get(eid, {})
        col, row = divmod(i, 3)
        entries.append({
            "id": eid,
            "tim": "MESS0/ME001.TIM",
            "chapter": 0,
            "event": 1,
            "page": i,
            "speaker": tribe_names[i],
            "box": "mess_tribe",
            "rect_px": [col * 128, row * 84, 128, 84],
            "jp": prev.get("jp", ""),
            "en": prev.get("en", ""),
            "status": prev.get("status", "pending_transcription"),
        })

    # MESS1..MESS5: 5 chapters x 10 events from 80012B90 & 800DD9AA
    for ch in range(5):
        for ev in range(10):
            idx_addr = 0x80012B90 + (ch * 10 + ev) * 4
            spk_addr = 0x800DD9AA + (ch * 10 + ev) * 10
            file_idx = struct.unpack_from("<i", exe_data, idx_addr - BASE)[0]
            rec_off = (0x800E8B6C - BASE) + file_idx * 0x60
            fname = exe_data[rec_off:rec_off + 32].split(b"\x00", 1)[0].decode("ascii")
            rel = fname.lstrip("\\").split(";")[0].replace("\\", "/")
            spk = list(struct.unpack_from("<5h", exe_data, spk_addr - BASE))
            data = (TREE / rel).read_bytes()
            sha = hashlib.sha1(data).hexdigest()
            t = tim.parse(data)
            px = t.indices()
            w, _ = t.size
            page_ink = [
                sum(1 for y in range(pg * 65, min(256, (pg + 1) * 65)) for b in px[y * w:(y + 1) * w] if b != 0)
                for pg in range(4)
            ]
            active_pages = [pg for pg in range(4) if spk[pg] != -99]
            dup = seen_sha.get(sha)
            seen_sha.setdefault(sha, rel)
            leftover = len(active_pages) == 0
            stem = Path(rel).stem
            tims_meta.append({
                "tim": rel,
                "chapter": ch + 1,
                "event": ev + 1,
                "file_idx": file_idx,
                "file_table_addr": f"{idx_addr:08X}",
                "speaker_table_addr": f"{spk_addr:08X}",
                "speakers": spk[:4],
                "flag": spk[4],
                "active_pages": len(active_pages),
                "page_ink": page_ink,
                "bpp": t.bpp,
                "size": list(t.size),
                "vram_rect": list(t.rect),
                "clut_rect": list(t.clut_rect) if t.clut_rect else None,
                "sha1": sha,
                "duplicate_of": dup,
                "leftover": leftover,
            })
            for pg in active_pages:
                eid = f"{stem}_p{pg}"
                prev = prev_entries.get(eid, {})
                h = 61 if pg == 3 else 65
                entries.append({
                    "id": eid,
                    "tim": rel,
                    "chapter": ch + 1,
                    "event": ev + 1,
                    "page": pg,
                    "speaker_id": spk[pg],
                    "speaker": spk_label(spk[pg]),
                    "box": "mess_page_last" if pg == 3 else "mess_page",
                    "rect_px": [0, pg * 65, 256, h],
                    "max_rows": 4 if pg == 3 else 5,
                    "jp": prev.get("jp", ""),
                    "en": prev.get("en", ""),
                    "status": prev.get("status", "pending_transcription"),
                })

    return {
        "source": "MESS0..MESS5/*.TIM",
        "format": "mess_tim",
        "tim_count": len(tims_meta),
        "tims": tims_meta,
        "entries": entries,
    }


def write_json(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def verify_all(exe_data):
    """Run roundtrip + coverage + MESS inventory verification. Returns list of error strings."""
    errors = []
    tables = load_tables()

    # 1. Verify EXE Shift-JIS JSONs roundtrip byte-exact and cover all 58 tables
    sjis_spans = []
    seen_tables = set()
    sjis_count = 0
    for fname, expected_tables in EXE_GROUPS.items():
        p = SCRIPT_DIR / fname
        if not p.is_file():
            errors.append(f"missing {p.relative_to(ROOT)}")
            continue
        doc = json.loads(p.read_text(encoding="utf-8"))
        for e in doc["entries"]:
            sjis_count += 1
            seen_tables.add(e["table"])
            a = int(e["addr"], 16)
            raw = exe_data[a - BASE:a - BASE + e["bytes"]]
            sjis_spans.append((a, a + e["bytes"], e["id"]))
            table = tables[e["encoding"]]
            # Direct Table codec roundtrip on raw bytes
            raw_dec, used = table.decode(raw, 0, length=len(raw))
            if used != len(raw) or table.encode(raw_dec) != raw:
                errors.append(f"{e['id']} @ {e['addr']}: raw Table roundtrip mismatch")
                continue
            # Extracted jp record roundtrip
            try:
                reenc = encode_sjis_record(e["jp"], e["bytes"], table, e["encoding"])
            except Exception as exc:
                errors.append(f"{e['id']} @ {e['addr']}: encode error: {exc}")
                continue
            if reenc != raw:
                errors.append(f"{e['id']} @ {e['addr']}: record roundtrip mismatch ({reenc.hex()} != {raw.hex()})")

    expected_all = {r["name"] for r in text_tables.rows()}
    if seen_tables != expected_all:
        errors.append(f"table set mismatch: missing={expected_all - seen_tables} extra={seen_tables - expected_all}")

    # Check non-overlap of extracted Shift-JIS spans
    sjis_spans.sort()
    for x, y in zip(sjis_spans, sjis_spans[1:]):
        if x[1] > y[0]:
            errors.append(f"overlapping Shift-JIS entries {x[2]} and {y[2]} at {y[0]:08X}")

    def in_sjis(lo, hi):
        return any(a <= lo and hi <= b for a, b, _ in sjis_spans)

    # 2. Full-EXE Shift-JIS coverage check (including kanji-only runs and 0x8197 terminators)
    draw_codes = set()
    for first, _addr, count in DRAWTEXT_RANGES:
        for i in range(count):
            draw_codes.add(first + i)
    draw_codes |= {0x815B, 0x8197, 0x81AB}

    pair_re = re.compile(rb"(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){2,}")
    for lo, hi, min_draw in (
        (0x80010000, 0x80014400, 2),
        (0x800CB640, BASE + len(exe_data), 2),
        (0x80014400, 0x800CB640, 4),
    ):
        chunk = exe_data[lo - BASE:hi - BASE]
        for m in pair_re.finditer(chunk):
            a, b = lo + m.start(), lo + m.end()
            if in_sjis(a, b) or a in KNOWN_NON_TEXT_SJIS:
                continue
            raw = m.group()
            try:
                s = raw.decode("cp932")
            except UnicodeDecodeError:
                continue
            if set(s) == {"　"}:
                continue
            draw_cnt = sum(1 for j in range(0, len(raw), 2) if ((raw[j] << 8) | raw[j + 1]) in draw_codes)
            jis1_cnt = sum(1 for j in range(0, len(raw), 2) if 0x889F <= ((raw[j] << 8) | raw[j + 1]) <= 0x9872)
            if draw_cnt >= min_draw or (min_draw == 2 and jis1_cnt >= 2):
                errors.append(f"uncovered Shift-JIS at {a:08X} ({len(raw)}B): {s[:24]!r}")

    # Check every 0x8197 (＠) in EXE is covered or known non-text
    for m in re.finditer(b"\x81\x97", exe_data[0x800:]):
        a = BASE + 0x800 + m.start()
        if not in_sjis(a, a + 2) and not (0x800F93D1 <= a < 0x800F9411):
            errors.append(f"uncovered 0x8197 terminator at {a:08X}")

    # 3. Verify EXE cell-list JSON roundtrip and coverage
    cell_spans = []
    cells_path = SCRIPT_DIR / "exe_cells.json"
    if not cells_path.is_file():
        errors.append("missing script/exe_cells.json")
    else:
        cdoc = json.loads(cells_path.read_text(encoding="utf-8"))
        for e in cdoc["entries"]:
            a = int(e["addr"], 16)
            raw = exe_data[a - BASE:a - BASE + e["bytes"]]
            cell_spans.append((a, a + e["bytes"], e["id"]))
            try:
                reenc = encode_cell_record(e, tables)
            except Exception as exc:
                errors.append(f"{e['id']} @ {e['addr']}: cell encode error: {exc}")
                continue
            if reenc != raw:
                errors.append(f"{e['id']} @ {e['addr']}: cell roundtrip mismatch")

    cell_spans.sort()
    for x, y in zip(cell_spans, cell_spans[1:]):
        if x[1] > y[0]:
            errors.append(f"overlapping cell entries {x[2]} and {y[2]} at {y[0]:08X}")

    def in_cell_or_known(lo, hi):
        return (
            any(a <= lo and hi <= b for a, b, _ in cell_spans)
            or any(a <= lo and hi <= b for a, b, _ in KNOWN_NON_DIALOGUE_CELLS)
        )

    # Scan for uncovered (u16 u, u16 v) cell runs >= 4 cells in pre-code data (80010000..80014400)
    fcells = load_font_cells()

    def cell_char(u, v):
        if u % 12 or v % 12 or u >= 252 or v >= 240:
            return None
        ch = fcells[v // 12][u // 12]
        return None if ch == "□" else ch

    p = 0x80010000
    while p < 0x80014400:
        s, q = "", p
        while q + 4 <= 0x80014400:
            ch = cell_char(*struct.unpack_from("<HH", exe_data, q - BASE))
            if ch is None:
                break
            s += ch
            q += 4
        if len(s) >= 4 and len(set(s.strip("　、。"))) >= 2:
            # Skip if every byte of this run falls inside cell_spans or known non-dialogue cells
            uncov = [addr for addr in range(p, q, 4) if not in_cell_or_known(addr, addr + 4)]
            if len(uncov) >= 4:
                errors.append(f"uncovered u16 cell list at {p:08X} ({len(s)} cells): {s[:24]!r}")
            p = q
        else:
            p += 4

    # 4. Verify story_messages.json covers all 52 MESS TIMs on disc with matching SHA-1 and page counts
    mess_path = SCRIPT_DIR / "story_messages.json"
    if not mess_path.is_file():
        errors.append("missing script/story_messages.json")
    else:
        mdoc = json.loads(mess_path.read_text(encoding="utf-8"))
        disc_mess = sorted(p.relative_to(TREE).as_posix() for p in TREE.glob("MESS*/*.TIM"))
        json_mess = sorted(m["tim"] for m in mdoc.get("tims", []))
        if disc_mess != json_mess:
            errors.append(f"MESS TIM set mismatch: disc={len(disc_mess)} json={len(json_mess)}")
        for m in mdoc.get("tims", []):
            p = TREE / m["tim"]
            if not p.is_file():
                errors.append(f"missing disc TIM {m['tim']}")
                continue
            sha = hashlib.sha1(p.read_bytes()).hexdigest()
            if sha != m["sha1"]:
                errors.append(f"{m['tim']}: sha1 mismatch")
        expected_pages = 6 + sum(m.get("active_pages", 0) for m in mdoc.get("tims", []) if m["chapter"] > 0)
        if len(mdoc.get("entries", [])) != expected_pages:
            errors.append(f"story_messages entries={len(mdoc.get('entries', []))} != expected {expected_pages}")
        for e in mdoc.get("entries", []):
            if not (e.get("jp") or "").strip():
                errors.append(f"story_messages {e.get('id')}: empty jp transcription")

    return errors, sjis_count, len(cell_spans), len(disc_mess) if mess_path.is_file() else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["tables", "dump", "verify"])
    ap.add_argument("--force", action="store_true", help="overwrite existing script/*.json files on dump")
    ap.add_argument("--preserve", action="store_true", help="preserve existing jp/en in story_messages.json on dump --force")
    a = ap.parse_args(argv)

    exe_data = EXE_PATH.read_bytes()
    if a.cmd == "tables":
        generate_tables(exe_data)
        print("wrote tbl/jp.tbl, tbl/jp_bios.tbl, tbl/cell_u16.tbl, tbl/cell_u8.tbl")
        return 0

    if a.cmd == "dump":
        if not (TBL_DIR / "jp.tbl").is_file():
            generate_tables(exe_data)
        tables = load_tables()
        docs = build_exe_docs(exe_data, tables)
        existing_mess = None
        mess_path = SCRIPT_DIR / "story_messages.json"
        if a.preserve and mess_path.is_file():
            existing_mess = json.loads(mess_path.read_text(encoding="utf-8"))
        docs["story_messages.json"] = build_story_messages_doc(exe_data, existing_doc=existing_mess)

        existing = [SCRIPT_DIR / name for name in docs if (SCRIPT_DIR / name).exists()]
        if existing and not a.force:
            names = ", ".join(str(p.relative_to(ROOT)) for p in existing)
            sys.exit(f"refusing to overwrite existing script files ({names}); pass --force")
        for name, doc in docs.items():
            write_json(SCRIPT_DIR / name, doc)
        total_entries = sum(len(d["entries"]) for d in docs.values())
        print(f"extracted {len(docs)} files ({total_entries} entries) into script/")
        return 0

    if a.cmd == "verify":
        errors, sjis_n, cell_n, mess_n = verify_all(exe_data)
        for err in errors[:50]:
            print("ERROR:", err)
        print(f"verify: {sjis_n} Shift-JIS + {cell_n} cell-list + {mess_n} MESS TIMs, {len(errors)} errors")
        return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
