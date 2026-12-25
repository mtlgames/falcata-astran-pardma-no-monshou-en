# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `references/emulator-qa.md` (§PCSX-Redux): `emu.py --selfcheck` with defaults fails on a slow-booting PS1 game (still black at frame 900) and blames input when the key is wrong. Falcata needed `--frames 2700 --mash-key circle`.
- `references/platform-ps1.md` (FMV): `str2352.py` refuses STR files dumped with 2048-byte sectors (no audio, plain Mode 2 Form 1: `LNK1`-`LNK5`). Wrapping each in sync + header + subheader `01 01 48 00` twice makes ffmpeg's psxstr read them.
- `references/platform-ps1.md` (Text): early PS1 games can keep menu text as `(u16 u, u16 v)` font-cell lists, invisible to a Shift-JIS scan and to `relsearch.py`. Scan a RAM dump for SPRT packets with the font's CLUT, then search the EXE for the u,v sequence (`tools/debug/fontprims.py`, `celllists.py` here). Also check `(u8 u, u8 v)` pairs: Falcata's name-entry prompts at `80013794` use 2-byte pairs and were missed by the `u16` scanner.
- `references/emulator-qa.md` (§PCSX-Redux): `skill.SKILL` in `tools/skill.py` is a `str`, not a `Path` (wrap with `Path(skill.SKILL)` before `/` joins), and `sheet.py` takes explicit paths or a directory (no `--glob` flag).
- `references/platform-ps1.md` (Free RAM): idle map/menu RAM dumps showed stack nadir `0x801F7C50`, but `watch.lua --var SPAN=1` in `battle_field` caught the stack reaching down to `0x801EB578` (~50 KB deeper) — always watch battle states before sizing a BSS/heap split.
- `references/pipeline.md` (§Marker): when a VWF skips space sprites, an all-spaces string produces `count == 0`; original PS1 `AddText` computed `last = base + (count - 1) * 0x14`, which underflows into the previous slot unless `count <= 0` returns early.
- `references/platform-ps1.md` (Text): code can build a whole sentence on the stack, `u[18]` at `sp+0` and `v[18]` at `sp+0x48`, one block per message, each ending in `j`. A scan for u,v stores next to each other misses it; look for functions that load many multiples of the cell size as constants (Falcata `8002EAA8`: 23 notices missed by the phase 1 survey).
- `references/graphics.md` (§Edit and re-import): count cells before drawing. English sentences cut into 12 px cells hardly share any (560 against 337 free), while single words fit; send sentences through the text engine.
- `references/translation.md` (§Review): the story pass took three rounds, each new round finding Important points in lines the round before had passed or suggested. Keep Minors for `docs/polish.md` once a chapter is `ok`, or it never settles.
