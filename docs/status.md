# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Phases 0-5 are done.
- **Done:** emulator (PCSX-Redux qa-2), BIOS, disc tools, guard and pre-commit hook, boot route to the title menu; recon
  (`docs/re/`): text engine, all 1,094 EXE strings in `tbl/text_tables.tsv`, story pictures and their paging, survey of every
  TIM and movie, main loop, verified RAM map; phase 2 debug tool (`tools/debug/`): cold-boot warp (`warp.lua`, `scenes.tsv`,
  `regen.py` — 39 scenes + 4 memory-card saves), PS1 save editor (`save.py`), and in-box string viewer (`string_viewer.lua`);
  phase 3 identity build (`tools/build.py --identity`, `tests/test_identity.py`); phase 4 extract (`tools/extract.py`,
  `script/exe_*.json`, `script/exe_cells.json`, `script/story_messages.json`, `tests/test_extract.py`, 100% roundtrip and
  EXE coverage); phase 5 engine spike & marker build (`asm/vwf.asm`, `tools/font_en.py`, `fonts/vwf_8x12.png`,
  `fonts/widths.tsv`, `tools/mess_render.py`, `tools/patch.py`, `tools/boxes_check.py`, `docs/boxes.tsv`, `tests/test_vwf.py`):
  - Proven free RAM `801D4400`-`801E7000` (`watch.lua --var SPAN=1` across 9 states; battle stack nadir `801EB578`), bumped
    `_start` BSS/heap start to `801E7000`, expanded `DrawText` to 60 slots x 64 double-buffered SPRTs with 1-byte proportional
    ASCII VWF (`ETC/FONT.TIM` `y=84..119`, MIT font in `docs/fonts.md`) + 2-byte Shift-JIS fallback + `AddText` `count==0`
    guard. Verified in PCSX-Redux `--debugger` (interpreter) mode, `romdiff.py` (`identical`, 0 out-of-range writes), and
    `jp_left.py` (0 uncovered EXE strings).
  - Built marker disc (`build/falcata_en.bin`, `tools/build.py --marker`), passed all 39 scenes + 4 saves (`regen.py` 43/43),
    verified 95-glyph ASCII + double-space torture shot (`work/qa/shots/torture_sheet.png`) in both `MESS1` and `DrawText`,
    measured all 73 text groups in-game into `docs/boxes.tsv` (caught tight budgets: `char_names` 64 px on advisor header,
    `money_labels` 56 px before digits, `music_titles` 16 ASCII chars / 256 px inside sky frame, `mess_page` row 5 236 px
    before `▼`), and passed `tools/boxes_check.py` (0 problems across 1,291 entries).
  - Decided runtime overlay captions in `800167CC` for the 15 JP movies (177.45 MB total, D9 in `docs/decisions.md`).
- **Next:** phase 6 translate in batches (copy `$SKILL/assets/batches.py` into `tools/batches.py` wired to our VWF pixel
  limits and `docs/boxes.tsv`, build `glossary.md`, translate `script/*.json` + movie caption script, run reviewer & story
  pass, and redraw graphics text from `docs/re/graphics.md`: `ETC/FONT.TIM` UI labels, `ETC/TITLE.TIM` ribbon, `ETC/FIN.TIM`,
  `IVENT/IVN5.TIM`, plus cell-list & name-entry English support).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking.
