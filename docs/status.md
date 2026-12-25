# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator, not started. Phases 0-7 are done.
- **Done:**
  - Phases 0-5: emulator, disc tools and hooks; recon (`docs/re/`); debug tool (`tools/debug/`: cold-boot warp to 39 scenes +
    4 saves, save editor, string viewer); identity build; extract; engine (`asm/vwf.asm`: `DrawText` with 60 slots x 64
    sprites, 1-byte ASCII VWF from `ETC/FONT.TIM` y 84-119; free RAM `801D4400`-`801E7000`; `tools/mess_render.py` for the
    story pictures) and the measured boxes in `docs/boxes.tsv`.
  - Phase 6, all 1,459 entries in English: `script/exe_*.json`, `story_messages.json`, `movies.json` (68 captions with
    start, end and rect), `labels.json` (100 words and sentences the code builds from font cells, including `label_deal_ribbon`
    added in phase 7). Glossary, style reference and synopsis written.
  - Phase 7 (`asm/phase7.asm`, `tools/phase7_data.py`, `tools/patch.py`, `tbl/allowed_ranges.txt`, `tests/test_phase7.py`):
    - Settled and ticked all 77 items in `docs/polish.md` (71 applied/settled, 6 rejected with rationale), added `計略` to
      `glossary.md`, re-ran story reviews (`claude:claude-opus-5-6:high`) on all 9 chapters (0 Critical, 0 Important; all 9
      `ok` verdicts current).
    - Wired `gfx.patch_font` (253 font cells, 52 free; rows 18-19 cols 0-15 shadow sprites preserved untouched and asserted
      by `gfx.py check` and `test_phase7.py`) before `font_en.patch_font_tim` for `ETC/FONT.TIM`, pinned original `PSX.EXE`
      SHA-1 in `tools/patch.py`, and wired `gfx.patch_picture` for `ETC/TITLE.TIM`, `ETC/FIN.TIM`, and `IVENT/IVN5.TIM`.
    - Wired all UI label panels (`ApplyLabels` across 19 panels + dynamic stat/Yes-No labels + command header + party setup
      + `label_name_done`), `u16` cell lists, 13 px -> 12 px pitch on title/confirm screens, English name-entry keyboard
      (uniform white VWF keys including `0-9`, `Space` + `Del` footer buttons, ASCII output table, empty-key cursor skip,
      VWF cursor, Cross->`OK`, trailing-space trim before duplicate check, non-empty validation), code-built sentences
      through `DrawText` slots 54..58 (`notice_00..22` with 1-row/2-row box height helper, `goodbye_0/1`, `fallen`,
      `raid_*`, `trade_ask`, `spend_ask`, `recruit_ask`, `mc_err_1/2/3`, `name_entry_prompts_00..02`), and
      `tbl/name_slots.json` (`advice` headers + `event_items` code coords).
    - Wired runtime movie caption overlay in `800167CC` synced to `StHEADER->frameCount` (`0x8010D150`) from `start` until
      `batches.caption_until(entry)` (D12), with per-caption `DrawSync(0)` inside `MovieDrawTile` so overlapping captions
      never race GPU DMA; adjusted `OPEN_03`/`OPEN_04` rects after viewing `OPEN.STR` in PCSX-Redux.
    - Verified cold-boot in PCSX-Redux (standard + `--debugger` interpreter smoke, `OPEN.STR`, `END6.STR`, title/options/MC
      error, party setup, map commands/status/feast/trade/plot, live name-entry typing/Space/Del/Cross/OK, battle tactics
      shadows, `game_end_fin`, `game_over`, `ch1_story`).
    - `python -X utf8 tools/check.py` (and `--story`) exits 0: 34 unit tests (including `romdiff.py` `--writes` +
      `tbl/allowed_ranges.txt`, full-binary branch-target safety scan, shadow preservation, keyboard/notice invariants,
      table/asset completeness, D12 movie timing, polish ticked), `batches.py lint`, `gfx.py check`, and story gate.
- **Next, phase 8:**
  1. Regenerate fresh cold-boot savestates (`tools/debug/regen.py`) on the English Phase 7 build (never reuse pre-Phase-7 states).
  2. Systematic visual QA across all 39 scenes, movies, and playthrough checks in PCSX-Redux, recording verdicts via `qa_gate.py`.
- **Build now:** `python -X utf8 tools/build.py` produces the complete English disc image (`build/falcata_en.bin` + `.cue`);
  passes boot smoke (`work/qa/smoke`, both dynarec and `--debugger` interpreter) and `python -X utf8 tools/check.py --story`.
- **Not checked yet:** full 39-scene QA pass + playthrough (Phase 8). 16 label words in the font have no known use (list in
  `docs/re/graphics.md`).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking.
