# Main loop, files and debug hooks

Verified by reading the listing and live PCSX-Redux runs (`tools/debug/warp.lua`, `tools/debug/save.py`); addresses are for `rom.sha1`.

## Flow (`8001756C`, main)

boot -> `LOGO`, `OPEN` movies -> back up the initial state -> title and party setup (`800A171C`, returns the menu choice)
-> chapter loop from `8001796C` -> after chapter 5: `END7`, music list (`80018218`), `80018080`.

Chapter loop, with `800DF4CA` = s16 chapter 0-4 (5 after Ch5 clear) and `800DF4CC` = s16 turn (verified via save diffs and warps):
play `MAPn`; chapter 4 also runs `800AD57C` (`IVN2`); play `LNKn`; run the map game `80019658`; play `ENDn` (chapters 1-4); add 1.
`END6` is played from `8001ABEC` (verified: triggered via `8012F424=0, 8012F426=11`, the bad-ending branch).

## Verified RAM map & debug hooks (phase 2)

- **BGM & movie skip:** `u32[0x8010CDF0]` = current BGM (`-1` boot/movie, `9` title/party setup, `0` map, `10` battle). `u16[0x8010D160]` bit 0 enables `circle` skip in `800167CC` (checked at `80016944`) for every STR movie.
- **Persistent state (also saved verbatim to memory card; see `tools/debug/save_layout.md`):**
  - `800DF4C4` (`0x4BC` bytes): game header (`+0x06` chapter `0..4`, `+0x08` turn, `+0x52` player force IDs).
  - `800DF980` (`243 * 0x44`): characters (`+0x02` 16B Shift-JIS name, `+0x24/+0x26` HP/MaxHP, `+0x28/+0x2A/+0x2C/+0x2E` STR/INT/CHA/Loyalty, `+0x36/+0x38/+0x3A` 3 item slots).
  - `800E3A0C` (`100 * 0x4C`, 70 used): forces (`+0x00` 16B name, `+0x14` side `1`=ally/`2`=enemy/`4`=guards, `+0x16/+0x18` X/Y, `+0x1A` count, `+0x1E` `s16[6]` members, `+0x2A` RB, `+0x2C` SL, `+0x2E` TR).
- **Map game struct (`8012EED4`, `$s0`/`$s7`):** `+0x08` (`8012EEDC`) turn phase (`3`=command menu), `+0x0A` (`8012EEDE`) active command (`-1`=icon bar, `0`=Move, `1`=Battle, `2`=Negotiate, `3`=Stratagem, `4`=Search, `5`=Party, `6`=System), `+0x16/+0x18` (`8012EEEA/EC`) script chapter/step, `+0x4CC` (`8012F3A0`) `0`=Game End/FIN (`8001A1DC`), `+0x550` (`8012F424`) `-1`=in map / `0`=Game Over or END6 (`8001A410`, substate `+0x552` `8012F426`: `0`=OVER, `11`=END6), `+0x5F0` (`8012F4C4`) `0`=story message (`MESSn`), `+0x1304` (`801301D8`) `0`=special event (`800AD7F4`), `+0x1772` (`80130646`) icon cursor `0..6`, `+0x2F22/+0x2F24` (`80131DF6/F8`) Party submenu cursor & cooldown.
- **Chapter clear:** `80019820` exits `80019658` with return 0 when the current map script opcode at `800E5C8C + ch*0x960 + step*12` is `-1` (`0xFFFF`). Clearing Ch5 enters `END7.STR` then `80018218` (`IVN4.TIM` `FIN`), where `triangle` (`0x10`) opens the Music List.
- **Special events (`800AD7F4` -> `800AD92C`):** struct at `8013983C` (`+0` substate, `+2` type: `0/1` Old Man/Informant, `3/4` Item Deal, `5` Name Entry `800B0EFC`, `6` Duel `800A9CF0`, `7/8` All-Items Recruit; `+0x2C` mode `1`). Hold `8012EEDC=0` while active so `8001B490` does not consume `8015ECA4`.
- **String viewer hook:** `DrawText` string drawer at `800158C4` (`a0`=desc with `ptr` at `+0x04`, `cols` at `+0x0C`, `rows` at `+0x0E`). Advisor speech box is `slot=12` (`desc=801303C8`); `tools/debug/string_viewer.lua` swaps `ptr/cols/rows` there.

## Files

- `800E8B6C`: 0x60-byte record per TIM (name; load address at +20; tpage +24, CLUT +26 after loading). `80014660(name, buffer,
  sectors)` reads, `80016644(record)` uploads.
- `800EC06C`: 0x44-byte record per movie; `800167CC(record)` plays it.
- `80016560` reads the pad into its own bit order: up 1, down 2, left 4, right 8, triangle 10, cross 20, square 40, circle 80,
  L1 100, R1 200, then two bits (400, 800) for buttons the 1995 pad did not have.

## Leftovers

- Holding bits `C00` at boot opens a sound test (`80018D78`). No text.
- `80019078`: plays all movies in order; no caller.
- `800144BC`-`80014620`: `PSDEMO` / `SYSTEM.CNF` demo-disc loader.

## Emulator notes

New game from the title state: down, circle (new game), circle (save off), circle (one player), circle (sound), then the party
screen; circle confirms it. The first story message is up about 1,560 frames after that.
