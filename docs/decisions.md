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
| D8 | 2026-12-25 | Publishing | publish, stop at the zip | Stop at a built and verified release zip. Never run `gh release create` or change the repo's visibility. |
| D9 | 2026-12-25 | Movie captions (`OPEN`, `MAP1`-`5`, `LNK1`, `END1`-`7`, `IVN2`) | re-encode STR frames vs runtime captions in `800167CC` | Runtime overlay captions in `800167CC` (pre-approved per D6): the 15 JP STR files total 177.45 MB, far above `patchaudit.py`'s 16 MB original-data limit if re-encoded. |
