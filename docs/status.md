# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. v1.0 published 2026-12-26 on GitHub (D13), after a short owner play session with no reports. All phases 0–9 pass.
- **Done:**
  - Phases 0–5: emulator, disc tools and hooks; recon (`docs/re/`); debug tool (`tools/debug/`: cold-boot warp to 39 scenes +
    8 saves, save editor, string viewer); identity build; extract; engine (`asm/vwf.asm`: `DrawText` with 60 slots x 64
    sprites, 1-byte ASCII VWF from `ETC/FONT.TIM` y 84–119; free RAM `801D4400`–`801E7000`; `tools/mess_render.py` for the
    story pictures) and the measured boxes in `docs/boxes.tsv`.
  - Phase 6: all 1,459 entries in English (`script/exe_*.json`, `story_messages.json`, `movies.json`, `labels.json`),
    glossary, style reference, synopsis, and redrawn art.
  - Phase 7 (`asm/phase7.asm`, `tools/phase7_data.py`, `tools/patch.py`, `tbl/allowed_ranges.txt`, `tests/test_phase7.py`):
    all UI labels, font cells, 3 pictures (`TITLE`, `FIN`, `IVN5`), English name-entry keyboard, code-built sentences via
    `DrawText` slots 54..58, runtime STR movie captions, and story/polish reviews wired and verified.
  - Phase 8 (`tools/tour.py`, `tools/qa_check.py`, `tools/debug/*_tour.lua`, `tools/debug/cover_hook.lua`,
    `tools/debug/make_stress_saves.py`, `docs/visual-qa-brief.md`, `docs/text_unshown.tsv`):
    fixed `item_panel2` freeze, MIPS load-delay hazards, UI centering/cursor alignment, movie mask overlaps, stress saves,
    and full tour + visual QA gate (`qa_check.py` exit 0).
  - Phase 9 (`tools/release.py`, `README.md`, `docs/release_readme.md`, `docs/playtester-brief.md`, `docs/bugs.md`,
    `docs/screenshots/01_title.png`..`04_battle.png`):
    - Turn-by-turn emulator playtesting (`play.py`) across all 5 chapters, Title/New Game/Party Setup, cold-boot Memory Card
      `Continue` load (`base_ch1_en.mcd`), map turn cycle, character status, `IVN2` briefing, and post-ending Music List
      (logged in `docs/bugs.md`).
    - Fixed live playtest bug on `LNK1.STR` where crossfading Japanese (`第一章 ミクトランの使者`) bled before `start` and
      after `end` due to `LIGHT=60%` measurement; swept all 68 captions across all 15 STR movies and widened fade-in/fade-out
      frame bounds on 51 captions (`script/movies.json`), verified clean on `LNK1` cold boot (`work/qa/verify_lnk1_fix/`).
    - Fixed Chapter 5 story re-review finding in `ME507_p2` (Zal's imperial pronunciation taunt) and 2-pass visual-QA findings
      on `MAP4_01` (+6 px dark box height covering Japanese drop-shadow tip) and `END7_04` (balanced line break).
    - Regenerated all 47 cold-boot savestates/saves (`regen.py`), re-toured on the final build (`tour.py --jobs 4`), updated
      manifests (`qa_gate.py scope` = `0 scenes to re-tour`), passed 2-pass visual QA (`285/285` ok/carried, `0` issues,
      `0` stale, `0` unticked polish; `antigravity:gemini-4-neon-high`) and story pass (`9/9` chapters `ok`).
    - Selected and verified 4 project-page screenshots (`docs/screenshots/01_title.png`, `02_story.png`, `03_map.png`,
      `04_battle.png`), filled in `README.md` with full Redump hashes and translation status, created `docs/release_readme.md`,
      and wired `tools/release.py` (`jp_left`, `textcover`, `boxes`, `debug_off`).
    - Verified `python -X utf8 tools/release.py --version 1.0 --force` exits 0:
      - `build/falcata_en.bin`: `223,127,184` bytes, CRC32 `5A415BF2`, SHA-1 `c1f9cfa28e6744396b3b0844d42345a4eab1953e`
      - `release/Falcata_EN_v1.0.xdelta`: `285,727` bytes, SHA-1 `c27ec3048469d115dc5d374e14d9f407bb50759b`
        (re-applied to clean original: byte-identical; `patchaudit.py`: `0.4 MB` carried, 0 original data)
      - `release/Falcata_EN_v1.0.zip`: `288,686` bytes, SHA-1 `749182edd1ead27792b54b9e39bb8ce6dfd20fb9`
        (`Falcata_EN_v1.0.xdelta` + `release_readme.md`).
- **Next:** player bug reports (`gh issue list --label bug`). Working files were cleaned with `tools/clean.py`: before any work, re-fetch
  the tools (AGENTS.md, New clone), unpack the disc to `work/disc`, and build. The owner's emulator settings and play-session card are
  in `work/saves/` (`pcsx_settings.json` goes back to `tools/pcsx/pcsx.json`; `owner_play_2026-12-26.mcd`).
- **Build now:** `python -X utf8 tools/build.py` -> `build/falcata_en.bin` + `.cue` (SHA-1 `c1f9cfa28e6744396b3b0844d42345a4eab1953e`);
  smoke `ok`; `tools/qa_check.py` and `tools/release.py --version 1.0 --force` both exit 0.
- **Not checked yet:** 16 unused label words in `ETC/FONT.TIM` have no known code references (`docs/re/graphics.md`).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
