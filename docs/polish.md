# Polish

Minor review findings, to settle in phase 7 before the final text is locked: apply (`batches.py fix`) or reject, then tick.
A changed line needs a fresh story verdict for its chapter (`tools/review.py story NN`, then `qa_gate.py verdict`).

## 01_chapter_1_the_envoy_from_mictlan

- [x] (applied) `ME110_p3` - ？ん、どこかで見たような… (the soldier starts to recognise something about the party) - "something about this looks familiar" has no clear referent for "this", so the scene's closing sting is soft. Keep it vague about whether he means the clothes or the people. - Suggested: `Huh? Wait, I've seen that somewhere before...`
- [x] (applied) `ME110_p3` - お前はどこの隊だ？ - "you lot" is British, while the same man says "bums" (p0) and "Man" (p2). - Suggested: `What unit are you guys from?`
- [x] (applied) `ME107_p0` - アストランテクトリは今、我に戦えとご宣託された - "bids us fight" drops the oracle (ご宣託), one of Tzacol's listed voice markers, at her most priestly moment. - Suggested first two rows: `As foretold, Mictlan desires Astran itself! / Now Astrantecuhtli's oracle bids us fight!` (still 4 rows in total)
- [x] (applied) `ME108_p0` - 天はミクトランがご支配なされる様じゃ - this answers `OPEN_05` ("The victor, to be lord of heaven"), but "The heavens shall be ruled by" blurs the echo. It also drops her 様じゃ. - Suggested: `It seems Mictlan shall now be lord of heaven...`
- [x] (applied) `ME109_p1` - 南門の奥で - "deep inside the south gate" sounds as if the king is inside the gate itself. - Suggested: `somewhere beyond the south gate`
- [x] (applied; remaining row-length notes pass pixel width gate) `ME109_p2` - 他の軍についたやつら - "the ones who joined the other armies" doesn't make clear that these are his own countrymen. - Suggested: `I wonder how our fellows / who joined the other armies are doing.` Row lengths: these rows run well past the guide of about 45 characters. If the pixel-width gate already passes them, ignore this. `ME108_p0` row 1 (55): `...Ahh, it seems our Tecuhtli / did not grant us his aid.` (uses the free fourth row) `ME110_p2` row 2 (54) and row 1 (50): rewrap to three rows. `ME109_p1` row 3 (52) and row 2 (50): rewrap to four rows. `ME107_p0` row 4 (52): the page is already at 4 rows, so it would need a trim, e.g. `Drive Mictlan out!` `ME101_p0` row 4 (51): `I have gathered you to search the countryside / and learn the truth of an ill-omened rumor.` Note on order, not a translation fault: `ME109` and `ME110` show Samangan already occupied, but in this file they come before `END1_04` and `END1_05`, where the party first reaches the city. The synopsis places these scenes in occupied Samangan, which is chapter 3, so they may belong in that chapter's file.

## 02_chapter_2_shadow_of_a_great_nation

- [x] (applied) `ME204_p1` - お前らの仲間を助けるつもりはなかったが - This is the payoff of Dastan's trick in ME203_p1 ("Your friends should be there, too"). The current line reads as a general disclaimer, so the contrast between "our friends" and "your friends" is weak. - Suggested: `It wasn't your friends / we were trying to save, you know.`
- [x] (applied) `ME208_p2` - どこかで見たような… - Rostam only half-remembers the crest, but "I've seen it somewhere before" is a flat statement. This is one of the planted hints that should stay as vague as the Japanese. - Suggested: `...? / That crest... I feel like I've seen it before... / Now where was it?`
- [x] (applied) `ME209_p2` - いや、どこかで見たような… - Same problem with the faces; the "maybe...?" on the next page softens it only partly. - Suggested: `No, wait. I feel like I've seen them somewhere...`
- [x] (applied, shortened for D12) `END2_01` / `END2_02` - 行き着いた都市も / 暗黒に呑まれ、…たどろうとしている - The first caption ends on a dangling "It, too,". The tense then jumps from "reached" to "is swallowed" with nothing to mark the move to the present. - Suggested: `Driven from their homeland, / they reached a city. Now it, too,` + `is being swallowed by darkness, / about to share Astran's fate.`
- [x] (applied) `END2_04` - 戦況をうかがうことになる - "Flees into the ruins ... to see which way the battle turns" makes watching the battle the reason for fleeing. The Japanese has them flee, then lie low and watch. - Suggested: `and waits to see / which way the battle turns.`

## 03_chapter_3_mictlantecuhtli

- [x] (applied) `ME308_p2` - The insolent army that styles itself envoys of the light, with its hateful sorcery and gold worship... (one run-on sentence, broken off when he notices the party). Problem: "An outrageous army" reads as if a new army is being introduced, but 軍は continues the Tahmuras army from p1. The full stop after "light" also weakens the cut-off that sets up "don't they sound kind of like you?" Suggested EN: `That insolent army, calling themselves / envoys of the light, with their hateful / sorcery and their wicked worship of gold...`
- [x] (applied) `ME304_p0` - The Tecuhtli is (おられる, reverent) east of the temple. Problem: the flat "is" loses the leader's reverence, which ME305_p0 "Is His Majesty within?" keeps. Bare "Tecuhtli" may also briefly suggest Astran's own god-king, though the Japanese has the same ambiguity, so keep the term. Suggested EN: `The Tecuhtli resides east of the temple. / There are four gates on the way, so all / we can do is attack and break through.`
- [x] (applied) `END3_03` - It was the king of the land of the dead, Mictlan. Problem: the Japanese uses ミクトラン as the king's name. In English, "the land of the dead, Mictlan" reads as the name of the land, so the chapter's last beat names a place instead of the person the party was seeking. Suggested EN: `Mictlan, king of / the land of the dead.` Using "Mictlantecuhtli" would echo the chapter title more strongly, but it departs from the source, so that is the controller's call.
- [x] (applied, tightened to fit 4-row mess_page_last) `ME301_p3` - Those whose homes burned are camping in the square. Problem: "Those who got burned out" can be misread as exhaustion. Suggested EN, first three rows: `Security's tight, you see. Everyone's shut up / indoors. Those who lost their homes to the fire / are sleeping in the square.` The rest of the page would need rewrapping within 5 rows.
- [x] (applied) `ME309_p0` - What, you lot after treasure too? Problem: the full, neutral question is stiffer than the casual looter of p1-p3 (あらされちまった). Suggested EN: `What's this? / You lot after treasure, too?`
- [x] (applied) `ME309_p1` - This was all shops, so it got ransacked first. Problem: "it got looted first of all" is awkward, and "it" has no clear antecedent. Suggested EN: `Then there's nothing for you around here. / Used to be a lot of shops, / so this place got picked clean first.`
- [x] (applied) `ME309_p3` - A legendary jewel, or something like that... Problem: "the legendary jewel" points to one specific jewel the player should know. とか is only a wistful example. Suggested EN: `Some legendary jewel, say...`
- [x] (applied; ME310_p3 passes pixel width gate) `ME308_p0` - This city is impregnable; it had never once fallen. Problem: "is impregnable" clashes with "had never once fallen", spoken after the city has fallen. Suggested EN: `This city was meant to be impregnable. / It was attacked time and again, / but it had never once fallen.` Row length: `ME310_p3` row 1 is 53 characters, and several other rows run to about 50, against the guideline of about 45. I can't measure pixel width from this text, so confirm these with the width gate.

## 04_chapter_4_high_king_zahhak

- [x] (applied) `ME401_p1` - ずいぶんと暴れたらしいな - Zahhak's first three lines all use "hell" ("serious hell", "Who the hell", "What the hell?" in ME402_p0), so his coarseness sounds like a tic. The style reference fixes the one in ME401_p2, so change this one. - suggested EN: `I hear you went on quite a rampage.`
- [x] (applied) `ME405_p1` - 俺らの国をとられたらくやしいだろう - The plural "our countries" weakens Zahhak's appeal to a shared home, the point of 俺ら. - suggested EN: `You'd hate it too, wouldn't you, if a / bunch like that took our land?`
- [x] (applied) `ME407_p0` - ハスの連中の仲間だろ！ - "are you not!" reads as a typo in English. - suggested EN for that row: `You are with that lotus bunch, are you not!?`
- [x] (applied) `ME407_p2` - イナカモノがなにしてんだよ！ - Same problem: a question ending in a bare "!". - suggested EN for that row: `What are you bumpkins doing here!?`
- [x] (applied) `ME410_p1` - 大きな、避けられない、戦いの中にあります / この戦いは… - "Battle" sounds like the single fight on screen. The next page says it ends when one of the two kings falls and that the north comes after, so the leader means the war. - suggested EN: `We are in the midst of a great / war that cannot be avoided. / We must bring this war to an end, and soon.`
- [x] (applied, shortened for D12) `END4_03` - タフムーラスを迎える統合軍 - The narrator moves from past tense (END4_01, END4_02) to present ("awaits"). The Japanese ends on a noun, so this may be deliberate. If not, match the two captions before it. - suggested EN: `The Unified Army awaited Tahmuras, the brutal / northern war-state that called itself the Army of Light.`

## 05_final_chapter_in_the_midst_of_history

- [x] (applied) `ME503_p1` - うれしいような複雑な気分だ, Fravag is half glad, half troubled - The line reads stiffly at his most personal moment. It is also one row of 51 characters, over the guide of about 45. - `Part of me is glad, / and yet my feelings are mixed.`
- [x] (applied) `ME504_p0` - the tale is popular and so still told, but its author is known - "but we even know who wrote it" muddles the contrast. His point is that this is a known piece of fiction, not a myth. - `The tale of Astran is the work of a / poet. It is popular, so it is still told / today, yet we know very well who wrote it.`
- [x] (applied) `ME505_p1` - 動けんなあ, weary resignation - "We can't move." is a flat report. The drawn-out なあ sets up the tired joke that closes the page (こんなのばっかしだな). - First row: `Can't move a muscle, can we...` (rest unchanged)
- [x] (applied) `ME505_p2` - ご苦労, Ahriman's dry mock thanks to people he has just trapped - "Well done. But..." can pass for real praise, which softens his cold irony. - `Heh heh heh. / So much effort. But I'd thank you / not to underestimate me. / You will come with me.`
- [x] (applied) `ME507_p1` - crush Tahmuras again at Samangan - The voice is fine, but the second row is 50 characters. - `Now is the time to avenge our ancestors! / Here in Samangan, / we'll crush Tahmuras once again!`
- [x] (applied) `ME508_p1` - …お前はアストランの戦士なのですね？, Tzacol slowly recognises one of her own - "are you not?" sounds like a challenge, so the dawning recognition is weaker. The leader's "Yes!" also answers a plain question better. - `...Then you are truly / a warrior of Astran?`
- [x] (settled by the D12 rewrite, which names Astran) `END7_05` - 歴史があったのだ, closing the account of Astran's founding - "its" points back two captions to Astran, but the nearest noun is "republic". - `ruled the native people, / and built his ideal republic. / Such was / Astran's history.`

## 06_map_events_and_searching

- [x] (applied) `informant_deals_010` - あかくもえるたいよう、そこに… - Lines 004-011 are direction hints running clockwise from north, so this one must mean west (the setting sun). "The sun, burning red" can also be read as sunrise, which is 006 (east), or as midday. The Japanese is nearly as vague, so this is optional. - suggested: `The sun, sinking red... / There lies the thing / you seek...`
- [x] (applied) `story_lines_034` - あそこにいけばミクトランにあえるだろう - "Meet Mictlan" makes Mictlan sound like one person's name. Elsewhere it is the invaders or the land of the dead. "Find" works for both and gives nothing away. - suggested: `If we go there, / we should be able / to find Mictlan.`
- [x] (applied) `event_notes_012` - せいこうだ！このつぎも… - The speaker hopes to succeed again. "And next time..." trails off with no clear sense, and sounds too close to the draw line 025 ("Next time, though..."), which means the opposite. - suggested: `It worked! Next / time, too...`
- [x] (applied) `search_talk_027` - わかった…。いずれまたあおう - わかった (accepting the refusal) and そうか in 028 both became "I see", so two of the three rejected-recruit replies open the same way. - suggested: `All right... / We'll meet again.`
- [x] (applied) `oldman_tips_015` - ひまがあったらさがすことじゃな - The じゃな is lost, so the old man sounds neutral here, while his neighbouring じゃ lines (012, 018) keep "eh" or "mind". - suggested: `Got time? Go searching, / eh. The more silver, / the better.`
- [x] (applied) `story_lines_068` - まぁ、だれでもいい。つぶしてやるからかかってこい！ - "I'll crush you, so come on!" follows the Japanese clause order and weakens the taunt after the laugh in 067. - suggested: `Well, any of you / will do. Come on, / I'll crush you!`

## 07_diplomacy

- [x] (applied) `deal_mood_018` - まかせてもらおうかな, easy confidence one step below certain - "How about you leave it to me?" reads as a tentative suggestion. It sounds less sure than 017 "without fail", so the ladder dips just before the top. - `Just leave / this one to me.`
- [x] (applied) `recruit_offer_003` - なかまになってあげよう, joining as a favour to you - "I suppose" makes the speaker reluctant, where the Japanese is patronising. - `I'll be kind / and join you.`
- [x] (applied) `recruit_offer_004` - ちからになってやろう, the haughtiest of the five offers - "I shall lend you my power" nearly repeats 002 "I'll lend you my strength", so two different attitudes read as one. - `You may count / on my help.`
- [x] (applied) `farewell_019` - ほんきなのか！やめてくれよ！, a shocked, casual plea - "Please don't!" is a little polite and mild after "Are you serious!?". - `Are you serious!? / Don't do it!`
- [x] (rejected: verified in psx.asm 80067b58 `slti $v0,$v0,3` that only trade_talk 000-002 draw an item name; 018 is plain padding) `trade_talk_018` - また＿＿ / きかいがあれば - The Japanese shows a gap on row 1, but the English prints "If there's" there and leaves no space. The sentence reads naturally without a name, so the gap may be plain padding, but I can't tell from the text alone. Check in the game that nothing is drawn there. - If it is padding, keep the current line. If a name is drawn, row 1 must leave its position clear, as in 000-002.

## 08_battle

- [x] (applied) `attack_mood_004` - なんとかかてそうだな, "looks like we'll manage to win" - This sits in the favourable tier, between "a bit dull" (003) and "80 percent our way" (007). "If only just" reads as even odds, on a par with 010 "It'll be close", so the ladder dips. The Japanese is also a little hedged here, but less sharply. - `Looks like we can / manage a win.`
- [x] (applied) `defend_mood_015` - ムッ, ざんねんだが にげよう - ムッ is a huff of annoyance. "Hmm..." makes it calm pondering and loses the grudging tone. - `Hmph! It's a shame, / but let's run.`
- [x] (applied) `duel_talk_020` - ・・・むむ、おまえはいったい - The speaker is taken aback by the opponent's strength. "Hmm" sounds merely curious. - `...Ngh! Just / what are you?`
- [x] (applied) `tactic_counter_003` - いくさにかつには たおされずに てきをたおせばいいのだ - いくさ is "battle" everywhere else in the chapter (`attack_mood_009`, `013`, `019`, `battle_timeout_000`), and this is a proposal inside one battle. The deadpan truism itself works well. - `To win a battle, just / beat them without / being beaten.`
- [x] (applied) `tactic_rest_002` - まだまだわからん。ここでしょうきゅうを - "Let's take a break" is too modern and casual for a gruff field commander. - `Nobody can tell / how this will go yet. / Let's rest for now.`
- [x] (applied) `tactic_morale_dn_001` - うまくだまして… - "Fool them well" is unidiomatic and blunts the sly trailing-off. - `Some of them seem / to lack spirit. If we / trick them well...`
- [x] (applied) `battle_talk_022` - しくじったか / ……。 - The two ellipses are run together as six dots on one row, which looks like a typo. The Japanese gives the stunned silence its own row. - `I've blundered... / ...`

## 09_names_and_menus

- [x] (applied) `notice_21` - 試合を断ります。よろしいですか？ - "Refuse the match." reads as an order to the player, and then "Is that OK?" asks about it. The sibling confirmations (`notice_15` to `notice_17`) state what is about to happen. - `Refusing the match. / Is that OK?`
- [x] (applied) `notice_18`, `notice_19` - 宴会を開きます。 - "Let's hold a feast." is chummier than the neutral system voice of the other notices, and in `notice_19` it sits oddly before "Is that OK?". - `Holding a feast. / How much to spend?` and `Holding a feast. / Is that OK?`
- [x] (rejected: kept "Whom?" to distinguish from label_head_ask_02 "Who?") `label_head_ask_01` - 誰を？ - "Whom?" is stiffer than "Who with?" (`label_head_ask_03`) and than the notices ("Who will you send?", "Who will you remove?"). If "Who?" would be confused with `label_head_ask_02` (誰が？), keep it as it is. - `Who?`
- [x] (rejected: "Fairies' Signpost" is 17 chars and overflows the 16-char sky panel) `music_titles_027` - 妖精達の道標 - the plural 達 is lost, so it sounds like one fairy's signpost or a signpost with a fairy theme. - `Fairies' Signpost`, with the leading spaces cut from 4 to 2 to stay centred.
- [x] (applied) `tactics_prompt_00` - 作戦を決めてください - this full-sentence prompt has no end punctuation, while the notices and Memory Card messages do. - `Choose your tactics.`

## Left over from the first review round

- [x] (rejected: Furia/Guas/Sasaran match the katakana cleanly per D2) `char_names_111` Furia, `char_names_118` Guas, `char_names_122` Sasaran - spellings the reviewer questioned (111: "Julia"?). Check against `glossary.md`.
- [x] (rejected: already ruled in glossary.md §Decisions) `force_names_002` Gal Flame - reviewer unsure of the reading. Check against `glossary.md`.
- [x] (applied: "Yes / No", with phase 7 highlight on Yes vs No) `mc_err_3_01` - はい　いいえ - "Yes No" with one space reads as one phrase. "Yes / No", or place the words where the cursor sits.
- [x] (applied as " Thieves' Feast" to fit 16-char sky panel; "Feast for Thieves" is 17 chars) `music_titles_002` - "Feast for Thieves" (宴 is "Feast" everywhere else). It needs 2 leading spaces less to fit one row.
- [x] (rejected: "In the Midst of History" matches 歴史の中で and synopsis) `MAP5_01` - 歴史の中で - "In the Midst of History" now; the reviewer also offered "In the Tide of History".

## From the story reviews after the caption rewrite

Points that repeat an entry above are left out. Caption suggestions fit the D12 limit by the reviewer's count: run `lint`.

- [x] (applied) `OPEN_06` - よみがえる - "awakening" loses the echo of "rise again" in `ME101_p1`. - `The souls of warriors, / rising once more...`
- [x] (applied) `ME109_p2` - 死んじまったかな… - too flat. - end of the page: `Maybe they've gone and got themselves killed...`
- [x] (applied) `ME201_p0` - 根の国ではなかったのか？ - "underworld" here, "land of the dead" in the glossary. - `Wasn't Samangan supposed to be / the land of the dead?`
- [x] (applied) `ME203_p3` - あいつらを捕まえて場所を聞こう - "where it is" has nothing to refer to. - `Let's catch some guards and / make them tell us where the camp is.`
- [x] (applied) `END3_03` - 死者の国の王 - "king of the dead" drops 国, the idea chapter 5 overturns. - `the king of the land of the dead, / Mictlantecuhtli.`
- [x] (applied) `ME306_p0` - Kainak sounds neutral in his warning. - `Say, is it you lot they're after? / I heard the High King's assassins were / on the move, but surely not, eh... / Once they've marked you, you're done for.`
- [x] (applied) `ME307_p1` - "Dressed just like you got caught" can be misread. - row 2: `They caught some people dressed just like you.`
- [x] (applied) `ME310_p0` - あーあ is resignation, and "either" points to nothing. - `Oh, great. They got us good. / If it falls this easy, guess Samangan's / no great place to make a living after all.`
- [x] (applied) `ME402_p0` - the third "hell" in Zahhak's first four lines. - `Huh? What? Is there / even a place called that?`
- [x] (applied) `ME402_p2` - long last row. - `Either way, I believe execution is fitting.`
- [x] (applied) `ME409_p0` - the bare "!" at the start looks like a typo. - `Ah! Are you not children of Astran?`
- [x] (applied) `END4_02` - "Its might" can read as the war's might. - `The frontier's might joined the High King, / drawn into one strong thread.`
- [x] (applied) `END7_04` - なのり - "as" is a weak word for passing himself off as the god. - `A routed soldier, posing as / Astrantecuhtli,`, though it drops "Once"
- [x] (applied) `END7_08` - 競争もなく - "Untested" is cryptic at this speed. - `Children died; without rivalry, / all were weak.`
- [x] (applied) `ME508_p0` - 我々と共に！ - loses the echo with "Stand with us" in `ME508_p2`. - `Stand with us! / Are we not warriors of Astran?`

## From the phase 6 harness review

- [x] (applied, gfx redrawn) `label_head_ask_09` - 確認 - "Confirm" also heads the character status page (パーティ 確認), where nothing is confirmed. - `Check` works
  on both screens; redraw with `tools/gfx.py draw`.
- [x] (applied, added 計略/けいりゃく to glossary.md) `oldman_tips_004` - けいりゃく - "trickery" hides that the tip means the menu command 計略, "Plot" (`label_head_cmd_3`). -
  `Without an expert / in plots, you're in / for a hard time.`, and add 計略 / けいりゃく to `glossary.md`.
