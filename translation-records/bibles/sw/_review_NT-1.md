# Review 1: Matthew, Mark, Luke
Severity: S serious, M moderate, m minor, - rewording only (independence or style). Every edit is logged in `_review_NT-1.log.tsv` (ref, old, new, severity, why).
Tools: tools/rev-1/v.py (view), tools/rev-1/fix.py (apply + log + quote check).
## Term choices
- δεξιός: kuume changed to kulia everywhere (glossary).
- ἐπιστάτα (Luk 5:5; 8:24 twice; 8:45; 9:33; 9:49; 17:13): "Bwana Mkubwa" (colonial-sounding) changed to **Mkuu**, "one set over others", distinct from Bwana (κύριε) and Mwalimu (διδάσκαλε).
- κάλαμος: mwanzi in all places (was unyasi in Mat 11:7; 12:20; Luk 7:24). σαπρός: -bovu, kept apart from πονηρός -baya. κρούω: piga hodi (was bisha). ἀναβλέπω: ona tena. τόκος: riba. πιστεύω: amini (msisadiki removed). ὕψιστος (Most High): "wa Aliye Juu Sana", never "wake Aliye".
- αὐτῶν ἐστιν ἡ βασιλεία (Mat 5:3, 10; 19:14 and parallels): "wao ndio wenye ufalme", because "ufalme ni wao" also reads "it is they".
- agapēseis: "Mpende jirani yako", one form with Rom 13:9, Gal 5:14, Jas 2:8.
- egō eimi + predicate: "Mimi ndimi" (Mat 22:32; 24:5; Mrk 12:26), with section B.
- Mat 1:7-10 Asafu, Amosi kept. Luk 18:13 "nirehemu" kept.
- Subject names that only the BSB supplies ("Jesus", "John") are not added, except Luk 19:4 (Yesu) and Mrk 10:6 (Mungu), where the Swahili would point to the wrong person.

## Books done
Matthew 1-28, Mark 1-16, Luke 1-24: every verse read against ORIG; parallels compared by eye and with tools/rev-1/par.py; names checked against _names.tsv; tools/check.py reports only the verses that have no BSB line.

## Faults
Serious 1, moderate 22, minor 123. Another 345 edits are rewordings (independence, or bringing parallels into line). The kuume/Mkuu replacements are not counted.
Overlap list for the three books: 338 verses before; 139 left (tools/rev-1/overlap.tsv). Those left are mostly names, fixed formulas or OT quotations shared with the epistles.

## For the final pass
- _glossary_NT-A.md and _names.tsv (G1988) still say "Bwana Mkubwa"; _glossary_NT-A.md still says "kuume". Not edited here.
- OT quotations shared with other sections were left as they stand: Gen 2:24 (Mat 19:5), Psa 110:1 (Mat 22:44), Psa 118:22 (Mat 21:42). Reword only everywhere at once.
- Doubts: ἱλάσθητι Luk 18:13 (rehemu or a kipatanisho word); βιάζεται Mat 11:12 taken as passive, "suffers violence"; "Mkuu" is also everyday address to a boss.
- κρούω is still "bisha" in Act 12:16 and "bisha hodi" in Rev 3:20; "sadiki" for believe in Act 17:4 and 28:24: unify with "piga hodi" and "amini" or decide the other way.
- A Swahili speaker should hear Mat 5:3-10 and 6:9-13 read aloud.

## Changes of meaning (S and M; the minor ones are in the log)
| Ref | Old | New | Why |
|---|---|---|---|
| Mat 2:16 | amefanyiwa mzaha na wale mamajusi | amehadaiwa na wale mamajusi | empaizo here = tricked, not made fun of |
| Mat 9:16 | kiraka cha kitambaa kipya katika vazi kuukuu; kwa maana kiraka hicho hulivuta lile vazi | kiraka cha kitambaa kisichofuliwa bado katika vazi kuukuu; kwa maana kiraka hicho hujivuta kutoka katika lile vazi | agnaphos = unshrunk; airei apo |
| Mat 11:12 | hadi sasa, ufalme wa mbinguni unashambuliwa kwa nguvu, na wenye nguvu wanauteka. | mpaka sasa, ufalme wa mbinguni unatendewa jeuri, na watu wenye jeuri wanauteka kwa nguvu. | biazetai/biastai: violence, one root |
| Mat 11:23 | ungalikuwepo hata leo | ingalikuwepo hata leo | Sodom (class 9) is the subject; u- would be read "you, Capernaum" |
| Mat 14:19 | Akawaagiza umati wa watu uketi | Akauagiza umati wa watu uketi | object prefix disagrees with umati |
| Mat 14:30 | alipouona upepo, aliogopa | alipoona jinsi upepo ulivyokuwa na nguvu, aliogopa | ischyron omitted (in BSB) |
| Mat 15:9 | wakifundisha maagizo ya wanadamu kana kwamba ni mafundisho ya Mungu | wakifundisha maagizo ya wanadamu kuwa ndiyo mafundisho | "of God" is added |
| Mat 22:40 | Sheria yote na Manabii vimetundikwa katika amri hizi mbili. | Sheria yote na Manabii hutegemea amri hizi mbili. | "are hung up in" is not Swahili idiom |
| Mat 24:38 | wakioa na kuozwa | wakioa na kuozesha | gamizontes active = giving in marriage |
| Mrk 2:21 | kiraka cha kitambaa kipya katika vazi kuukuu; la sivyo, kile kiraka hulivuta, kipya kikilivuta kuukuu, na pale | kiraka cha kitambaa kisichofuliwa bado katika vazi kuukuu; la sivyo, kiraka hicho kipya hujivuta kutoka katika lile kuukuu, na pale | agnaphos = unshrunk; clearer |
| Mrk 6:3 | mwana wa Mariamu, na ndugu yao Yakobo, na Yose | mwana wa Mariamu, na ndugu wa Yakobo, na Yose | read as "their brother James" |
| Mrk 7:7 | wakifundisha maagizo ya wanadamu kana kwamba ni mafundisho ya Mungu | wakifundisha maagizo ya wanadamu kuwa ndiyo mafundisho | "of God" is added |
| Mrk 10:6 | Lakini tangu mwanzo wa kuumbwa ulimwengu, aliwafanya | Lakini tangu mwanzo wa uumbaji, Mungu aliwafanya | subject would be read as Moses; ktisis |
| Mrk 12:34 | Yesu alipoona kwamba amejibu kwa busara, akamwambia, “Wewe hauko mbali na ufalme wa Mungu.” Wala hakuna mtu aliyethubutu kumwuliza swali tena. | Naye Yesu, akiona kwamba amejibu kwa busara, alimwambia, “Huko mbali na ufalme wa Mungu.” Na baada ya hapo hakuna mtu aliyethubutu tena kumwuliza swali. | "hauko" is the wrong person prefix for "you"; overlap |
| Mrk 14:61 | Mwana wake Mbarikiwa | Mwana wa Mbarikiwa | read as "his blessed Son" |
| Mrk 15:21 | baba yao Aleksanda na Rufo | baba wa Aleksanda na Rufo | read as "their father Alexander" |
| Luk 1:32 | naye ataitwa Mwana wake Aliye Juu Sana; na Bwana Mungu atampa kiti cha enzi cha Daudi baba yake | naye ataitwa Mwana wa Aliye Juu Sana; na Bwana Mungu atampa kiti cha enzi cha baba yake Daudi | old text could be read "his Son who is Most High" |
| Luk 1:76 | nabii wake Aliye Juu Sana | nabii wa Aliye Juu Sana | as 1:32 |
| Luk 3:5 | na njia za kuparuza zitasawazishwa | na njia zisizo sawa zitasawazishwa | kuparuza = scratching |
| Luk 6:35 | wana wake Aliye Juu Sana | wana wa Aliye Juu Sana | as 1:32 |
| Luk 6:37 | msilaumu, nanyi hamtalaumiwa kamwe | msitie hatiani, nanyi hamtatiwa hatiani kamwe | katadikazo = condemn, not blame |
| Luk 16:11 | ni nani atakayewaaminisha mali ya kweli? | ni nani atakayewakabidhi mali ya kweli? | aminisha = make someone believe; pisteuo = entrust |
| Luk 18:35 | akiomba. | akiombaomba. | kuomba alone = praying |

## Minor faults
| Ref | Old | New | Why |
|---|---|---|---|
| Mat 2:16 | kulingana na wakati alioupata kwa | kulingana na wakati aliokuwa ameuhakikisha kwa | akriboo |
| Mat 3:10 | penye mzizi wa miti | penye mizizi ya miti | natural plural |
| Mat 5:3 | kwa maana ufalme wa mbinguni ni wao. | kwa maana wao ndio wenye ufalme wa mbinguni. | "ni wao" also reads "it is they" |
| Mat 5:4 | kwa maana hao watafarijiwa | kwa maana wao ndio watakaofarijiwa | autoi emphatic; whole series 5:3-10 |
| Mat 5:10 | kwa maana ufalme wa mbinguni ni wao. | kwa maana wao ndio wenye ufalme wa mbinguni. |  |
| Mat 5:14 | Mji uliojengwa juu ya mlima hauwezi kufichika. | Mji ulioko juu ya mlima hauwezi kufichwa. | keimene = set, not "built" |
| Mat 5:22 | atastahili Baraza | atastahili kushtakiwa mbele ya Baraza | "deserve the Council" unclear |
| Mat 5:39 | msishindane na mtu mwovu. Bali mtu akikupiga kofi kwenye shavu lako la kulia, mgeuzie na la pili. | msimpinge mtu mwovu. Bali yeyote anayekupiga kofi kwenye shavu lako la kulia, mgeuzie na lile lingine. | antistenai = resist, not compete |
| Mat 6:20 | Bali jiwekeeni hazina mbinguni, mahali ambapo nondo wala kutu haviharibu, na ambapo wezi hawavunji wala hawaibi. | Bali jikusanyieni hazina mbinguni, ambako nondo hawaharibu wala kutu haiharibu, na ambako wezi hawavunji wala hawaibi. | agreement of nondo/kutu |
| Mat 7:13 | kwa maana lango ni pana na njia ni ya wasaa iendayo kwenye maangamizi, na wanaoingia kwa hilo ni wengi | kwa maana lango ni pana, na njia iendayo kwenye maangamizi ni ya wasaa, na wanaoingia kwa lango hilo ni wengi | relative split from its noun |
| Mat 7:14 | na njia imesonga iendayo kwenye uzima, na wanaoiona ni wachache | na njia iendayo kwenye uzima imesonga, na wanaoipata ni wachache | relative split from its noun |
| Mat 7:17 | kila mti mzuri huzaa matunda mazuri, lakini mti mbaya huzaa | kila mti mwema huzaa matunda mazuri, lakini mti mbovu huzaa | agathos/kalos, sapros/poneros kept apart |
| Mat 7:18 | Mti mzuri hauwezi kuzaa matunda mabaya, wala mti mbaya hauwezi | Mti mwema hauwezi kuzaa matunda mabaya, wala mti mbovu hauwezi |  |
| Mat 8:21 | miongoni mwa wanafunzi akamwambia | miongoni mwa wanafunzi wake akamwambia | autou |
| Mat 8:26 | Mbona mnaogopa, enyi | Mbona ninyi ni waoga, enyi | deiloi = cowardly |
| Mat 9:8 | Makundi ya watu walipoona hayo waliogopa, wakamtukuza | Makundi ya watu yalipoona hayo yaliogopa, yakamtukuza | noun class |
| Mat 9:33 | Makundi ya watu wakastaajabu, wakisema | Makundi ya watu yakastaajabu, yakisema | noun class |
| Mat 10:9 | Msichukue dhahabu | Msijipatie dhahabu | ktaomai = acquire |
| Mat 10:35 | na mkwe dhidi ya | na mkwe wa kike dhidi ya | nymphe = daughter-in-law |
| Mat 11:5 | vipofu wanapata kuona, viwete | vipofu wanaona tena, viwete | anablepo |
| Mat 11:7 | Je, unyasi uliotikiswa na upepo? | Je, mwanzi unaotikiswa na upepo? | kalamos = reed, as 27:29; present participle |
| Mat 11:20 | miji ambayo yalitendeka ndani yake matendo yake mengi ya nguvu, kwa | miji ambayo sehemu kubwa ya matendo yake ya nguvu ilitendeka ndani yake, kwa | pleistai = most of |
| Mat 12:20 | Unyasi uliopondeka | Mwanzi uliopondeka | kalamos |
| Mat 12:32 | hatasamehewa, wala katika zama hizi wala katika zile zijazo | hatasamehewa, si katika zama hizi wala katika zile zijazo |  |
| Mat 12:33 | au ufanyeni mti kuwa mbaya, na matunda yake kuwa mabaya | au ufanyeni mti kuwa mbovu, na matunda yake kuwa mabovu | sapros |
| Mat 13:32 | huwa kubwa kuliko mimea yote ya bustani, ikawa mti | huwa kubwa kuliko mimea yote ya bustani, na kuwa mti | tense |
| Mat 13:44 | ambayo mtu aliiona, akaificha; na kwa furaha yake akaenda, akauza vyote alivyo navyo, akalinunua shamba lile | ambayo mtu aliipata, akaificha; na kwa furaha yake huenda, huuza vyote alivyo navyo, na kulinunua shamba lile | mixed tenses; Greek presents |
| Mat 14:13 | Lakini makundi ya watu waliposikia, walimfuata | Lakini makundi ya watu yaliposikia, yalimfuata | noun class |
| Mat 15:4 | ‘Yeyote amtukanaye baba yake au mama yake, lazima auawe.’ | ‘Mtu amtukanaye baba au mama, lazima afe.’ | teleutato = die; no possessives |
| Mat 15:30 | yakamjia, wakiwa na viwete, vipofu, vilema, bubu, na wengine wengi; wakawaweka miguuni pake | yakamjia, yakiwa na viwete, vipofu, vilema, bubu, na wengine wengi; yakawaweka miguuni pake | noun class |
| Mat 15:31 | hata umati ukastaajabu walipowaona bubu | hata umati ukastaajabu ulipowaona bubu | noun class |
| Mat 15:31 | Wakamtukuza Mungu | Nao ukamtukuza Mungu | noun class |
| Mat 16:27 | Kwa maana Mwana wa Adamu atakuja katika utukufu wa Baba yake pamoja na malaika zake, na hapo ndipo | Kwa maana Mwana wa Adamu yu karibu kuja katika utukufu wa Baba yake, pamoja na malaika zake; na wakati huo ndipo | mellei |
| Mat 17:17 | Enyi kizazi kisichoamini na kilichopotoka, nitakaa nanyi hadi lini? Nitawavumilia hadi lini? | Ewe kizazi kisichoamini na kilichopotoka, nitakuwa pamoja nanyi mpaka lini? Nitawavumilia ninyi mpaka lini? | enyi (plural) with a singular noun |
| Mat 19:19 | mheshimu baba yako na mama yako, na, mpende jirani yako | mheshimu baba yako na mama yako,’ na, ‘Mpende jirani yako | quotation marks |
| Mat 19:23 | ni vigumu kwa tajiri kuingia katika ufalme wa mbinguni | mtu tajiri ataingia kwa shida katika ufalme wa mbinguni | future + adverb as Greek |
| Mat 20:25 | na wakubwa wao huwatumikisha kwa mamlaka yao | na wakubwa wao hutumia mamlaka juu yao | tumikisha = make to serve |
| Mat 20:34 | mara wakapata kuona, wakamfuata | mara wakaona tena, wakamfuata | anablepo, as 11:5 |
| Mat 21:9 | makundi ya watu waliomtangulia na waliomfuata wakapaza sauti, wakisema | makundi ya watu yaliyomtangulia na yaliyomfuata yakapaza sauti, yakisema | noun class |
| Mat 21:10 | mji wote ulitikisika, wakisema, | mji wote ulitikisika, watu wakisema, | subject |
| Mat 21:11 | Makundi ya watu wakasema | Makundi ya watu yakasema | noun class |
| Mat 22:5 | huyu shambani kwake, na huyu kwenye biashara yake | mmoja shambani kwake, na mwingine kwenye biashara yake | clearer |
| Mat 22:32 | ‘Mimi ni Mungu wa Abrahamu, na Mungu | ‘Mimi ndimi Mungu wa Abrahamu, na Mungu | ego eimi + article |
| Mat 23:29 | mnajenga makaburi ya manabii, na kuyapamba makaburi ya wenye haki, | mnayajenga makaburi ya manabii na kuyapamba maziara ya wenye haki, | taphos and mnemeion are two words |
| Mat 23:38 | nyumba yenu mnaachiwa, nayo ni ukiwa | mnaachiwa nyumba yenu, nayo ni ukiwa | word order |
| Mat 24:6 | lakini ule mwisho bado | lakini mwisho haujafika bado | verbless clause abrupt |
| Mat 24:23 | msisadiki | msiamini | pisteuo = amini |
| Mat 24:26 | msisadiki | msiamini | pisteuo = amini |
| Mat 24:24 | hata kuwapotosha, kama yamkini, wateule nao | ili kuwapotosha, ikiwezekana, hata wateule | order; yamkini archaic here |
| Mat 24:30 | Ndipo itakapoonekana mbinguni ishara ya Mwana wa Adamu; na hapo makabila yote ya dunia yataomboleza, nao watamwona Mwana wa Adamu akija juu ya mawingu ya mbinguni, pamoja na nguvu na utukufu mwingi. | Wakati huo ishara ya Mwana wa Adamu itaonekana mbinguni; ndipo makabila yote ya dunia yatakapoomboleza, nayo yatamwona Mwana wa Adamu akija juu ya mawingu ya mbinguni, pamoja na nguvu na utukufu mkuu. | noun class; overlap |
| Mat 25:27 | kwa watoa riba, nami nilipokuja ningaliipokea iliyo yangu pamoja na faida yake | kwa wafanya biashara ya fedha, nami nilipokuja ningaliipokea iliyo yangu pamoja na riba | trapezites = banker; tokos = interest |
| Mat 26:20 | wale kumi na wawili | wale Kumi na Wawili | capital as elsewhere |
| Mat 26:53 | zaidi ya majeshi kumi na mawili ya malaika | zaidi ya legioni kumi na mbili za malaika | legion |
| Mrk 1:3 | mapito yake,’” | mapito yake.’” |  |
| Mrk 1:15 | Tubuni, na iaminini Injili. | Tubuni, mkaiamini Injili. |  |
| Mrk 3:8 | umati mkubwa wa watu, waliposikia mambo yote aliyokuwa akiyafanya, wakamjia | umati mkubwa wa watu, uliposikia mambo yote aliyokuwa akiyafanya, ukamjia | noun class |
| Mrk 4:29 | mara huutia mundu | mara huupeleka mundu | apostellei |
| Mrk 4:32 | hukua, ikawa kubwa kuliko mimea yote ya bustani, na kufanya | hukua na kuwa kubwa kuliko mimea yote ya bustani, na kufanya | tense |
| Mrk 4:40 | Mbona mnaogopa hivi? | Mbona ninyi ni waoga hivi? | deiloi, as Mat 8:26 |
| Mrk 5:24 | umati mkubwa wa watu ukamfuata, wakamsonga | umati mkubwa wa watu ukamfuata, ukimsonga | noun class |
| Mrk 6:18 | Kwa maana Yohana alimwambia Herode | Kwa kuwa Yohana alikuwa akimwambia Herode | imperfect, as Mat 14:4 |
| Mrk 7:10 | ‘Yeyote amtukanaye baba yake au mama yake, lazima auawe.’ | ‘Mtu amtukanaye baba au mama, lazima afe.’ | as Mat 15:4 |
| Mrk 9:15 | ukashangaa sana, wakamkimbilia, wakamsalimu | ukashangaa sana, ukamkimbilia, ukamsalimu | noun class |
| Mrk 9:19 | Enyi kizazi kisichoamini, nitakaa kwenu hadi lini? Nitawavumilia hadi lini? | Ewe kizazi kisichoamini, nitakuwa pamoja nanyi mpaka lini? Nitawavumilia ninyi mpaka lini? | as Mat 17:17 |
| Mrk 10:23 | “Jinsi ilivyo vigumu kwa wenye mali kuingia katika ufalme wa Mungu!” | “Kwa shida namna gani wenye mali wataingia katika ufalme wa Mungu!” | as Mat 19:23, future |
| Mrk 10:42 | na wakubwa wao huwatumikisha kwa mamlaka yao | na wakubwa wao hutumia mamlaka juu yao | as Mat 20:25 |
| Mrk 11:22 | “Mwaminini Mungu. | “Iweni na imani kwa Mungu. | echete pistin |
| Mrk 12:41 | jinsi umati wa watu wanavyotia fedha | jinsi umati wa watu unavyotia fedha | noun class |
| Mrk 12:42 | ambazo ni sawa na robo ya senti | ambazo thamani yake ni senti moja | kodrantes = senti in Mat 5:26 |
| Mrk 13:7 | lakini ule mwisho bado | lakini mwisho haujafika bado | as Mat 24:6 |
| Mrk 13:21 | msisadiki | msiamini | as Mat 24:23 |
| Mrk 13:22 | ili kuwapotosha, kama yamkini, wateule nao | ili kuwapotosha, ikiwezekana, hata wateule | as Mat 24:24 |
| Mrk 14:72 | Petro akalikumbuka neno Yesu alilomwambia | Petro akalikumbuka lile neno ambalo Yesu alikuwa amemwambia | English relative |
| Mrk 14:72 | Akavunjika moyo, akalia. | Akaangua kilio. | vunjika moyo = lose heart |
| Mrk 15:40 | Mariamu mama yao Yakobo mdogo na Yose | Mariamu mama wa Yakobo mdogo na Yose | as 15:21 |
| Mrk 15:47 | Mariamu mama yake Yose | Mariamu mama wa Yose |  |
| Mrk 16:1 | Mariamu mama yake Yakobo | Mariamu mama wa Yakobo |  |
| Luk 1:17 | kuigeuza mioyo ya baba iwaelekee watoto | kuigeuza mioyo ya akina baba iwaelekee watoto | plural pateron |
| Luk 1:30 | umepata neema kwa Mungu | umepata kibali kwa Mungu | glossary: find favor |
| Luk 1:35 | nguvu zake Aliye Juu Sana | nguvu za Aliye Juu Sana | as 1:32 |
| Luk 1:42 | na umebarikiwa uzao wa tumbo lako | na limebarikiwa tunda la tumbo lako | karpos = fruit |
| Luk 1:48 | vizazi vyote wataniita heri | vizazi vyote vitaniita heri | noun class |
| Luk 2:24 | “Hua wawili, au makinda mawili ya njiwa.” | “Jozi ya hua, au njiwa wachanga wawili.” | zeugos = pair |
| Luk 2:52 | na katika kupendwa na Mungu na wanadamu | na katika kibali kwa Mungu na kwa wanadamu | charis = favor |
| Luk 3:9 | penye mzizi wa miti | penye mizizi ya miti | as Mat 3:10 |
| Luk 4:1 | Yesu, akiwa amejaa Roho Mtakatifu, akarudi kutoka Yordani, akaongozwa na Roho jangwani | Naye Yesu, akiwa amejaa Roho Mtakatifu, alirudi kutoka Yordani, akawa akiongozwa na Roho jangwani | imperfect |
| Luk 4:19 | kuutangaza mwaka wa Bwana wa kibali | niutangaze mwaka wa kibali cha Bwana | clearer |
| Luk 4:42 | Makundi ya watu yakawa yakimtafuta, wakamfikia, wakataka kumzuia | Makundi ya watu yakawa yakimtafuta, yakamfikia, yakataka kumzuia | noun class |
| Luk 5:18 | watu wakamchukua mtu aliyepooza juu ya kitanda; wakatafuta | watu wakaja wakimchukua mtu aliyepooza juu ya kitanda; wakatafuta | pherontes |
| Luk 6:16 | na Yuda Iskariote, aliyekuwa msaliti | na Yuda Iskariote, ambaye aligeuka kuwa msaliti | egeneto = became |
| Luk 6:43 | hakuna mti mzuri uzaao matunda mabaya, wala mti mbaya uzaao matunda mazuri | hakuna mti mzuri uzaao matunda mabovu, wala tena mti mbovu uzaao matunda mazuri | sapros, as Mat 7:17; palin |
| Luk 7:6 | yule akida akatuma rafiki kwake, akimwambia | yule akida akawatuma rafiki zake kwake, akimwambia |  |
| Luk 7:22 | vipofu wanapata kuona, viwete | vipofu wanaona tena, viwete | as Mat 11:5 |
| Luk 7:24 | unyasi uliotikiswa na upepo | mwanzi unaotikiswa na upepo | as Mat 11:7 |
| Luk 8:39 | katika mji wote yote ambayo | katika mji wote mambo yote ambayo | wote yote |
| Luk 9:11 | Lakini makundi ya watu walipojua, walimfuata; naye akawapokea | Lakini makundi ya watu yalipojua, yalimfuata; naye akawapokea | noun class |
| Luk 9:33 | ,” asijue analolisema. | ,” bila kujua analolisema. |  |
| Luk 9:41 | Enyi kizazi kisichoamini na kilichopotoka, nitakaa nanyi na kuwavumilia hadi lini? | Ewe kizazi kisichoamini na kilichopotoka, nitakuwa pamoja nanyi na kuwavumilia mpaka lini? | as Mat 17:17 |
| Luk 10:18 | “Nilimwona Shetani akianguka kutoka mbinguni kama umeme. | “Nilikuwa nikimwona Shetani akianguka kama umeme kutoka mbinguni. | imperfect; Greek order |
| Luk 11:14 | na makundi ya watu wakastaajabu | na makundi ya watu yakastaajabu | noun class |
| Luk 11:28 | “Afadhali, heri wale | “Zaidi ya hayo, heri wale | menoun; "afadhali, heri" unnatural |
| Luk 11:29 | Makundi ya watu walipokuwa wakizidi kukusanyika | Makundi ya watu yalipokuwa yakizidi kukusanyika | noun class |
| Luk 11:30 | Kwa maana kama vile Yona alivyokuwa ishara kwa Waninawi, ndivyo Mwana wa Adamu atakavyokuwa kwa kizazi hiki. | Kwa kuwa kama Yona alivyokuwa ishara kwa watu wa Ninawi, ndivyo Mwana wa Adamu naye atakavyokuwa kwa kizazi hiki. | kai |
| Luk 12:53 | mama mkwe dhidi ya mkwe wake, na mkwe dhidi | mama mkwe dhidi ya mkwe wake wa kike, na mkwe wa kike dhidi | as Mat 10:35 |
| Luk 17:27 | alipoingia katika safina, gharika ikaja | alipoingia katika safina, na gharika ikaja |  |
| Luk 18:24 | “Jinsi ilivyo vigumu kwa wenye mali kuingia katika ufalme wa Mungu! | “Kwa shida namna gani wenye mali huingia katika ufalme wa Mungu! | as Mrk 10:23 |
| Luk 18:30 | hatapokea zaidi mara nyingi wakati huu | hatapokea mara nyingi zaidi wakati huu | word order |
| Luk 19:4 | kwa sababu alikuwa karibu kupita | kwa sababu Yesu alikuwa karibu kupita | subject unclear |
| Luk 19:23 | pamoja na faida yake | pamoja na riba | tokos, as Mat 25:27 |
| Luk 19:37 | umati wote wa wanafunzi wakaanza kufurahi | umati wote wa wanafunzi ukaanza kufurahi | noun class |
| Luk 19:37 | matendo yote ya nguvu waliyoyaona | matendo yote ya nguvu uliyoyaona | noun class |
| Luk 22:30 | ili mle na kunywa mezani pangu katika ufalme wangu, na kuketi katika viti vya enzi | mpate kula na kunywa mezani pangu katika ufalme wangu; nanyi mtaketi juu ya viti vya enzi | future kathesesthe |
| Luk 22:37 | Andiko hili ni lazima litimizwe kwangu | hili lililoandikwa ni lazima litimizwe kwangu | to gegrammenon |
| Luk 22:48 | Lakini Yesu akamwambia, “Yuda, je, unamsaliti Mwana wa Adamu kwa busu?” | Naye Yesu akamwambia, “Yuda, je, ni kwa busu unamsaliti Mwana wa Adamu?” | emphasis on philemati; overlap |
| Luk 23:48 | Na makundi yote ya watu waliokuwa wamekusanyika kulitazama tukio hilo, walipoona yaliyotukia, wakarudi nyumbani wakijipiga vifua. | Na makundi yote ya watu yaliyokuwa yamekusanyika kulitazama tukio hilo, yalipoona yaliyotukia, yakarudi nyumbani yakijipiga vifua. | noun class |
| Luk 24:10 | Mariamu mama yake Yakobo | Mariamu mama wa Yakobo | as Mrk 16:1 |
| Luk 24:29 | kwa kuwa kunakuwa jioni, na mchana umekwisha | kwa kuwa jioni inakaribia, na mchana umekwisha | unnatural |
| Luk 24:47 | toba na msamaha wa dhambi zitahubiriwa | toba na msamaha wa dhambi vitahubiriwa | noun class |
| Luk 24:49 | mimi nawatumia ahadi ya Baba yangu juu yenu | mimi naituma ahadi ya Baba yangu juu yenu | double object |
| Luk 13:35 | nyumba yenu mnaachiwa. Nami nawaambia, hamtaniona tena mpaka wakati utakapokuja mtakaposema | mnaachiwa nyumba yenu. Nami nawaambia, hamtaniona kamwe mpaka wakati utakapofika ambapo mtasema | as Mat 23:38; relative clumsy |
| Luk 16:26 | wala watu wa kwenu wasivuke | wala walio huko wasivuke | hoi ekeithen |
| Mrk 14:39 | Kisha akaenda tena kuomba, akisema maneno yale yale. | Kisha akaenda tena, akaomba akisema neno lile lile. | logon singular; overlap |
| Mat 26:44 | akisema maneno yale yale tena | akisema neno lile lile tena | logon singular |
