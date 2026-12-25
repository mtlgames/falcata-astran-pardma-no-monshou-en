# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `references/emulator-qa.md` (§PCSX-Redux): `emu.py --selfcheck` with defaults fails on a slow-booting PS1 game (still black at frame 900) and blames input when the key is wrong. Falcata needed `--frames 2700 --mash-key circle`.
