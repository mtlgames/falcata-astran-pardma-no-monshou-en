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
- **Names are game state**: 243 characters (`800DF980`, 0x44 bytes, name at +2), 100 forces (`800E3A0C`, 0x4C bytes, name
  at +0) and the header at `800DF4C4` are copied to the stack at boot and restored for a new game. The save and load
  routines (`800A86D4`, `800A8B1C`) use the same blocks, so names go into the memory card (guess: not seen in a save). An old Japanese save shows Japanese names unless they are fixed on load.
- The player can rename characters (keyboard in graphics.md), so names must keep a typeable encoding.

## Free space

- EXE: the zero runs in `800CC900`-`800EE000` sit inside tables. No safe gap found yet - guess.
- RAM: `801D4314` is the end of BSS; the heap starts at `801D4318` and only library code calls malloc. Seven dumps
  (title, party setup, map, message) are zero from `801D42FD` to `801F7C50`, the lowest stack use seen. About 0x18000
  bytes from `801D4400` are a **candidate**: fill with a trap value and tour battle and saving before using them.
