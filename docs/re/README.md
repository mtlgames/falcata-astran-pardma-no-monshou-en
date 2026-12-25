# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | EXE strings: encoding, `DrawText`, table list (`tbl/text_tables.tsv`), free space | verified; free RAM is a candidate |
| [messages.md](messages.md) | Story messages: `MESSn` pictures, paging, file and speaker tables | verified |
| [graphics.md](graphics.md) | Survey of Japanese in TIMs, label cells and movies | verified; battle, trade, save and ending screens not toured |
| [engine.md](engine.md) | Main loop, chapter variable, file records, leftovers useful for the debug tool | verified by reading; warps untested |
