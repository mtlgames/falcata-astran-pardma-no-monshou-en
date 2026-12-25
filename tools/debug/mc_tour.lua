-- Tour a specific (MC_I1, MC_I2, MC_I3) Memory Card dialog combo by hooking 0x800A8FF4 (mc_err)
-- from --state-in work/states/title.sstate (Continue -> Stereo triggers MC check).
-- Overriding 0x800A8FF4($a0,$a1,$a2) runs native box sizing, Yes/No cursor loop, and HookMcErrInit/YN!

local mem = PCSX.getMemPtr()
local function r32(a)
  return mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
       + mem[(a + 2) % 0x200000] * 65536 + mem[(a + 3) % 0x200000] * 16777216
end

local i1 = tonumber(MC_I1 or 0)
local i2 = tonumber(MC_I2 or -1)
local i3 = tonumber(MC_I3 or -1)
local tag = tostring(MC_TAG or "mc")
local seen = {}
local opened = false

local function u32(v) return v < 0 and (v + 0x100000000) or v end

L.on_exec(0x800A8FF4, function()
  local regs = PCSX.getRegisters()
  regs.GPR.n.a0 = u32(i1)
  regs.GPR.n.a1 = u32(i2)
  regs.GPR.n.a2 = u32(i3)
  opened = true
  L.log(string.format("MC_OVERRIDE tag=%s i1=%d i2=%d i3=%d", tag, i1, i2, i3))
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

local open_n = nil
L.on_frame(function(n)
  if n == 10 then
    -- Continue -> Sound System -> Stereo -> triggers MC check (800A8FF4)
    L.press("circle", 6); L.press("-", 110)
    L.press("circle", 6); L.press("-", 80)
  end
  if opened and open_n == nil then
    open_n = n
  end
  if open_n then
    local dt = n - open_n
    if i1 == 6 then
      -- "Loading..." only loops 3 frames in 800A8FF4, so shoot immediately on frame 2
      if dt == 2 then
        L.shot(tag .. ".png")
        L.log("MC_DONE " .. tag)
        L.stop()
      end
    elseif dt == 25 then
      L.shot(tag .. ".png")
      if i3 ~= 1 then
        L.log("MC_DONE " .. tag)
        L.stop()
      else
        L.press("right", 6); L.press("-", 20)
      end
    elseif i3 == 1 and dt == 55 then
      L.shot(tag .. "_no.png")
      L.log("MC_DONE " .. tag)
      L.stop()
    end
  end
end)
