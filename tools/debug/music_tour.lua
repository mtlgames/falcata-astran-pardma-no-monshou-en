-- Tour all 28 music titles on the Music List screen (0x80018218) and log TEXT <addr> for each.
-- Run from --state-in work/states/music_list.sstate with emu.py --debugger.

local mem = PCSX.getMemPtr()
local function w16(a, v)
  if v < 0 then v = v + 65536 end
  mem[a % 0x200000] = v % 256
  mem[(a + 1) % 0x200000] = math.floor(v / 256) % 256
end

local cur = 0
local step = 0
local seen = {}

-- At 0x80018CA0: lh $v0, 0x6D4($sp) reads the selected track index right before KanjiFntPrint.
L.on_exec(0x80018CA0, function()
  if cur >= 28 then return end
  local regs = PCSX.getRegisters()
  local sp = regs.GPR.n.sp % 2^32
  w16(sp + 0x6D4, cur)
end)

L.on_exec(0x80018CB4, function()
  local regs = PCSX.getRegisters()
  local idx = regs.GPR.n.v0 % 65536
  if idx < 28 and not seen[idx] then
    seen[idx] = true
    L.log(string.format("TEXT %08X", 0x800100A8 + idx * 0x28))
  end
end)

L.on_frame(function(n)
  if n < 10 then return end
  step = step + 1
  if step == 6 then
    local fn = string.format("track_%02d.png", cur)
    L.shot(fn)
    L.log(string.format("MUSIC_SHOT %02d %s", cur, fn))
    cur = cur + 1
    step = 0
    if cur >= 28 then
      L.log("MUSIC_DONE 28")
      L.stop()
    end
  end
end)
