# Review of the Tajik draft: Job, Psalms, Proverbs, Ecclesiastes, Song of Songs (Dec 21, 2026)

Method: every verse was read beside the word-by-word English glosses of the Hebrew in the ORIG line. The Hebrew words themselves, and the BSB and KJV, were looked at only for doubtful places, not verse by verse. Then the whole text was checked by script: key terms by Strong's number against the glossaries, names against the other books, 80-odd New Testament quotations, numbers, Selah, negatives and rare spellings. tools/check.py reports no problems. tools/lint.py shows only speeches that run across chapters and natural repetitions.

Total: 4785 verses read, 29 verses corrected.

## Job: 1070 verses read, 8 corrected

- 8:7: Ва ибтидои ту хурд мебуд, аммо -> Ва ибтидои ту хурд буд, аммо (tense: a plain past, not a habitual or unreal form)
- 21:20: нобудшавии ӯро бубинад -> нобудшавии худро бубинад ("his own" destruction; ӯро could mean another person's)
- 24:8: аз набудани паноҳ сахраро ба оғӯш -> аз набудани паноҳ харсангро ба оғӯш (tsur is харсанг (glossary); сахра is sela)
- 26:12: Раҳабро мекӯбад -> Раҳабро кӯфт (tense: both verbs are perfect)
- 32:9: На танҳо бузургон ҳакиманд, ва на танҳо пирон инсофро мефаҳманд. -> На бузургонанд, ки ҳакиманд, ва на пиронанд, ки инсофро мефаҳманд. (addition: "only" is not in the Hebrew)
- 34:4: Он чиро, ки дуруст аст, барои худ -> Инсофро барои худ (key term mishpat, repeated in verses 5 and 6)
- 34:6: Бар зидди ҳаққи худ дурӯғ -> Бар зидди инсофи худ дурӯғ (key term mishpat, as in verse 5)
- 39:28: дандонаи сахра ва паноҳгоҳ -> дандонаи сахра ва қалъа (metsudah is қалъа (glossary); паноҳгоҳ is misgab)

## Psalms: 2461 verses read, 7 corrected

- 29:6: Сирюнро -> Сирйӯнро (name as in Deuteronomy 3:9)
- 40:2: бар харсанг гузошт -> бар сахра гузошт (sela is сахра (glossary); харсанг is tsur)
- 68:4: барои он ки бар абрҳо савор аст, роҳ тайёр кунед -> онеро, ки бар абрҳо савор аст, баланд хонед (wrong meaning beside the BSB, KJV and the ORIG gloss "lift up"; "prepare a way" is another sense of sollu)
- 83:9: Сисаро -> Сисеро (name as in Judges, 1 Samuel and the main glossary)
- 90:12: дили ҳаким ба даст -> дили боҳикмат ба даст (the noun hokmah: "a heart of wisdom")
- 119:112: Дили худро ба ба ҷо овардани фароизи ту моил кардаам, то абад, то охир. -> Дили худро моил кардаам, то фароизи туро ба ҷо оварам, то абад, то охир. (grammar: doubled ба)
- 127:2: нони ранҷро мехӯред; ӯ ба маҳбуби -> нони ранҷро мехӯред; ҳамин тавр ӯ ба маҳбуби (omission: ken, "thus")

## Proverbs: 915 verses read, 13 corrected

- 4:2: ба шумо таълими нек медиҳам; шариати маро тарк накунед -> ба шумо панди нек медиҳам; таълими маро тарк накунед (the father's torah is таълим elsewhere in the book (1:8; 3:1; 6:20; 7:2))
- 6:35: порро бисёр -> пораро бисёр (spelling: "bribe" is пора)
- 15:27: порҳо -> пораҳо (spelling: plural of пора)
- 16:18: афтидан -> афтодан (spelling, as in the rest of the Bible)
- 17:27: рӯҳи ором дорад бофаҳм -> рӯҳи ором дорад, бофаҳм (punctuation)
- 20:1: майи тез пурғавғо -> шароби сахт пурғавғо (shekar is шароби сахт (glossary))
- 21:14: порои зери либос -> пораи зери либос (spelling of пора)
- 28:15: қавми бечора -> қавми камбағал (dal is камбағал (glossary))
- 29:10: росткорон ҷони ӯро меҷӯянд -> росткорон дар бораи ҷони ӯ ғамхорӣ мекунанд (wrong meaning: "seek his life" says that the upright want to kill him; BSB "care for his life")
- 29:16: афтидани -> афтодани (spelling, as in the rest of the Bible)
- 30:26: дар харсанг месозанд -> дар сахра месозанд (sela is сахра (glossary); харсанг is tsur)
- 31:4: майи тезро хостан -> шароби сахтро хостан (shekar is шароби сахт (glossary))
- 31:6: Майи тезро ба -> Шароби сахтро ба (shekar is шароби сахт (glossary))

## Ecclesiastes: 222 verses read, 1 corrected

- 5:6: фиришта -> фаришта (spelling: "angel/messenger" is фаришта everywhere else)

## Song of Songs: 117 verses read, 0 corrected

No corrections.

## Proverbs 30:1: both options

The Hebrew as traditionally pointed has names: "to Ithiel, to Ithiel and Ucal" (so the KJV and the ORIG gloss). Divided differently, the same letters read "I am weary, O God; I am weary, O God, and worn out". The BSB mixes the two: it keeps "to Ithiel" once, then reads "I am weary, O God, and worn out". The text was left as drafted (option A).

- A (in the text): Суханони Огур писари Ёқе, калом. Ин мард мегӯяд: «Хаста шудаам, эй Худо, хаста шудаам, эй Худо, ва тамом гаштаам.
- B (names): Суханони Огур писари Ёқе, калом. Ин мард ба Итиил, ба Итиил ва Укол мегӯяд: (the opening « then moves to the start of verse 2)

## Decisions to confirm

- Proverbs 29:10: the Hebrew says "the upright seek his life". The text now follows the BSB ("care for his life"). The other reading is that bloodthirsty men seek the life of the upright.
- Proverbs 8:22: дошт ("had, possessed") for qanah; the BSB has "created".
- Job 7:20: "a burden to myself" follows the Hebrew text; an old variant has "to you".
- Psalm 68:4: "exalt him who rides on the clouds"; the other reading is "prepare a way for him who rides through the deserts".
- Psalm 22:16 "pierced" follows the BSB and KJV; the Hebrew text glossed in ORIG has "like a lion".

## Left alone, for the reviewers of other books

- 1 Kings 4:31 has Этони азроҳӣ; Psalms 88 and 89 have эзроҳӣ and Эйтон, as in _glossary_B.md. One spelling is needed.
- _glossary_B.md still lists Сисаро and Сирюн; the text now has Сисеро (Judges) and Сирйӯн (Deuteronomy 3:9).
- _glossary_C.md lists Левиётон, but Isaiah, Job and Psalms all have Левиатон.
- Strong drink (shekar): шароби сахт in the glossary, Deuteronomy, Judges and now Proverbs; Isaiah has шароби тез, Numbers 6:3 нӯшокии маст.
- Bribe: 1 Samuel 8:3 and 12:3 have ришва; elsewhere it is пора.
- The spellings лағжидан/лағжиш and лағзиш both occur across the Bible.

## Words for a native reader

1. сарв for cedar (cypress in everyday Tajik; кедр is the other choice) and санавбар for cypress/fir.
2. аз пайи бод давидан for "striving after wind" (Ecclesiastes).
3. Беҳудагии беҳудагиҳо (Ecclesiastes 1:2; 12:8).
4. гурдаҳо (kidneys) for the inmost self (Psalms 7:9; 16:7; 26:2; 73:21; Proverbs 23:16).
5. Суруди сууд for "song of ascents"; Маскил, Миктом and Шиггоён left as Hebrew words.
6. хушбахт мехонанд for "call blessed" (Psalm 72:17; Proverbs 31:28; Song 6:9).
7. марди бомеҳру вафо (Proverbs 11:17) and дили боҳикмат (Psalm 90:12): natural?
8. ҷони ман ташнаи туст and like uses of ҷон for nephesh.
9. сояи мамот for "shadow of death": understood when read aloud?
10. хушнудӣ for God's favour (ratson).
