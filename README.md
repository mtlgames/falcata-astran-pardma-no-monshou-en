# Falcata: Astran Pardma no Monshou English translation

Unofficial English fan translation of **Falcata: Astran Pardma no Monshou** (PlayStation, Gust, 1995): the source
text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a memory
card (`.mcd`) or savestate helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story (`MESS0`–`MESS5`, map/battle/diplomacy lines) | Translated |
| Menus, items, classes, traits, system & memory-card messages | Translated |
| Title ribbon, `To be continued`, trial card, UI labels | Translated (`LOGO.STR` GUST maker mark kept Japanese) |
| Name entry | Translated (English A–Z / a–z keyboard with Space and Del) |
| FMV narration, chapter cards, briefing (`IVN2`), endings (`END1`–`END7`) | Translated (runtime English captions over STR movies) |
| Music List (`music_titles`) and credits (`END7`) | Translated (credits are Latin; GUST Co., Ltd. card captioned) |

Known issues: none known; see [Issues](../../issues). Sixteen unused font-label words with no known code references
are documented in `docs/re/graphics.md`.

## Supported base disc

Redump Japanese release: **Falcata - Astran Pardma no Monshou (Japan)** (`SLPS-00055`, 12 tracks).
Only Track 01 (data) is patched; Tracks 02–12 (CD audio) are untouched.

- **Track 01:** `Falcata - Astran Pardma no Monshou (Japan) (Track 01).bin`
  - **Size:** 223,127,184 bytes
  - **CRC32:** `1AC3C53A`
  - **MD5:** `2a87bd6e006be2f9b1ba65a4cb839dcf`
  - **SHA-1:** `1db90a48f50c60c24142973d43e03ec15f245f44`
- All 12 track SHA-1 hashes are pinned in [`rom.sha1`](rom.sha1).

**Tested in:** PCSX-Redux (QA release `qa-2`, SCPH-5500 Japanese BIOS). Always cold-boot the patched disc rather than
loading Japanese savestates (savestates keep the unpatched EXE and VRAM).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `asm/` | MIPS R3000A assembly patches (`vwf.asm` VWF engine, `phase7.asm` UI/keyboard/movie captions). |
| `gfx/` | Redrawn English UI labels and picture overlays (`TITLE`, `FIN`, `IVN5`). |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, QA tour, release. |
| `tests/` | `unittest` suite (ROM-dependent tests skip when the disc dump is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Build your own patched disc

Needs Python 3.12+ and your own Redump dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/falcata-astran-pardma-no-monshou-en
cd falcata-astran-pardma-no-monshou-en
# copy your dump to rom/: the .cue and all 12 track .bin files, named as in rom.sha1
#   (track 01: 223,127,184 bytes, SHA-1 1db90a48f50c60c24142973d43e03ec15f245f44; the build refuses any other dump)
python -X utf8 tools/build.py                          # -> build/falcata_en.bin + .cue
python -X utf8 tools/check.py                          # tests + text lint + art check
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Gust's and is included only so
the translation can be checked against it. Falcata: Astran Pardma no Monshou is (c) Gust; this project is not affiliated with them.
This is an unofficial fan translation — do not share pre-patched ROMs or disc images.

The translation was made with extensive AI assistance (Claude by Anthropic and Gemini by Google). Corrections are very welcome.
