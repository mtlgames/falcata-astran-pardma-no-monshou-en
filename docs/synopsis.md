# Synopsis - Falcata: Astran Pardma no Monshou

Who is who, the plot in story order, and what must stay hidden until when. `tools/batches.py chapters` reads the
`scripts:` lines: each word is an id pattern, in story order.

A strategy game: each turn the party moves on a city map, searches, trades, recruits, tricks and fights. Story pages
(ME###) show a portrait and text; movies between chapters have captions drawn into the picture. Most other lines are
stock barks that any of 243 characters can say.

**Late reveal (chapter 5, do not hint earlier):** Astran is no divine city. A defeated northern lord, Siyamak of Kabul,
fled into a closed valley five generations ago and played the god "Astrantecuhtli" to the natives. The "Mictlan" and the
"land of the dead" are only the outside world. Hints the Japanese itself plants (old-fashioned speech, the crest seen on a
mural, "envoys of the light", the war of 150 years ago) must stay as vague as they are.

## Chapter 1 The Envoy from Mictlan
Astran, a farming valley walled off from the world, worships the Tecuhtli. High Priestess Tzacol sends the party to look
into strange cries. An army that the prophecy calls Mictlan arrives; tribute fails; Astran falls. The survivors flee
beyond the outer wall, which they believe to be the realm of the dead, and reach Samangan.
ME109 and ME110 are idle talk by soldiers (Turan mercenaries among them) met in occupied Samangan.

scripts: OPEN_* LNK1_* ME10* ME110* END1_*

## Chapter 2 Shadow of a Great Nation
In Samangan the party are vagrants, hunted by the guards. Dastan, a drifter they saw earlier that day, gives them "tips"
so that they free his friends. They meet Kaveh and Amuel, a fugitive soldier who finds their speech a hundred years old.
A great army attacks and Samangan falls.

scripts: MAP2_* ME2* END2_*

## Chapter 3 Mictlantecuhtli
Samangan is occupied by the High King's army. The party takes the High King for Mictlantecuhtli, lord of the dead, and
wants to beg him for their country back. The old informant Kainak lets them believe it. The High King's assassins, the
Shadow, catch them.

scripts: MAP3_* ME3* END3_*

## Chapter 4 High King Zahhak
The High King is Zahhak, a rough and cheerful conqueror, with his cold masked aide Ahriman. Zahhak has never heard of
Astran except as a myth, likes the party's magic, and takes them to war against Afrasiab of Turan. The chronicler Sarathi
sees a likeness to northerners of 150 years ago. The party finds Tzacol fighting on the other side and wins her back.
IVN2 is Zahhak's own briefing on the war.

scripts: MAP4_* ME4* IVN2_* END4_*

## Final Chapter In the Midst of History
Fravag, a general of the invading Tahmuras, visits alone at night: the party's crest is his family's. The truth about
Astran comes out. Then the last war against Jamshid, the self-styled Holy Sage-King, or, if the party changes sides,
against Zahhak. END5 is the ending where the Unified Army wins; END6 is the bad ending, told in Jamshid's propaganda
voice; END7 is the epilogue, told by a cool, slightly bitter historian.

scripts: MAP5_* ME5* END5_* END6_* END7_*

## Map events and searching
Stock lines on the map, in no fixed order: `story_lines` belong to story battles of all chapters, `advice` is a party
member proposing a move, `oldman_tips` and `informant*` are the old informant.

scripts: ME001_* advice_* story_lines_* event_* item_* search_talk_* oldman_tips_* informant_*

## Diplomacy
A ladder of moods per action, from hopeless (000) to certain (last), then the talk with the other side.

scripts: deal_mood_* invite_mood_* farewell_* leader_offer_* ally_* recruit_offer_* captive_* invite_talk_* trade_talk_* trick_* steal_mood_* move_mood_*

## Battle
Moods before attack and defence, duels, tactics proposals and shouts.

scripts: attack_mood_* defend_mood_* duel_* tactic_* battle_*

## Names and menus

scripts: char_names_* force_names_* type_names_* class_names_* member_label_* music_titles_* save_title_* help_* setup_* money_labels_* name_* personality_* label_* notice_* goodbye_* fallen raid_* trade_ask spend_ask recruit_ask tactics_* ok_yn_* title_* confirm_* mc_err_*
