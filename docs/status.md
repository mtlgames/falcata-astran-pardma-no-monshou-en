# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check, not started. Phases 0-6 are done.
- **Done:**
  - Phases 0-5: emulator, disc tools and hooks; recon (`docs/re/`); debug tool (`tools/debug/`: cold-boot warp to 39 scenes +
    4 saves, save editor, string viewer); identity build; extract; engine (`asm/vwf.asm`: `DrawText` with 60 slots x 64
    sprites, 1-byte ASCII VWF from `ETC/FONT.TIM` y 84-119; free RAM `801D4400`-`801E7000`; `tools/mess_render.py` for the
    story pictures) and the measured boxes in `docs/boxes.tsv`.
  - Phase 6, all 1,458 entries in English: `script/exe_*.json`, `story_messages.json`, `movies.json` (68 captions with
    start, end and rect, from `tools/caption_times.py`), `labels.json` (99 words and sentences the code builds from font
    cells, 23 of them notices the phase 1 survey had missed). Glossary, style reference and synopsis written.
  - Reviews with `claude:claude-opus-5-6:high` (`tools/review.py`): one round over every line, three or more over every story
    chapter. All 9 chapters are `ok` on the current text; the open Minor points are in `docs/polish.md`.
  - After the harness review of phase 6: movie captions cut to 2 rows and 20 characters per second, which
    `batches.py lint` now enforces (D12). 32 of the 68 are still above the 15 aimed for, the fastest at 19.7.
  - Graphics (`tools/gfx.py`, `gfx/`): 309 font cells of menu words and keyboard keys, the title ribbon, "To be continued" and
    the trial-version card. Looked at as before/after previews only (`work/gfx/`), never in the game.
- **Next, phase 7** (details in `docs/re/graphics.md`, "What phase 7 changes in the code for the labels"):
  1. `tools/build.py` calls `gfx.patch_font` (it leaves rows 7-9 to `font_en.patch_font_tim`) and `gfx.patch_picture`.
  2. Point the code at the new cells: label constants, cell lists, 12 px pitch, keyboard and its output table, FIN sprite size.
  3. Send the sentences through `DrawText` (D10); put names where `tbl/name_slots.json` says.
  4. Movie captions as a runtime overlay in the player loop `800167CC` (D9): each shows from `start` in `script/movies.json`
     until `batches.caption_until(entry)`, which can be later than its `end` (D12). The lint counts on that extra time.
  5. Settle `docs/polish.md`: apply or reject, tick, and get a fresh story verdict for each changed chapter.
  6. Write the phase 7 check into `docs/status.json`: `check.py`, `romdiff.py` with allowed ranges, control codes.
- **Build now:** `tools/build.py` already inserts the English EXE strings and story pictures, and passes the boot smoke test;
  labels, cell lists, sentences built in code, pictures and movie captions are still Japanese in it.
- **Not checked yet:** four scenes of the current build were looked at in the game (`ch4_brief`, `char_status`,
  `informant_deal`, `all_items_event`: English fits); everywhere else widths are only computed against the measured boxes.
  16 label words in the font have no known use (list in `docs/re/graphics.md`).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking.
