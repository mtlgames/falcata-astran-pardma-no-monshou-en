# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. Phases 0-2 are done. `tools/build.py` still writes an unmodified copy of track 01.
- **Done:** emulator (PCSX-Redux qa-2), BIOS, disc tools, guard and pre-commit hook, boot route to the title menu; recon
  (`docs/re/`): text engine, all 1,094 EXE strings in `tbl/text_tables.tsv`, story pictures and their paging, survey of every
  TIM and movie, main loop, verified RAM map; phase 2 debug tool (`tools/debug/`): cold-boot warp (`warp.lua`, `scenes.tsv`,
  `regen.py` — 39 scenes covering title/load-error/options/party-setup, chapters 1-5, all map/battle/trade/invite/stratagem/party
  submenus, old man, informant, name entry, duel, all-items event, suspend/FIN, game over, END6, END7, ending FIN and music list,
  plus opt-in `GOD`/`FAST`/`NOENC`), PS1 memory-card save editor (`save.py`, `save_layout.md`, `tests/test_save.py`, 4 verified
  saves in `work/saves/`), and in-box string viewer (`string_viewer.lua`, `view_strings.py`). Touring all 39 screens found
  no new Japanese TIMs and uncovered the `(u8 u, u8 v)` name-entry prompt cell list at `80013794` (`docs/re/graphics.md`)
  plus corrected `入` in `tbl/font_cells.txt`.
- **Next:** phase 3 identity build (`dumpsxiso` -> `mkpsxiso` byte-identical track 01 rebuild test).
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
