"""Comprehensive Phase 8/9 emulator QA tour for Falcata: Astran Pardma no Monshou (PS1).

    python -X utf8 tools/tour.py                       # full EN tour (all groups)
    python -X utf8 tools/tour.py --jp                  # JP reference tour (scenes, movies, mess, music)
    python -X utf8 tools/tour.py --only scenes movies  # specific groups
    python -X utf8 tools/tour.py --only scenes --filter title,banquet  # scoped re-tour

Groups:
  scenes  - all 39 cold-boot scenes (1 PNG each + TEXT coverage logs on EN)
  movies  - all 15 captioned STR movies (68 captions, EN & JP)
  music   - all 28 music titles on Music List (EN & JP)
  notices - all 23 notice_00..22 inside the real notice box (EN)
  mc      - all 13 mc_err_* prompts + Yes/No highlight inside the real MC dialog (EN)
  mess    - all 48 active MESS1..5 story events (~125 pages live in-emulator, EN & JP) + ME001 tribes
  flow    - live interactive flows (name_entry typing/Space/Del/dup/OK, suspend goodbye, battle tactics, party setup)
  stress  - cold-boot English stress saves (low, max, wide) through menus + zoomed name/number crops
  sv      - string viewer sweep of all 1,065 DrawText EXE strings + 7 extra Phase 7 sentences (2x zoomed crops)
"""
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import phase7_data  # noqa: E402
import skill  # noqa: E402
import text_tables  # noqa: E402
import tim  # noqa: E402

sys.path.append(str(Path(skill.SCRIPTS)))
import pool  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
EMU = str(Path(skill.SCRIPTS) / "emu.py")
SHEET = str(Path(skill.SCRIPTS) / "sheet.py")
EN_ROM = "build/falcata_en.cue"
JP_ROM = "rom/Falcata - Astran Pardma no Monshou (Japan).cue"
NON_DRAWTEXT = {"music_titles", "save_title"}
ADVISOR_CROP = "144,10,168,64"


def sha1_file(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()[:12]


def make_sheet(pngs, out_png, cols=2, div=1, crop=None, zoom=1):
    """Build one contact sheet from an ordered list of PNG paths."""
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = PY + [SHEET] + [str(p) for p in pngs] + ["--cols", str(cols), "--out", str(out_png)]
    if crop:
        cmd += ["--crop", crop]
    if zoom and zoom != 1:
        cmd += ["--zoom", str(zoom)]
    else:
        cmd += ["--div", str(div)]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"sheet.py failed ({out_png.name}): {r.stderr or r.stdout}")


def chunked_sheets(pngs, out_prefix, per_sheet=4, cols=2, div=1, crop=None, zoom=1):
    """Split pngs into chunks of per_sheet and write <out_prefix>.png (or _01.png..)."""
    pngs = list(pngs)
    if not pngs:
        return []
    written = []
    if len(pngs) <= per_sheet:
        p = Path(f"{out_prefix}.png")
        make_sheet(pngs, p, cols=min(cols, len(pngs)), div=div, crop=crop, zoom=zoom)
        written.append(p)
    else:
        for i in range(0, len(pngs), per_sheet):
            part = pngs[i : i + per_sheet]
            idx = i // per_sheet + 1
            p = Path(f"{out_prefix}_{idx:02d}.png")
            make_sheet(part, p, cols=min(cols, len(part)), div=div, crop=crop, zoom=zoom)
            written.append(p)
    return written


def read_scenes_tsv():
    out = []
    for line in (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        cols = s.split("\t")
        name = cols[0]
        frames = int(cols[2]) if len(cols) > 2 else 4200
        out.append((name, frames))
    return out


def run_scenes(rom, out_dir, cover_dir, jp=False, workers=4, filt=None, force=False):
    scenes = read_scenes_tsv()
    if filt:
        scenes = [(n, f) for n, f in scenes if n in filt]
    if not scenes:
        return
    run_base = (out_dir / "_run") if jp else cover_dir
    run_base.mkdir(parents=True, exist_ok=True)
    (out_dir / "scenes").mkdir(parents=True, exist_ok=True)
    rom_tag = sha1_file(ROOT / (JP_ROM if jp else "build/falcata_en.bin"))
    warp_tag = sha1_file(ROOT / "tools/debug/warp.lua")

    def run_one(name):
        frames = dict(scenes)[name]
        rdir = run_base / f"scene_{name}"
        rdir.mkdir(parents=True, exist_ok=True)
        cmd = PY + [
            EMU, rom, "--out", str(rdir),
            "--script", "tools/debug/warp.lua",
            "--var", f"SCENE='{name}'",
            "--frames", str(frames),
            "--smoke",
        ]
        if not jp:
            cmd += ["--debugger", "--script", "tools/debug/cover_hook.lua"]
        if jp and name == "music_list":
            cmd += ["--state-out", str(rdir / "music_list.sstate")]
        code = pool.run_cmd(cmd, rdir / "pool.log", timeout=180)
        if code == 0 and (rdir / "final.png").is_file():
            shutil.copy2(rdir / "final.png", out_dir / "scenes" / f"{name}.png")
            return 0
        return code or 1

    res = pool.run_pool(
        [n for n, _ in scenes],
        run_one,
        workers=workers,
        key=None if force else (lambda n: f"{rom_tag}:{warp_tag}:{n}"),
        marker=None if force else (lambda n: run_base / f"scene_{n}" / ".done"),
    )
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    print(f"scenes ({'JP' if jp else 'EN'}): {len(scenes) - len(bad)}/{len(scenes)} ok" + (f" FAIL: {bad}" if bad else ""))
    if bad:
        sys.exit(1)


def run_movies(rom, out_dir, cover_dir, jp=False, workers=4, filt=None, force=False):
    entries = json.loads((ROOT / "script/movies.json").read_text(encoding="utf-8"))["entries"]
    by_mov = {}
    for e in entries:
        by_mov.setdefault(e["movie"], []).append(e)
    movies = [m for m in phase7_data.MOVIE_ORDER if m in by_mov]
    if filt:
        movies = [m for m in movies if m in filt]
    if not movies:
        return
    run_base = (out_dir / "_run") if jp else cover_dir
    run_base.mkdir(parents=True, exist_ok=True)
    (out_dir / "movies").mkdir(parents=True, exist_ok=True)
    rom_tag = sha1_file(ROOT / (JP_ROM if jp else "build/falcata_en.bin"))
    lua_tag = sha1_file(ROOT / "tools/debug/movie_tour.lua")

    orig_exe = (ROOT / "work/disc/tree/PSX.EXE").read_bytes()

    def run_one(mname):
        midx = phase7_data.MOVIE_ORDER.index(mname)
        max_tbl = struct.unpack_from("<I", orig_exe, 0x800EC06C - 0x8000F800 + midx * 0x44 + 40)[0]
        caps = by_mov[mname]
        spec_parts = []
        max_f = 0
        for e in caps:
            st, en = e["start"], min(e["end"], max_tbl - 2)
            mid = min((st + en) // 2, st + 12)
            mid = max(st + 2, min(en - 2, mid)) if en - st >= 6 else st + 1
            spec_parts.append(f"{e['id']}={mid}")
            max_f = max(max_f, mid)
        spec = ",".join(spec_parts)
        # 4 emu frames per STR frame + 1500 boot margin
        emu_frames = max(2200, max_f * 5 + 1800)
        rdir = run_base / f"movie_{mname}"
        if rdir.exists():
            for old in rdir.glob("*.png"):
                old.unlink()
        rdir.mkdir(parents=True, exist_ok=True)
        cmd = PY + [
            EMU, rom, "--debugger", "--out", str(rdir),
            "--script", "tools/debug/movie_tour.lua",
            "--var", f"MOV_IDX={midx}",
            "--var", f"SHOT_SPEC='{spec}'",
            "--frames", str(emu_frames),
        ]
        code = pool.run_cmd(cmd, rdir / "pool.log", timeout=240)
        if code != 0:
            return code
        shots = sorted(p for p in rdir.glob("*.png") if p.name != "final.png")
        if len(shots) != len(caps):
            print(f"movie {mname}: expected {len(caps)} shots, got {len(shots)}", file=sys.stderr)
            return 1
        chunked_sheets(shots, out_dir / "movies" / mname, per_sheet=2, cols=1, div=1)
        return 0

    res = pool.run_pool(
        movies,
        run_one,
        workers=workers,
        key=None if force else (lambda m: f"{rom_tag}:{lua_tag}:{m}"),
        marker=None if force else (lambda m: run_base / f"movie_{m}" / ".done"),
        cost=lambda m: max(e["end"] for e in by_mov[m]),
    )
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    print(f"movies ({'JP' if jp else 'EN'}): {len(movies) - len(bad)}/{len(movies)} ok" + (f" FAIL: {bad}" if bad else ""))
    if bad:
        sys.exit(1)


def run_music(rom, out_dir, cover_dir, jp=False, force=False):
    run_base = (out_dir / "_run") if jp else cover_dir
    rdir = run_base / "music_all"
    state = (out_dir / "_run/scene_music_list/music_list.sstate") if jp else (ROOT / "work/states/music_list.sstate")
    if not state.is_file():
        print(f"music ({'JP' if jp else 'EN'}): missing {state} (run scenes first)", file=sys.stderr)
        sys.exit(1)
    rom_tag = sha1_file(ROOT / (JP_ROM if jp else "build/falcata_en.bin"))
    mfile = rdir / ".done"
    if not force and pool.current(mfile, rom_tag):
        print(f"music ({'JP' if jp else 'EN'}): skipped")
        return
    if rdir.exists():
        for old in rdir.glob("track_*.png"):
            old.unlink()
    rdir.mkdir(parents=True, exist_ok=True)
    cmd = PY + [
        EMU, rom, "--debugger", "--out", str(rdir),
        "--state-in", str(state),
        "--script", "tools/debug/music_tour.lua",
        "--frames", "300",
    ]
    code = pool.run_cmd(cmd, rdir / "pool.log", timeout=120)
    shots = sorted(rdir.glob("track_*.png"))
    if code != 0 or len(shots) != 28:
        print(f"music ({'JP' if jp else 'EN'}): FAIL code={code} shots={len(shots)}", file=sys.stderr)
        sys.exit(1)
    chunked_sheets(shots, out_dir / "music" / "tracks", per_sheet=2, cols=1, div=1)
    pool.mark(mfile, rom_tag)
    print(f"music ({'JP' if jp else 'EN'}): 28 tracks ok")


def run_notices(rom, out_dir, cover_dir, force=False):
    rdir = cover_dir / "notices_all"
    state = ROOT / "work/states/banquet.sstate"
    rom_tag = sha1_file(ROOT / "build/falcata_en.bin")
    mfile = rdir / ".done"
    if not force and pool.current(mfile, rom_tag):
        print("notices: skipped")
        return
    if rdir.exists():
        for old in rdir.glob("*.png"):
            old.unlink()
    rdir.mkdir(parents=True, exist_ok=True)
    cmd = PY + [
        EMU, rom, "--debugger", "--out", str(rdir),
        "--state-in", str(state),
        "--script", "tools/debug/notice_tour.lua",
        "--frames", "260",
    ]
    code = pool.run_cmd(cmd, rdir / "pool.log", timeout=120)
    shots = sorted(p for p in rdir.glob("*.png") if p.name != "final.png")
    if code != 0 or len(shots) != 23:
        print(f"notices: FAIL code={code} shots={len(shots)}", file=sys.stderr)
        sys.exit(1)
    chunked_sheets(shots, out_dir / "notices" / "notice", per_sheet=4, cols=2, div=1)
    pool.mark(mfile, rom_tag)
    print("notices: 23 notices ok")


def run_mc(rom, out_dir, cover_dir, workers=4, force=False):
    # Authentic in-game (i1, i2, i3) MC dialog combos covering all 13 mc_err_* strings
    combos = [
        ("mc0", 0, 0, -1),  # The Memory Card is damaged. / Cannot save.
        ("mc1", 1, 1, -1),  # Please insert a Memory Card. / Cannot load.
        ("mc2", 2, 3, 1),   # This is a new Memory Card. / OK to format the card? / Yes / No
        ("mc3", 3, 0, 0),   # The Memory Card is full. / Cannot save. / Memory Card blocks: 4
        ("mc4", 4, 1, -1),  # There is no save file. / Cannot load.
        ("mc5", 5, 2, 1),   # A save file exists. / OK to overwrite? / Yes / No
        ("mc6", 6, -1, -1), # Loading...
    ]
    state = ROOT / "work/states/title.sstate"
    rom_tag = sha1_file(ROOT / "build/falcata_en.bin")

    def run_one(tag):
        _, i1, i2, i3 = next(c for c in combos if c[0] == tag)
        rdir = cover_dir / f"mc_{tag}"
        rdir.mkdir(parents=True, exist_ok=True)
        cmd = PY + [
            EMU, rom, "--debugger", "--out", str(rdir),
            "--state-in", str(state),
            "--script", "tools/debug/mc_tour.lua",
            "--var", f"MC_TAG='{tag}'",
            "--var", f"MC_I1={i1}",
            "--var", f"MC_I2={i2}",
            "--var", f"MC_I3={i3}",
            "--frames", "360",
        ]
        return pool.run_cmd(cmd, rdir / "pool.log", timeout=120)

    res = pool.run_pool(
        [c[0] for c in combos],
        run_one,
        workers=workers,
        key=None if force else (lambda t: f"{rom_tag}:{t}"),
        marker=None if force else (lambda t: cover_dir / f"mc_{t}" / ".done"),
    )
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    if bad:
        print(f"mc: FAIL {bad}", file=sys.stderr)
        sys.exit(1)
    shots = []
    for tag, _, _, _ in combos:
        rdir = cover_dir / f"mc_{tag}"
        shots.extend(sorted(p for p in rdir.glob(f"{tag}*.png")))
    if len(shots) < 9:
        print(f"mc: expected 9 shots, got {len(shots)}", file=sys.stderr)
        sys.exit(1)
    chunked_sheets(shots, out_dir / "mc" / "mc_dialogs", per_sheet=4, cols=2, div=1)
    print(f"mc: {len(shots)} shots ok")


def run_mess(rom, out_dir, cover_dir, jp=False, workers=4, filt=None, force=False):
    mdoc = json.loads((ROOT / "script/story_messages.json").read_text(encoding="utf-8"))
    events = sorted({(int(e["tim"][4]) - 1, int(e["tim"][9:11]) - 1) for e in mdoc["entries"] if e["tim"].startswith("MESS") and e["tim"][4] in "12345"})
    # Only valid 0..9 events (ME101..ME508; skip unused ME509/ME510 if present)
    events = [(ch, ev) for ch, ev in events if 0 <= ev <= 9 and not (ch == 4 and ev >= 8)]
    names = [f"ME{ch+1}{ev+1:02d}" for ch, ev in events]
    by_name = {f"ME{ch+1}{ev+1:02d}": (ch, ev) for ch, ev in events}
    want_me001 = filt is None or "ME001" in filt
    if filt:
        names = [n for n in names if n in filt]
    if not names and not want_me001:
        return
    run_base = (out_dir / "_run") if jp else cover_dir
    run_base.mkdir(parents=True, exist_ok=True)
    (out_dir / "mess").mkdir(parents=True, exist_ok=True)
    if want_me001:
        me001_tim = ROOT / ("work/disc/tree/MESS0/ME001.TIM" if jp else "work/build/mess/MESS0_ME001.TIM")
        if me001_tim.is_file():
            tim.load(str(me001_tim)).image(0, transparent=(12, 20, 96)).convert("RGB").save(out_dir / "mess" / "ME001.png")
    if not names:
        print(f"mess ({'JP' if jp else 'EN'}): ME001 ok")
        return
    rom_tag = sha1_file(ROOT / (JP_ROM if jp else "build/falcata_en.bin"))
    lua_tag = sha1_file(ROOT / "tools/debug/mess_tour.lua")

    def run_one(name):
        ch, ev = by_name[name]
        rdir = run_base / f"mess_{name}"
        if rdir.exists():
            for old in rdir.glob("ME*.png"):
                old.unlink()
        rdir.mkdir(parents=True, exist_ok=True)
        cmd = PY + [
            EMU, rom, "--debugger", "--out", str(rdir),
            "--script", "tools/debug/mess_tour.lua",
            "--var", f"MESS_CH={ch}",
            "--var", f"MESS_EV={ev}",
            "--frames", "4600",
        ]
        code = pool.run_cmd(cmd, rdir / "pool.log", timeout=180)
        if code != 0:
            return code
        shots = sorted(rdir.glob(f"{name}_p*.png"))
        if not shots:
            print(f"mess {name}: 0 page shots", file=sys.stderr)
            return 1
        # Dialogue text-box crops (portrait + story box, 1-col x 2 -> vqa.py pairs EN|JP & zooms 2x)
        chunked_sheets(shots, out_dir / "mess" / name, per_sheet=2, cols=1, crop="16,80,288,144", zoom=1)
        return 0

    res = pool.run_pool(
        names,
        run_one,
        workers=workers,
        key=None if force else (lambda n: f"{rom_tag}:{lua_tag}:{n}"),
        marker=None if force else (lambda n: run_base / f"mess_{n}" / ".done"),
    )
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    print(f"mess ({'JP' if jp else 'EN'}): {len(names) - len(bad)}/{len(names)} ok" + (f" FAIL: {bad}" if bad else ""))
    if bad:
        sys.exit(1)


def run_sv(rom, out_dir, cover_dir, workers=4, filt=None, force=False):
    """Run string_viewer.lua over ALL DrawText EXE tables + 7 extra Phase 7 sentences."""
    state = ROOT / "work/states/ch1_cmd.sstate"
    by_name = {r["name"]: r for r in text_tables.rows()}
    def rng(tname, lo=0, hi=None):
        cnt = by_name[tname]["count"]
        return (tname, lo, (cnt - 1) if hi is None else min(hi, cnt - 1))

    # Build groups of ~70-100 strings each for fast parallel execution (100% of DrawText tables)
    groups = [
        ("names_chars_a", [rng("char_names", 0, 80)]),
        ("names_chars_b", [rng("char_names", 81, 161)]),
        ("names_chars_c", [rng("char_names", 162)]),
        ("names_forces", [rng("force_names")]),
        ("names_misc_ui", [
            rng("class_names"), rng("type_names"), rng("item_names"),
            rng("member_label"), rng("help_cancel_a"), rng("help_ok_a"),
            rng("help_ok_b"), rng("help_refuse"), rng("setup_classes"),
            rng("setup_buttons"), rng("setup_players"), rng("money_labels"),
            rng("name_entry"), rng("personality"),
        ]),
        ("map_advice_story", [rng("advice"), rng("story_lines")]),
        ("map_events_search", [
            rng("event_items"), rng("event_notes"), rng("item_gain"),
            rng("item_loss"), rng("search_talk"),
        ]),
        ("map_oldman_info", [
            rng("oldman_tips"), rng("informant"), rng("informant_deals"),
        ]),
        ("diplomacy_a", [
            rng("deal_mood"), rng("invite_mood"), rng("farewell"),
            rng("leader_offer"), rng("ally_mood"), rng("ally_talk"),
        ]),
        ("diplomacy_b", [
            rng("ally_answer"), rng("recruit_offer"), rng("captive"),
            rng("captive_mood"), rng("invite_talk"), rng("trade_talk"),
            rng("trick_talk"), rng("trick_mood"), rng("steal_mood"),
            rng("move_mood"),
        ]),
        ("battle_a", [
            rng("attack_mood"), rng("defend_mood"),
            rng("duel_mood"), rng("duel_talk"),
        ]),
        ("battle_b", [
            rng("tactic_full"), rng("tactic_charge"), rng("tactic_counter"),
            rng("tactic_rest"), rng("tactic_retreat"), rng("tactic_reinf"),
            rng("tactic_morale_dn"), rng("tactic_morale_up"),
            rng("battle_talk"), rng("battle_timeout"),
        ]),
        ("p7_sentences_extra", None),  # 7 extra Phase 7 sentences (fallen, raid_*, trade/spend/recruit_ask)
    ]
    if filt:
        groups = [(g, spec) for g, spec in groups if g in filt]
    if not groups:
        return
    # Parse build/strings.tsv for extra Phase 7 sentences
    str_addr = {}
    for line in (ROOT / "build/strings.tsv").read_text(encoding="utf-8").splitlines():
        if "\t" in line:
            sid, addr = line.split("\t", 1)
            str_addr[sid] = int(addr, 16)
    extra_sids = ["fallen", "raid_trapped", "raid_must", "raid_ask", "trade_ask", "spend_ask", "recruit_ask"]

    (out_dir / "sv").mkdir(parents=True, exist_ok=True)
    rom_tag = sha1_file(ROOT / "build/falcata_en.bin")

    def items_for(gname, spec):
        out = []
        if spec is None:
            for sid in extra_sids:
                out.append((sid, str_addr[sid], 16, 2))
            return out
        for tname, lo, hi in spec:
            r = by_name[tname]
            c, rows = (int(x) for x in r["grid"].split("x"))
            for idx in range(lo, hi + 1):
                out.append((f"{tname}:{idx}", r["addr"] + idx * r["stride"], c, rows))
        return out

    spec_map = dict(groups)

    def run_one(gname):
        items = items_for(gname, spec_map[gname])
        rdir = cover_dir / f"sv_{gname}"
        if rdir.exists():
            for old in rdir.glob("f*.png"):
                old.unlink()
        rdir.mkdir(parents=True, exist_ok=True)
        list_path = rdir / "list.tsv"
        list_path.write_text(
            "\n".join(f"{sid}\t{addr:08X}\t{c}\t{r}" for sid, addr, c, r in items) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        frames = 120 + len(items) * 5 + 60
        cmd = PY + [
            EMU, rom, "--debugger",
            "--out", str(rdir),
            "--state-in", str(state),
            "--script", "tools/debug/string_viewer.lua",
            "--var", f"STR_FILE='{list_path.resolve().as_posix()}'",
            "--frames", str(frames),
            "--smoke",
        ]
        code = pool.run_cmd(cmd, rdir / "pool.log", timeout=180)
        if code != 0:
            return code
        shots = sorted(p for p in rdir.glob("f*.png") if p.name != "final.png")
        if len(shots) != len(items):
            print(f"sv {gname}: expected {len(items)} shots, got {len(shots)}", file=sys.stderr)
            return 1
        chunked_sheets(shots, out_dir / "sv" / gname, per_sheet=15, cols=3, crop=ADVISOR_CROP, zoom=2)
        return 0

    res = pool.run_pool(
        [g for g, _ in groups],
        run_one,
        workers=workers,
        key=None if force else (lambda g: f"{rom_tag}:{g}"),
        marker=None if force else (lambda g: cover_dir / f"sv_{g}" / ".done"),
    )
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    print(f"sv: {len(groups) - len(bad)}/{len(groups)} ok" + (f" FAIL: {bad}" if bad else ""))
    if bad:
        sys.exit(1)


def run_flow(rom, out_dir, cover_dir, workers=4, force=False):
    """Run interactive flow checks: name_entry typing/Space/Del/dup/OK, suspend goodbye, battle tactics, party setup."""
    (out_dir / "flow").mkdir(parents=True, exist_ok=True)
    rom_tag = sha1_file(ROOT / "build/falcata_en.bin")

    # 1. Suspend / Goodbye (from map_system.sstate -> press circle on Suspend/Quit -> goodbye_0 & goodbye_1)
    # 2. Live name entry: type 'A B', Del, Undo, duplicate name 'Fwaru' (triggers name_entry_prompts_02), confirm 'Hero'
    # 3. Battle tactics cycling all 5 tactics + OK? Y/N
    # 4. Party setup cycling Party Change / Color Change / Confirm? Is everything OK? Yes / No
    flows = {
        "suspend_goodbye": {
            "state": "work/states/map_system.sstate",
            "route": "20 -;6 down;30 -;6 circle;40 -;6 circle;480 -",
            "shots": "10,60,115,550",
            "frames": 580,
        },
        "battle_tactics_flow": {
            "state": "work/states/battle_tactics.sstate",
            "route": "15 -;6 down;25 -;6 down;25 -;6 down;25 -;6 down;25 -;6 up;25 -;6 circle;40 -",
            "shots": "10,35,65,95,125,180",
            "frames": 200,
        },
        "party_setup_flow": {
            "state": "work/states/party_setup.sstate",
            "route": "15 -;6 down;25 -;6 circle;40 -;6 circle;40 -;6 down;25 -;6 circle;40 -;6 up;25 -;6 up;25 -;6 circle;50 -",
            "shots": "10,60,120,175,260",
            "frames": 290,
        },
        "name_entry_live": {
            "state": "work/states/name_entry.sstate",
            # Type 'F' (0,5), Space (11,2), 'A' (0,0), Del (11,6), then Cross->OK!
            "route": "15 -;6 right;15 -;6 circle;20 -;6 right;15 -;6 circle;20 -;6 up;15 -;6 right;15 -;6 right;15 -;6 circle;20 -;6 right;15 -;6 right;15 -;6 right;15 -;6 right;15 -;6 circle;20 -;6 cross;25 -;6 circle;60 -",
            "shots": "10,65,105,170,250,310,360",
            "frames": 380,
        },
        "name_entry_dup": {
            "state": "work/states/name_entry.sstate",
            # Cross jumps to OK (col 15), Left x5 lands on Del (col 7), Circle x8 clears "Shaclaw", Cross->Circle triggers "That name can't be used!!"
            "route": "15 -;6 cross;15 -;6 left;15 -;6 left;15 -;6 left;15 -;6 left;15 -;6 left;15 -;6 circle;15 -;6 circle;15 -;6 circle;15 -;6 circle;15 -;6 circle;15 -;6 circle;15 -;6 circle;15 -;6 circle;20 -;6 cross;20 -;6 circle;45 -",
            "shots": "10,160,315,390",
            "frames": 410,
        },
    }

    def run_one(fname):
        cfg = flows[fname]
        rdir = cover_dir / f"flow_{fname}"
        if rdir.exists():
            for old in rdir.glob("f*.png"):
                old.unlink()
        rdir.mkdir(parents=True, exist_ok=True)
        cmd = PY + [
            EMU, rom, "--debugger",
            "--out", str(rdir),
            "--state-in", cfg["state"],
            "--script", "tools/debug/cover_hook.lua",
            "--route-str", cfg["route"],
            "--shots", cfg["shots"],
            "--frames", str(cfg["frames"]),
        ]
        code = pool.run_cmd(cmd, rdir / "pool.log", timeout=120)
        if code != 0:
            return code
        shots = sorted(p for p in rdir.glob("f*.png") if p.name != "final.png")
        if not shots:
            return 1
        chunked_sheets(shots, out_dir / "flow" / fname, per_sheet=4, cols=2, div=1)
        return 0

    res = pool.run_pool(
        list(flows),
        run_one,
        workers=workers,
        key=None if force else (lambda f: f"{rom_tag}:{f}"),
        marker=None if force else (lambda f: cover_dir / f"flow_{f}" / ".done"),
    )
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    print(f"flow: {len(flows) - len(bad)}/{len(flows)} ok" + (f" FAIL: {bad}" if bad else ""))
    if bad:
        sys.exit(1)


def run_stress(rom, out_dir, cover_dir, workers=4, force=False):
    """Boot English stress saves cold with --sav and tour menus + zoomed name/number crops."""
    saves = [
        ("stress_low", ROOT / "work/saves/stress_low.mcd"),
        ("stress_max", ROOT / "work/saves/stress_max.mcd"),
        ("stress_wide", ROOT / "work/saves/stress_wide.mcd"),
    ]
    missing = [str(p) for _, p in saves if not p.is_file()]
    if missing:
        print(f"stress: missing saves {missing} (run tools/debug/make_stress_saves.py first)", file=sys.stderr)
        sys.exit(1)
    (out_dir / "stress").mkdir(parents=True, exist_ok=True)
    rom_tag = sha1_file(ROOT / "build/falcata_en.bin")

    # Route: skip intro -> Title Continue -> Load card -> Ch map -> open Party -> Status (cycle members) -> Treasure -> Banquet
    def run_one(sname):
        sav = dict(saves)[sname]
        rdir = cover_dir / f"stress_{sname}"
        if rdir.exists():
            for old in rdir.glob("*.png"):
                old.unlink()
        rdir.mkdir(parents=True, exist_ok=True)
        cmd = PY + [
            EMU, rom, "--debugger",
            "--out", str(rdir),
            "--sav", str(sav),
            "--script", "tools/debug/stress_tour.lua",
            "--script", "tools/debug/cover_hook.lua",
            "--frames", "6200",
        ]
        code = pool.run_cmd(cmd, rdir / "pool.log", timeout=180)
        if code != 0:
            return code
        shots = sorted(p for p in rdir.glob("*.png") if p.name != "final.png")
        if len(shots) < 4:
            print(f"stress {sname}: only {len(shots)} shots", file=sys.stderr)
            return 1
        chunked_sheets(shots, out_dir / "stress" / sname, per_sheet=4, cols=2, div=1)
        # Zoomed 2x crops of status & treasure panels (names + numbers)
        status_shots = [p for p in shots if "status" in p.name]
        if status_shots:
            chunked_sheets(status_shots, out_dir / "stress" / f"{sname}_status_zoom", per_sheet=2, cols=2, crop="16,40,288,184", zoom=2)
        treasure_shots = [p for p in shots if "treasure" in p.name or "banquet" in p.name]
        if treasure_shots:
            chunked_sheets(treasure_shots, out_dir / "stress" / f"{sname}_menu_zoom", per_sheet=2, cols=2, crop="16,40,288,184", zoom=2)
        return 0

    res = pool.run_pool(
        [s for s, _ in saves],
        run_one,
        workers=workers,
        key=None if force else (lambda s: f"{rom_tag}:{sha1_file(dict(saves)[s])}:{s}"),
        marker=None if force else (lambda s: cover_dir / f"stress_{s}" / ".done"),
    )
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    print(f"stress: {len(saves) - len(bad)}/{len(saves)} ok" + (f" FAIL: {bad}" if bad else ""))
    if bad:
        sys.exit(1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jp", action="store_true", help="run JP reference tour on rom/ into work/qa/tour_jp")
    ap.add_argument("--rom", help="override ROM .cue path")
    ap.add_argument("--out", help="override output tour dir")
    ap.add_argument("--only", nargs="+", choices=["scenes", "movies", "music", "notices", "mc", "mess", "flow", "stress", "sv"])
    ap.add_argument("--filter", help="comma-separated item names within --only group")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--force", action="store_true", help="ignore pool skip markers")
    a = ap.parse_args(argv)

    rom = a.rom or (JP_ROM if a.jp else EN_ROM)
    out_dir = Path(a.out) if a.out else (ROOT / ("work/qa/tour_jp" if a.jp else "work/qa/tour"))
    cover_dir = ROOT / "work/qa/cover"
    out_dir.mkdir(parents=True, exist_ok=True)
    if not a.jp:
        cover_dir.mkdir(parents=True, exist_ok=True)
        if (ROOT / "build/strings.tsv").is_file():
            shutil.copy2(ROOT / "build/strings.tsv", cover_dir / "strings.tsv")

    filt = set(a.filter.split(",")) if a.filter else None
    groups = a.only or (["scenes", "movies", "music", "mess"] if a.jp else
                        ["scenes", "movies", "music", "notices", "mc", "mess", "flow", "stress", "sv"])

    for g in groups:
        if g == "scenes":
            run_scenes(rom, out_dir, cover_dir, jp=a.jp, workers=a.jobs, filt=filt, force=a.force)
        elif g == "movies":
            run_movies(rom, out_dir, cover_dir, jp=a.jp, workers=a.jobs, filt=filt, force=a.force)
        elif g == "music":
            run_music(rom, out_dir, cover_dir, jp=a.jp, force=a.force)
        elif g == "notices":
            run_notices(rom, out_dir, cover_dir, force=a.force)
        elif g == "mc":
            run_mc(rom, out_dir, cover_dir, workers=a.jobs, force=a.force)
        elif g == "mess":
            run_mess(rom, out_dir, cover_dir, jp=a.jp, workers=a.jobs, filt=filt, force=a.force)
        elif g == "flow":
            run_flow(rom, out_dir, cover_dir, workers=a.jobs, force=a.force)
        elif g == "stress":
            run_stress(rom, out_dir, cover_dir, workers=a.jobs, force=a.force)
        elif g == "sv":
            run_sv(rom, out_dir, cover_dir, workers=a.jobs, filt=filt, force=a.force)
    print(f"tour done -> {out_dir}")


if __name__ == "__main__":
    main()
