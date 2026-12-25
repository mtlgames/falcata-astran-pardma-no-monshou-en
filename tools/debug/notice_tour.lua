-- Tour all 23 notices (notice_00..22) inside Falcata's real notice box on banquet.sstate.
-- Logs TEXT <addr> for textcover.py and shoots each notice.

local mem = PCSX.getMemPtr()
local function r32(a)
  return mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
       + mem[(a + 2) % 0x200000] * 65536 + mem[(a + 3) % 0x200000] * 16777216
end
local function w16(a, v)
  if v < 0 then v = v + 65536 end
  mem[a % 0x200000] = v % 256
  mem[(a + 1) % 0x200000] = math.floor(v / 256) % 256
end

-- Notice cases: 0..8 -> notice_00..08, 10..23 -> notice_09..22 (case 9 is blank)
local cases = {}
for i = 0, 8 do cases[#cases + 1] = { c = i, id = string.format("notice_%02d", i) } end
for i = 10, 23 do cases[#cases + 1] = { c = i, id = string.format("notice_%02d", i - 1) } end

local idx = 1
local step = 0
local seen = {}
local hook_fired = false

L.on_exec(0x8002E97C, function()
  if idx > #cases then return end
  hook_fired = true
  local regs = PCSX.getRegisters()
  local a0 = regs.GPR.n.a0 % 2^32
  w16(a0 + 2, cases[idx].c)
end)

L.on_exec(0x800158C4, function()
  local regs = PCSX.getRegisters()
  local desc = regs.GPR.n.a0 % 2^32
  local ptr = r32(desc + 8)
  if ptr >= 0x80010000 and ptr < 0x80200000 and not seen[ptr] then
    seen[ptr] = true
    L.log(string.format("TEXT %08X", ptr))
  end
end)

L.on_frame(function(n)
  if not hook_fired then return end
  step = step + 1
  if step == 5 then
    local it = cases[idx]
    local fn = string.format("%02d_%s.png", idx, it.id)
    L.shot(fn)
    L.log(string.format("NOTICE_SHOT %s case=%d file=%s", it.id, it.c, fn))
    idx = idx + 1
    step = 0
    if idx > #cases then
      L.log("NOTICE_DONE " .. #cases)
      L.stop()
    end
  end
end)
