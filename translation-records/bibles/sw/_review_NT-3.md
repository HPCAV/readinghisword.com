# Review 3: Romans to Jude, without 1-3 John (Dec 23, 2026)

Every verse was read against ORIG. All 18 books are done; tools/check.py is clean (Rom 16:24 is empty on purpose: no BSB line).

## Counts
Faults: serious 2, moderate 21, minor 54. Verses reworded for independence: 240 edits (some verses twice).
| Book | serious | moderate | minor | reworded |
|---|---|---|---|---|
| Rom | 1 | 4 | 11 | 43 |
| 1Co | 0 | 7 | 7 | 55 |
| 2Co | 0 | 2 | 5 | 17 |
| Gal | 0 | 0 | 4 | 16 |
| Eph | 0 | 0 | 2 | 14 |
| Php | 0 | 0 | 0 | 12 |
| Col | 0 | 2 | 1 | 10 |
| 1Th | 0 | 0 | 0 | 5 |
| 2Th | 0 | 1 | 0 | 6 |
| 1Ti | 0 | 0 | 1 | 5 |
| 2Ti | 1 | 0 | 0 | 7 |
| Tit | 0 | 0 | 0 | 3 |
| Phm | 0 | 0 | 0 | 0 |
| Heb | 0 | 4 | 16 | 20 |
| Jas | 0 | 0 | 2 | 16 |
| 1Pe | 0 | 0 | 3 | 9 |
| 2Pe | 0 | 1 | 2 | 2 |
| Jud | 0 | 0 | 0 | 0 |

## Terms unified (for the final pass)
- δεξιά: mkono wa kulia everywhere (glossary).
- δυνάμεις as works: matendo ya nguvu (2Co 12:12; Gal 3:5; Heb 2:4); miujiza only in 1Co 12:10, 28, 29.
- σκηνή: hema, class 5 (hema hili, lile hema la kwanza), all through Hebrews (8:2, 5; 9:2-21; 11:9; 13:10), 2Co 5 and 2Pe 1:13-14. *Rev 15:5 still has "hema ya ushuhuda", against Act 7:44 "hema la ushuhuda": for reviewer 2 or the final pass.* Maskani stays for mishkan in the OT.
- ζῳοποιέω: -pa uzima, toa uzima (was huisha in places).
- γράμμα set against the Spirit: maandishi (2Co 3:6 with Rom 2:29; 7:6). Andiko is only "the Scripture".
- ῥίζα: mzizi (Rom 11:16; 15:12; Heb 12:15), as Rev 5:5.
- κέντρον (1Co 15:55-56): mwiba, as Rev 9:10.
- ἀνάμνησις (1Co 11:24-25): kwa ukumbusho wangu, now the same as Luk 22:19. Section A named 1Co as its model, but the two differed.
- κατακρίνω: hukumu kuwa na hatia; plain krinō hukumu.
- κτίσις: viumbe in Rom 8; uumbaji in Col 1:15 and Heb 9:11, where "creatures" gave a wrong sense.

## The passages named for special care
- **1Co 6:9** kept: *wanaume wanaojitoa kwa wanaume, wanaume wanaolala na wanaume*. Two Greek words, two phrases, active and passive, plain but decent; 1Ti 1:10 has the second. A local pastor should confirm it can be read aloud.
- **Heb 9:15-17**: Greek has one word, diathēkē, for covenant and will. The draft changed from agano to wosia in vv. 16-17, so "Therefore even the first covenant" (v. 18) lost its ground. Now *agano la wosia* in 16-17 and agano elsewhere. This departs from the glossary row "wosia"; if Dick prefers plain wosia (ESV "will"), only these two verses change.
- **2Pe 2:4**: Tartarus. *Jehanamu* is our word for Gehenna, the final hell, but these angels are held until the judgment. Now *katika vilindi vya Kuzimu* (into the depths of Hades). Alternative: the bare name Tartaro.
- **sarx and sōma**: Rom 8:13 both mwili (sarx against the Spirit); 1Co 6:16 both mwili mmoja (Gen 2:24); 1Co 15:39, 50 mwili wa nyama; 2Co 4:10-11, Col 1:22; 2:11 mwili / mwili wa nyama: all sound. Col 1:24 and 2:23 have plain mwili for both; the sense is clear from the words around it. Col 2:17 sōma (against shadow) is now *kilicho halisi*.
- **"Right hand", miujiza**: settled by the glossary, see above.

## Doubts left
- 1Co 2:1: ORIG has mystērion, BSB and ESV "testimony"; kept ushuhuda with the BSB.
- Rom 8:1 and others, katakrima *adhabu ya hatia*: understood, but *hukumu ya hatia* may be the better set phrase. Left, because it is a consistent section choice.
- 1Th 4:4 skeuos ("vessel"): mwili, with the ESV; "wife" is the other view.
- Rom 16:1 Phoebe diakonos: mhudumu, by the glossary.
- Letter openings, greetings and closing blessings still look like other Bibles; they are fixed formulas.
- Independence: 267 verses of this section were on _overlap.tsv; about 80 remain, nearly all formulas, name lists and very short verses. This was measured with a copy of tools/overlap.py that writes to tools/rev-3/ (it prints references and scores only); no Swahili Bible text was seen.

## Changes of meaning, sense or agreement
| Ref | Grade | Old | New | Why |
|---|---|---|---|---|
| Rom 1:20 | minor | hata wao hawana udhuru | hata wasiwe na udhuru |  |
| Rom 2:1 | minor | ewe mwanadamu, kila mmoja wako unayehukumu | ewe mwanadamu, yeyote uwaye unayehukumu | "each one of you" (sing.) is not Swahili |
| Rom 4:1 | minor | Basi tuseme nini kwamba Abrahamu, baba yetu kulingana na mwili, alipata? | Basi tuseme kwamba Abrahamu, baba yetu kulingana na mwili, alipata nini? | English order |
| Rom 5:9 | moderate | Basi, kwa kuwa sasa tumehesabiwa haki kwa damu yake, zaidi sana tutaokolewa kupitia yeye kutoka katika ghadhabu ya Mungu. | Sasa basi, tukiwa tumekwisha kuhesabiwa haki kwa damu yake, zaidi sana tutaokolewa kupitia yeye kutoka katika ile ghadhabu. | "of God" was added; overlap |
| Rom 5:20 | minor | iliingia kando | iliingia kati |  |
| Rom 7:13 | minor | dhambi iwe mbaya kupita kiasi | dhambi iwe yenye dhambi kupita kiasi | hamartōlos |
| Rom 8:26 | moderate | hatujui kuomba kama itupasavyo | hatujui tuombe nini kama itupasavyo | ti proseuxōmetha: "what to pray" was lost |
| Rom 8:31 | moderate | ni nani aliye juu yetu? | ni nani aliye dhidi yetu? | "juu yetu" is read as "above us" |
| Rom 8:34 | moderate | Ni nani atakayehukumu? | Ni nani atakayewahukumu kuwa na hatia? | katakrinō, condemn, not judge |
| Rom 8:34 | minor | mkono wa kuume | mkono wa kulia | glossary |
| Rom 11:14 | minor | walio mwili wangu na damu yangu | walio wa mwili wangu | "and blood" was added |
| Rom 11:16 | minor | ikiwa shina la mizizi ni takatifu | ikiwa mzizi ni mtakatifu | rhiza as in vv. 17-18 |
| Rom 14:6 | serious | naye asiyekula, haili kwa ajili ya Bwana, naye anamshukuru Mungu | naye asiyekula, anaacha kula kwa ajili ya Bwana, naye anamshukuru Mungu | "haili" is not the person form (hali), and it read "does not eat for the Lord" |
| Rom 16:27 | minor | kwa Mungu pekee, mwenye hekima, uwe | kwa Mungu aliye pekee mwenye hekima, uwe | monō sophō |
| Rom 15:12 | minor | “Litakuwapo shina la Yese, naye atainuka kuwatawala Mataifa; Mataifa watamtumaini yeye.” | “Mzizi wa Yese utakuwapo, yeye ainukaye kuwatawala Mataifa; Mataifa watamtumaini yeye.” | rhiza = mzizi, as Rev 5:5 |
| 1Co 1:28 | minor | Mungu alivichagua vitu vya hali ya chini vya ulimwengu, na vinavyodharauliwa, na hata visivyokuwepo, ili avibatilishe vilivyopo, | Mungu aliyachagua yaliyo ya hali ya chini katika ulimwengu, na yanayodharauliwa, na hata yasiyokuwapo, ili ayabatilishe yaliyopo, | to match v. 27 |
| 1Co 6:20 | minor | kwa maana | Kwa maana |  |
| 1Co 9:22 | minor | Kwa walio dhaifu nilikuwa dhaifu | Kwa walio dhaifu nikawa dhaifu | egenomēn |
| 1Co 11:24 | moderate | na alipokwisha kushukuru, aliumega, akasema, “Huu ni mwili wangu, ulio kwa ajili yenu; fanyeni hivi kwa kunikumbuka mimi.” | na alipokwisha kushukuru, akaumega, akasema, “Huu ni mwili wangu, ulio kwa ajili yenu; fanyeni hivi kwa ukumbusho wangu.” | same Greek as Luk 22:19; both places now agree |
| 1Co 11:25 | moderate | Vivyo hivyo alitwaa kikombe pia baada ya kula, akisema, “Kikombe hiki ni agano jipya katika damu yangu; fanyeni hivi, kila mnapokinywa, kwa kunikumbuka mimi.” | Vivyo hivyo akatwaa kikombe baada ya chakula, akisema, “Kikombe hiki ni agano jipya katika damu yangu; fanyeni hivi, kila mnapokinywa, kwa ukumbusho wangu.” | as Luk 22:20 |
| 1Co 12:5 | minor | na kuna aina mbalimbali za huduma, lakini Bwana ni yeye yule; | na huduma ziko za namna mbalimbali, lakini Bwana ni yule yule; | with v. 4 |
| 1Co 12:6 | minor | na kuna aina mbalimbali za utendaji, lakini Mungu ni yeye yule, atendaye yote katika wote. | na utendaji uko wa namna mbalimbali, lakini ni Mungu yule yule, atendaye yote katika wote. | with v. 4 |
| 1Co 12:7 | moderate | Kila mmoja hupewa ufunuo wa Roho kwa faida ya wote. | Lakini kila mmoja hupewa udhihirisho wa Roho kwa faida ya wote. | phanerōsis is manifestation; ufunuo is kept for apokalypsis |
| 1Co 13:12 | moderate | tunaona katika kioo, kwa giza, | tunaona katika kioo, kama katika fumbo, | en ainigmati; "kwa giza" = in darkness |
| 1Co 15:7 | minor | kisha mitume wote | kisha akawatokea mitume wote | concord |
| 1Co 15:45 | minor | roho yenye kuhuisha | roho yenye kutoa uzima | zōopoieō as v. 22 |
| 1Co 15:51 | moderate | hatutalala sote, lakini sote tutabadilishwa | si sote tutakaolala, lakini sote tutabadilishwa | "hatutalala sote" can mean "none of us will sleep" |
| 1Co 15:52 | moderate | kwa dakika moja | kwa nukta moja | en atomō; dakika = a minute |
| 1Co 15:55 | moderate | uko wapi uchungu wako wa kuuma? | uko wapi mwiba wako? | kentron, sting; the draft read "your bitterness of hurting"; mwiba as Rev 9:10 |
| 2Co 1:23 | minor | kwamba ni ili kuwahurumia ninyi nimekuwa sijaja tena Korintho | kwamba sikuja tena Korintho ili niwahurumie ninyi | unnatural |
| 2Co 3:6 | moderate | ambaye pia ametutosheleza kuwa wahudumu wa agano jipya, si wa andiko bali wa Roho. Kwa maana andiko huua, bali Roho huhuisha. | ambaye pia alitutosheleza tuwe wahudumu wa agano jipya, si wa maandishi bali wa Roho; kwa maana maandishi huua, lakini Roho hutoa uzima. | gramma = maandishi as Rom 2:29; 7:6; "andiko" is the word for Scripture |
| 2Co 5:1 | moderate | hema yetu ya duniani tunayokaa ndani yake ikibomolewa | hema letu la duniani tunalokaa ndani yake likibomolewa | hema is class 5 in the glossary |
| 2Co 5:2 | minor | katika hema hii | katika hema hili | class 5 |
| 2Co 5:4 | minor | katika hema hii | katika hema hili | class 5 |
| 2Co 12:12 | minor | maajabu na miujiza | maajabu na matendo ya nguvu | glossary |
| 2Co 13:14 | minor | ushirika wa Roho Mtakatifu, uwe pamoja | ushirika wa Roho Mtakatifu, viwe pamoja | concord with three subjects |
| Gal 2:9 | minor | mkono wa kuume | mkono wa kulia | glossary |
| Gal 3:5 | minor | kutenda miujiza | kutenda matendo ya nguvu | glossary |
| Gal 3:21 | minor | iwezayo kuhuisha | iwezayo kutoa uzima | zōopoieō |
| Gal 3:22 | minor | ili ile ahadi kwa imani katika Yesu Kristo wapewe wale wanaoamini | ili ile ahadi iliyo kwa imani katika Yesu Kristo itolewe kwa wale wanaoamini | syntax |
| Eph 1:20 | minor | mkono wake wa kuume | mkono wake wa kulia | glossary |
| Eph 2:5 | minor | alituhuisha pamoja na Kristo | alitupa uzima pamoja na Kristo | zōopoieō |
| Col 1:15 | moderate | Yeye ni sura ya Mungu asiyeonekana, mzaliwa wa kwanza wa viumbe vyote. | Yeye ndiye sura ya Mungu asiyeonekana, mzaliwa wa kwanza wa uumbaji wote. | "wa viumbe vyote" (first-born of all creatures) reads as if he were one of them; ktisis is singular, creation |
| Col 2:13 | minor | aliwahuisha pamoja naye | aliwapa uzima pamoja naye | zōopoieō |
| Col 2:17 | moderate | lakini mwili wenyewe ni wa Kristo | lakini kilicho halisi ni cha Kristo | sōma against skia: "the body itself" was not intelligible |
| 2Th 3:3 | moderate | Lakini Bwana ni mwaminifu; yeye atawaimarisha na kuwalinda na yule mwovu. | Lakini Bwana ni mwaminifu, naye atawaimarisha na kuwalinda dhidi ya yule mwovu. | "kuwalinda na yule mwovu" could be heard as "with the evil one" |
| 1Ti 1:20 | minor | ili wafundishwe wasikufuru | ili waadibishwe wasikufuru | paideuō |
| 2Ti 2:12 | serious | yeye naye atatukana sisi | sisi nasi tutakanwa naye | "atatukana" is the ordinary form for "he will insult" |
| Heb 1:3 | minor | mkono wa kuume | mkono wa kulia | glossary |
| Heb 1:13 | minor | mkono wangu wa kuume | mkono wangu wa kulia | glossary |
| Heb 2:4 | minor | kwa miujiza ya namna nyingi | kwa matendo ya nguvu ya namna nyingi | glossary |
| Heb 8:1 | minor | mkono wa kuume | mkono wa kulia | glossary |
| Heb 8:2 | minor | wa ile maskani ya kweli, ambayo Bwana aliisimamisha | wa lile hema la kweli, ambalo Bwana alilisimamisha | skēnē: one word (hema, class 5) through Hebrews; the draft used maskani here and hema in ch. 9 |
| Heb 8:5 | minor | kuijenga maskani | kulijenga hema | skēnē |
| Heb 9:2 | minor | Kwa maana ilitengenezwa hema; katika ile ya kwanza mlikuwamo kinara cha taa, na meza, na mikate iliyowekwa mbele za Mungu. Hiyo inaitwa Mahali Patakatifu. | Kwa maana lilitengenezwa hema; katika lile la kwanza mlikuwamo kinara cha taa, na meza, na mikate iliyowekwa mbele za Mungu. Hilo linaitwa Mahali Patakatifu. | class 5 |
| Heb 9:4 | minor | yenye madhabahu ya dhahabu | lenye madhabahu ya dhahabu | class 5 |
| Heb 9:5 | moderate | palikuwa na makerubi ya utukufu, yakikitia kivuli | palikuwa na makerubi wa utukufu, wakikitia kivuli | cherubim are animate |
| Heb 9:6 | minor | katika ile hema ya kwanza | katika lile hema la kwanza | class 5 |
| Heb 9:7 | minor | katika ile ya pili | katika lile la pili | class 5 |
| Heb 9:8 | minor | maadamu ile hema ya kwanza ilikuwa bado imesimama | maadamu lile hema la kwanza lilikuwa bado limesimama | class 5 |
| Heb 9:9 | minor | Hiyo ni mfano | Hilo ni mfano | class 5 |
| Heb 9:11 | moderate | katika hema iliyo kuu na kamilifu zaidi, isiyofanywa kwa mikono, yaani isiyo ya viumbe hivi | katika hema lililo kuu na kamilifu zaidi, lisilofanywa kwa mikono, yaani lisilo la uumbaji huu | ktisis: "not of this creation", not "these creatures"; class 5 |
| Heb 9:16 | moderate | Kwa maana palipo na wosia, ni lazima kithibitishwe kifo chake yeye aliyeufanya. | Kwa maana palipo na agano la wosia, ni lazima kithibitishwe kifo chake yeye aliyelifanya. | the one word diathēkē runs through vv. 15-20; "wosia" alone cut the argument (v. 18 "Therefore") |
| Heb 9:17 | moderate | Kwa kuwa wosia huwa na nguvu tu mtu akiisha kufa; hauna nguvu kamwe wakati yeye aliyeufanya yu hai. | Kwa kuwa agano la wosia huwa na nguvu tu mtu akiisha kufa; halina nguvu kamwe wakati yeye aliyelifanya yu hai. | as v. 16 |
| Heb 10:16 | minor | “Hili ndilo agano nitakalolifanya nao baada ya siku zile, asema Bwana: nitaziweka sheria zangu katika mioyo yao, na katika fikira zao nitaziandika,” | “Agano nitakalofanya nao baada ya siku zile, asema Bwana, ni hili: nitazitia sheria zangu katika mioyo yao, na juu ya fikira zao nitaziandika,” | to agree with 8:10 |
| Heb 12:2 | minor | mkono wa kuume | mkono wa kulia | glossary |
| Heb 12:15 | minor | shina lolote la uchungu lisichipuke na kusumbua, na wengi wakatiwa unajisi kwa hilo | mzizi wowote wa uchungu usichipuke na kusumbua, na wengi wakatiwa unajisi kwa huo | rhiza = mzizi |
| Heb 13:10 | minor | wanaoitumikia maskani | wanaolitumikia hema | skēnē |
| Jas 5:13 | minor | Na aimbe zaburi. | Na aimbe sifa. | psallō as 1Co 14:15 |
| 1Pe 1:13 | minor | zifungeni viuno fikira zenu | vifungeni viuno vya fikira zenu | unnatural |
| 1Pe 3:18 | minor | akihuishwa katika Roho | akipewa uzima katika Roho | zōopoieō |
| 1Pe 3:22 | minor | mkono wa kuume | mkono wa kulia | glossary |
| 2Pe 1:13 | minor | katika hema hii | katika hema hili | class 5 |
| 2Pe 1:14 | minor | kuiweka mbali hema yangu | kuliweka mbali hema langu | class 5 |
| 2Pe 2:4 | moderate | bali aliwatupa Jehanamu na kuwatia | bali aliwatupa katika vilindi vya Kuzimu na kuwatia | tartaroō: Jehanamu is kept for Gehenna, the final hell; these angels are held until judgment |
| Rom 8:27 | minor | kwa maana yeye huwaombea | kwa maana Roho huwaombea | subject was unclear |
| Jas 1:17 | minor | vikishuka kwa Baba | vikishuka kutoka kwa Baba | direction |

## Reworded from the Greek (independence)
Old and new texts of these verses: tools/rev-3/log.tsv (grade O).
- Rom: 1:1, 1:14, 3:16, 3:19, 3:29, 4:23, 5:8, 5:12, 5:19, 6:4, 6:8, 6:14, 6:15, 6:23, 7:8, 7:14, 8:11, 8:14, 8:16, 8:19, 8:20, 8:27, 8:35, 8:36, 8:39, 9:1, 9:2, 9:26, 10:8, 10:9, 10:12, 10:17, 11:1, 11:21, 11:27, 12:5, 12:21, 14:17, 15:22, 15:33, 16:13, 16:20
- 1Co: 1:1, 1:2, 1:13, 1:16, 1:25, 1:27, 2:5, 3:1, 3:4, 3:6, 3:11, 3:16, 3:23, 4:21, 6:3, 6:12, 6:19, 7:2, 7:23, 9:1, 9:4, 9:5, 9:20, 9:21, 10:7, 10:23, 11:8, 11:9, 11:13, 11:15, 11:23, 11:27, 12:4, 12:12, 12:19, 12:29, 12:30, 12:31, 13:6, 14:14, 14:15, 14:18, 14:33, 15:5, 15:9, 15:13, 15:22, 15:24, 15:40, 15:44, 15:46, 15:56, 16:19, 11:25
- 2Co: 1:1, 2:11, 3:3, 3:8, 3:17, 4:1, 4:5, 5:3, 5:7, 5:13, 6:7, 6:18, 8:9, 11:2, 11:11, 12:2
- Gal: 1:6, 1:15, 1:18, 1:19, 2:1, 2:16, 3:11, 3:13, 4:16, 4:21, 4:26, 5:14, 5:18, 5:19, 5:21, 5:24
- Eph: 1:1, 1:15, 2:20, 3:1, 4:4, 4:30, 5:8, 5:9, 6:1, 6:3, 6:16
- Php: 1:1, 1:8, 1:21, 1:29, 2:10, 2:11, 2:13, 3:5, 4:2, 4:13, 4:16
- Col: 1:1, 1:3, 1:17, 1:19, 2:3, 3:1, 3:16, 3:20, 3:21, 4:5
- 1Th: 3:11, 4:4, 4:9, 5:5, 5:18
- 2Th: 1:12, 2:5, 2:16, 3:5, 3:12, 3:15
- 1Ti: 1:1, 1:2, 2:5, 4:3, 5:2
- 2Ti: 1:1, 1:2, 1:7, 2:8, 2:13, 2:22, 4:13
- Tit: 1:1, 3:7, 3:15
- Heb: 1:6, 2:18, 3:1, 3:19, 5:9, 8:8, 8:10, 9:3, 9:20, 10:4, 10:12, 10:21, 11:24, 11:40, 12:29, 13:8, 13:12, 13:14, 13:24
- Jas: 1:1, 1:13, 1:17, 1:20, 2:5, 2:11, 2:18, 2:24, 3:8, 3:10, 3:12, 4:8, 4:9, 4:13, 4:15, 5:2
- 1Pe: 1:1, 1:4, 1:15, 1:16, 1:25, 2:4, 2:21, 2:25, 4:14
- 2Pe: 3:8
