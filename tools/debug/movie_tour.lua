-- Cold-boot movie caption tour for Falcata (PS1).
-- Replaces the first PlayMovie(rec_ptr) call at 0x800167CC with movie index MOV_IDX (0..20),
-- shoots each requested caption frame in SHOT_SPEC ("id=frame,id=frame,..."), and logs TEXT <addr>.
--
-- Usage:
--   emu.py build/falcata_en.cue --debugger --out work/qa/mov_OPEN \
--       --script tools/debug/movie_tour.lua \
--       --var "MOV_IDX=1" --var "SHOT_SPEC='OPEN_01=120,OPEN_02=280'" --frames 4000

local mem = PCSX.getMemPtr()
local function r32(a)
  return mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
       + mem[(a + 2) % 0x200000] * 65536 + mem[(a + 3) % 0x200000] * 16777216
end

local mov_idx = tonumber(MOV_IDX)
assert(mov_idx and mov_idx >= 0 and mov_idx < 21, "movie_tour.lua: pass MOV_IDX=0..20")

local targets = {}
for tok in tostring(SHOT_SPEC or ""):gmatch("[^,]+") do
  local id, fr = tok:match("^([^=]+)=(%d+)$")
  if id then
    targets[#targets + 1] = { id = id, frame = tonumber(fr), done = false }
  end
end
assert(#targets > 0, "movie_tour.lua: empty SHOT_SPEC")
table.sort(targets, function(a, b) return a.frame < b.frame end)

local started = false
local done_count = 0
local seen = {}

-- Redirect the very first movie played after boot (LOGO) to MOV_IDX
L.on_exec(0x800167CC, function()
  if not started then
    started = true
    local regs = PCSX.getRegisters()
    local rec = 0x800EC06C + mov_idx * 0x44
    regs.GPR.n.a0 = rec
    L.log(string.format("MOV_START idx=%d rec=%08X targets=%d", mov_idx, rec, #targets))
  end
end)

-- Log TEXT <addr> for every DrawTextString call (captures all movie caption strings for textcover.py)
L.on_exec(0x800158C4, function()
  local regs = PCSX.getRegisters()
  local desc = regs.GPR.n.a0 % 2^32
  local ptr = r32(desc + 8)
  if ptr >= 0x80010000 and ptr < 0x80200000 and not seen[ptr] then
    seen[ptr] = true
    L.log(string.format("TEXT %08X", ptr))
  end
end)

local last_str_frame = -1
L.on_frame(function(n)
  if not started then return end
  -- StHEADER->frameCount at 0x8010D150 is the next frame; displayed frame is frameCount - 1
  local raw_fc = r32(0x8010D150)
  if raw_fc == 0 or raw_fc > 5000 then return end
  local disp_f = raw_fc - 1
  if disp_f < last_str_frame and done_count > 0 then
    -- Movie ended/wrapped
    L.log(string.format("MOV_END idx=%d done=%d/%d frame=%d", mov_idx, done_count, #targets, n))
    L.stop()
    return
  end
  last_str_frame = disp_f
  for i = 1, #targets do
    local t = targets[i]
    if not t.done and disp_f >= t.frame then
      t.done = true
      done_count = done_count + 1
      local fn = string.format("%02d_%s.png", i, t.id)
      L.shot(fn)
      L.log(string.format("MOV_SHOT %s target=%d disp=%d file=%s", t.id, t.frame, disp_f, fn))
      if done_count >= #targets then
        L.log(string.format("MOV_DONE idx=%d shots=%d frame=%d", mov_idx, done_count, n))
        L.stop()
        return
      end
      break -- at most one shot per emulator frame
    end
  end
end)
