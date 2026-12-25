-- Tour any story message event (MESS1..MESS5) in-emulator by overriding 800A6668/800A669C arguments.
-- Cold-boots through New Game into Chapter 1 opening story, overrides (ch, ev) to (MESS_CH, MESS_EV),
-- and shoots every page cleanly!
--
-- Usage:
--   emu.py build/falcata_en.cue --debugger --out work/qa/mess_1_0 \
--       --script tools/debug/mess_tour.lua --var "MESS_CH=0" --var "MESS_EV=0" --frames 4500

local mem = PCSX.getMemPtr()
local function r16(a)
  local v = mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
  return v >= 32768 and v - 65536 or v
end
local function r32(a)
  return mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
       + mem[(a + 2) % 0x200000] * 65536 + mem[(a + 3) % 0x200000] * 16777216
end
local function w8(a, v) mem[a % 0x200000] = v % 256 end

local ch = tonumber(MESS_CH or 0)
local ev = tonumber(MESS_EV or 0)
local active = false

-- Override story message init 800A6668(ch, ev)
L.on_exec(0x800A6668, function()
  local regs = PCSX.getRegisters()
  regs.GPR.n.a0 = ch
  regs.GPR.n.a1 = ev
  active = true
  L.log(string.format("MESS_INIT ch=%d ev=%d", ch, ev))
end)

-- Override story message TIM load 800A669C(ch, ev, is_bg): only when is_bg == 0
L.on_exec(0x800A669C, function()
  local regs = PCSX.getRegisters()
  if (regs.GPR.n.a2 % 65536) == 0 then
    regs.GPR.n.a0 = ch
    regs.GPR.n.a1 = ev
  end
end)

local phase, t0 = 0, 0
local last_page = -1
local page_wait = 0
local shots = 0

L.on_frame(function(n)
  if not active then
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
        L.press("down", 6); L.press("-", 30)
        L.press("circle", 6); L.press("-", 50)
        L.press("right", 6); L.press("-", 30)
        L.press("circle", 6); L.press("-", 50)
        L.press("circle", 6); L.press("-", 50)
        L.press("circle", 6); L.press("-", 180)
        L.press("circle", 6); L.press("-", 60)
        L.press("circle", 6); L.press("-", 60)
        phase = 2; t0 = n
      end
    elseif phase == 2 then
      w8(0x8010D160, 1)
      if L.route_done() and n % 22 == 0 then
        L.press("circle", 4)
      end
    end
    return
  end

  -- Story message active: 0x8012F4C4 == 0 while message is displayed; 0x800DDB9C+8 = current page (0..3)
  if r16(0x8012F4C4) ~= 0 then
    if shots > 0 then
      L.log(string.format("MESS_DONE ch=%d ev=%d pages=%d", ch, ev, shots))
      L.stop()
    end
    return
  end

  local pg = r16(0x800DDB9C + 8)
  if pg ~= last_page then
    last_page = pg
    page_wait = 0
  else
    page_wait = page_wait + 1
  end

  -- Wait 80 frames for text fade-in, shoot, then press circle to advance
  if page_wait == 80 then
    local fn = string.format("ME%d%02d_p%d.png", ch + 1, ev + 1, pg)
    L.shot(fn)
    shots = shots + 1
    L.log(string.format("MESS_SHOT %s", fn))
    L.press("circle", 6); L.press("-", 20)
  elseif page_wait > 140 and page_wait % 40 == 0 and L.route_done() then
    L.press("circle", 6); L.press("-", 20)
  end
end)
