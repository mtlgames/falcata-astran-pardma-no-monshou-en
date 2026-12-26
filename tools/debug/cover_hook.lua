-- Reusable text-coverage hook for Falcata (PS1): logs TEXT <hex_addr> once per distinct string drawn.
-- Works with emu.py --debugger alongside any route or Lua tour script.
-- Covers:
--   1. DrawTextString (0x800158C4): EXE tables, Phase 7 SentencesData, name_entry_prompts, movie captions.
--   2. KanjiFntPrint in music_list (0x80018CB4): music_titles[0..27] @ 0x800100A8 (stride 0x28).

local mem = PCSX.getMemPtr()
local function r16(a)
  local v = mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
  return v >= 32768 and v - 65536 or v
end
local function r32(a)
  return mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
       + mem[(a + 2) % 0x200000] * 65536 + mem[(a + 3) % 0x200000] * 16777216
end

local seen = {}
local function mark(addr)
  if addr < 0x80010000 or addr >= 0x80200000 then return end
  if not seen[addr] then
    seen[addr] = true
    L.log(string.format("TEXT %08X", addr))
  elseif L.text then  -- humanqa.py only: a repeat read, so reports name lines shown again
    L.text(addr)
  end
end

L.on_exec(0x800158C4, function()
  local regs = PCSX.getRegisters()
  local desc = regs.GPR.n.a0 % 2^32
  mark(r32(desc + 8))
end)

L.on_exec(0x80018CB4, function()
  local regs = PCSX.getRegisters()
  local idx = regs.GPR.n.v0 % 65536
  if idx < 28 then
    mark(0x800100A8 + idx * 0x28)
  end
end)
