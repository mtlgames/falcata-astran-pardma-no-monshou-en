-- String viewer for Falcata (PS1): shows any EXE string (or list of strings) in the game's own speech box.
-- Requires emu.py --debugger (PCSX-Redux QA fork runs exec hooks under dynarec at near full speed).
--
-- Usage:
--   emu.py build/falcata_en.cue --debugger --out work/qa/sv --script tools/debug/string_viewer.lua \
--       --var "STR_FILE='work/qa/sv/list.tsv'" [--state-in work/states/ch1_cmd.sstate] --frames 4000
--
-- STR_FILE lines (TSV): id<TAB>hex_addr<TAB>cols<TAB>rows
-- Or pass a single string: --var "STR_ADDR=0x800EFDBC" --var "STR_COLS=10" --var "STR_ROWS=3" --var "STR_ID='story_lines:0'"
-- Logs "TEXT <hex_addr>" (for textcover.py) and "VIEW <id> <hex_addr> <shot>" per shown string.

local mem = PCSX.getMemPtr()
local function r16(a) local v = mem[a%0x200000]+mem[(a+1)%0x200000]*256; return v>=32768 and v-65536 or v end
local function r32(a) return mem[a%0x200000]+mem[(a+1)%0x200000]*256+mem[(a+2)%0x200000]*65536+mem[(a+3)%0x200000]*16777216 end
local function w8(a, v) mem[a%0x200000] = v end
local function w16(a, v) if v<0 then v=v+65536 end; mem[a%0x200000]=v%256; mem[(a+1)%0x200000]=math.floor(v/256)%256 end
local function w32(a, v) w16(a, v%65536); w16(a+2, math.floor(v/65536)%65536) end

local items = {}
if STR_FILE then
  local p = (STR_FILE:match("^%a:") or STR_FILE:match("^/")) and STR_FILE or (ROOT .. STR_FILE)
  for line in io.lines(p) do
    if line ~= "" and not line:match("^#") then
      local id, addr, cols, rows = line:match("^([^\t]+)\t([^\t]+)\t(%d+)\t(%d+)")
      if id then
        items[#items + 1] = { id = id, addr = tonumber(addr, 16), cols = tonumber(cols), rows = tonumber(rows) }
      end
    end
  end
elseif STR_ADDR then
  items[1] = { id = STR_ID or string.format("%08X", STR_ADDR), addr = STR_ADDR, cols = STR_COLS or 10, rows = STR_ROWS or 3 }
else
  error("string_viewer.lua: pass STR_FILE or STR_ADDR")
end
if #items == 0 then error("string_viewer.lua: empty string list") end

local active = false
local idx = 1
local step = 0
local target_slot = nil
local ADVICE_LO, ADVICE_HI = 0x800EEE2E, 0x800EF900

-- Hook DrawText string drawer (800158C4: $a0 = desc*, $a1 = slot)
L.on_exec(0x800158C4, function()
  if not active or idx > #items then return end
  local regs = PCSX.getRegisters()
  local desc = regs.GPR.n.a0 % 2^32
  local slot = regs.GPR.n.a1 % 65536
  local ptr = r32(desc + 8)
  if target_slot == nil and ptr >= ADVICE_LO and ptr < ADVICE_HI then
    target_slot = slot
    L.log(string.format("SV locked advisor slot=%d desc=%08X orig_ptr=%08X", slot, desc, ptr))
  end
  if target_slot ~= nil and slot == target_slot then
    local it = items[idx]
    w32(desc + 8, it.addr)
    w16(desc + 0x14, it.cols)
    w16(desc + 0x16, it.rows)
  end
end)

-- Boot to Chapter 1 command menu if not started from a state already there
local phase, t0 = 0, 0
L.on_frame(function(n)
  -- Already on Ch1 command menu (e.g. --state-in work/states/ch1_cmd.sstate)?
  if not active and r16(0x12F4C4) ~= 0 and r16(0x12EEDC) == 3 and r16(0x12EEDE) == -1 then
    active = true
    step = 0
    L.log("SV active at frame " .. n)
    return
  end
  if not active then
    local bgm = r32(0x10CDF0)
    if phase == 0 then
      if bgm == 0xFFFFFFFF then
        w8(0x10D160, 1)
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
      w8(0x10D160, 1)
      if bgm ~= 9 and bgm ~= 0xFFFFFFFF and n > t0 + 350 then
        phase = 3; t0 = n
      elseif L.route_done() and n % 22 == 0 then
        L.press("circle", 4)
      end
    elseif phase == 3 then
      if r16(0x12F4C4) == 0 then
        if n % 22 == 0 and L.route_done() then L.press("circle", 4) end
      end
    end
    return
  end

  if target_slot == nil then return end
  -- Wait 4 frames per string so GPU double-buffer renders the replaced string cleanly
  step = step + 1
  if step == 4 then
    local it = items[idx]
    local shot = string.format("f%06d.png", n)
    L.shot(shot)
    L.log(string.format("TEXT %08X", it.addr))
    L.log(string.format("VIEW %s %08X %s", it.id, it.addr, shot))
    idx = idx + 1
    step = 0
    if idx > #items then
      L.log(string.format("SV done: %d strings shown", #items))
      L.stop()
    end
  end
end)
