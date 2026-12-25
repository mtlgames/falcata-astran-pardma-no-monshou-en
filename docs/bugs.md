# Playtest bug log

Bugs found during Phase 9 turn-by-turn emulator playtesting (`play.py` on `build/falcata_en.cue`, PCSX-Redux + `scph5500.bin`).

## 2026-12-25 - Release candidate playtest (all 5 chapters, save load, ending)

Sessions played (`work/playtest/`):
- **Title, New Game, Party Setup & Chapter 1 (`ch1`, steps 0000–0006):** Title (`Continue` / `New Game`) -> `Save: On / Off` -> `How many players? 1 2 3 4` -> `Sound System` -> Party Setup (`Shaclaw`, `Gran Moon`, `Gal Flame`, `Hawkwind`, `Ard Unit`, `Auburn`; `Party Change` / `Color Change`; `Confirm?` / `Is everything OK?`) -> `MAP1` -> `LNK1` -> `ME101` -> Chapter 1 map (`Move Where?`, advisor bubbles with dynamic force/character names).
- **Cold-boot Memory Card Continue (`ch1_load_cold`, steps 0000–0005, `--sav work/saves/base_ch1_en.mcd`):** Cold boot -> skip opening -> `Continue` -> `Stereo` -> `Loading...` -> Chapter 1 map (`ME101`); also verified `There is no save file. Cannot load.` error dialog (`ch1_load`, step 0002).
- **Chapter 2 (`ch2`, steps 0000–0006):** `ME201` -> Samangan map -> `Move Where?` -> `Confirm? Yes No` -> `Menu What?` -> `End Turn` -> AI force (`Gran Moon`) turn execution.
- **Chapter 3 (`ch3`, steps 0000–0006):** `ME301` (Informant Kainak) -> Occupied Samangan map -> `Battle` / `Talk What?` (`Invite` / `Trade`).
- **Chapter 4 (`ch4`, steps 0000–0007):** `ME401`–`ME403` (Zahhak & Ahriman) -> `IVN2` war briefing movie with runtime English captions -> Chapter 4 map (`ME404`).
- **Final Chapter (`ch5`, steps 0000–0007):** `ME506`–`ME507` -> Chapter 5 map -> `Party What?` (`Feast`, `Treasure` -> `You have no treasure.`, `Members` -> `Party Check` character status panel).
- **Ending & Music List (`ending`, steps 0000–0001):** `FIN` screen -> `triangle` -> Music List (`Memory`, `Into Battle`, `Victory (2)`, `Defeat (1)`).

### Issues

- [x] (fixed in v1.0 RC rebuild; verified in `work/qa/verify_lnk1_fix/lnk1_sheet.png`) step 0005 (`ch1`) - text - `LNK1.STR` Chapter 1 title card - Burned-in Japanese (`第一章 ミクトランの使者`) was visible for ~6 STR frames before caption onset (frame 9) and ~5 STR frames after caption end (frame 63) during crossfade because `caption_times.py` measured at `LIGHT=60%`. Swept all 68 captions across all 15 STR movies and widened fade-in/fade-out `start`/`end` bounds in `script/movies.json` (51 captions updated, keeping overlapping-area captions disjoint and D12 CPS lint at 0 errors). Re-verified `LNK1` cold-boot across frames 1–71 with zero Japanese bleed.
