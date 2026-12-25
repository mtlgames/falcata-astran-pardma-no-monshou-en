# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release, not started. Phases 0-8 are done.
- **Done:**
  - Phases 0-5: emulator, disc tools and hooks; recon (`docs/re/`); debug tool (`tools/debug/`: cold-boot warp to 39 scenes +
    4 saves, save editor, string viewer); identity build; extract; engine (`asm/vwf.asm`: `DrawText` with 60 slots x 64
    sprites, 1-byte ASCII VWF from `ETC/FONT.TIM` y 84-119; free RAM `801D4400`-`801E7000`; `tools/mess_render.py` for the
    story pictures) and the measured boxes in `docs/boxes.tsv`.
  - Phase 6, all 1,459 entries in English: `script/exe_*.json`, `story_messages.json`, `movies.json` (68 captions with
    start, end and rect), `labels.json` (100 words and sentences the code builds from font cells, including `label_deal_ribbon`
    added in phase 7). Glossary, style reference and synopsis written.
  - Phase 7 (`asm/phase7.asm`, `tools/phase7_data.py`, `tools/patch.py`, `tbl/allowed_ranges.txt`, `tests/test_phase7.py`):
    all UI labels, font cells, 3 pictures (`TITLE`, `FIN`, `IVN5`), English name-entry keyboard, code-built sentences via
    `DrawText` slots 54..58, runtime STR movie captions, and story/polish reviews wired and verified.
  - Phase 8 (`tools/tour.py`, `tools/qa_check.py`, `tools/debug/*_tour.lua`, `tools/debug/cover_hook.lua`,
    `tools/debug/make_stress_saves.py`, `docs/visual-qa-brief.md`, `docs/text_unshown.tsv`):
    - Fixed critical bugs discovered during live emulator QA:
      - `item_panel2` Yes/No infinite-loop freeze at `0x8003F49C` (overran `0x8003F4D4` by 2 insns; fixed to 14 exact insns
        with `sw $zero, 0x2F8($a1)` + `.if org() > 0x8003F4D4` guard; audited all 76 `.org` blocks in `asm/phase7.asm`).
      - MIPS R3000A load-delay hazards at `0x8003CE3C` (`item_panel1`) and `0x8003F51C` (`item_panel2`) leaving `Effect` stat
        blank on Trade/Treasure menus (placed `lui $at` in the delay slot; audited all of `asm/phase7.asm`).
    - Fixed all visual QA findings across scenes, movies, music, notices, MC dialogs, story events, interactive flows, stress
      saves, and string-viewer sweeps:
      - Dynamic centering of all 28 `music_list` titles (`HookMusicPrint` at `0x80062F0C`), `Confirm`/`Cancel` and `YES`/`NO`
        prompts (`HookDrawTextPad` at `0x80075C20`), `game_end_fin` goodbye lines (`DrawSentenceAtSprt`), `game_over` text,
        `name_entry` VWF cursor (`HookNameCursorX` base `0x99`) + prompt centering + `Del` col-6-only selection, battle enemy
        banner spacing (`0x8010CDC2`), and `status_panel` Loyalty offset (`dx = -7`).
      - Movie caption timing & drop-shadow mask fixes (`OPEN_02..03`, `END2_01..04`, `END5_01..05`, `END6_05`, `END7_02..08`,
        `END7_15..16`) so zero burned-in Japanese leaks remain and `END2` captions sit cleanly below the artwork.
      - Refined dialogue, battle, diplomacy, event-item, and story phrasing/line breaks (`script/exe_*.json`,
        `script/story_messages.json`); re-ran story reviews on all 9 chapters (`9/9 ok`, 0 Critical/Important, 0 unticked polish).
      - Stress-tested 3 cold-boot English memory-card saves (`stress_low`, `stress_max` at 99/99 cap, `stress_wide` Ch2 T15)
        through Command, Status, Treasure, and Feast menus; regenerated all 47 cold-boot savestates/saves (`regen.py`).
    - `python -X utf8 tools/qa_check.py` exits 0 on final build: 35/35 unit tests, `boxes_check`, `batches.py lint`,
      `gfx.py check` (263 cells used, 42 free), `9/9` story chapters `ok`, boot smoke `ok`, `textcover` `1209/1210` shown
      (`1` dead-code string waived in `docs/text_unshown.tsv`), `jp_left --sjis` `0` Japanese runs, `ocr_jp` `0` real JP
      across 124 tour frames, all 5 `inkbox.py` centering checks within 0-2 px, and `qa_gate.py check` `285/285` sheets
      `ok`/carried (`0` issues, `0` stale, `0` unticked polish; reviewed with `antigravity:gemini-4-neon-high`).
- **Next, phase 9:**
  1. Run `python -X utf8 tools/release.py --version 1.0` to build and verify the release patch (`xdelta3` / `.cue`) and README.
  2. Pick and check the 4 project-page proof screenshots in `docs/screenshots/`, then hand over to the user for publishing
     (never run `gh release create` or change repo visibility without the user).
- **Build now:** `python -X utf8 tools/build.py` produces the verified English disc image (`build/falcata_en.bin` + `.cue`);
  `python -X utf8 tools/qa_check.py` exits 0.
- **Not checked yet:** Phase 9 release patch packaging and proof screenshots. 16 label words in the font have no known use
  (list in `docs/re/graphics.md`).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking.
