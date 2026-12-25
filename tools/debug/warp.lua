-- Debug warp for Falcata: Astran Pardma no Monshou (PS1)
-- Cold-boots from disc and lands on any scene, menu, battle, special event, chapter or ending by name.
--
--   python -X utf8 "$SKILL/scripts/emu.py" build/falcata_en.cue --out work/qa/warp \
--       --script tools/debug/warp.lua --var "SCENE='battle_tactics'" --frames 4800 --smoke
--
-- Options: --var GOD=1 (pin party HP & stats), --var FAST=1 (max RB/SL, skip movies), --var NOENC=1 (suppress random map events)
-- scene_states.py regen passes SCENE_FLAG / SCENE_VAL and checks SCENE_OK / SCENE_FAIL in log.txt.
-- Without SCENE (e.g. scene_states.py --sav-cases), only cheats and SCENE_FLAG logging run.

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function r16(a)
  local v = mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
  return v >= 32768 and v - 65536 or v
end
local function r32(a)
  return mem[a % 0x200000] + mem[(a + 1) % 0x200000] * 256
       + mem[(a + 2) % 0x200000] * 65536 + mem[(a + 3) % 0x200000] * 16777216
end
local function w16(a, v)
  if v < 0 then v = v + 65536 end
  mem[a % 0x200000] = v % 256
  mem[(a + 1) % 0x200000] = math.floor(v / 256) % 256
end
local function w32(a, v)
  w16(a, v % 65536)
  w16(a + 2, math.floor(v / 65536) % 65536)
end

-- Key RAM addresses (verified from work/re/psx.asm)
local ADDR_BGM      = 0x8010CDF0  -- u32 current BGM track (-1=boot/movie, 9=title, 0=map, 10=battle)
local ADDR_MOVSKIP  = 0x8010D160  -- u16 bit 0 = movie skippable with circle
local ADDR_CHAPTER  = 0x800DF4CA  -- s16 chapter (0..4 = Ch1..5, 5 = post-Ch5/END7/Music List)
local ADDR_CHARS    = 0x800DF980  -- 243 character records, stride 0x44
local ADDR_FORCES   = 0x800E3A0C  -- 100 force records, stride 0x4C
local ADDR_SCRIPTS  = 0x800E5C8C  -- chapter map event script table (stride 0x960 per ch, 12 per step)
local ADDR_MAP      = 0x8012EED4  -- map game state struct ($s7/$s0)
local ADDR_TURN_ST  = 0x8012EEDC  -- s16 player turn phase (3 = command menu open)
local ADDR_CMD      = 0x8012EEDE  -- s16 active map command (-1=icon bar, 0=move..6=system)
local ADDR_MAP_CH   = 0x8012EEEA  -- s16 map script chapter index
local ADDR_MAP_STEP = 0x8012EEEC  -- s16 map script step index
local ADDR_FIN_FLG  = 0x8012F3A0  -- s16 0 triggers 8001A1DC (Game End / Suspend FIN)
local ADDR_OVER_FLG = 0x8012F424  -- s16 0 triggers 8001A410 (Game Over / END6)
local ADDR_OVER_SUB = 0x8012F426  -- s16 8001A410 substate (0=Game Over, 11=END6.STR)
local ADDR_MSG_FLG  = 0x8012F4C4  -- s16 0 = story message (MESSn) active
local ADDR_SP_FLG   = 0x801301D8  -- s16 0 = special event (800AD7F4) active
local ADDR_ICON_CUR = 0x80130646  -- s16 icon bar cursor (0..6)
local ADDR_PARTY_CU = 0x80131DF6  -- s16 party submenu cursor (0x8012EED4 + 0x2F22)
local ADDR_PARTY_CD = 0x80131DF8  -- s16 party submenu cooldown (0x8012EED4 + 0x2F24)
local ADDR_SP_INIT  = 0x8010CE4C  -- s16 special event init flag
local ADDR_SP_STATE = 0x8013983C  -- special event struct (+0 substate, +2 type 0..8, +8 cursor, +2C mode)

local function place_neighbors(side)
  -- Pin Shaclaw (force 0) to (5,3) so RNG starting-node shifts never separate it from forces 1..3.
  w16(ADDR_FORCES + 0x16, 5)
  w16(ADDR_FORCES + 0x18, 3)
  local coords = { {1, 5, 1}, {2, 4, 4}, {3, 4, 2} }
  for _, c in ipairs(coords) do
    local o = ADDR_FORCES + c[1] * 0x4C
    w16(o + 0x14, side)
    w16(o + 0x16, c[2])
    w16(o + 0x18, c[3])
    w16(o + 0x2C, 50)
    if side == 2 then
      w16(o + 0x2A, 99)
      local cnt = r16(o + 0x1A)
      for m = 0, math.min(cnt, 6) - 1 do
        local cid = r16(o + 0x1E + m * 2)
        if cid >= 0 and cid < 243 then
          w16(ADDR_CHARS + cid * 0x44 + 0x28, 9) -- high STR so enemy always fights instead of retreating
        end
      end
    end
  end
end

local function prep_shaclaw()
  w16(ADDR_FORCES + 0x2A, 50)  -- RB
  w16(ADDR_FORCES + 0x2C, 50)  -- SL
  w16(ADDR_CHARS + 0x36, 0)    -- Bracelet on Fwaru
  w16(ADDR_FORCES + 0x2E, 1)   -- TR
end

-- Scene definitions. kind:
--   "title"  : lands during title/new-game/party-setup flow
--   "chapter": lands on chapter ch (0..4) opening story message / map
--   "cmd"    : enters Ch1 Turn 1 command menu, runs setup(), then waits settle frames
--   "sp"     : enters Ch1 Turn 1, triggers special event sp_id (0..8), optional YES/followup
--   "ending" : triggers chapter clear / game over / fin / music list
local SCENES = {
  -- Boot, title, memory card error, options, party setup
  title          = { kind = "title", step = "title" },
  title_load_err = { kind = "title", step = "load_err" },
  title_newgame  = { kind = "title", step = "newgame" },
  title_sound    = { kind = "title", step = "sound" },
  party_setup    = { kind = "title", step = "party_setup" },

  -- Chapters 1-5 opening story messages (MESSn) & maps
  ch1_story = { kind = "chapter", ch = 0, settle = 260 },
  ch2_story = { kind = "chapter", ch = 1, settle = 220 },
  ch3_story = { kind = "chapter", ch = 2, settle = 220 },
  ch4_brief = { kind = "chapter", ch = 3, settle = 220 },
  ch5_story = { kind = "chapter", ch = 4, settle = 260 },

  -- Chapter 1 map command menu & submenus
  ch1_cmd        = { kind = "cmd", settle = 80 },
  map_move       = { kind = "cmd", icon = 0, settle = 140 },
  map_search     = { kind = "cmd", icon = 4, settle = 140 },
  map_system     = { kind = "cmd", icon = 6, settle = 140 },
  battle_select  = { kind = "cmd", icon = 1, neighbors = 2, sub = "battle_select", settle = 210 },
  battle_intro   = { kind = "cmd", icon = 1, neighbors = 2, sub = "battle_intro", settle = 740 },
  battle_tactics = { kind = "cmd", icon = 1, neighbors = 2, sub = "battle_tactics", settle = 1200 },
  battle_field   = { kind = "cmd", icon = 1, neighbors = 2, sub = "battle_field", settle = 980 },
  trade_menu     = { kind = "cmd", icon = 2, neighbors = 1, sub = "trade", settle = 330 },
  invite_menu    = { kind = "cmd", icon = 2, neighbors = 1, sub = "invite", settle = 330 },
  stratagem_menu = { kind = "cmd", icon = 3, neighbors = 2, settle = 140 },
  trick_confirm  = { kind = "cmd", icon = 3, neighbors = 2, sub = "trick", settle = 340 },
  banquet        = { kind = "cmd", icon = 5, sub = "banquet", settle = 260 },
  treasure       = { kind = "cmd", icon = 5, sub = "treasure", settle = 260 },
  char_status    = { kind = "cmd", icon = 5, sub = "char_status", settle = 330 },
  dismiss        = { kind = "cmd", icon = 5, sub = "dismiss", settle = 330 },

  -- Special events (Old Man, Informant, Name Entry, Duel, All-Items)
  oldman_prompt   = { kind = "sp", sp_id = 0, yes = false, settle = 160 },
  oldman_tip      = { kind = "sp", sp_id = 0, yes = true,  settle = 240 },
  informant_deal  = { kind = "sp", sp_id = 3, yes = false, settle = 160 },
  name_select     = { kind = "sp", sp_id = 5, yes = true,  settle = 240 },
  name_entry      = { kind = "sp", sp_id = 5, yes = true,  extra_circle = true, settle = 360 },
  duel            = { kind = "sp", sp_id = 6, yes = true,  extra_circle = true, settle = 380 },
  all_items_event = { kind = "sp", sp_id = 7, yes = false, settle = 160 },

  -- Endings, Game Over, Suspend/FIN, Post-Ending Music List
  game_end_fin  = { kind = "ending", mode = "fin",        settle = 380 },
  game_over     = { kind = "ending", mode = "game_over",  settle = 300 },
  end6_bad      = { kind = "ending", mode = "end6",       settle = 260 },
  end7_epilogue = { kind = "ending", mode = "end7",       ch = 4, settle = 320 },
  ending_fin    = { kind = "ending", mode = "ending_fin", ch = 4, settle = 680 },
  music_list    = { kind = "ending", mode = "music_list", ch = 4, settle = 880 },
}

local function cheats()
  if GOD then
    for _, cid in ipairs({0, 48, 49}) do
      local co = ADDR_CHARS + cid * 0x44
      local mhp = r16(co + 0x26)
      if mhp > 0 then w16(co + 0x24, mhp) end
      w16(co + 0x28, 9); w16(co + 0x2A, 9); w16(co + 0x2C, 9)
    end
  end
  if FAST then
    if peek(ADDR_MOVSKIP) == 0 then poke(ADDR_MOVSKIP, 1) end
    w16(ADDR_FORCES + 0x2A, 99)
    w16(ADDR_FORCES + 0x2C, 99)
  end
  if NOENC and not (SCENE and SCENES[SCENE] and SCENES[SCENE].kind == "sp") then
    if r16(ADDR_SP_FLG) == 0 then w16(ADDR_SP_FLG, -1) end
  end
end

local has_scene = SCENE ~= nil and SCENE ~= ""
local cfg = has_scene and SCENES[SCENE] or nil
if has_scene and not cfg then error("warp.lua: no scene " .. tostring(SCENE)) end

local warped = not has_scene
local phase, t0, sub = 0, 0, 0
local last_flag = nil

local function check_flag(n)
  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last_flag then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last_flag = ok
    end
  end
end

L.on_frame(function(n)
  cheats()
  if not has_scene then
    check_flag(n)
    return
  end

  local bgm = r32(ADDR_BGM)

  -- Phase 0: skip LOGO and OPEN movies until Title screen (BGM == 9)
  if phase == 0 then
    if bgm == 0xFFFFFFFF then
      poke(ADDR_MOVSKIP, 1)
      if n > 540 and n % 18 == 0 and L.route_done() then L.press("circle", 4) end
    elseif bgm == 9 then
      phase = 1; t0 = n
      L.log("TITLE frame " .. n)
    end
    check_flag(n)
    return
  end

  -- Phase 1: Title flow
  if phase == 1 then
    if cfg.kind == "title" then
      if n == t0 + 160 then
        warped = true
        L.log("WARP " .. SCENE .. " frame " .. n)
        if cfg.step == "title" then
          -- already idle on title
        elseif cfg.step == "load_err" then
          L.press("circle", 6); L.press("-", 120); L.press("circle", 6); L.press("-", 100)
        elseif cfg.step == "newgame" then
          L.press("down", 6); L.press("-", 30); L.press("circle", 6); L.press("-", 50)
        elseif cfg.step == "sound" then
          L.press("down", 6); L.press("-", 30); L.press("circle", 6); L.press("-", 50)
          L.press("right", 6); L.press("-", 30); L.press("circle", 6); L.press("-", 50)
          L.press("circle", 6); L.press("-", 50)
        elseif cfg.step == "party_setup" then
          L.press("down", 6); L.press("-", 30); L.press("circle", 6); L.press("-", 50)
          L.press("right", 6); L.press("-", 30); L.press("circle", 6); L.press("-", 50)
          L.press("circle", 6); L.press("-", 50); L.press("circle", 6); L.press("-", 160)
        end
        phase = 9; t0 = n
      end
      check_flag(n)
      return
    end
    -- All gameplay scenes: start New Game (Save OFF, 1P, Stereo), optionally override chapter
    if n == t0 + 160 then
      if cfg.ch then w16(ADDR_CHAPTER, cfg.ch) end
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
    check_flag(n)
    return
  end

  -- Phase 2: skip MAPn / LNK(n) movies until map game starts
  if phase == 2 then
    poke(ADDR_MOVSKIP, 1)
    if bgm ~= 9 and bgm ~= 0xFFFFFFFF and n > t0 + 350 then
      phase = 3; t0 = n
      if cfg.kind == "chapter" then
        warped = true
        L.log("WARP " .. SCENE .. " frame " .. n)
        phase = 9; t0 = n
      end
    elseif L.route_done() and n % 22 == 0 then
      L.press("circle", 4)
    end
    check_flag(n)
    return
  end

  -- Phase 3: wait for opening story message to finish (and command menu for cmd/sp/fin/gameover/end6)
  if phase == 3 then
    if cfg.kind == "ending" and (cfg.mode == "end7" or cfg.mode == "ending_fin" or cfg.mode == "music_list") then
      if r16(ADDR_MSG_FLG) == 0 then
        if n % 22 == 0 and L.route_done() then L.press("circle", 4) end
      else
        local s3 = r16(ADDR_MAP_STEP)
        local ch_idx = r16(ADDR_MAP_CH)
        w16(ADDR_SCRIPTS + ch_idx * 0x960 + s3 * 12, -1)
        w16(ADDR_CMD, -1)
        warped = true
        L.log("WARP " .. SCENE .. " frame " .. n)
        phase = 4; t0 = n
      end
      check_flag(n)
      return
    end
    if r16(ADDR_MSG_FLG) == 0 then
      if n % 22 == 0 and L.route_done() then L.press("circle", 4) end
    elseif r16(ADDR_TURN_ST) ~= 3 then
      if n % 30 == 0 and L.route_done() then L.press("circle", 4); L.press("-", 12) end
    elseif r16(ADDR_TURN_ST) == 3 and r16(ADDR_CMD) == -1 and L.route_done() then
      prep_shaclaw()
      warped = true
      L.log("WARP " .. SCENE .. " frame " .. n)
      phase = 4; t0 = n
      if cfg.kind == "cmd" then
        if cfg.neighbors then
          place_neighbors(cfg.neighbors)
          if cfg.neighbors == 1 then
            w16(ADDR_CHARS + 1 * 0x44 + 0x36, 1); w16(ADDR_FORCES + 1 * 0x4C + 0x2E, 1)
            w16(ADDR_CHARS + 2 * 0x44 + 0x36, 2); w16(ADDR_FORCES + 2 * 0x4C + 0x2E, 1)
            w16(ADDR_CHARS + 3 * 0x44 + 0x36, 3); w16(ADDR_FORCES + 3 * 0x4C + 0x2E, 1)
          end
        end
        if cfg.icon ~= nil then w16(ADDR_ICON_CUR, cfg.icon) end
      elseif cfg.kind == "sp" then
        w16(ADDR_FORCES + 0x2C, 500)
        w16(ADDR_TURN_ST, 0) -- pause map command menu so 8015ECA4 reaches 800AD7F4
        w16(ADDR_SP_FLG, 0)
        w16(ADDR_SP_INIT, 0)
      elseif cfg.kind == "ending" then
        if cfg.mode == "fin" then
          w16(ADDR_FIN_FLG, 0)
        elseif cfg.mode == "game_over" then
          w16(ADDR_OVER_FLG, 0); w16(ADDR_OVER_SUB, 0)
        elseif cfg.mode == "end6" then
          w16(ADDR_OVER_FLG, 0); w16(ADDR_OVER_SUB, 11)
        end
      end
    end
    check_flag(n)
    return
  end

  -- Phase 4: drive submenu / special event / ending transition
  if phase == 4 then
    local dt = n - t0
    if cfg.kind == "cmd" then
      if cfg.icon ~= nil and dt == 71 then
        L.press("circle", 2); L.press("-", 50)
        if cfg.sub == "battle_select" then
          L.press("circle", 2); L.press("-", 50)
        elseif cfg.sub == "battle_intro" or cfg.sub == "battle_field" or cfg.sub == "battle_tactics" then
          L.press("circle", 3); L.press("-", 50) -- target
          L.press("circle", 3); L.press("-", 45) -- toggle Fwaru
          L.press("down", 6); L.press("-", 35)
          L.press("down", 6); L.press("-", 35)
          L.press("down", 6); L.press("-", 35)   -- けってい
          L.press("circle", 3); L.press("-", 50) -- confirm けってい
          L.press("circle", 3); L.press("-", 60) -- confirm はい
        elseif cfg.sub == "trade" then
          L.press("down", 2); L.press("-", 35)
          L.press("down", 2); L.press("-", 35)
          L.press("circle", 2); L.press("-", 50)
          L.press("circle", 2); L.press("-", 50)
        elseif cfg.sub == "invite" then
          L.press("circle", 2); L.press("-", 50)
          L.press("circle", 2); L.press("-", 50)
          L.press("circle", 2); L.press("-", 50)
          L.press("circle", 2); L.press("-", 50)
        elseif cfg.sub == "trick" then
          L.press("circle", 2); L.press("-", 50)
          L.press("circle", 2); L.press("-", 50)
          L.press("circle", 2); L.press("-", 40)
          L.press("down", 6); L.press("-", 35)
          L.press("circle", 2); L.press("-", 50)
        elseif cfg.sub == "banquet" then
          L.press("circle", 2); L.press("-", 50)
        elseif cfg.sub == "treasure" then
          L.press("circle", 2); L.press("-", 60)
        elseif cfg.sub == "char_status" or cfg.sub == "dismiss" then
          L.press("circle", 2); L.press("-", 60)
          L.press("circle", 2); L.press("-", 60)
        end
      end
      if dt == 95 then
        if cfg.sub == "treasure" then w16(ADDR_PARTY_CU, 1); w16(ADDR_PARTY_CD, 0)
        elseif cfg.sub == "char_status" then w16(ADDR_PARTY_CU, 2); w16(ADDR_PARTY_CD, 0)
        elseif cfg.sub == "dismiss" then w16(ADDR_PARTY_CU, 3); w16(ADDR_PARTY_CD, 0) end
      end
      if (cfg.sub == "battle_field" or cfg.sub == "battle_tactics") and dt == 720 then
        L.press("circle", 5); L.press("-", 60)
      end
      if cfg.sub == "battle_tactics" and dt == 1100 then
        L.press("circle", 6); L.press("-", 60)
      end
      if dt >= cfg.settle then check_flag(n); L.stop(); return end
    elseif cfg.kind == "sp" then
      if r16(ADDR_SP_FLG) == 0 then w16(ADDR_TURN_ST, 0) end
      if sub == 0 and r16(ADDR_SP_INIT) == 1 then
        sub = 1
        w16(ADDR_SP_STATE, 0)
        w16(ADDR_SP_STATE + 2, cfg.sp_id)
        w32(ADDR_SP_STATE + 0x2C, 1)
        -- Clear stale item-name overlay pointer (slot 7) when forcing Old Man over a random event
        if cfg.sp_id == 0 then w32(ADDR_SP_STATE + 0x70, 0x800F90D7) end
      elseif sub == 1 and cfg.yes and dt == 60 then
        sub = 2
        L.press("up", 6); L.press("-", 20); L.press("circle", 6); L.press("-", 90)
        if cfg.extra_circle then
          L.press("circle", 6); L.press("-", 90)
        end
      end
      if dt >= cfg.settle then check_flag(n); L.stop(); return end
    elseif cfg.kind == "ending" then
      if cfg.mode == "ending_fin" or cfg.mode == "music_list" then
        poke(ADDR_MOVSKIP, 1)
        if dt < 480 and dt % 20 == 0 and L.route_done() then L.press("circle", 4) end
        if cfg.mode == "music_list" and dt == 680 then
          L.press("triangle", 6); L.press("-", 60)
          L.press("down", 6); L.press("-", 60)
        end
      end
      if dt >= cfg.settle then check_flag(n); L.stop(); return end
    end
    check_flag(n)
    return
  end

  -- Phase 9: settle & stop for title / chapter scenes
  if phase == 9 then
    local wait = (cfg.kind == "chapter") and cfg.settle
              or (cfg.step == "title") and 60
              or (cfg.step == "load_err") and 195
              or (cfg.step == "newgame") and 110
              or (cfg.step == "sound") and 240
              or (cfg.step == "party_setup") and 620
              or 120
    if n >= t0 + wait then
      check_flag(n)
      L.stop()
      return
    end
  end

  check_flag(n)
end)
