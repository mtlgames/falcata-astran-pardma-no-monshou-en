-- Stress-save menu tour for Falcata (PS1): cold-boots with --sav, loads via Continue -> Stereo,
-- then opens Status (3 members), Treasure, Banquet, and Battle Select, shooting each screen.

local mem = PCSX.getMemPtr()
local function r16(a) local v=mem[a%0x200000]+mem[(a+1)%0x200000]*256; return v>=32768 and v-65536 or v end
local function r32(a) return mem[a%0x200000]+mem[(a+1)%0x200000]*256+mem[(a+2)%0x200000]*65536+mem[(a+3)%0x200000]*16777216 end
local function w8(a, v) mem[a%0x200000] = v % 256 end
local function w16(a, v) if v<0 then v=v+65536 end; mem[a%0x200000]=v%256; mem[(a+1)%0x200000]=math.floor(v/256)%256 end

local ADDR_BGM      = 0x8010CDF0
local ADDR_MOVSKIP  = 0x8010D160
local ADDR_TURN_ST  = 0x8012EEDC
local ADDR_CMD      = 0x8012EEDE
local ADDR_MSG_FLG  = 0x8012F4C4
local ADDR_ICON_CUR = 0x80130646
local ADDR_PARTY_CU = 0x80131DF6
local ADDR_PARTY_CD = 0x80131DF8

local phase, t0 = 0, 0
L.on_frame(function(n)
  local bgm = r32(ADDR_BGM)
  -- Phase 0: skip LOGO/OPEN to Title
  if phase == 0 then
    if bgm == 0xFFFFFFFF then
      w8(ADDR_MOVSKIP, 1)
      if n > 540 and n % 18 == 0 and L.route_done() then L.press("circle", 4) end
    elseif bgm == 9 then
      phase = 1; t0 = n
    end
    return
  end
  -- Phase 1: Continue -> Stereo -> Load save
  if phase == 1 then
    if n == t0 + 160 then
      L.press("circle", 6); L.press("-", 160)   -- Continue
      L.press("circle", 6); L.press("-", 160)   -- Stereo -> Loading...
      phase = 2; t0 = n
    end
    return
  end
  -- Phase 2: wait for map command menu (skipping opening story message if any)
  if phase == 2 then
    w8(ADDR_MOVSKIP, 1)
    if n > t0 + 380 then
      if r16(ADDR_MSG_FLG) == 0 then
        if n % 22 == 0 and L.route_done() then L.press("circle", 4) end
      elseif r16(ADDR_TURN_ST) == 3 and r16(ADDR_CMD) == -1 and L.route_done() then
        phase = 3; t0 = n
        L.log("STRESS_MAP frame " .. n)
      elseif n % 30 == 0 and L.route_done() then
        L.press("circle", 4)
      end
    end
    return
  end
  -- Phase 3: tour Command -> Status (member 0, 1, 2) -> Treasure -> Banquet
  if phase == 3 then
    local dt = n - t0
    if dt == 80 then
      L.shot("01_cmd.png")
      w16(ADDR_ICON_CUR, 5) -- Party
    elseif dt == 95 then
      L.press("circle", 2); L.press("-", 50)
    elseif dt == 120 then
      w16(ADDR_PARTY_CU, 2); w16(ADDR_PARTY_CD, 0) -- Members/Status
    elseif dt == 145 then
      L.press("circle", 2); L.press("-", 50)
      L.press("circle", 2); L.press("-", 50)
    elseif dt == 260 then
      L.shot("02_status_0.png")
      L.press("down", 6); L.press("-", 40)
    elseif dt == 315 then
      L.shot("03_status_1.png")
      L.press("down", 6); L.press("-", 40)
    elseif dt == 370 then
      L.shot("04_status_2.png")
      -- Exit Status back to icon bar (Party icon remains selected)
      L.press("cross", 6); L.press("-", 40)
      L.press("cross", 6); L.press("-", 50)
    elseif dt == 480 then
      L.press("circle", 2); L.press("-", 40)   -- Open Party submenu
    elseif dt == 505 then
      w16(ADDR_PARTY_CU, 1); w16(ADDR_PARTY_CD, 0) -- Highlight Treasure
    elseif dt == 525 then
      L.press("circle", 2); L.press("-", 60)   -- Open Treasure
    elseif dt == 595 then
      L.shot("05_treasure.png")
      L.press("cross", 6); L.press("-", 50)    -- Exit Treasure back to Party submenu
    elseif dt == 655 then
      w16(ADDR_PARTY_CU, 0); w16(ADDR_PARTY_CD, 0) -- Highlight Feast/Banquet
    elseif dt == 675 then
      L.press("circle", 2); L.press("-", 60)   -- Open Feast/Banquet
    elseif dt == 745 then
      L.shot("06_banquet.png")
      L.log("STRESS_DONE frame " .. n)
      L.stop()
    end
  end
end)
