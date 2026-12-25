# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Phases 0-1 are done. `tools/build.py` still writes an unmodified copy of track 01.
- **Done:** emulator (PCSX-Redux qa-2), BIOS, disc tools, guard and pre-commit hook, boot route to the title menu; recon
  (`docs/re/`): text engine, all 1,094 EXE strings in `tbl/text_tables.tsv`, story pictures and their paging, survey of every
  TIM and movie, main loop. No earlier patch and no official English names were found on the web.
- **Next:** the debug tool. `docs/re/engine.md` has the leads, none tried yet: chapter number at `800DF4CA`, movie player
  `800167CC`, story message module, an unused play-all-movies routine at `80019078`. Still untoured: battle, trade,
  duel, informant, old man, banquet, save/load, name entry, game over, endings, music list. Add any new Japanese found
  there to `docs/re/graphics.md`.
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
