"""Create a clean English Turn 1 base save (work/saves/base_ch1_en.mcd) and 3 English stress saves.

    python -X utf8 tools/debug/make_stress_saves.py

Cold-boots build/falcata_en.cue on an empty memory card, starts New Game with Save ON (formatting &
saving Turn 1 with genuine English character/force names), then builds stress_low/max/wide.mcd
with tools/debug/save.py --ascii.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "tools/debug"))
import save as save_mod  # noqa: E402
import skill  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
EMU = str(Path(skill.SCRIPTS) / "emu.py")

MAKE_SAVE_LUA = """
local mem = PCSX.getMemPtr()
local function r16(a) local v=mem[a%0x200000]+mem[(a+1)%0x200000]*256; return v>=32768 and v-65536 or v end
local function r32(a) return mem[a%0x200000]+mem[(a+1)%0x200000]*256+mem[(a+2)%0x200000]*65536+mem[(a+3)%0x200000]*16777216 end
local function w8(a, v) mem[a%0x200000] = v % 256 end

local phase, t0 = 0, 0
L.on_frame(function(n)
  local bgm = r32(0x8010CDF0)
  if phase == 0 then
    if bgm == 0xFFFFFFFF then
      w8(0x8010D160, 1)
      if n > 540 and n % 18 == 0 and L.route_done() then L.press("circle", 4) end
    elseif bgm == 9 then
      phase = 1; t0 = n
    end
  elseif phase == 1 then
    if n == t0 + 160 then
      -- New Game -> Save ON (default!) -> 1P -> Stereo -> Party Setup
      L.press("down", 6); L.press("-", 30)
      L.press("circle", 6); L.press("-", 60)   -- New Game
      L.press("circle", 6); L.press("-", 60)   -- Save: On
      L.press("circle", 6); L.press("-", 60)   -- 1 Player
      L.press("circle", 6); L.press("-", 200)  -- Stereo -> Party Setup
      L.press("circle", 6); L.press("-", 60)   -- Party Setup OK
      L.press("circle", 6); L.press("-", 60)   -- Confirm Yes -> writes save!
      phase = 2; t0 = n
    end
  elseif phase == 2 then
    w8(0x8010D160, 1)
    if bgm ~= 9 and bgm ~= 0xFFFFFFFF and n > t0 + 400 then
      phase = 3; t0 = n
      L.log("IN_MAP frame " .. n)
    elseif L.route_done() and n > t0 + 500 and n % 45 == 0 then
      L.press("circle", 6)
    end
  elseif phase == 3 then
    if r16(0x8012F4C4) == 0 then
      if n % 22 == 0 and L.route_done() then L.press("circle", 4) end
    elseif r16(0x8012EEDC) == 3 then
      L.log("SAVED_AND_READY frame " .. n)
      L.shot("ready.png")
      L.stop()
    elseif n % 30 == 0 and L.route_done() then
      L.press("circle", 4)
    end
  end
end)
"""


def make_base_en(force=False):
    dst = ROOT / "work/saves/base_ch1_en.mcd"
    if dst.is_file() and not force:
        return dst
    out = ROOT / "work/qa/mk_en_save"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    lua_path = out / "make_save.lua"
    lua_path.write_text(MAKE_SAVE_LUA, encoding="utf-8", newline="\n")
    # Use a valid formatted empty PS1 memory card (tools/pcsx/memcard2.mcd) so New Game + Save ON writes fresh English save
    blank = ROOT / "tools/pcsx/memcard2.mcd"
    cmd = PY + [
        EMU, "build/falcata_en.cue",
        "--out", str(out),
        "--sav", str(blank),
        "--script", str(lua_path),
        "--frames", "6500",
    ]
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode:
        sys.exit(f"make_en_save emu failed: {r.returncode}")
    mcd = out / "memcard1.mcd"
    data = mcd.read_bytes()
    blocks = save_mod.find_save_blocks(data)
    payload = save_mod.read_payload(data, blocks)
    # Confirm English ASCII force 0 name ("Shaclaw") and char 0 name ("Fwaru")
    f0 = payload[save_mod.FORCES_OFF : save_mod.FORCES_OFF + 16].split(b"\x00")[0].decode("ascii", "replace")
    c0 = payload[save_mod.CHARS_OFF + 2 : save_mod.CHARS_OFF + 18].split(b"\x00")[0].decode("ascii", "replace")
    assert f0 == "Shaclaw" and c0 == "Hvar", f"unexpected names in English save: force0={f0!r}, char0={c0!r}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mcd, dst)
    print(f"created {dst} (force0={f0!r}, char0={c0!r}, blocks={blocks})")
    return dst


def build_stress_saves(base):
    py = PY + [str(ROOT / "tools/debug/save.py"), str(base), "--ascii"]
    cases = [
        (
            ROOT / "work/saves/stress_low.mcd",
            [
                "--chapter", "0", "--turn", "0", "--ruby", "0", "--silver", "0",
                "--char-hp", "0:1",
                "--char-name", "0:A", "--force-name", "0:A",
                "--items", "0",
            ],
        ),
        (
            ROOT / "work/saves/stress_max.mcd",
            [
                "--chapter", "2", "--turn", "20", "--ruby", "99", "--silver", "99",
                "--members", "0,50,43,93,181,29",
                "--max-stats",
                "--items", "8,12,10,14,6,4",
            ],
        ),
        (
            ROOT / "work/saves/stress_wide.mcd",
            [
                "--chapter", "1", "--turn", "15", "--ruby", "99", "--silver", "99",
                "--members", "0,50,43,93,48,49",
                "--max-stats",
                "--items", "8,12,10,14,6,4",
                "--char-name", "0:WWWWWWWW",
                "--char-name", "50:WWWWWWWWW",
                "--force-name", "0:WWWWWWWW",
            ],
        ),
    ]
    for out, flags in cases:
        r = subprocess.run(py + ["-o", str(out)] + flags, cwd=ROOT)
        if r.returncode:
            sys.exit(r.returncode)


def main():
    base = make_base_en(force="--force" in sys.argv[1:])
    build_stress_saves(base)


if __name__ == "__main__":
    main()
