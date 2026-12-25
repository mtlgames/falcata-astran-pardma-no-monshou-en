# Text in PSX.EXE

EXE: load `80010000`, file offset = address - `8000F800`, entry `80014400`, `$gp` `8010CD10`. Everything lives in this
one file: no overlays, no compression, no archives. Annotated listing: `python -X utf8 tools/psxdis.py
work/disc/tree/PSX.EXE work/re/psx.asm`.

## Encoding - verified (`tests/test_recon.py`, on-screen text)

Shift-JIS, two bytes per character, drawn from `ETC/FONT.TIM` (12x12 cells, 21 per row; `tbl/font_cells.txt`).
`DrawText` turns a code into a cell through one `(u16 u, u16 v)` table per range:

| Codes | Table | Entries |
|---|---|---|
| 8140-8149 `　、。，．・：；？！` | 800CB748 | 10 (`；` draws as `…`) |
| 824F-8258 digits | 800CB770 | 10 |
| 8260-8279 A-Z (no lower case) | 800CB798 | 26 |
| 829F-82F1 hiragana | 800CB800 | 83 |
| 8340-8396 katakana | 800CB94C | 87 |
| 815B `ー` | 8010CD18 | 1 |

Any other code draws cell (108,0). No kanji: the cells of `ゎゐゑヮヰヱ` hold 滅亡格盗試合 for the labels.

Control codes, no arguments: `8197` (＠) ends the string; `81AB` (↓) starts a new row (handled in code, not seen in
the script). An odd code after `ス` (8383, `ャ`, followed by a byte pair outside every range) is read as `835C` with a
one-byte step: a workaround for one misaligned string, harmless.

A row also ends when the column count is full, so rows are padded with `　` and the tail with `＠`.

## DrawText - verified (listing; packets seen in RAM dumps)

`80015848 DrawText(desc *, s16 slot)`: 103 call sites. `desc`:

| Off | Meaning | Off | Meaning |
|---|---|---|---|
| +00 | number to print (when +04 is not 0) | +16 | rows |
| +04 | 0 = text, else number (`80015DA0`) | +18 | extra x step (cell is 12) |
| +08 | string pointer | +1A | extra y step (cell is 12) |
| +0C, +10 | x, y | +1C..+22 | r, g, b, semi-transparency |
| +14 | columns | +24, +26 | tpage, CLUT (from FONT's file record) |

- Each slot owns 32 SPRTs of 0x14 bytes in two frame buffers: `8010D7C4` and `80116DC4`, 0x280 bytes per slot, 60 slots.
  **At most 32 glyphs per string**: more run into the next slot. English at one glyph per sprite needs a bigger pool,
  glyph pairs, or text rendered into VRAM (phase 5 decides).
- `80016498 AddText(ot, slot)` links a slot into the ordering table. Counts are in `8015EA58 + slot*8`, the active buffer
  in `8015EA54 + slot*8`.
- `80016358` sets the colour, `8001622C` position, cell and size of one sprite.

## Where the strings are - verified (`python -X utf8 tools/text_tables.py check`)

`tbl/text_tables.tsv` lists every range: 58 tables, 1,094 fixed-size records. There are **no pointer tables**: code takes
`base + index * stride` (base = one `lui`/`addiu` pair, in the `ref` column). The field after the text is a NUL plus
padding, so English can use the whole field; a one-byte encoding gives 60 characters where the original had 30.
Group names in the table are readings of the lines, not proven labels.

- **Inserted names**: runs of `　` inside a line (`　　　　　　を　いただきたい。`) are where code puts an item or character
  name. How (copied into the string, or a second DrawText over it) still has to be traced per table: phase 5.
- **Where the English wants those names** is in `tbl/name_slots.json` (px, row), tested in `tests/test_translation.py`.
  `advice`: a second DrawText placed by the header before each text (nine s16 at `800EEE1C`, stride 0x50: flags for force,
  character and item, then col,row of each, in 12 px cells). `event_items`: 15 cells x 2 rows, not 10x3 (`8002D540`); the
  force goes to row 0 and the item to row 1 after "found" (`8002D3FC`, `8002D404`, `8002D47C`).
- **Names are game state**: 243 characters (`800DF980`, 0x44 bytes, name at +2), 100 forces (`800E3A0C`, 0x4C bytes, name
  at +0) and the header at `800DF4C4` are copied to the stack at boot and restored for a new game. The save and load
  routines (`800A86D4`, `800A8B1C`) use the same blocks, so names go into the memory card (guess: not seen in a save). An old Japanese save shows Japanese names unless they are fixed on load.
- The player can rename characters (keyboard in graphics.md), so names must keep a typeable encoding.

## Free space - verified (Phase 5 `watch.lua --var SPAN=1` across 9 states)

- EXE: `800156D0`-`8001655C` (`InitDrawText`..`AddText`, 3,724 bytes) has no external mid-function branch targets and holds our entire VWF engine (`asm/vwf.asm`) + 96-byte width table in place with ~1.5 KB to spare.
- RAM: `_start` (`80014408`/`80014450`) clears BSS to `801D4314` and passes `801D4318` to `InitHeap`. Live write-watch (`watch.lua --var SPAN=1`) across `battle_field`, `battle_tactics`, `trade_menu`, `duel`, `name_entry`, `party_setup`, `title_load_err`, `ch1_cmd` and `music_list` showed `battle_field` has the deepest stack (`0x801EB578`), with zero writes in `0x801D4318`-`0x801E8000`. `asm/vwf.asm` bumps `_start` BSS end / `InitHeap` start to `0x801E7000`, dedicating `0x801D4400`-`0x801E7000` (`0x12C00` bytes) as `DrawText` Buffer 1 while Buffer 0 takes the original `0x8010D7C4`-`0x801203C4` (`0x12C00` bytes) — giving 60 slots x 64 SPRTs (stride `0x500`) and 17.4 KB headroom below the battle stack.

## VWF engine & inserted names - verified (Phase 5 marker & torture build, `tests/test_vwf.py`)

- `asm/vwf.asm` + `tools/font_en.py`: 95 printable ASCII glyphs (`0x20`-`0x7E`) packed as a 32x3 grid of 8x12 cells at `ETC/FONT.TIM` `y=84..119` (rows 7-9, leaving digits, A-Z, hiragana, UI kanji labels and shadows untouched during Phase 5).
- `DrawTextString` (`800158C4`, entry kept for `string_viewer.lua`): `0x00` ends string, `0x0A` (`\n`) starts next row, `0x20`-`0x7E` draws proportional VWF sprites (skipping spaces so spaces use 0 sprites, capped at 64 sprites/slot), `>= 0x80` falls back to original 2-byte Shift-JIS. `AddText` (`80016498`) guards `count <= 0` safely.
- Inserted names are drawn by a second `DrawText` call over the blank spaces (not `memcpy`): `advice` (`800EEE1C`, stride `0x50`) stores 3 flags + 3 `(col, row)` positions in the 18-byte record header before the 60B text; `trade_talk` (`0..2`) and `event_notes` draw the overlaid name at `(0, 0)` (putting `\n` first puts English dialogue cleanly on row 1 with zero overlap).
- `music_titles` (`800100A8`, BIOS `KanjiFntPrint`) renders 1-byte ASCII natively at 16 px/char; keep EN <= 16 chars (256 px) to stay inside the sky panel (`work/qa/shots/music_list.png`). `save_title` (`800DF458`) remains Shift-JIS for the PS1 BIOS memory-card manager.
