"""Patch PSX.EXE, ETC/FONT.TIM, and MESS0..MESS5 TIMs for English or Phase 5 marker builds.

Returns a dict of {disc_rel_path: local_file_path} overrides for tools/build.py.
Also logs every PSX.EXE byte write to work/build/writes.txt for romdiff verification.
"""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import font_en  # noqa: E402
import gfx  # noqa: E402
import mess_render  # noqa: E402
import phase7_data  # noqa: E402
import text_tables  # noqa: E402
import tim as tim_mod  # noqa: E402

TREE = ROOT / "work/disc/tree"
SCRIPT_DIR = ROOT / "script"
BASE = text_tables.BASE  # 0x8000F800
ORIG_EXE_SIZE = 1040384
ORIG_EXE_SHA1 = "ae3347b5f60b0ca1798d0b5c843b180c2ff1d722"

EXE_FILES = [
    "exe_names.json",
    "exe_ui.json",
    "exe_map.json",
    "exe_diplomacy.json",
    "exe_battle.json",
]

# Short table tags for compact [id] markers that fit even 8-byte fields
SHORT_TAG = {
    "member_label": "mb",
    "item_names": "it",
    "setup_players": "sp",
    "char_names": "ch",
    "force_names": "fc",
    "class_names": "cl",
    "type_names": "tp",
    "help_cancel_a": "hc",
    "help_ok_a": "ha",
    "help_ok_b": "hb",
    "help_refuse": "hr",
    "setup_classes": "sc",
    "setup_buttons": "sb",
    "money_labels": "ml",
    "name_entry": "ne",
    "music_titles": "mt",
    "save_title": "sv",
    "personality": "ps",
    "advice": "ad",
    "story_lines": "st",
    "event_items": "ei",
    "event_notes": "en",
    "item_gain": "ig",
    "item_loss": "il",
    "search_talk": "sr",
    "oldman_tips": "om",
    "informant": "in",
    "informant_deals": "id",
    "deal_mood": "dm",
    "invite_mood": "im",
    "farewell": "fw",
    "leader_offer": "lo",
    "ally_mood": "am",
    "ally_talk": "at",
    "ally_answer": "aa",
    "recruit_offer": "ro",
    "captive": "cp",
    "captive_mood": "cm",
    "invite_talk": "iv",
    "trade_talk": "tr",
    "trick_talk": "tk",
    "trick_mood": "tm",
    "steal_mood": "sm",
    "move_mood": "mm",
    "attack_mood": "ak",
    "defend_mood": "df",
    "duel_mood": "dl",
    "duel_talk": "dt",
    "tactic_full": "tf",
    "tactic_charge": "tc",
    "tactic_counter": "tk2",
    "tactic_rest": "ts",
    "tactic_retreat": "tr2",
    "tactic_reinf": "ti",
    "tactic_morale_dn": "tmd",
    "tactic_morale_up": "tmu",
    "battle_talk": "bt",
    "battle_timeout": "bo",
}


def find_armips():
    for name in ("armips.exe", "armips"):
        p = ROOT / "tools" / "armips" / name
        if p.is_file():
            return str(p)
    found = shutil.which("armips")
    if not found:
        sys.exit("missing armips: run fetch_emu.py armips")
    return found


def make_exe_marker(entry):
    """Build a box-filling [tag+idx] marker string fitting inside entry['bytes'] - 1."""
    tname = entry["table"]
    idx = entry["index"]
    nbytes = entry["bytes"]
    cols, rows = (int(x) for x in entry["grid"].split("x"))

    if tname == "save_title":
        # Must remain valid Shift-JIS for PS1 BIOS memory-card manager
        return "Ｆａｌｃａｔａ　ＥＮ"
    if tname == "music_titles":
        # KanjiFntPrint (BIOS font): test 1-byte ASCII centered/short
        return f"[mt{idx:02d}] Music Track"[:18]

    tag = SHORT_TAG.get(tname, tname[:2])
    if nbytes <= 8:
        return f"{tag}{idx}"[:nbytes - 1]
    if nbytes <= 12:
        # e.g. item_names (12B -> 11 chars): "[it00] Item"
        return f"[{tag}{idx:02d}] Item"[:nbytes - 1]
    if rows == 1:
        # 1-row field (16..32B)
        prefix = f"[{tag}{idx:03d}] " if entry["table"] == "char_names" else f"[{tag}{idx:02d}] "
        fill = "QuickBrownFox1234567890"
        max_px = cols * 12
        s = prefix
        for ch in fill:
            if len(s) + 1 > nbytes - 1:
                break
            if font_en.text_width(s + ch) > max_px:
                break
            s += ch
        return s

    # Multi-line DrawText box (e.g. 8x2=32B, 10x2=40B, 10x3=60B)
    prefix = f"[{tag}{idx:02d}] "
    target_px = cols * 12 - 2
    filler = "The quick brown fox jumps over the lazy dog 0123456789."
    # Distribute bytes evenly across rows within nbytes - 1
    max_total = nbytes - 1
    lines = []
    pos = 0
    for r in range(rows):
        rem_rows = rows - r - 1
        used_so_far = sum(len(x) for x in lines) + len(lines)
        budget_chars = max_total - used_so_far - rem_rows
        if budget_chars <= 0:
            break
        line = prefix if r == 0 else f"L{r+1}: "
        if len(line) > budget_chars:
            line = line[:budget_chars]
        while len(line) < budget_chars:
            ch = filler[pos % len(filler)]
            if font_en.text_width(line + ch) > target_px:
                break
            line += ch
            pos += 1
        lines.append(line.rstrip())
    return "\n".join(lines)[:max_total]


def make_mess_marker(entry):
    """Build a box-filling marker string for a MESS0..MESS5 story entry."""
    eid = entry["id"]
    rw, rh = entry["rect_px"][2], entry["rect_px"][3]
    max_rows = entry.get("max_rows", rh // 13)
    if entry["box"] == "mess_tribe":
        return f"[{eid}] Tribe desc\nThe quick brown fox\njumps over the lazy\ndog 0123456789."
    lines = [
        f"[{eid}] {entry.get('speaker') or 'Narrator'} - Row 1 width test 0123456789",
        "Row 2: The quick brown fox jumps over the lazy dog!",
        "Row 3: Pack my box with five dozen liquor jugs.",
        "Row 4: Sphinx of black quartz, judge my vow!",
        "Row 5: Bottom line margin check 0123456789.",
    ]
    return "\n".join(lines[:max_rows])


def encode_exe_string(text, entry):
    """Encode an English (or marker) string to exact fixed-length bytes for entry."""
    nbytes = entry["bytes"]
    tname = entry["table"]
    if tname == "save_title":
        raw = text.encode("cp932")
        if len(raw) > nbytes:
            raise ValueError(f"{entry['id']}: save_title {len(raw)}B > {nbytes}B")
        return raw + b"\x00" * (nbytes - len(raw))
    if tname == "music_titles":
        # ASCII (or Shift-JIS) NUL-padded to 36 bytes
        raw = text.encode("cp932")
        if len(raw) > nbytes - 1:
            raise ValueError(f"{entry['id']}: music_title {len(raw)}B > {nbytes - 1}B")
        return raw + b"\x00" * (nbytes - len(raw))

    raw = text.encode("ascii")
    if len(raw) > nbytes - 1:
        raise ValueError(f"{entry['id']}: {len(raw)}B exceeds max {nbytes - 1}B ({text!r})")
    return raw + b"\x00" * (nbytes - len(raw))


def patch_all(work_dir, marker=False, qa_overrides=None):
    """Generate patched PSX.EXE, ETC/FONT.TIM, and MESSn TIMs in work_dir.

    Returns dict {disc_path: local_path}.
    """
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    qa = dict(qa_overrides or {})

    # 1. Write VWF width table and Phase 7 data binaries for armips
    widths_bin = work_dir / "vwf_widths.bin"
    widths_bin.write_bytes(font_en.width_table_bytes())
    labels_bin = work_dir / "labels_data.bin"
    labels_bin.write_bytes(phase7_data.build_labels_bin())
    sentences_bin = work_dir / "sentences_data.bin"
    sentences_bin.write_bytes(phase7_data.build_sentences_bin())
    movies_hdr_bin = work_dir / "movies_hdr.bin"
    movies_str_bin = work_dir / "movies_str.bin"
    mh, ms = phase7_data.build_movies_bins()
    movies_hdr_bin.write_bytes(mh)
    movies_str_bin.write_bytes(ms)

    # 2. Patch PSX.EXE: verify pinned original EXE hash, apply text + Phase 7 data writes, then assemble asm/vwf.asm
    orig_exe = (TREE / "PSX.EXE").read_bytes()
    if len(orig_exe) != ORIG_EXE_SIZE or hashlib.sha1(orig_exe).hexdigest() != ORIG_EXE_SHA1:
        raise RuntimeError(
            f"PSX.EXE mismatch: got {len(orig_exe)}B sha1={hashlib.sha1(orig_exe).hexdigest()}, "
            f"expected {ORIG_EXE_SIZE}B sha1={ORIG_EXE_SHA1}"
        )
    exe_buf = bytearray(orig_exe)
    writes = []

    def put(off, data, label):
        expected = orig_exe[off:off + len(data)]
        writes.append(f"{off:X} {expected.hex()} {data.hex()} {label}")
        exe_buf[off:off + len(data)] = data

    # Patch EXE strings
    written_tables = {}
    expected_tables = {}
    for fname in EXE_FILES:
        doc = json.loads((SCRIPT_DIR / fname).read_text(encoding="utf-8"))
        for e in doc["entries"]:
            eid = e["id"]
            tname = e["table"]
            if eid in qa:
                txt = qa[eid].replace("\\n", "\n")
                expected_tables[tname] = expected_tables.get(tname, 0) + 1
            elif e.get("en"):
                txt = e["en"]
                expected_tables[tname] = expected_tables.get(tname, 0) + 1
            elif marker:
                txt = make_exe_marker(e)
                expected_tables[tname] = expected_tables.get(tname, 0) + 1
            else:
                continue
            raw = encode_exe_string(txt, e)
            off = int(e["addr"], 16) - BASE
            put(off, raw, eid)
            written_tables[tname] = written_tables.get(tname, 0) + 1
    assert written_tables == expected_tables, f"EXE table count mismatch: {written_tables} vs {expected_tables}"

    # Apply Phase 7 direct EXE data patches (cell lists, keyboard grid, advice slots, mc_err widths, prompts)
    for addr, data, tag in phase7_data.build_direct_exe_patches(orig_exe):
        put(addr - BASE, data, tag)

    exe_out = work_dir / "PSX.EXE"
    exe_out.write_bytes(exe_buf)

    # Run armips to assemble asm/vwf.asm (+ asm/phase7.asm) onto exe_out
    armips = find_armips()
    cmd = [
        armips, str(ROOT / "asm/vwf.asm"), "-erroronwarning",
        "-strequ", "OUT_EXE", str(exe_out),
        "-strequ", "WIDTHS_BIN", str(widths_bin),
        "-strequ", "LABELS_BIN", str(labels_bin),
        "-strequ", "SENTENCES_BIN", str(sentences_bin),
        "-strequ", "MOVIES_HDR_BIN", str(movies_hdr_bin),
        "-strequ", "MOVIES_STR_BIN", str(movies_str_bin),
    ]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"armips failed ({r.returncode}): {r.stderr or r.stdout}")

    # Log ASM writes as well for romdiff audit
    final_exe = exe_out.read_bytes()
    assert len(final_exe) == len(orig_exe), "PSX.EXE size changed unexpectedly"

    # Export build/strings.tsv (id<TAB>hex_addr) for textcover.py and qa_gate.py scope
    export_strings_tsv(final_exe, work_dir / "strings.tsv", mh, ms)

    i = 0
    while i < len(final_exe):
        if final_exe[i] != exe_buf[i]:
            j = i
            while j < len(final_exe) and final_exe[j] != exe_buf[j]:
                j += 1
            writes.append(f"{i:X} {orig_exe[i:j].hex()} {final_exe[i:j].hex()} asm_vwf")
            i = j
        else:
            i += 1
    (work_dir / "writes.txt").write_text("\n".join(writes) + "\n", encoding="utf-8", newline="\n")

    overrides = {"PSX.EXE": str(exe_out)}

    # 3. Patch ETC/FONT.TIM with English labels/cell strips + 256x36 VWF ASCII sheet at y=84..119
    ft = tim_mod.load(TREE / "ETC/FONT.TIM")
    gfx.patch_font(ft)
    font_en.patch_font_tim(ft)
    font_out = work_dir / "ETC_FONT.TIM"
    font_out.write_bytes(ft.tobytes())
    overrides["ETC/FONT.TIM"] = str(font_out)

    # 3b. Patch Phase 6 English picture TIMs (TITLE.TIM, FIN.TIM, IVN5.TIM)
    pic_dir = work_dir / "pics"
    pic_dir.mkdir(parents=True, exist_ok=True)
    for pic_name, pic_spec in gfx.PICTURES.items():
        disc_rel = pic_spec["file"]
        pt = tim_mod.load(TREE / disc_rel)
        gfx.patch_picture(pic_name, pt)
        out_p = pic_dir / disc_rel.replace("/", "_")
        out_p.write_bytes(pt.tobytes())
        overrides[disc_rel] = str(out_p)

    # 4. Patch MESS0..MESS5 TIMs
    mdoc = json.loads((SCRIPT_DIR / "story_messages.json").read_text(encoding="utf-8"))
    by_tim = {}
    for e in mdoc["entries"]:
        by_tim.setdefault(e["tim"], []).append(e)

    mess_dir = work_dir / "mess"
    mess_dir.mkdir(parents=True, exist_ok=True)
    for tim_rel, entries in sorted(by_tim.items()):
        has_any = marker or any(e["id"] in qa or e.get("en") for e in entries)
        if not has_any:
            continue

        def get_txt(e):
            if e["id"] in qa:
                return qa[e["id"]].replace("\\n", "\n")
            if e.get("en"):
                return e["en"]
            if marker:
                return make_mess_marker(e)
            return ""

        orig_tim = (TREE / tim_rel).read_bytes()
        patched = mess_render.render_mess_tim(orig_tim, entries, get_txt)
        out_p = mess_dir / tim_rel.replace("/", "_")
        out_p.write_bytes(patched)
        overrides[tim_rel] = str(out_p)
        # Keep ME002.TIM identical to ME001.TIM
        if tim_rel == "MESS0/ME001.TIM":
            overrides["MESS0/ME002.TIM"] = str(out_p)

    return overrides


def export_strings_tsv(final_exe, dst, movies_hdr_bin=None, movies_str_bin=None):
    """Write id<TAB>hex_addr for every RAM-addressed string (EXE tables, Phase 7 sentences, name prompts, movie captions)."""
    rows = []
    for fname in EXE_FILES:
        doc = json.loads((SCRIPT_DIR / fname).read_text(encoding="utf-8"))
        for e in doc["entries"]:
            rows.append((e["id"], f"{int(e['addr'], 16):08X}"))

    # Phase 7 SentencesData @ 0x800A97A0 (45 entries; mc_err_3_01 draws via SID_MC_YES at index 45)
    sent_base = 0x800A97A0
    sent_off = sent_base - BASE
    for i, sid in enumerate(phase7_data.SENTENCE_IDS):
        slot_i = 45 if sid == "mc_err_3_01" else i
        rel = struct.unpack_from("<H", final_exe, sent_off + slot_i * 2)[0]
        rows.append((sid, f"{sent_base + rel:08X}"))

    # name_entry_prompts_00..02 @ 0x80013794..0x800137CC
    cells_doc = json.loads((SCRIPT_DIR / "exe_cells.json").read_text(encoding="utf-8"))
    for e in cells_doc["entries"]:
        if e["table"] == "name_entry_prompts":
            rows.append((e["id"], f"{int(e['addr'], 16):08X}"))

    # Movie captions in MoviesStr (locate exact MoviesStr RAM base in assembled EXE)
    if movies_hdr_bin is None or movies_str_bin is None:
        movies_hdr_bin, movies_str_bin = phase7_data.build_movies_bins()
    mpos = final_exe.find(movies_str_bin)
    assert mpos >= 0, "MoviesStr blob not found in assembled PSX.EXE"
    mstr_ram = BASE + mpos
    m_entries = json.loads((SCRIPT_DIR / "movies.json").read_text(encoding="utf-8"))["entries"]
    by_movie = {}
    for e in m_entries:
        by_movie.setdefault(e["movie"], []).append(e)
    cap_i = 0
    for m_name in phase7_data.MOVIE_ORDER:
        for e in by_movie.get(m_name, []):
            str_off = struct.unpack_from("<H", movies_hdr_bin, 0x2C + cap_i * 12 + 4)[0]
            rows.append((e["id"], f"{mstr_ram + str_off:08X}"))
            cap_i += 1

    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(f"{sid}\t{addr}" for sid, addr in rows) + "\n", encoding="utf-8", newline="\n")
    return dst
