# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `references/emulator-qa.md` (§PCSX-Redux): `emu.py --selfcheck` with defaults fails on a slow-booting PS1 game (still black at frame 900) and blames input when the key is wrong. Falcata needed `--frames 2700 --mash-key circle`.
- `references/platform-ps1.md` (FMV): `str2352.py` refuses STR files dumped with 2048-byte sectors (no audio, plain Mode 2 Form 1: `LNK1`-`LNK5`). Wrapping each in sync + header + subheader `01 01 48 00` twice makes ffmpeg's psxstr read them.
- `references/platform-ps1.md` (Text): early PS1 games can keep menu text as `(u16 u, u16 v)` font-cell lists, invisible to a Shift-JIS scan and to `relsearch.py`. Scan a RAM dump for SPRT packets with the font's CLUT, then search the EXE for the u,v sequence (`tools/debug/fontprims.py`, `celllists.py` here).
