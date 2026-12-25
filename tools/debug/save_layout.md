# Falcata PS1 Memory Card Save Layout

Verified from `PSX.EXE` save/load routines (`800A86B4` save, `800A8A40` load, descriptor `800DF49C`, MC wrapper `800149F4`) and verified against a game-written `memcard1.mcd` (`work/saves/base_ch1.mcd`).

## Memory Card File

- **Card size:** 131,072 bytes (16 blocks of 8,192 bytes).
- **Filename:** `BISLPS-00010FALCATA0` (4 blocks = 32,768 bytes, linked via directory frames `1..15` in Block 0).
- **Checksums:** Standard PS1 memory card directory-frame XOR (byte 127 = XOR of bytes `0..126` for each 128-byte frame in Block 0). Falcata itself stores **no** game-level checksum over the payload (`800A8A40` copies `0x62F8` bytes straight back into RAM).

## 4-Block Save Payload (32,768 bytes, e.g. `.mcd` offset `0x2000..0x9FFF`)

| Offset | Size | RAM address | Contents |
|---|---:|---|---|
| `0x0000` | `0x0100` | — | PS1 save header (`SC\x11\x04`, Shift-JIS title `　ファルカタ　セーブデータ　`, 16-colour CLUT, 16×16 4bpp icon) |
| `0x0100` | `0x408C` | `800DF980` | 243 character records × `0x44` bytes |
| `0x418C` | `0x1DB0` | `800E3A0C` | 100 force records × `0x4C` bytes (70 used) |
| `0x5F3C` | `0x04BC` | `800DF4C4` | Game header (chapter, turn, player forces, map flags) |
| `0x63F8` | `0x0008` | — | Zero padding (`800149F4` writes `0x6300` bytes from `8013353C`) |

## Character Record (`800DF980`, stride `0x44`, 243 entries)

| Offset | Type | Meaning |
|---|---|---|
| `+0x00` | `s16` | Status / state |
| `+0x02` | `char[16]` | Name (Shift-JIS, full-width space padded, NUL at `+0x12`) |
| `+0x14` | `s16` | Class (`0..5` tribes, `6` Monk, `7` Priest) |
| `+0x16` | `s16` | Gender (`0` = ♂, `1` = ♀) |
| `+0x18` | `s16` | Portrait index |
| `+0x24` | `s16` | Current HP (`体力`) |
| `+0x26` | `s16` | Max HP |
| `+0x28` | `s16` | Strength (`武力`) |
| `+0x2A` | `s16` | Intelligence (`知力`) |
| `+0x2C` | `s16` | Charisma (`魅力`) |
| `+0x2E` | `s16` | Loyalty (`忠誠`) |
| `+0x36` | `s16[3]` | Equipped / held item IDs (`-1` = none, `0..14` = `item_names`) |

## Force Record (`800E3A0C`, stride `0x4C`, 100 entries)

| Offset | Type | Meaning |
|---|---|---|
| `+0x00` | `char[16]` | Force name (Shift-JIS, full-width space padded) |
| `+0x12` | `s16` | Faction / group ID |
| `+0x14` | `s16` | Allegiance / side (`1` = player/allies, `2` = Mictlan, `4` = Guards) |
| `+0x16` | `s16` | Map node X |
| `+0x18` | `s16` | Map node Y |
| `+0x1A` | `s16` | Member count (`1..6`) |
| `+0x1C` | `s16` | Force / leader index |
| `+0x1E` | `s16[6]` | Member character indices (`-1` = empty) |
| `+0x2A` | `s16` | RB (rubies / supplies) |
| `+0x2C` | `s16` | SL (silver / `銀粒`) |
| `+0x2E` | `s16` | TR (treasure / item count) |

## Game Header (`800DF4C4`, size `0x4BC`)

| Offset | Type | RAM | Meaning |
|---|---|---|---|
| `+0x04` | `s16` | `800DF4C8` | Map BGM track |
| `+0x06` | `s16` | `800DF4CA` | Chapter (`0..4` = Chapters 1..5) |
| `+0x08` | `s16` | `800DF4CC` | Turn counter |
| `+0x12` | `s16` | `800DF4D6` | Player count / mode |
| `+0x52` | `s16[4]` | `800DF516` | Player-controlled force IDs (`-1` = unused) |
