# Glossary - Falcata: Astran Pardma no Monshou

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
`tools/batches.py check` enforces the tables below, plus every name in `script/exe_names.json` (243 people, forces, items,
classes): that file is the one source for a name that is not listed here.

## Rulings (options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated, after a name (Zahhak-sama). Name order: Western (given name first). A title with 様 and no
  name becomes the plain English title: 司祭様 = High Priestess, 姫さま = Princess.
- Romanisation source: official English names, else an earlier fan patch, else Hepburn without macrons. This game's names
  come from the Shahnameh, the Avesta, Aztec myth and maps, so the usual English form of the source name wins over a
  letter-by-letter Hepburn one (Zahhak, not Zahhaku; Nagyvarad, not Najivarado).
- Credits: English.
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening. STR, INT, HP and CHA are the
  usual names of those stats, not abbreviations.
- Sound effects and cries: English equivalents (Gah!, Gwaaah...).

## Style rules
- Plain ASCII. ・・・ and … -> ..., ！？ -> !?, ― -> --, 『』 -> '...'.
- Speech has no quotation marks: a portrait or a speech cloud shows who speaks, and the Japanese opens 「 without closing
  it half of the time. A name written above the line in the Japanese stays, with a colon ("High Priestess:").
- The advice, mood and battle lines are said by any character, man or woman, high or low: keep each line's own register
  (rough, humble, old) and never write he/she for the speaker.
- A gap (＿＿) is a name the game draws at a fixed place. Never attach 's, a comma or a, an, the to it. Item events and
  advice have their name positions in `tbl/name_slots.json`.
- Old people (じゃ, のう, わし): "eh", "lad", "mark my words", never flat. Priestly speech (Tzacol): solemn, slightly
  archaic, no thee or thou. Rough men (ぜ, やがる, めえ): contractions, "'em", "damn".

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ザッハーク | Zahhak | | the High King; also his army and class; brash, rough, laughs a lot; the party takes him for Mictlantecuhtli | Zahak, Zohak |
| ツァコル | Tzacol | | High Priestess of Astran, a young woman with old-fashioned speech | Tsakol |
| ダスターン | Dastan | | the drifter who helps in chapter 2, breezy | Dustan |
| カーヴェ | Kaveh | | comrade freed in chapter 2 | Kave, Kaave |
| ジャムシード | Jamshid | | king of Tahmuras | Jamsheed |
| ジャム | Jam | | short for Jamshid, END5 only | |
| アフラースィヤフ | Afrasiab | | King of the Steppe, Turan | |
| アハリマン | Ahriman | | Zahhak's masked aide, head of the Shadow | |
| フラワグ | Fravag | | Tahmuras general who defects in chapter 5 | Frawag |
| スィヤーマク | Siyamak | | Fravag's ancestor, lord of Kabul, the likely founder of Astran | |
| サーラティ | Sarathi | | Zahhak's army chronicler, chapter 4 | |
| ターズ | Taz | | thief freed in chapter 2 | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| アストラン | Astran | | title spelling | Aztlan, Astoran |
| ミクトラン | Mictlan | | the invaders, and the land of the dead | Miktlan |
| サマンガーン | Samangan | | the great city, "forest of citrine" | |
| トゥラーン | Turan | | the steppe nomads in the east | Tooran |
| タフムーラス | Tahmuras | | the northern war-state, "Army of Light" | Tahmurath |
| カーブル | Kabul | | | |
| アルヤナ・ワエージャフ | Airyana Vaejah | | Avestan homeland of the Aryans | |
| 黄水晶の森 | forest of citrine | | epithet of Samangan | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| テクトリ | Tecuhtli | | Nahuatl "lord": Astran's god-king | Tekutli, Tectli |
| ミクトランテクトリ | Mictlantecuhtli | | lord of the dead | |
| アストランテクトリ | Astrantecuhtli | | Astran's god, in truth its founder | |
| パードマ | Pardma | | title spelling; the red lotus of the crest | Padma |
| 紅蓮華の紋章 | red lotus crest | | | |
| 統王 | High King | | Zahhak's title | |
| 蛇王 | Serpent King | | Zahhak's nickname | |
| 賢聖王 | Holy Sage-King | | Jamshid's title | |
| 統合軍 | Unified Army | | | |
| カゲ | Shadow | | Zahhak's assassin unit | |
| ルミン | vagrant / vagrants | | 流民, the guards' word for the homeless and the party's own | |
| 情報屋 / じょうほうや | informant | | | |
| 光の使者 | envoy of the light / envoys of the light | | | |
| 統合戦争 | Unification War | | | |
| ギン / ぎん | silver | | the currency, 銀粒 = silver | |
| 計略 / けいりゃく | plot / plots | | the menu command | |
| えんぐん | aid / reinforcements | | | |
| HP | HP | | | |

## Decisions from earlier batches
- search_talk_042 ムーンリング -> Rune Ring: a slip in the source. Lines 033-047 name the fifteen items in item order; this
  is the tenth, ルーンリング, and Moon Ring already has line 037.
- プレカタール -> Pre-Katar and ハリストーン -> Hari Stone: made-up names, kept as they sound (ハリ may be 玻璃, crystal).
- やけたロール -> Burnt Roll: a scroll (まきもの in search_talk_040).
- ナゾのジジィ -> Odd Geezer: "Mystery Geezer" is wider than the 64 px name plate.
- シタラ, シターレ, シートラー -> Sitara, Sitare, Sitra: the Persian for "star", and Hepburn "Shi" reads badly here.
- ベビーピアス -> Tiny Stud: "Baby Stud" has a second reading in English and "Baby Earring" does not fit 68 px.
- ヘイスト -> Heister: a kind of robber among Thief, Burglar and Bandit, so "heist" and not "haste".
- シャクロー Shaclaw, アーバーン Auburn, ガル・フレイム Gal Flame, トラープ Torap: made-up or untraced names, as they sound.
- Village and mercenary names were taken from an atlas by the game's writers (Kemalpasha, Irapuato, Chicoutimi): the real
  place's spelling wins (Temouchent, Cocconato, Ostellato, Kishangarh, Gujarat, Chinon).
- 取消 on the name keyboard -> Undo: a full word that fits the two cells of the button.
- フラワグ is written Fravag, like フラワーギー Fravagi: the Bundahishn pair Fravak and Fravakain.
