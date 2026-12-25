# Japanese drawn as graphics

Survey of all 128 TIMs and 21 movies (every TIM rendered and looked at; each movie sampled about 40 times), plus a first
tour of the title, party setup, map and first message. Battle, trading, saving and ending screens have not been toured
yet: do it with the phase 2 debug tool and add rows here.

## To redraw

| Id | Source | Japanese | Notes |
|---|---|---|---|
| mess | `MESS0`-`MESS5`, 52 TIMs | all story messages | see messages.md; transcribe, translate and render as text |
| labels | `ETC/FONT.TIM` rows 10-19 (`tbl/font_cells.txt`) | menu words: 進 戻 取消 決定？ 全員行動済 援軍 参 確認 / 移動 戦闘 交渉 計略 探す パーティ機能 依頼 斬 逃 / 名前 属性 性別 体力 武力 知力 魅力 装備 忠誠 勝利 上 書 一 / 目当て 銀粒 条件提示 宝箱 交換 誘う 失敗 捕 自 数 作 / 宴会 解雇 ターン終了 設定 ゲーム終了 新 再開 壊 人 / はい いいえ どこに？ 続 最初 始 何人 遊 容量 外 杯 共同 / 誰が？ 誰を？ 誰と？ 相手は？ 誰に？ 退却 断 大 渡 / 何を？ いくら？ 所持 価値 効果 成功 仲間 使者は？ / 倒 中 疲 様 下 / 電源 導 虚言 | drawn as whole rectangles; about 120 places in code store the v coordinate as an immediate, no table |
| cell lists | `(u16 u, u16 v)` lists in the EXE | see below | one sprite per cell, spaces included |
| title | `ETC/TITLE.TIM` | ファルカタ on the ribbon | the logo itself already reads "Falcata" |
| fin | `ETC/FIN.TIM` | つづく | "To be continued" |
| demo | `IVENT/IVN5.TIM` | お疲れさま！続きは製品版でお楽しみ下さい。 | trial-version card; use not traced |
| music | BIOS kanji font | 28 track names (`music_titles` in `tbl/text_tables.tsv`) | text, shown after `END7`; needs its own Latin glyphs or full-width Latin |

`ETC/OVER.TIM` (GAME OVER), `IVENT/IVN4.TIM` (FIN), `ETC/ICON.TIM` (DEF, OFE, VS, HP) and `FACE/KAO3.TIM` (NO EQUIP) are
already Latin. No other TIM has text.

### Cell lists - verified (decoded with `python -X utf8 tools/debug/celllists.py`; title menu seen on screen)

| Address | Text |
|---|---|
| 80012654 | 作戦を決めてください / フルパワー / とつげき / カウンター / かいふく / 退却 |
| 80012718 | OK？ Y／N |
| 800129B8 | 続きから始める / 最初から始める / セーブ　オン／オフ / 何人で遊びますか？ / 1 2 3 4人 / サウンドシステム / ステレオ / モノラル |
| 80012AE8 | 決定？ / すべてよろしいですか？ / はい・いいえ |
| 80012D00-80013040 | memory-card messages: insert a card, card full, file exists, can't load, format it?, yes / no |
| 80013144 | name-entry keyboard (kana) |

The decoder misreads some `80012D00`-`80013040` entries (junk between strings): those lists mix in another record type or
characters built from two cells. Trace the reader before extracting them.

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
