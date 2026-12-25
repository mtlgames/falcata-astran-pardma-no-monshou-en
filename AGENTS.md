# Falcata: Astran Pardma no Monshou (PS1) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<SKILL_DIR>/SKILL.md`). `python tools/skill.py` prints its folder. Read it before ROM, text or QA work.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py`        -> build/falcata_en.bin + .cue (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests, text lint, art; the pre-commit hook runs this; `--story` adds the story-pass verdicts)
- Text:     `python -X utf8 tools/batches.py fix FILE.tsv` (id<TAB>English, checked, then written to `script/`); reviews: `tools/review.py story NN`; art: `tools/gfx.py draw`, then `check`
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/falcata_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/debug/regen.py` (39 scenes + 4 saves -> `work/states/`; single scene: `emu.py ... --script tools/debug/warp.lua --var "SCENE='...'"`, strings: `tools/debug/view_strings.py`, saves: `tools/debug/save.py`); never ask the user to play to a scene
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- New clone: `git config core.hooksPath tools/hooks`; tools: `python -X utf8 "$(python tools/skill.py)/scripts/fetch_emu.py" pcsx` (also `psx-bios`, `mkpsxiso`, `armips`, `xdelta3`)

## Paths
- Original disc: `rom/` (.cue + 12 .bin; gitignored; SHA-1s in `rom.sha1`, checked by `tools/check_rom.py`). Track 01 is data, 02-12 are CD audio. Unpacked files: `work/disc/tree` (`dumpsxiso -x tree -s layout.xml` run in `work/disc`).
- Emulator: this repo's own copy in `tools/pcsx/` (PCSX-Redux QA fork, latest release, installed one in `tools/pcsx/SOURCE.txt`, https://github.com/mtlgames/pcsx-redux/releases; gitignored), BIOS `tools/bios/scph5500.bin`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Circle confirms and skips movies; Start does nothing in the opening. The title menu needs ~900 frames after the skip.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
