# Story messages (MESSn pictures)

## Picture format - verified (all rendered; roundtrip in `tests/test_recon.py`)

`MESSn/MEnnn.TIM`: 256x256, 4bpp, image at VRAM (448,0), CLUT (144,496) (`MESS0`: (0,480)). White text with blue
antialiasing on transparent, 12x12 glyphs, 13 px row pitch, 21 columns.

- `MESS1`-`MESS5` = chapters 1-5, 10 events each. Quotes and speaker names (`司祭`, `情報屋`) are part of the picture.
- `ME001`/`ME002` are identical: six tribe descriptions (3 rows x 2 columns). Where they show is not traced.
- `ME509`/`ME510` are identical copies of `ME301`'s text, with no pages in the speaker table: leftovers.

## Display - verified (listing; packet seen in RAM: `SPRT (32,144) uv (0,65) 256x65`)

Module `800A6474`-`800A7194`. State at `800DDB9C`: +4 chapter, +6 event, +8 page.

- A page is one 256x65 sprite at (32,144) with v = 65 x page: **5 rows of 13 px**. Page 4 is clipped to 61 px (4 rows).
  English has 256 px x 5 rows per page, plenty for a proportional font.
- File: `s32[5][10]` at `80012B90`, `[chapter][event]` -> index into the file records at `800E8B6C` (0x60 bytes each:
  name, tpage at +24, CLUT at +26). A second kind of picture loads `BAC1`-`BAC5` through `80012C58`.
- Speakers: `s16[5][10][5]` at `800DD9AA`: four pages of portrait ids, then an unknown value 0-4 (guess: window or side).
  `-99` = no page, `-1`/`-2` = a member of the player's party, `>= 0` = character index.
- The number of pages is therefore editable: an event can grow to four pages by filling its `-99` entries.
