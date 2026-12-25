# Falcata: Astran Pardma no Monshou - English Translation v{VERSION}

Unofficial English fan translation patch for **Falcata: Astran Pardma no Monshou** (PlayStation, Gust, 1995).
No pre-patched ROMs or disc images are included; you need your own dump of the Japanese game.

## Supported base disc (Redump)

- **Original Track 01:** {BASE}
- **Patched Track 01:** {PATCHED}
- **Audio tracks:** Tracks 02–12 (`(Track 02).bin` through `(Track 12).bin`) are unchanged.

## How to patch

1. Obtain a clean Redump dump of *Falcata - Astran Pardma no Monshou (Japan)* (`.cue` + 12 `.bin` files).
2. Apply `Falcata_EN_v{VERSION}.xdelta` to `Falcata - Astran Pardma no Monshou (Japan) (Track 01).bin` using
   **xdelta3** or **Delta Patcher**:
   ```sh
   xdelta3 -d -B 223127184 -s "Falcata - Astran Pardma no Monshou (Japan) (Track 01).bin" Falcata_EN_v{VERSION}.xdelta "Falcata_EN_Track01.bin"
   ```
3. Copy your original `.cue` file next to the patched Track 01 `.bin` and Tracks 02–12, and update the first
   `FILE "..."` line in the `.cue` to point to `Falcata_EN_Track01.bin`.
4. Launch the `.cue` file in your PlayStation emulator or ODE.

## Important notes

- **Cold boot:** Always start the patched disc from a cold boot. Do not load savestates taken on the Japanese disc
  (they retain the original executable and VRAM). Standard memory card saves (`.mcd`) work normally.
- **Controls:** Circle confirms menus, advances dialogue, and skips FMVs (Start does not skip the opening); Cross
  cancels menus (jumps to OK on Name Entry); Triangle opens the Music List on the post-ending `FIN` screen.
- **Tested in:** PCSX-Redux (QA release `qa-2`, SCPH-5500 BIOS).

## Translation status

- All story dialogue (`MESS0`–`MESS5`), map/battle/diplomacy text, menus, items, classes, traits, notices, and
  memory-card dialogs are translated.
- Title ribbon, `To be continued`, trial card, and UI labels are redrawn in English (`LOGO.STR` GUST maker mark kept).
- Full English name-entry keyboard (A–Z / a–z, Space, Del).
- All 15 captioned STR movies (`OPEN`, `LNK1`, `MAP2`–`MAP5`, `END1`–`END7`, `IVN2`) have runtime English captions.
- Post-ending Music List (28 tracks) is translated.

## Bugs & source

Report bugs (with a memory card `.mcd` or savestate if possible) at:
https://github.com/mtlgames/falcata-astran-pardma-no-monshou-en/issues

## Credits & licence

Tools and English translation: MIT licence. Original game (c) Gust; unofficial fan project, not affiliated with Gust.
Built with extensive AI assistance (Claude by Anthropic and Gemini by Google).
