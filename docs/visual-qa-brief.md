# Visual-QA reviewer brief - Falcata: Astran Pardma no Monshou (PS1)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png` and read that. Keep every file you write in
  your chunk's own folder: parallel reviewers overwrote each other's helper scripts in a shared one.
- When something looks wrong, open the same id from `tour_jp/` (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 $SKILL/scripts/inkbox.py SHOT.png x,y,w,h`.

## Judge
An `issue` is any of:
- Japanese still visible (except intentional logo/maker marks listed under Standing non-bugs);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- layout a player reported after release, every one passed by sheet reviewers: a cursor or icon covering a letter;
  two choices joined on one line or under one cursor; a page whose first row is blank; text left over from the
  previous entry or screen (a name plate or line end not erased); a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a list whose entries open a detail view (mail, quest, item or card description, log page) with no opened entry
  on the sheet: the tour never showed that box, so nobody has checked it (`issue`: "detail view not toured");
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp;
- anything identical in the original's sheet;
- the GUST maker logo movie (`LOGO.STR`) keeps its small red katakana maker mark (D5/graphics.md);
- the title logo already reads "Falcata" (only the ribbon beneath it was redrawn from ファルカタ to English);
- `ETC/ICON.TIM` (`DEF`, `OFE`, `VS`, `HP`) and `FACE/KAO3.TIM` (`NO EQUIP`) are original English art;
- runtime movie captions (`OPEN`, `MAP2`-`5`, `LNK1`, `END1`-`7`, `IVN2`) are drawn over a dark background box covering the burned-in Japanese caption rect (D9); dark box edges or slight movie compression noise outside the box are expected, while any visible Japanese peeking outside the dark box IS an `issue`;
- in `string_viewer` zoomed speech-box sheets (`sv_*`), the advisor portrait and background come from the Chapter 1 command screen while the string inside the speech cloud is swapped across all EXE string tables; leading blank rows on strings whose game code overlays a name (`advice`, `event_items`, `event_notes`, `item_gain`, `item_loss`, `trade_talk` 0-2) are expected when shown standalone in the string viewer (and verified with real names in the scene/flow sheets);
- `stress_*` saves intentionally use synthetic test names (`A`, `WWWWWWWW`, etc.) and max numbers (`99`/`999`) to stress-test box widths and truncation;
- on `game_end_fin` (suspend/FIN clouds), the game's original renderer only displays the clouds (`v=51, h=120`) and never blits `FIN.TIM`'s lower region (`To be continued`), matching the Japanese original;
- `music_list` uses the PS1 BIOS `KanjiFntPrint` 16 px fixed-width font over the sky background (matching the Japanese original), so spaces and punctuation such as `(` take one full 16 px cell (`Victory (1)`, `Defeat (2)`); flag only edge clipping or off-centre alignment;
- on the Name Entry screen (`flow/name_entry_*`), the 8 fixed-width underlines are part of the original static background graphic while the English name is proportional VWF and the top white down-arrow tracks the active *next-to-edit* character slot (e.g. after typing `B` and `C` into slots 0-1 of `BCaclaw`, the arrow sits over slot 2 `a`); footer buttons (`Space`, `Next`, `Back`, `Undo`) span 2-3 grid cells just like original Japanese `進む`/`戻る`/`取消`, so the 12 px keyboard reticle highlights whichever cell of the button the cursor moved to;
- in the map advisor panel, long character names (~45-64 px) extend slightly over the top-left puff of the white speech cloud, identical to 5+ character Japanese names (`ピーラーン`, `パシャング`) in the original `ch1_cmd` screen.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
