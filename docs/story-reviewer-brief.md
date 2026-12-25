# Story reviewer brief - Falcata: Astran Pardma no Monshou

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it before
  judging, in passes (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`.
- `docs/synopsis.md` (plot, who is who, late reveals), `docs/style-reference.md` (voice per character),
  `glossary.md` (rulings at the top).

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row: speech quirks,
  register, how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.

## This game
- ` / ` marks a row break; ＿＿ is a name the game draws there. Stock-line chapters (map events, diplomacy, battle, names) are
  not one scene: judge voice, consistency between similar lines, and whether each mood ladder still climbs step by step.
- Limits are hard: 8x2 boxes 31 characters, 10x3 boxes 59, story pages 5 rows of about 45 characters. Only a
  page whose id ends in `_p3` holds 4 rows, because the picture ends there; the last page of a shorter scene holds 5. The
  check already enforces rows and pixel widths, so never report either as a problem in the current English.
- Movie captions (`OPEN`, `MAP`, `LNK1`, `END`, `IVN2`) run on a fixed clock that cannot be slowed. The speaker column gives the
  most characters each can hold to be readable (20 a second; 15 is the aim), in at most 2 rows. They are condensed on
  purpose: a dropped detail is an issue only if the plot or a later line needs it. Count a suggested EN against the limit.
