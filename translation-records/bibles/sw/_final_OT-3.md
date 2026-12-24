# Final pass, Old Testament, agent 3: open points, script searches, second reading, reader questions (Dec 24, 2026)
562 verses changed: 218 single edits (moderate 28, minor 190) and 10 mechanical changes, whose every changed line was read. Old and new text of every verse: tools/finalot/a3/log.tsv. The Bible as it stood at the start: tools/finalot/snap/a3-start-sw/; before each mechanical change: snap/a3-*. No Swahili Bible was opened; tools/overlap.py was run for references only. No New Testament verse was changed by this agent.

## 1. Open points settled
| Point | Settled |
|---|---|
| Known mismatches (OT-FINAL.md, notes) | all mended here or by agent 2; 2Ki 18:31, 19:11, 20:1 and 25:29, Luk 3:35, Jer 52:2, 18 were already right |
| "Ee" (ESV "O") | small in mid-sentence in every book, capital only at the start of a sentence or quotation |
| Mfalme or mfalme | small for men in mid-sentence, as already in the NT; capital only of God, in Bonde la Mfalme, Bwawa la Mfalme, and Mfalme wa Wayahudi (NT) |
| hema | class 5, plural mahema, now also in Num, Deu, Psa, Sng, Dan, Hos, Hab, Zec, Mal |
| yashar "in the eyes of the LORD" | yaliyo sawa in 2 Chronicles too (8 reigns) |
| raqqah | panja in Jdg 4-5 and Sng 4:3; 6:7 |
| "I will be his father" (1Ch 17:13; 22:10; 28:6) | mwana small, as 2Sa 7:14 |
| The golden calf and Jeroboam's calves | class 1 (ndama wa, yule ndama), as Deu 9 and Kings already had it: Exo 32, 2Ch, Neh, Hos |
| Draw a sword | chomoa in every book (Lev 26:33; Num 22; Jos 5:13; Jdg 8:20; 9:54; Isa 21:15) |
| Readings the reviewers of C, D and G judged from memory of the ESV | gone through again, also from memory: all agree with what I know of it; none changed. Ezk 43:7 rightly keeps "mahali pao pa juu". Someone with an ESV should still check them |
| tsitsit | "vishada" in Num 15:38-39 stands beside "pindo" for kanaf, although the terms list has pindo |

## 2. Searches over all 66 books
| Pattern | Result |
|---|---|
| mashindano, shindana for strife | 21 verses mended (Gen, 1Sa, Job, Isa, Jer, Hos, Hab); kept for wrestling (Gen 30, 32; Hos 12), contests and the NT |
| -teta | one left, Psa 103:9: -toa mashtaka; -tetea remains only for defend |
| -lisha for grazing | Job 1:14; Jer 6:3; 50:19 |
| bure as "free of charge" | Psa 60:11; 108:12; Isa 30:7; Pro 23:29; elsewhere it rightly means in vain or for nothing |
| huenda heard as "perhaps" | eight places |
| kukucha heard as daybreak | 1Ki 8:43; 2Ch 6:33 |
| mwisho wa dunia, wa mbingu | Deu 30:4; Neh 1:9 |
| juu ya for against | every OT verse whose BSB has "against" was listed and read; about 45 mended; "hasira juu ya", "hukumu juu ya" kept: they are ordinary Swahili |
| "eat" heard as "rule" | Lev 11:4, 9, 21, 22; Psa 21:9; also Exo 15:7 |
| "kwa hiyo" for "with it" | Exo 25:14, 28; 38:7; Lev 7:7; 15:32; 22:9; Jdg 17:4; 1Ki 15:22 |
| "alizaliwa wana" | 2Sa 3:2; 5:13-14; 14:27; Jer 20:15 |
| kila for "each time" with a name | Exo 33:8; 34:34 |
| hofu yako, yao for fear caused by someone | Psa 105:38; Ezk 26:17; 32:24-26, 32 |
| -tupa "give us" heard as "throw" | eight verses where nothing after the verb showed the sense (Psa 85:7 "utupe wokovu wako"); the rest left as church Swahili |
| singular object prefix with several persons | 17 verses |
| object relatives | 10 verses (Psa 106:38; 1Ki 13:23; 2Ki 12:15 moderate) |
| ugua "groan" heard as "fall ill" | 21 verses now have -ugulia; the noun kuugua kept |
| jumuiya, kabila, umati, kusanyiko | Neh 8:17; eight places of "kabila zote" |
| akalipa, "akazaliwa mwana", mwanasimba, piga mahema, kama hamta-, bali without a negative, -nge- foretold | nothing left |
| numbers against the BSB, both ways | every number of the OT compared by value; no error (differences are readings listed under Text, or verse division) |
| quotation marks | nesting and closing right in every chapter; 89 places with a stray space mended |
| doubled words, spaces, figures, punctuation | none wrong |
| short and long verses | the 120 extremes read; nothing missing or added |
| Hebrew negatives without a Swahili negative | five hits, all right |
| BWANA against YHWH, question marks | no error; BWANA is supplied for clearness in about 12 verses |
| noun class of possessives, demonstratives, verbs | 1,750 hits sifted to 540 and read; seven mended |
| rare word forms (615 words found once) | read; one mended (1Ch 27:6) |

## 3. Second reading of the verses reworded for independence
All 676 verses listed by the seven reviewers were read again in Swahili and against the word glosses of ORIG. They are sound. Mended: Num 21:28 ("from the town of Sihon"), 2Ch 14:2 (term; by agent 2), Ezk 30:24 (groans of one fatally wounded), Ezk 24:23. No wording lost its sense by being moved.

## 4. Reader questions
_reader-questions.md now has 60: 35 from the Old Testament, 25 kept from the New (dropped: Mat 5:3; 6:27; Mrk 14:62; Jhn 1:14; 20:23; Act 13:48; Rom 1:17; 1Co 7:36; 11:10; 13:12; 2Co 3:6; Gal 3:16, 24; 1Th 4:4; 2Pe 2:4). The verse texts are taken from the book files; after any later change run tools/finalot/a3/rq.py.

## 5. Checks
tools/check.py: only the verses that are empty on purpose. tools/overlap.py: median 0.54; 1,058 verses near-identical in the whole Bible against 1,054 at the start, mostly names, lists, formulas and verses matched to parallels.

## 6. Left for a native reader
Eph 5:6 still has "kwa maana kwa sababu ya" (kept: finished New Testament, and it matches Col 3:6). "Nyumba ya Israeli" has a plural verb in Jeremiah and Ezekiel and a verb of its own class in Exodus, Joshua and Judges (reader question on Ezk 12:27). fahali and mafahali both stand as the plural. "nguvu yangu" and "nguvu zangu". The obscure verses named in _review_OT-D.md, -E.md, -F.md and -G.md.

## 7. Mechanical changes
| Change | Verses | Where |
|---|---|---|
| Ee > ee in mid-sentence | 67 | Num 2, Deu 2, Jos 1, Jdg 6, Isa 14, Lam 9, Dan 23, Hos 1, Jol 3, Jon 4, Hab 2 (verses in log.tsv) |
| Mfalme + name > mfalme (title of a human king) in mid-sentence | 113 | 1Ch 11, 2Ch 35, Ezr 17, Neh 2, Est 21, Isa 7, Dan 17, Hag 2, Zec 1 (verses in log.tsv) |
| yaliyo ya haki machoni pa BWANA > yaliyo sawa | 8 | 2Ch 20:32, 2Ch 24:2, 2Ch 25:2, 2Ch 26:4, 2Ch 27:2, 2Ch 28:1, 2Ch 29:2, 2Ch 34:2 |
| hema za/zao/zako... > mahema ya/yao/yako... | 20 | Num 16:26, Num 16:27, Num 24:5, Deu 1:27, Deu 11:6, Deu 33:18, Psa 69:25, Psa 78:51, Psa 78:55, Psa 83:6, Psa 84:10, Psa 118:15, Psa 120:5, Sng 1:5, Sng 1:8, Dan 11:45, Hos 9:6, Hab 3:7, Zec 12:7, Mal 2:12 |
| watu wa kabila zote/nyingi > makabila yote/mengi | 8 | Isa 34:1, Isa 43:9, Isa 49:22, Isa 61:9, Mic 1:2, Mic 5:8, Hab 2:5, Zec 8:22 |
| kisasi juu ya > kisasi dhidi ya | 16 | Jos 10:13, Jdg 11:36, Jdg 15:7, Jdg 16:28, Est 8:13, Jer 5:9, Jer 5:29, Jer 9:9, Jer 11:20, Jer 15:15, Jer 20:10, Jer 20:12, Jer 46:10, Jer 50:15, Ezk 25:12, Ezk 25:17 |
| Upanga juu ya > Upanga dhidi ya | 3 | Jer 50:35, Jer 50:36, Jer 50:37 |
| ghafula > ghafla | 18 | Num 6:9, Num 35:22, Jos 10:9, Jos 11:7, Jdg 20:33, Isa 29:5, Isa 30:13, Isa 47:9, Isa 47:11, Isa 48:3, Jer 4:20, Jer 6:26, Jer 15:8, Jer 18:22, Jer 51:8, Hab 2:7, Zep 1:18, Mal 3:1 |
| ileile, uleule, hiyohiyo, huohuo, lilelile > two words | 14 | Gen 21:2, Num 6:11, Deu 16:6, Deu 21:23, Deu 24:15, Deu 32:48, Jos 5:11, Jos 6:15, Jdg 6:25, Jdg 7:9, 1Sa 6:4, 1Sa 18:2, 1Ch 17:3, Dan 5:30 |
| space between closing quotation marks removed | 89 | 1Sa 15, 2Sa 18, 1Ki 33, 2Ki 23 (verses in log.tsv) |

## 8. Single edits
| Ref | Old | New | Severity | Why |
|---|---|---|---|---|
| Num 24:5 | Jinsi zilivyo nzuri mahema yako | Jinsi yalivyo mazuri mahema yako | minor | agreement after hema > mahema |
| Hab 3:7 | Niliziona mahema ya Kushani zikiwa | Niliyaona mahema ya Kushani yakiwa | minor | same |
| Zec 12:7 | ataziokoa mahema | atayaokoa mahema | minor | same |
| Dan 11:45 | atazipiga mahema | atayapiga mahema | minor | same |
| 2Ki 24:20 | Kwa maana kwa sababu ya hasira ya BWANA mambo hayo yalitokea Yerusalemu na Yuda, mpaka | Kwa maana mambo hayo yalitokea Yerusalemu na Yuda kwa sababu ya hasira ya BWANA, mpaka | minor | doubled kwa maana kwa sababu; as Jer 52:3 |
| 2Ki 18:32 | mpaka nitakapokuja na kuwachukua mpaka nchi | mpaka nitakapokuja na kuwapeleka katika nchi | minor | as Isa 36:17 |
| 1Ch 17:13 | naye atakuwa Mwana kwangu | naye atakuwa mwana kwangu | minor | terms list 9: small letter |
| 1Ch 22:10 | atakuwa Mwana kwangu | atakuwa mwana kwangu | minor | same |
| 1Ch 28:6 | awe Mwana kwangu | awe mwana kwangu | minor | same |
| 1Ch 21:17 | mkono wako na uwe juu yangu na juu ya nyumba ya baba yangu, lakini usiwe juu ya watu wako kuwa pigo | mkono wako na uwe dhidi yangu na dhidi ya nyumba ya baba yangu, lakini usiwe dhidi ya watu wako kuwa pigo | minor | against; as 2Sa 24:17 |
| Deu 14:21 | Usimpike mwana-mbuzi | Usimtokose mwana-mbuzi | minor | same Hebrew as Exo 23:19; 34:26 |
| 1Ki 15:22 | na mfalme Asa akajenga kwa hiyo Geba ya Benyamini, na Mispa | na mfalme Asa akavitumia kujenga Geba ya Benyamini, na Mispa | minor | kwa hiyo is heard as therefore; as 2Ch 16:6 |
| 2Ki 11:2 | Wakamficha mbele ya Athalia, asiuawe. | Wakamficha ili Athalia asimwone, naye hakuuawa. | moderate | heard as: hid him in front of Athaliah |
| 2Sa 3:2 | Daudi akazaliwa wana huko Hebroni | Daudi akapata wana huko Hebroni | moderate | heard as: David was born |
| 2Ch 2:16 | kwa maboya ya magogo baharini | kwa vyelezo vya magogo baharini | minor | boya = buoy; rafts, as 1Ki 5:9 |
| 2Ch 9:23 | waisikie hekima yake | ili kuisikia hekima yake | minor | as 1Ki 10:24 |
| 2Ch 22:2 | Athalia, binti ya Omri | Athalia, mjukuu wa Omri | moderate | Ahab's daughter; as 2Ki 8:26 |
| Isa 15:5 | wanapanda mteremko wa Luhithi | wanapanda mwinuko wa Luhithi | minor | ma'aleh = ascent; as Jer 48:5 |
| 2Ki 25:14 | na bakuli ndogo | na mabakuli madogo | minor | terms list: bakuli dogo; as Jer 52:18 |
| Sng 4:3 | Kipaji chako ni kama | Panja lako ni kama | minor | raqqah = temple of the head; as Jdg 4-5 |
| Sng 6:7 | Kipaji chako ni kama | Panja lako ni kama | minor | same |
| Lev 11:4 | Lakini hawa hamtawala katika wale wacheuao, au katika wale wenye ukwato uliogawanyika: ngamia | Lakini msile hawa katika wale wacheuao, au katika wale wenye ukwato uliogawanyika: ngamia | moderate | hamtawala is heard as you will not rule |
| Lev 11:9 | Hawa mtawala katika wote waliomo majini: kila mwenye mapezi na magamba aliye majini, baharini na mitoni, hao mtawala. | Mnaweza kula hawa katika wote waliomo majini: kila mwenye mapezi na magamba aliye majini, baharini na mitoni, mnaweza kumla. | moderate | mtawala is heard as ruler |
| Lev 11:21 | Lakini hawa mtawala katika wadudu | Lakini mnaweza kula hawa katika wadudu | moderate | same |
| Lev 11:22 | Katika hao mtawala hawa: | Katika hao mnaweza kula hawa: | moderate | same |
| Psa 21:9 | na moto utawala | na moto utawateketeza | moderate | heard as: the fire will reign |
| Exo 15:7 | nayo yawala kama mabua makavu | nayo yawateketeza kama mabua makavu | minor | yawala is unclear to the ear |
| Deu 30:4 | wako mwisho wa mbingu | wako kwenye miisho ya mbingu | minor | mwisho = end in time |
| Neh 1:9 | wako mwisho wa mbingu | wako kwenye miisho ya mbingu | minor | same |
| 1Ki 8:43 | na kukucha wewe | na kukuogopa wewe | moderate | kukucha is heard as daybreak; as Psa 119:38 |
| 2Ch 6:33 | na kukucha wewe | na kukuogopa wewe | moderate | same |
| Exo 25:14 | ili kulibeba sanduku kwa hiyo | ili itumiwe kulibeba sanduku | minor | kwa hiyo is heard as therefore |
| Exo 25:28 | na meza itabebwa kwa hiyo | nayo itumiwe kuibeba meza | minor | same |
| Exo 38:7 | ili kuibeba kwa hiyo | ili itumiwe kuibeba | minor | same |
| Lev 7:7 | kuhani afanyaye upatanisho kwa hiyo, itakuwa yake | kuhani afanyaye upatanisho kwa sadaka hiyo, itakuwa yake | minor | same |
| Lev 15:32 | hata akawa najisi kwa hiyo | hata akawa najisi kwa sababu yake | minor | same |
| Lev 22:9 | kwa ajili yake, na kufa kwa hiyo | kwa ajili yake, na kufa kwa sababu yake | minor | same |
| Jdg 17:4 | naye akatengeneza kwa hiyo sanamu | naye akavitumia kutengeneza sanamu | minor | same |
| Exo 33:8 | Ikawa kila Musa alipotoka | Ikawa kila mara Musa alipotoka | minor | kila Musa = every Moses |
| Exo 34:34 | Lakini kila Musa alipoingia | Lakini kila mara Musa alipoingia | minor | same |
| Psa 105:38 | kwa kuwa hofu yao ilikuwa imewaangukia | kwa kuwa hofu kwa sababu yao ilikuwa imeiangukia | minor | hofu yao is heard as their own fear |
| Ezk 26:17 | waliowatia hofu yao wote wakaao huko | waliowatia hofu wote wakaao huko | minor | same |
| Ezk 32:24 | waliotia hofu yao katika nchi | waliotia hofu katika nchi | minor | same; as 32:23 |
| Ezk 32:25 | kwa kuwa hofu yao ilitiwa katika nchi | kwa kuwa hofu kwa sababu yao ilitiwa katika nchi | minor | same |
| Ezk 32:26 | walitia hofu yao katika nchi | walitia hofu katika nchi | minor | same |
| Ezk 32:32 | nimetia hofu yangu katika nchi | nimetia hofu kwa sababu yangu katika nchi | minor | hofu yangu = the fear I feel |
| 2Sa 14:27 | Absalomu alizaliwa wana watatu | Absalomu alipata wana watatu | moderate | heard as Absalom being born |
| 2Sa 5:13 | na Daudi akazaliwa tena wana na mabinti | na Daudi akapata tena wana na mabinti | moderate | heard as David being born |
| 2Sa 5:14 | majina ya wale aliozaliwa huko | majina ya wale waliozaliwa kwake huko | minor | relative heard wrongly; as 1Ch 14:4 |
| Jer 20:15 | “Umezaliwa mtoto wa kiume,” | “Mtoto wa kiume amezaliwa kwako,” | moderate | heard as: you have been born |
| Lev 26:33 | na kuufuta upanga nyuma yenu | na kuuchomoa upanga nyuma yenu | moderate | futa = wipe; draw = chomoa |
| Jdg 8:20 | hakufuta upanga wake | hakuuchomoa upanga wake | moderate | same |
| Isa 21:15 | upanga uliofutwa alani | upanga uliochomolewa alani | moderate | same |
| Gen 26:20 | kwa sababu walishindana naye | kwa sababu walizozana naye | minor | shindana = compete |
| 1Sa 2:10 | Wanaoshindana na BWANA | Wanaompinga BWANA | minor | same |
| Job 9:3 | Mtu akitaka kushindana naye mahakamani | Mtu akitaka kubishana naye mahakamani | minor | shindana = compete; riv |
| Job 9:14 | kuyachagua maneno yangu ya kushindana naye | kuyachagua maneno yangu ya kubishana naye | minor | same |
| Job 10:2 | nijulishe kwa nini unashindana nami | nijulishe kwa nini unanishtaki | minor | same |
| Job 13:6 | yaangalieni mashindano ya midomo yangu | yazingatieni mashtaka ya midomo yangu | minor | mashindano = contests; rivot = pleadings |
| Job 13:19 | Ni nani atakayeshindana nami? | Ni nani atakayenishtaki? | minor | riv = bring a case |
| Job 23:6 | Je, angeshindana nami kwa ukuu | Je, angebishana nami kwa ukuu | minor | same |
| Job 33:13 | Kwa nini unashindana naye, ukisema | Kwa nini unabishana naye, ukisema | minor | same |
| Job 33:19 | na kwa mashindano yasiyokoma mifupani mwake | na kwa mapambano yasiyokoma mifupani mwake | minor | mashindano = contests |
| Job 40:2 | atashindana na Mwenyezi | atabishana na Mwenyezi | minor | same |
| Isa 41:11 | wale wanaoshindana nawe | wale wanaogombana nawe | minor | riv |
| Isa 49:25 | mimi nitashindana na yeye ashindanaye nawe | mimi nitampinga yeye akupingaye | minor | as Psa 35:1 |
| Isa 50:8 | Ni nani atakayeshindana nami? | Ni nani atakayebishana nami? | minor | riv |
| Isa 58:4 | ili kugombana na kushindana | ili kugombana na kuzozana | minor | same |
| Jer 2:9 | nitazidi kushindana nanyi, asema BWANA, na pamoja na wana wa wana wenu nitashindana | nitazidi kuwashtaki ninyi, asema BWANA, na wana wa wana wenu nitawashtaki | minor | riv = bring a case |
| Jer 2:29 | Mbona mnashindana nami? | Mbona mnanishtaki? | minor | same |
| Jer 15:10 | mtu wa ugomvi na mtu wa mashindano | mtu wa ugomvi na mtu wa mabishano | minor | mashindano = contests |
| Jer 18:19 | sauti ya wanaoshindana nami | sauti ya wanaonipinga | minor | same |
| Jer 50:24 | kwa sababu ulishindana na BWANA | kwa sababu ulimpinga BWANA | minor | same |
| Hos 4:4 | mtu yeyote asishindane, wala mtu asimkemee mwingine; kwa maana watu wako ni kama wale washindanao na kuhani | mtu yeyote asishtaki, wala mtu asimkemee mwingine; kwa maana watu wako ni kama wale wamshtakio kuhani | minor | riv = bring a case |
| Hab 1:3 | na mashindano yanainuka | na mabishano yanainuka | minor | mashindano = contests |
| Psa 103:9 | Hatateta sikuzote | Hatatoa mashtaka sikuzote | moderate | teta = gossip, quarrel; as Isa 57:16 |
| Job 1:14 | punda walikuwa wakilisha kando yao | punda walikuwa wakila malishoni kando yao | minor | lisha = feed others |
| Jer 6:3 | watalisha kila mmoja mahali pake | watachunga kila mmoja mahali pake | minor | same |
| Jer 50:19 | naye atalisha Karmeli na Bashani | naye atakula malishoni Karmeli na Bashani | minor | same |
| Psa 60:11 | wokovu wa mwanadamu ni bure | wokovu wa mwanadamu ni ubatili | moderate | heard as: man's salvation is free of charge |
| Psa 108:12 | wokovu wa mwanadamu ni bure | wokovu wa mwanadamu ni ubatili | moderate | same |
| Isa 30:7 | Misri husaidia bure na bila faida | msaada wa Misri ni ubatili na utupu | minor | husaidia bure = helps free of charge |
| Pro 23:29 | majeraha ya bure | majeraha bila sababu | minor | bure = free of charge |
| Pro 10:9 | Aendaye kwa ukamilifu huenda salama | Aenendaye kwa ukamilifu huenenda salama | minor | huenda is heard as perhaps |
| Ecc 1:7 | huko huenda tena | huko inaendelea kwenda tena | minor | same; Hebrew: they go again |
| Ecc 2:14 | lakini mpumbavu huenda gizani | lakini mpumbavu hutembea gizani | minor | same |
| Ecc 3:20 | Wote huenda mahali pamoja | Wote wanakwenda mahali pamoja | minor | same |
| Ecc 3:21 | roho ya wana wa wanadamu huenda juu | roho ya wana wa wanadamu hupanda juu | minor | same |
| Ecc 9:3 | na baada ya hayo huenda kwa wafu | na baada ya hayo wanakwenda kwa wafu | minor | same |
| Jdg 11:40 | binti za Israeli huenda kumwombolezea | binti za Israeli walikwenda kumwombolezea | minor | same |
| Hos 4:14 | wanaume wenyewe huenda kando na makahaba | wanaume wenyewe wanakwenda kando pamoja na makahaba | minor | same |
| Num 22:23 | upanga wake uliofutwa mkononi mwake | upanga wake uliochomolewa mkononi mwake | moderate | futa = wipe; draw = chomoa |
| Num 22:31 | upanga wake uliofutwa mkononi mwake | upanga wake uliochomolewa mkononi mwake | moderate | same |
| Jos 5:13 | upanga wake uliofutwa mkononi mwake | upanga wake uliochomolewa mkononi mwake | moderate | same |
| Gen 31:53 | Yakobo akaapa kwa yeye ambaye Isaka | Yakobo akaapa kwake yeye ambaye Isaka | minor | bare kwa yeye |
| Exo 33:16 | Je, si kwa wewe kwenda pamoja nasi | Je, si kwa kwenda kwako pamoja nasi | minor | bare kwa wewe |
| Num 31:3 | kisasi cha BWANA juu ya Midiani | kisasi cha BWANA dhidi ya Midiani | minor | juu ya for against |
| Jos 24:22 | Ninyi ni mashahidi juu ya nafsi zenu | Ninyi ni mashahidi dhidi ya nafsi zenu | minor | same |
| Jdg 7:2 | Israeli asije akajisifu juu yangu | Israeli asije akajisifu dhidi yangu | minor | same |
| Jdg 9:54 | watu wasije wakasema juu yangu | watu wasije wakasema kunihusu | minor | juu yangu for about |
| 2Sa 4:8 | kisasi leo juu ya Sauli na juu ya uzao wake | kisasi leo dhidi ya Sauli na dhidi ya uzao wake | minor | against |
| 1Ki 2:27 | alilolisema huko Shilo juu ya nyumba ya Eli | alilolisema huko Shilo kuhusu nyumba ya Eli | minor | juu ya nyumba = on the roof |
| 1Ki 22:23 | amenena ubaya juu yako | amenena ubaya dhidi yako | minor | against |
| 2Ch 18:22 | amenena ubaya juu yako | amenena ubaya dhidi yako | minor | same |
| 2Ki 9:25 | BWANA alitamka juu yake neno hili | BWANA alitamka dhidi yake neno hili | minor | same |
| 2Ki 10:10 | alilolisema BWANA juu ya nyumba ya Ahabu | alilolisema BWANA dhidi ya nyumba ya Ahabu | minor | same |
| 2Ki 19:21 | BWANA amelinena juu yake: | BWANA amelinena kumhusu: | minor | about him; juu yake is unclear |
| Isa 37:22 | BWANA amelinena juu yake: | BWANA amelinena kumhusu: | minor | same |
| Psa 71:10 | adui zangu wamesema juu yangu | adui zangu wamesema dhidi yangu | minor | against |
| Psa 109:6 | Weka mtu mwovu juu yake | Weka mtu mwovu dhidi yake | minor | same |
| Psa 109:20 | wasemao mabaya juu ya nafsi yangu | wasemao mabaya dhidi ya nafsi yangu | minor | same |
| Isa 48:14 | atayatimiza mapenzi yake juu ya Babeli | atayatimiza mapenzi yake dhidi ya Babeli | minor | same |
| Jer 11:17 | ametamka mabaya juu yako | ametamka mabaya dhidi yako | minor | same |
| Jer 16:10 | ametamka maafa haya makubwa yote juu yetu | ametamka maafa haya makubwa yote dhidi yetu | minor | same |
| Jer 19:15 | maafa yote niliyoyanena juu yake | maafa yote niliyoyanena dhidi yake | minor | same |
| Jer 27:13 | kama BWANA alivyonena juu ya taifa | kama BWANA alivyonena dhidi ya taifa | minor | same |
| Jer 28:8 | walitabiri juu ya nchi nyingi na juu ya falme kubwa | walitabiri dhidi ya nchi nyingi na dhidi ya falme kubwa | minor | same |
| Jer 35:17 | maafa yote niliyoyanena juu yao | maafa yote niliyoyanena dhidi yao | minor | same |
| Jer 36:31 | maafa yote niliyoyanena juu yao | maafa yote niliyoyanena dhidi yao | minor | same |
| Ezk 18:22 | hayatakumbukwa juu yake | hayatakumbukwa dhidi yake | minor | same |
| Ezk 33:16 | hazitakumbukwa juu yake | hazitakumbukwa dhidi yake | minor | same |
| Hos 5:1 | Kwa maana hukumu hii ni juu yenu | Kwa maana hukumu hii ni dhidi yenu | minor | same; ni juu yenu = is your duty |
| Hab 2:6 | mafumbo ya dhihaka juu yake | mafumbo ya dhihaka dhidi yake | minor | same |
| Mic 2:4 | watatunga mithali juu yenu | watatunga mithali dhidi yenu | minor | same |
| Gen 12:5 | na watu waliowapata huko Harani | na watu ambao wao walikuwa wamewapata huko Harani | minor | object relative: heard as the people who got them |
| Gen 31:43 | au wana wao waliowazaa? | au wana wao ambao wao waliwazaa? | minor | object relative: heard as sons who bore them |
| Lev 25:27 | yule mtu aliyemwuzia | yule mtu ambaye yeye alimwuzia | minor | object relative: heard as the man who sold to him |
| Deu 25:6 | mzaliwa wa kwanza atakayemzaa atasimama | mzaliwa wa kwanza ambaye mwanamke huyo atamzaa atasimama | minor | object relative |
| Lam 2:20 | watoto waliowalea kwa upendo | watoto ambao wao waliwalea kwa upendo | minor | object relative: heard as children who reared them |
| 1Ki 13:23 | akamtandikia punda, yule nabii aliyemrudisha | akamtandikia punda yule nabii ambaye yeye alikuwa amemrudisha | moderate | object relative: the guest was brought back (Hebrew, ESV) |
| 2Ki 12:15 | watu waliowakabidhi fedha hiyo mikononi mwao | watu ambao fedha hiyo ilikabidhiwa mikononi mwao | moderate | heard as the men who handed over the money |
| 2Ki 17:34 | wana wa Yakobo, ambaye alimwita jina lake Israeli | wana wa Yakobo, ambaye BWANA alimwita jina lake Israeli | minor | who named whom |
| Psa 105:26 | na Haruni ambaye alimchagua | na Haruni ambaye yeye alimchagua | minor | object relative |
| Psa 106:38 | na ya binti zao, waliowatolea dhabihu sanamu za Kanaani | na ya binti zao, ambao waliwatoa dhabihu kwa sanamu za Kanaani | moderate | heard as the daughters who sacrificed to the idols |
| Jdg 9:54 | Futa upanga wako | Chomoa upanga wako | moderate | futa = wipe; draw = chomoa |
| Ecc 8:8 | katika vita hiyo | katika vita hivyo | minor | vita class 8 |
| Psa 55:18 | katika vita iliyopiganwa nami | katika vita vilivyopiganwa nami | minor | same |
| Pro 24:6 | utafanya vita yako | utafanya vita vyako | minor | same |
| 2Ch 3:15 | na taji iliyokuwa juu | na taji lililokuwa juu | minor | taji class 5 |
| 2Ch 3:15 | juu ya kila moja ilikuwa dhiraa | juu ya kila moja lilikuwa dhiraa | minor | taji class 5 |
| 1Ki 3:6 | umemwekea fadhili hii kubwa | umemwekea fadhili hizi kubwa | minor | fadhili always zi- |
| Lev 26:19 | na kuifanya mbingu yenu iwe kama chuma | na kuzifanya mbingu zenu ziwe kama chuma | minor | mbingu class 10 |
| Num 21:28 | na mwali wa moto katika mji wa Sihoni | na mwali wa moto kutoka mji wa Sihoni | minor | min: from |
| Exo 2:23 | Wana wa Israeli wakaugua kwa sababu ya utumwa | Wana wa Israeli wakaugulia kwa sababu ya utumwa | minor | ugua is heard as fall ill; groan = ugulia |
| Job 24:12 | Kutoka mjini watu huugua | Kutoka mjini watu huugulia | minor | same |
| Psa 55:2 | nami naugua | nami naugulia | minor | same |
| Psa 77:3 | nami naugua; | nami naugulia; | minor | same |
| Pro 29:2 | watu huugua | watu huugulia | minor | same |
| Isa 16:7 | Mtaugua, mkiwa | Mtaugulia, mkiwa | minor | same |
| Isa 24:7 | wanaugua. | wanaugulia. | minor | same |
| Jer 22:23 | jinsi utakavyougua utungu | jinsi utakavyougulia utungu | minor | same |
| Jer 48:31 | wataugua kwa ajili | wataugulia kwa ajili | minor | same |
| Jer 51:52 | waliojeruhiwa wataugua. | waliojeruhiwa wataugulia. | minor | same |
| Lam 1:4 | makuhani wake wanaugua | makuhani wake wanaugulia | minor | same |
| Lam 1:8 | naye mwenyewe anaugua na | naye mwenyewe anaugulia na | minor | same |
| Lam 1:11 | Watu wake wote wanaugua wakitafuta | Watu wake wote wanaugulia wakitafuta | minor | same |
| Lam 1:21 | Wamesikia kwamba ninaugua, | Wamesikia kwamba ninaugulia, | minor | same |
| Ezk 9:4 | watu wanaougua na kulia | watu wanaougulia na kulia | minor | same |
| Ezk 21:6 | ugua! Ugua mbele | ugulia! Ugulia mbele | minor | same |
| Ezk 21:7 | ‘Mbona unaugua?’ | ‘Mbona unaugulia?’ | minor | same |
| Ezk 24:23 | na kuugua kila mtu kwa ndugu yake | na kuugulia kila mtu kwa ndugu yake | minor | same |
| Ezk 26:15 | waliojeruhiwa watakapougua, | waliojeruhiwa watakapougulia, | minor | same |
| Ezk 30:24 | naye ataugua mbele ya mfalme huyo, kama auguavyo mtu aliyejeruhiwa | naye ataugulia mbele ya mfalme huyo, kama auguliavyo mtu aliyejeruhiwa vibaya hata kufa | minor | same; chalal = fatally wounded |
| Jol 1:18 | Jinsi wanyama wanavyougua! | Jinsi wanyama wanavyougulia! | minor | same |
| Neh 8:17 | wakatengeneza vibanda, wakakaa katika vibanda hivyo | likatengeneza vibanda, likakaa katika vibanda hivyo | minor | kusanyiko takes its own verb |
| 2Sa 20:4 | wakusanyike kwa siku tatu | wakusanyike ndani ya siku tatu | moderate | heard as: for three days |
| Isa 59:4 | ajiteteaye kwa kweli | ajiteteaye kwa ukweli | minor | kwa kweli = really |
| Psa 85:7 | na utupe wokovu wako | na utupatie wokovu wako | moderate | utupe is heard as: throw away your salvation |
| Num 14:8 | atatuingiza katika nchi hii na kutupa, | atatuingiza katika nchi hii na kutupatia, | minor | kutupa alone is heard as throw |
| Deu 1:25 | anatupa ni njema | anatupatia ni njema | minor | same |
| Deu 2:29 | Mungu wetu, anatupa | Mungu wetu, anatupatia | minor | same |
| Deu 26:3 | kwamba atatupa | kwamba atatupatia | minor | same |
| Jos 5:6 | kwamba atatupa | kwamba atatupatia | minor | same |
| 1Sa 30:23 | kwa vitu alivyotupa BWANA | kwa vitu alivyotupatia BWANA | minor | same |
| Mal 3:14 | wajibu aliotupa | wajibu aliotupatia | minor | same |
| Lev 11:44 | jitakaseni, mwe watakatifu | jitakaseni, muwe watakatifu | minor | spelling |
| Lev 20:7 | jitakaseni, mwe watakatifu | jitakaseni, muwe watakatifu | minor | same |
| Lev 20:26 | ili mwe wangu | ili muwe wangu | minor | same |
| Dan 9:16 | kwa maana kwa sababu ya dhambi zetu, na kwa sababu ya maovu ya baba zetu, Yerusalemu na watu wako wamekuwa kitu cha aibu mbele ya wote wanaotuzunguka. | kwa maana Yerusalemu na watu wako wamekuwa kitu cha aibu mbele ya wote wanaotuzunguka, kwa sababu ya dhambi zetu, na kwa sababu ya maovu ya baba zetu. | minor | doubled kwa maana kwa sababu |
| Hab 1:16 | kwa sababu kwa hivyo fungu lake | kwa sababu kwa hizo fungu lake | minor | agreement: the nets |
| Gen 34:13 | wakamjibu Shekemu na Hamori | wakawajibu Shekemu na Hamori | minor | singular object with two persons |
| Lev 10:6 | Musa akamwambia Haruni, na Eleazari na Ithamari | Musa akawaambia Haruni, na Eleazari na Ithamari | minor | same |
| Lev 10:12 | Musa akamwambia Haruni, na Eleazari na Ithamari | Musa akawaambia Haruni, na Eleazari na Ithamari | minor | same |
| Num 12:4 | BWANA akamwambia Musa, na Haruni, na Miriamu | BWANA akawaambia Musa, na Haruni, na Miriamu | minor | same |
| Num 32:2 | wakamwambia Musa, na Eleazari kuhani | wakawaambia Musa, na Eleazari kuhani | minor | same |
| 2Ki 21:7 | BWANA alimwambia Daudi na Sulemani mwanawe | BWANA aliwaambia Daudi na Sulemani mwanawe | minor | same |
| 2Ch 33:7 | Mungu alimwambia Daudi na Sulemani mwana wake | Mungu aliwaambia Daudi na Sulemani mwana wake | minor | same |
| 2Ki 22:12 | Mfalme akamwamuru Hilkia kuhani | Mfalme akawaamuru Hilkia kuhani | minor | same |
| 2Ch 34:20 | Mfalme akamwamuru Hilkia | Mfalme akawaamuru Hilkia | minor | same |
| Jer 36:26 | Mfalme akamwamuru Yerahmeeli | Mfalme akawaamuru Yerahmeeli | minor | same |
| Exo 6:3 | Nami nilimtokea Abrahamu, na Isaka, na Yakobo | Nami niliwatokea Abrahamu, na Isaka, na Yakobo | minor | singular object with several persons |
| Gen 34:24 | wakamsikiliza Hamori na Shekemu | wakawasikiliza Hamori na Shekemu | minor | same |
| Gen 49:31 | Huko walimzika Abrahamu na Sara | Huko waliwazika Abrahamu na Sara | minor | same |
| Gen 49:31 | huko walimzika Isaka na Rebeka | huko waliwazika Isaka na Rebeka | minor | same |
| 1Sa 11:7 | kumfuata Sauli na Samweli | kuwafuata Sauli na Samweli | minor | same |
| Jos 21:1 | wakamkaribia Eleazari kuhani, na Yoshua | wakawakaribia Eleazari kuhani, na Yoshua | minor | same |
| Jdg 1:10 | wakampiga Sheshai, na Ahimani, na Talmai | wakawapiga Sheshai, na Ahimani, na Talmai | minor | same |
| Psa 106:16 | walimhusudu Musa, na Haruni | waliwahusudu Musa, na Haruni | minor | same |
| Gen 22:24 | akamzaa Teba | akawazaa Teba | minor | object agreement, plural list |
| Gen 25:3 | Yokshani akamzaa Sheba na Dedani | Yokshani akawazaa Sheba na Dedani | minor | same |
| Gen 36:5 | Oholibama akamzaa Yeushi | Oholibama akawazaa Yeushi | minor | same |
| 1Ch 4:2 | Yahathi akamzaa Ahumai na Lahadi | Yahathi akawazaa Ahumai na Lahadi | minor | same |
| Exo 32:8 | wamejifanyia ndama ya kusubu, wameisujudia, wameitolea dhabihu | wamejifanyia ndama wa kusubu, wamemsujudia, wamemtolea dhabihu | minor | the calf: animals class 1, as Deu 9 and Kings |
| Exo 32:19 | akaiona ile ndama | akamwona yule ndama | minor | same |
| Exo 32:20 | Akaitwaa ile ndama waliyoifanya, akaichoma kwa moto, akaisaga mpaka ikawa unga laini | Akamtwaa yule ndama waliyemfanya, akamchoma kwa moto, akamsaga mpaka akawa unga laini | minor | same |
| Exo 32:24 | ikatoka ndama hii | akatoka ndama huyu | minor | same |
| Exo 32:35 | waliifanya ile ndama, ambayo Haruni aliifanya | walimfanya yule ndama, ambaye Haruni alimfanya | minor | same |
| 2Ch 11:15 | na wa ndama alizozitengeneza | na wa ndama aliowatengeneza | minor | same; as 1Ki 12:32 |
| 2Ch 13:8 | na mnazo ndama za dhahabu ambazo Yeroboamu aliwatengenezea | na mnao ndama wa dhahabu ambao Yeroboamu aliwatengenezea | minor | same |
| Neh 9:18 | ndama ya kusubu | ndama wa kusubu | minor | same |
| Hos 8:5 | Ameikataa ndama yako | Amemkataa ndama wako | minor | same |
| Hos 8:6 | Kwa maana hii pia imetoka kwa Israeli; fundi aliifanya, nayo si Mungu; naam, ndama ya Samaria itakuwa vipande vipande. | Kwa maana huyu pia ametoka kwa Israeli; fundi alimfanya, naye si Mungu; naam, ndama wa Samaria atakuwa vipande vipande. | minor | same |
| Hos 10:5 | kwa ajili ya ndama ya Beth-Aveni; kwa maana watu wake wataiombolezea, na makuhani wake wa sanamu walioishangilia, kwa sababu ya utukufu wake | kwa ajili ya ndama wa Beth-Aveni; kwa maana watu wake watamwombolezea, na makuhani wake wa sanamu waliomshangilia, kwa sababu ya utukufu wake | minor | same |
| Hos 10:6 | Hiyo nayo itachukuliwa mpaka Ashuru, iwe ushuru | Huyo naye atachukuliwa mpaka Ashuru, awe ushuru | minor | same |
| Psa 109:6 | na mshitaki asimame | na mshtaki asimame | minor | one spelling |
| Sng 1:4 | wana haki kukupenda | wanakupenda ipasavyo | minor | broken phrase; wana haki = they have the right |
| 1Ch 27:6 | alikuwemo | alikuwamo | minor | spelling |
| Num 24:5 | Jinsi yalivyo mazuri mahema yako, ee Yakobo, makao yako, ee Israeli! | Jinsi mahema yako yalivyo mazuri, ee Yakobo, na makao yako, ee Israeli! | minor | independent wording |
