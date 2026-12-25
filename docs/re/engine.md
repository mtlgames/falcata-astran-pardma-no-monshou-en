# Main loop, files and debug hooks

Verified by reading the listing unless marked; addresses are for `rom.sha1`.

## Flow (`8001756C`, main)

boot -> `LOGO`, `OPEN` movies -> back up the initial state -> title and party setup (`800A171C`, returns the menu choice)
-> chapter loop from `8001796C` -> after chapter 5: `END7`, music list (`80018218`), `80018080`.

Chapter loop, with `800DF4CA` = s16 chapter 0-4 and `800DF4CC` = s16 cleared at each chapter end (guess: turn):
play `MAPn`; chapter 4 also runs `800AD57C` (`IVN2`); play `LNKn`; run the map game `80019658`; play `ENDn` (chapters 1-4); add 1.
`END6` is played from `8001ABEC` (guess: the bad-ending branch).

**Warp idea for phase 2:** write `800DF4CA` at `80017974` (before it is read) to start any chapter; call `800167CC(record)`
to play any movie; set `800DDB9C`+4/+6 and call the message module for any story picture.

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
