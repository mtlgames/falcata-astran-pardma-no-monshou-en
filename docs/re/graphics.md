# Japanese drawn as graphics

Survey of all 128 TIMs and 21 movies (every TIM rendered and looked at; each movie sampled about 40 times), plus a full
tour of all 39 screens with the phase 2 debug tool (title, memory-card error, options, party setup, chapters 1-5,
command menu, battle select/intro/field/tactics, trade, invite, stratagem/trick, banquet, treasure, status, dismiss,
old man, informant, name entry, duel, all-items event, suspend/FIN, game over, END6, END7 epilogue, ending FIN, music list).

## To redraw

| Id | Source | Japanese | Notes |
|---|---|---|---|
| mess | `MESS0`-`MESS5`, 52 TIMs | all story messages | see messages.md; transcribe, translate and render as text |
| labels | `ETC/FONT.TIM` rows 10-19 (`tbl/font_cells.txt`) | menu words: 進 戻 取消 決定？ 全員行動済 援軍 参 確認 / 移動 戦闘 交渉 計略 探す パーティ機能 依頼 斬 逃 / 名前 属性 性別 体力 武力 知力 魅力 装備 忠誠 勝利 上 書 一 / 目当て 銀粒 条件提示 宝箱 交換 誘う 失敗 捕 自 数 作 / 宴会 解雇 ターン終了 設定 ゲーム終了 新 再開 壊 入 / はい いいえ どこに？ 続 最初 始 何人 遊 容量 外 杯 共同 / 誰が？ 誰を？ 誰と？ 相手は？ 誰に？ 退却 断 大 渡 / 何を？ いくら？ 所持 価値 効果 成功 仲間 使者は？ / 倒 中 疲 様 下 / 電源 導 虚言 | drawn as whole rectangles or per-glyph SPRTs; about 120 places in code store u,v as immediates, no table (covers inline UI prompts seen on toured screens: `相手がいません`, `宴会を開きます。いくら使いますか？` / `最大`, `何かボタンを、おして下さい。` / `行動` / `性格`, `お疲れ様でした。 電源をOFFにして下さい`, `は滅亡しました…`, `終了`) |
| cell lists | `(u16 u, u16 v)` and `(u8 u, u8 v)` lists in the EXE | see below | one sprite per cell, spaces included |
| title | `ETC/TITLE.TIM` | ファルカタ on the ribbon | the logo itself already reads "Falcata" |
| fin | `ETC/FIN.TIM` | つづく | "To be continued" |
| demo | `IVENT/IVN5.TIM` | お疲れさま！続きは製品版でお楽しみ下さい。 | trial-version card; use not traced |
| music | BIOS kanji font | 28 track names (`music_titles` in `tbl/text_tables.tsv`) | text, shown after `END7`; needs its own Latin glyphs or full-width Latin |

`ETC/OVER.TIM` (GAME OVER), `IVENT/IVN4.TIM` (FIN), `ETC/ICON.TIM` (DEF, OFE, VS, HP) and `FACE/KAO3.TIM` (NO EQUIP) are
already Latin. No other TIM has text.

### Cell lists - verified (`tbl/cell_lists.tsv`, roundtrip in `tests/test_extract.py`)

| Address | Format | Text |
|---|---|---|
| 80012654 | `u16` (1x10) | 作戦を決めてください |
| 8001267C | `u16` (5x5) | フルパワー / とつげき / カウンター / かいふく / 退却 |
| 80012720 | `u16` (1x6) | OK？Y／N |
| 800129B8 | `u16` (2x7) | 続きから始める / 最初から始める |
| 800129F0 | `u16` (3x9) | セーブ　オン／オフ / 何人で遊びますか？ / 1　2　3　4人 |
| 80012A5C | `u16` (3x8) | サウンドシステム / ステレオ / モノラル |
| 80012AE8 | `u16` (3x11) | 決定？ / すべてよろしいですか？ / はい・いいえ |
| 80012D0C / 80012EC0 / 80012FB8 | `u16 xoff` + 15 `(u16 u, u16 v)` (stride `0x3E`: 7 + 4 + 2 entries) | memory-card messages (`xoff = trailing_blanks * 6` centering offset): 壊れています, 入れてください, 新しいメモリーカードです, いっぱいです, ファイルがありません, ファイルがあります, ロード中です / セーブできません, ロードできません, 上書きしてもよろしいですか, フォーマットしてよろしいですか / 容量は4です, はい　いいえ |
| 800131F4 | `u16` (240 cells) | name-entry keyboard (kana + A-Z + 4 footer buttons at `80013588`: 進む / 戻る / 決定 / 取消); `800135B4` holds the matching little-endian `u16` Shift-JIS output table |
| 80013794 | `u8` (3x14) | `名前を入れて！` / `どの名前を書き換えますか？` / `この名前はつかえません！！` |

Note: `tbl/font_cells.txt` row 15 col 19 (`u=228, v=168`) was corrected from `人` to `入` after touring `title_load_err`
and `name_entry` (`メモリーカードを入れてください`, `名前を入れて！`). No new TIM graphics with Japanese were found
across the 39 toured screens: all untoured UI strings above draw from `ETC/FONT.TIM` cells (or BIOS kanji on `music_list`).
In `advice` strings (`8001D8B4`-`8001D910`), inserted names are drawn by a second `DrawText` call over the blank cells.

## Movies - verified (decoded with ffmpeg)

STR, 320x240 (`END1`-`END4` 320x176), Japanese burned into the picture. The audio has not been checked for voices.

| File | Frames | Japanese |
|---|---|---|
| OPEN | 1795 | opening poem, about 8 cards; ファルカタ ribbon |
| MAP1-MAP5 | 140-339 | chapter cards: 第一章 ミクトランの使者, 第二章 大国の影, 第三章 ミクトランテクトリ, 第四章 統王ザッハーク, 最終章 歴史の中で |
| LNK1 | 125 | the chapter 1 card again, held and faded out |
| END1-END4 | 270-290 | end-of-chapter narration, 4-6 captions each |
| END5, END6 | 895 | good and bad ending narration |
| END7 | 1816 | epilogue (about 14 captions), credits in Latin letters, 株式会社ガスト |
| IVN2 | 435 | map briefing, about 9 captions |
| IVN1, LNK2-LNK5 | 60-660 | none |
| LOGO | 348 | GUST maker logo with small red kana; leave |

- All use 2336-byte Mode 2 sectors in the tree (convert with the skill's `str2352.py`), except `LNK1`-`LNK5`: 2048-byte
  sectors, no audio.
- `80019078` plays every movie in story order and nothing calls it: a ready-made QA hook.
- **Caption plan (Phase 5, D9):** the 15 Japanese STRs total **177.45 MB** on disc (`OPEN` 40 MB, `END7` 40.5 MB,
  `END5/6` 40 MB, `IVN2` 9.7 MB, `MAP1`-`5`/`LNK1`/`END1`-`4` 47.4 MB), well over `patchaudit.py`'s 16 MB carry limit
  if re-encoded. Instead, render runtime English captions/subtitles via the STR player loop (`800167CC`) in Phase 7
  (zero original footage carried in the patch).
