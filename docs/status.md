# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Setup (phase 0) is done. `tools/build.py` still writes an unmodified copy of track 01.
- **Done:** emulator (PCSX-Redux qa-2), BIOS, disc tools, guard and pre-commit hook, boot route to the title menu.
- **Next:** recon. First observations, none proven beyond what is said here:
  - The disc is small and uses plain files (`work/disc/tree`): `PSX.EXE` (1,040,384 bytes, no SYSTEM.CNF), TIM images, 21 STR movies, 18 SEQ tracks. No archives seen.
  - Guess: story text is drawn as images. `MESS0`-`MESS5` hold 52 files `MEnnn.TIM` of 33,312 bytes each, and `ETC/FONT.TIM` is a possible font. Not opened yet.
  - The title menu (続きから始める / 最初から始める), the sound-system choice (ステレオ / モノラル) and the no-save-file message are Japanese; not yet known whether they are text or graphics.
  - `MOVIE/OPEN.STR` probably holds the opening, which has Japanese lines burned into the picture (seen at frames ~2700-4100 of a cold boot). The other movies need checking (`END*`, `IVN*`, `LNK*`, `MAP*`).
  - The title logo reads "Falcata" in Latin letters with a ファルカタ ribbon below.
  - Not yet searched: earlier patches and official English names.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
