# Playtester brief - Falcata: Astran Pardma no Monshou (PS1)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (`build/falcata_en.cue`), a session dir of your own (`work/playtest/<chapter>`), and a goal. Optional:
  `--sav` (a stage save in `work/saves/`) or `--state` (`work/states/<scene>.sstate` built on the same build).
- Turn budget (default 80 calls). Stop at the goal or the budget, whichever comes first.
- `glossary.md` for binding character, faction, place and item spellings.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 $SKILL/scripts/play.py SESSION --rom build/falcata_en.cue --bios tools/bios/scph5500.bin --state work/states/title.sstate --wait 30
python -X utf8 $SKILL/scripts/play.py SESSION circle
python -X utf8 $SKILL/scripts/play.py SESSION down circle --gap 20 --wait 60
python -X utf8 $SKILL/scripts/play.py SESSION circle circle circle --gap 90 --every 30
python -X utf8 $SKILL/scripts/play.py SESSION --back 2
```
Each call prints one PNG path. Read that PNG, then decide the next press. Never read a PNG in the same batch of tool
calls as the command that makes it.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut
  mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Genre notes (Falcata)
- **Confirm:** `circle` confirms choices, advances story pages (`MESSn`), and skips FMVs (Start does nothing in the opening).
- **Cancel / Back:** `cross` cancels menus and returns to the icon bar (on Name Entry, `cross` jumps to `OK`).
- **Post-ending Music List:** press `triangle` on the `FIN` screen (`ending_fin.sstate`).
- **Title -> New Game flow:** `down` -> `circle` (New Game) -> `circle` (Save On/Off) -> `circle` (Players) -> `circle` (Sound) -> Party Setup (`circle` selects/confirms).
- **Map command bar (7 icons left to right):** Move (`0`), Battle (`1`), Deal/Negotiate (`2`), Plot/Stratagem (`3`), Search (`4`), Party (`5`: Check/Status, Treasure, Feast, Dismiss), System (`6`: End Turn, Sound, Save/Quit).
- **Battle:** select enemy force on adjacent node -> choose attackers -> battle intro -> `Choose your tactics.` (`OK? Y / N`: `circle` accepts, `cross` refuses / changes tactic).
- **Save/Load:** check Continue on title screen with a memory card (`--sav work/saves/base_ch1_en.mcd`).

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.<state>`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned (which button confirms, how to end a turn), for the next playtester.
