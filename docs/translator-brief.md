# Translator brief - Falcata: Astran Pardma no Monshou (PS1)

You translate part of the Japanese script into English for a fan patch. It is a strategy game: a small band flees the fallen
city of Astran and is caught up in the wars outside. The tone is grave, with coarse and comic side characters.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next.
Do all translation yourself; do not dispatch subagents. Read files over ~4 KB in parts (Read with offset/limit).

## Read first
1. `docs/style-reference.md`: character voices and approved example pairs. Match them.
2. `build/terms_<batch>.txt`: binding glossary rows for this batch (rulings and style rules: top of `glossary.md`).
3. `docs/synopsis.md`: plot, who is who, late reveals. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. ` / ` separates the rows of one box: translate the box as one utterance.
＿＿ is a name the game draws there. The limit is rows x pixels, then a byte cap where there is one, and for movie captions
the characters that can be read in the time on screen. Lines are in story order: use neighbours for context.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`. Text wraps by itself; write
`\n` only where a break must fall.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run one line with `python -X utf8 tools/batches.py fit "text\nmore" --id ID`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning. Jokes and wordplay must still land.
- Keep the speaker audible: じゃ/のう/わし, ぜ/ねぇ, かしら/わよ and the like become English devices, never neutral prose.
- Names and terms exactly as in the glossary. Never abbreviate to fit: keep the meaning and report `LONG: id`.
- Honorifics stay after a name (Zahhak-sama); Western name order.
- Never attach 's, a comma or a, an, the to a drawn name (＿＿).
- Hard limits: 8x2 boxes 31 characters, 10x3 boxes 59, story pages 5 rows (a `_p3` page 4), music titles 16, names 64 px.
- **Movie captions** (box `movie`) run on a fixed clock: at most 2 rows, about 15 characters per second, never over 20
  (`docs/decisions.md` D12). Condense: keep the fact the plot needs and drop repeated adjectives and filler. A sentence that
  runs over several captions must still read as one.
- Menu commands named in a tip use the command's own English name, so the player can find it.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
