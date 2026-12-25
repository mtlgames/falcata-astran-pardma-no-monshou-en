# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Phases 0-4 are done.
- **Done:** emulator (PCSX-Redux qa-2), BIOS, disc tools, guard and pre-commit hook, boot route to the title menu; recon
  (`docs/re/`): text engine, all 1,094 EXE strings in `tbl/text_tables.tsv`, story pictures and their paging, survey of every
  TIM and movie, main loop, verified RAM map; phase 2 debug tool (`tools/debug/`): cold-boot warp (`warp.lua`, `scenes.tsv`,
  `regen.py` — 39 scenes covering title/load-error/options/party-setup, chapters 1-5, all map/battle/trade/invite/stratagem/party
  submenus, old man, informant, name entry, duel, all-items event, suspend/FIN, game over, END6, END7, ending FIN and music list,
  plus opt-in `GOD`/`FAST`/`NOENC`), PS1 memory-card save editor (`save.py`, `save_layout.md`, `tests/test_save.py`, 4 verified
  saves in `work/saves/`), and in-box string viewer (`string_viewer.lua`, `view_strings.py`). Touring all 39 screens found
  no new Japanese TIMs and uncovered the `(u8 u, u8 v)` name-entry prompt cell list at `80013794` (`docs/re/graphics.md`)
  plus corrected `入` in `tbl/font_cells.txt`; phase 3 identity build (`tools/build.py`, `tests/test_identity.py`): fresh
  `dumpsxiso` unpack -> staged `mkpsxiso` repack with Track 01 truncation at Track 02 `INDEX 00` reproduces Track 01
  byte-for-byte (`1db90a48f50c60c24142973d43e03ec15f245f44`, 223,127,184 bytes), supports per-file overrides without
  mutating `work/disc/tree`, and passes smoke boot; phase 4 extract (`tools/extract.py`, `tbl/jp.tbl`, `tbl/jp_bios.tbl`,
  `tbl/cell_u16.tbl`, `tbl/cell_u8.tbl`, `tbl/cell_lists.tsv`, `tests/test_extract.py`): decoded all 1,094 EXE Shift-JIS
  strings (58 tables) into `script/exe_{names,ui,map,diplomacy,battle}.json`, cracked the `80012D0C`-`80013034` memory-card
  cell list layout (`u16 xoff + 15*(u16 u, u16 v)`, stride `0x3E`) and extracted all 38 EXE cell-list strings (`u16`,
  `xoff_u16`, `u8`) into `script/exe_cells.json`, and inventoried + transcribed all 52 `MESS0`-`MESS5` TIMs (6 tribe
  descriptions + 153 active story pages across chapters 1-5, plus 3 duplicate/leftover TIMs) into `script/story_messages.json`.
  Every EXE Shift-JIS and cell-list record roundtrips byte-for-byte through `tools/tbl.py` with full-EXE coverage verified.
- **Next:** phase 5 engine spike and marker build (proportional font / sprite-pool or VRAM text plan for `DrawText` + `MESSn`
  renderer, marker build covering every text group, box measurements and `docs/boxes.tsv` width gate).
- **Shape of the work (from recon):**
  - EXE strings are fixed records of 60 or 32 bytes, drawn 10x3 or 8x2 in 12-px cells, at most 32 sprites per string. English
    needs a proportional font and more sprites (or text rendered to VRAM): phase 5.
  - Story text is 52 pictures, 4 pages of 256x65 px each: transcribe, translate, render.
  - 15 of 21 movies have Japanese burned in (`OPEN`, `MAP1`-`5`, `LNK1`, `END1`-`7`, `IVN2`; `LOGO` keeps its maker logo).
    Re-encoded movies are the game's own footage in the patch: the skill's `patchaudit.py` limits that, so decide between
    re-encoding only the changed blocks and drawing captions at run time before phase 6.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: how movie captions get into the patch (above) will be decided
  by patch size unless the owner says otherwise.
