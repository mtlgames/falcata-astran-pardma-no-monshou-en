# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 come from the owner's standing answers for unattended runs.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-25 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-25 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-25 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-25 | Abbreviations | engine work first (default), abbreviate | Default: engine work first; abbreviate only as a flagged last resort. |
| D5 | 2026-12-25 | Graphics text left in Japanese | none (default), list | None: translate titles, menus, banners and cards. The Japanese logo stays only if it has no official English version. |
| D6 | 2026-12-25 | Specs and plans | need approval, pre-approved | Pre-approved; go through every checkpoint without asking. |
| D7 | 2026-12-25 | Review agent | claude, codex, opencode, antigravity | `claude:claude-opus-5-6:high`, through the skill's `review_agent.py`. |
| D8 | 2026-12-25 | Publishing | publish, stop at the zip | Stop at a built and verified release zip. Never run `gh release create` or change the repo's visibility. (v1.0: superseded by D13.) |
| D13 | 2026-12-26 | Publish v1.0 | publish, keep private | The user played the build, found nothing wrong and said to publish, then clean up. Covers v1.0 only: later releases still need the user's say-so. |
| D9 | 2026-12-25 | Movie captions (`OPEN`, `MAP1`-`5`, `LNK1`, `END1`-`7`, `IVN2`) | re-encode STR frames vs runtime captions in `800167CC` | Runtime overlay captions in `800167CC` (pre-approved per D6): the 15 JP STR files total 177.45 MB, far above `patchaudit.py`'s 16 MB original-data limit if re-encoded. |
| D10 | 2026-12-25 | English for text the code draws from `FONT.TIM` cells | all as graphics; sentences through `DrawText`, words as graphics; everything through `DrawText` | Words (menus, panels, title options, keyboard) are redrawn in the font page; sentences (notices, memory-card messages, name prompts) go through `DrawText`. All as graphics needs 560 cells and the page has 337 to give (pre-approved per D6). |
| D11 | 2026-12-25 | A-Z cells of the original font | keep, overwrite | Overwrite: only the name keyboard and "OK? Y/N" used them, and both are redrawn. Digits and punctuation stay. |
| D12 | 2026-12-25 | Movie captions too long for their time on screen | shorten the English; hold the movie frame longer; both | Shorten: at most 2 rows and 20 characters per second (aim 15), checked by `batches.py lint`. A caption may stay up to 20 frames after the Japanese one has gone, never past the next one's start; the phase 7 hook must take that end from `batches.caption_until`. No frame is held, so movies keep their length and music sync (pre-approved per D6). |
