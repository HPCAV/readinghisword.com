# Final consistency pass, New Testament (Dec 2026)
106 verses changed; 107 edits, every one listed below. The text before this pass is in tools/final/before/. Scripts and raw hit lists are in tools/final/. No Swahili Bible was opened; tools/overlap.py was run for references only.

## 1. Points the reviews left open
| Point | Settled | What was done |
|---|---|---|
| hema class 5 | yes | already class 5 in all 20 places; Rev 15:5 too |
| sikuzote / siku zote | sikuzote (51 places against 9) | Mat, Mrk, Luk, Rom changed; "siku zote" stays at Mat 28:20 and Rom 14:5, where the Greek says "all the days", "every day" |
| knock | piga hodi | Act 12:13, 16; Rev 3:20 |
| believe | amini | Act 17:4; 28:24 |
| Heb 9:15-17 | agano; agano la wosia in vv. 16-17 | kept as review 3 left it: v. 18 "therefore" needs the same word |
| Luk 18:13 | nirehemu | kept: kipatanisho has no natural verb form for a prayer |
| patriarchēs | babu mkuu, mababu wakuu | Act 7:8-9 |
| Bwana Mkubwa, kuume, miujiza, wosia, Jehanamu (2Pe 2:4) | Mkuu, kulia, matendo ya nguvu, agano la wosia, vilindi vya Kuzimu | stale rows corrected in _glossary_NT-A, -B, -C.md and _names.tsv (G1988) |

## 2. Names
Every name in the Greek was checked by Strong's number against _names.tsv, and every capitalised word in the text was listed. One change: Luk 3:32 Shela is now Sala, because this man is Boaz's father (Salmon), not the Shelah of v. 35; _names.tsv G4527 has both. The other hits were words of the Majority Text, which the BSB leaves out.

## 3. Parallels
All pairs of verses with five or more Greek words in a row in common (2,811 pairs) were compared, and those where the Greek agrees closely but the Swahili does not were read. Also read side by side: about 50 sets of Old Testament quotations, 24 passages of Ephesians and Colossians, 2 Peter 2-3 and Jude, letter openings and closings, "Amin, amin" (25 times, one form), "Amin, nawaambia", and the "I am" sayings. The parallels were already close; the changes are in the list.
- The openings of Eph, Col and 2Ti again read as 2Co 1:1 ("mtume wa Kristo Yesu kwa mapenzi ya Mungu"). Review 3 had turned them round to stand further from other Bibles, but the Greek is the same, and the turned order could be heard as "God, the apostle of Christ". They are fixed formulas and show again in _overlap.tsv.

## 4. Checks by script
| Check | Result |
|---|---|
| numbers against the BSB, both ways | no errors; differences are the Greek's own units (stadia, ratili) and "one and a half years" given as months |
| quotation marks | all closed in every chapter; Mrk 10:7-8 given the marks of its OT quotation, as Mat 19:5 |
| double spaces, doubled words, figures | none wrong; doubled words are idioms (ile ile, wawili wawili) or names |
| very short or long verses | the 70 extremes read; nothing missing or added |
| noun class: possessive, demonstrative, adjective, number, subject, object and relative, for every noun with enough examples | about 25 faults mended, mostly plural verbs after umati and makundi ya watu |
| word forms | wrong forms mended at Act 5:20 (mwaambieni) and Act 5:38 (mwaacheni); one spelling each for vema, nyosha, kumwua, mwuaji, akiisha |

tools/check.py: only the verses that are empty on purpose, because they have no BSB line. tools/overlap.py: median likeness 0.57; 265 verses near-identical, counting the trial chapters (261 before this pass), nearly all names, formulas and very short verses.

## 5. Lists
_glossary.md has a new section 10 with the three section lists folded in and a table of OT quotations whose wording is fixed. _reader-questions.md has 40 places for a native Baptist reader.

## 6. Left as they are
- adhabu ya hatia (condemnation), haki for "the right to" (Jhn 1:12; 1Co 9), 1Co 2:1 ushuhuda (the Greek words in our source have "mystery"), 1Co 11:10 "ishara ya" (added for sense).
- mpaka in the Gospels and hadi elsewhere: both are right, and a change would be taste.
- msimamizi (Gospels) and wakili (letters) for oikonomos: a steward of goods, and a trustee of God's mysteries.
- The Swahili was judged by rule and by comparison within our own text. No native speaker has read it yet.

## All edits
| Ref | Old | New | Why |
|---|---|---|---|
| Mat 2:8 | Mkishamwona | Mkiisha kumwona | one form of kwisha |
| Mat 4:6 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Mat 10:32 | mbele ya Baba yangu | mbele za Baba yangu | mbele za of God, as Rev 3:5 and the rest |
| Mat 10:33 | mbele ya Baba yangu | mbele za Baba yangu | same |
| Mat 12:23 | yakashangaa, wakasema | yakashangaa, yakasema | noun class |
| Mat 13:35 | kuwekwa msingi wa ulimwengu | kuwekwa misingi ya ulimwengu | katabole kosmou: one phrase, as Jhn, Eph, 1Pe, Rev |
| Mat 13:41 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Mat 15:27 | mabwana zao | mabwana wao | one concord for mabwana (class 2) |
| Mat 16:27 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Mat 22:33 | Makundi ya watu waliposikia hayo, waliyastaajabia | Makundi ya watu yaliposikia hayo, yaliyastaajabia | noun class, as Mat 9:8 and the rest |
| Mat 24:31 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Mat 25:34 | kuwekwa msingi wa ulimwengu | kuwekwa misingi ya ulimwengu | same |
| Mat 25:41 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Mat 26:11 | Kwa maana maskini mnao siku zote pamoja nanyi, lakini mimi hamnami siku zote. | Kwa maana maskini mnao sikuzote pamoja nanyi, lakini mimi hamnami sikuzote. | spelling: sikuzote |
| Mat 27:29 | taji ya miiba, wakaiweka | taji la miiba, wakaliweka | taji class 5 (all other places) |
| Mrk 10:7 | Kwa sababu hii mwanamume | ‘Kwa sababu hii mwanamume | OT quotation takes marks (glossary 6), as Mat 19:5 |
| Mrk 10:8 | watakuwa mwili mmoja; hivyo | watakuwa mwili mmoja’; hivyo | same |
| Mrk 14:7 | maskini mnao siku zote | maskini mnao sikuzote | spelling |
| Mrk 14:7 | hamnami siku zote | hamnami sikuzote | spelling |
| Mrk 15:17 | taji ya miiba | taji la miiba | taji class 5 |
| Luk 3:7 | makundi ya watu waliotoka | makundi ya watu yaliyotoka | noun class |
| Luk 3:10 | Makundi ya watu wakamwuliza, wakisema | Makundi ya watu yakamwuliza, yakisema | noun class |
| Luk 3:32 | mwana wa Shela | mwana wa Sala | Sala here is Boaz father (Salmon), not Shelah of 3:35; as BSB |
| Luk 4:10 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Luk 11:50 | kuwekwa msingi wa ulimwengu | kuwekwa misingi ya ulimwengu | same |
| Luk 15:31 | siku zote | sikuzote | spelling |
| Luk 18:1 | siku zote | sikuzote | spelling |
| Luk 21:21 | Hapo walio Yudea | Ndipo walio Yudea | tote, as Mat 24:16; Mrk 13:14 |
| Luk 21:36 | mbele ya Mwana wa Adamu | mbele za Mwana wa Adamu | same, as Rev 7:9; 14:10 |
| Jhn 1:27 | hata kuufungua ukanda wa kiatu chake | hata kuilegeza kamba ya kiatu chake | as Mrk 1:7; Luk 3:16 |
| Jhn 2:10 | wakisha kulewa | wakiisha kulewa | one form |
| Jhn 4:17 | vyema | vema | one spelling of the adverb (majority vema) |
| Jhn 6:2 | kwa sababu waliziona ishara | kwa sababu uliziona ishara | noun class |
| Jhn 8:48 | vyema | vema | one spelling of the adverb (majority vema) |
| Jhn 10:4 | Akisha kuwatoa | Akiisha kuwatoa | one form |
| Jhn 12:12 | kwenye sikukuu, waliposikia | kwenye sikukuu, uliposikia | noun class |
| Jhn 13:13 | vyema | vema | one spelling of the adverb (majority vema) |
| Jhn 16:21 | akisha kumzaa | akiisha kumzaa | one form |
| Jhn 18:23 | vyema | vema | one spelling of the adverb (majority vema) |
| Act 2:6 | umati ukakusanyika, wakashangazwa | umati ukakusanyika, ukashangazwa | noun class |
| Act 4:25 | na kabila za watu zikawaza | na makabila ya watu yakawaza | kabila, plural makabila |
| Act 4:32 | wale walioamini walikuwa na moyo mmoja | wale walioamini ilikuwa na moyo mmoja | noun class (jamii) |
| Act 5:20 | mwaambieni watu | mkawaambie watu | wrong verb form |
| Act 5:38 | mwaacheni | waacheni | wrong verb form |
| Act 6:7 | kundi kubwa la makuhani wakaitii | kundi kubwa la makuhani likaitii | noun class |
| Act 7:8 | akawazaa wale baba wa makabila kumi na mawili | akawazaa wale mababu wakuu kumi na wawili | patriarches = babu mkuu (Act 2:29; Heb 7:4) |
| Act 7:9 | Na baba hao, wakimwonea | Na mababu hao wakuu, wakimwonea | same |
| Act 8:6 | kwa nia moja wakayazingatia yaliyosemwa na Filipo, walipomsikia | kwa nia moja ukayazingatia yaliyosemwa na Filipo, ulipomsikia | noun class |
| Act 10:22 | vyema | vema | one spelling of the adverb (majority vema) |
| Act 10:33 | vyema | vema | one spelling of the adverb (majority vema) |
| Act 12:13 | Alipobisha mlango wa lango | Alipopiga hodi kwenye mlango wa lango | krouo = piga hodi |
| Act 12:16 | akaendelea kubisha | akaendelea kupiga hodi | krouo |
| Act 14:11 | wakapaza sauti zao, wakisema | ukapaza sauti, ukisema | noun class |
| Act 15:28 | vyema | vema | one spelling of the adverb (majority vema) |
| Act 15:29 | vyema | vema | one spelling of the adverb (majority vema) |
| Act 16:2 | vyema | vema | one spelling of the adverb (majority vema) |
| Act 16:16 | mabwana zake | mabwana wake | same |
| Act 17:4 | wakasadiki | wakaamini | peitho; amini |
| Act 22:12 | vyema | vema | one spelling of the adverb (majority vema) |
| Act 28:24 | Wengine walisadiki | Wengine waliamini | amini |
| Act 28:25 | vyema | vema | one spelling of the adverb (majority vema) |
| Rom 2:4 | unaudharau wingi wa wema | unaudharau utajiri wa wema | ploutos = utajiri (Eph 3:8; Col 1:27) |
| Rom 9:23 | aujulishe wingi wa utukufu | aujulishe utajiri wa utukufu | ploutos tes doxes, as Col 1:27 |
| Rom 11:10 | siku zote | sikuzote | spelling |
| 1Co 6:5 | muone aibu | mwone aibu | one spelling |
| 1Co 14:35 | waume wao | waume zao | kin possessive, as Eph 5; Col 3; wake zao |
| 1Co 15:34 | muone aibu | mwone aibu | one spelling |
| 2Co 6:9 | kama wanaoadhibiwa, lakini | kama wanaoadibishwa, lakini | paideuo = adibisha (glossary C), as 1Co 11:32; Heb 12:6; Rev 3:19 |
| 2Co 10:14 | hatujinyooshi | hatujinyoshi | one spelling (nyosha, 58 places) |
| Eph 1:1 | Paulo, kwa mapenzi ya Mungu mtume wa Kristo Yesu, kwa | Paulo, mtume wa Kristo Yesu kwa mapenzi ya Mungu, kwa | same Greek as 2Co 1:1 |
| Eph 1:7 | kulingana na wingi wa neema | kulingana na utajiri wa neema | ploutos |
| Eph 1:18 | na wingi wa utukufu wa urithi | na utajiri wa utukufu wa urithi | ploutos, as Col 1:27 |
| Eph 2:7 | auonyeshe wingi upitao | auonyeshe utajiri upitao | ploutos |
| Eph 3:16 | kulingana na wingi wa utukufu | kulingana na utajiri wa utukufu | ploutos |
| Php 3:13 | kujinyoosha | kujinyosha | one spelling |
| Col 1:1 | Paulo, kwa mapenzi ya Mungu mtume wa Kristo Yesu, na | Paulo, mtume wa Kristo Yesu kwa mapenzi ya Mungu, na | same Greek as 2Co 1:1 |
| 1Th 2:15 | waliomuua | waliomwua | one spelling (mwua, 40 places) |
| 1Th 2:19 | mbele ya Bwana wetu | mbele za Bwana wetu | same |
| 2Th 2:8 | atamuua | atamwua | one spelling |
| 2Ti 1:1 | Paulo, kwa mapenzi ya Mungu mtume wa Kristo Yesu, kulingana | Paulo, mtume wa Kristo Yesu kwa mapenzi ya Mungu, kulingana | same Greek as 2Co 1:1 |
| Tit 1:4 | mtoto wangu wa kweli kulingana | mtoto wangu halisi kulingana | gnesio tekno, as 1Ti 1:2 |
| Tit 2:4 | waume wao | waume zao | same |
| Tit 2:5 | waume wao | waume zao | same |
| Phm 1:1 | na Timotheo ndugu yetu | na ndugu yetu Timotheo | as 2Co 1:1; Col 1:1 |
| Heb 2:5 | alikouweka ulimwengu ujao | alikoutiisha ulimwengu ujao | hypotasso = tiisha, as 1Co 15:27; Eph 1:22 |
| Heb 2:8 | uliviweka vitu vyote chini ya miguu yake.” Kwa maana katika kuviweka vitu vyote chini yake, hakukiacha chochote kisichowekwa chini yake. Lakini sasa hatuoni bado vitu vyote vikiwa vimewekwa chini yake. | ulivitiisha vitu vyote chini ya miguu yake.” Kwa maana katika kuvitiisha vitu vyote chini yake, hakukiacha chochote kisichotiishwa chini yake. Lakini sasa hatuoni bado vitu vyote vikiwa vimetiishwa chini yake. | Psa 8:6 as 1Co 15:27; Eph 1:22 |
| Heb 12:13 | zilizonyooka | zilizonyoka | one spelling |
| Jas 5:6 | kumuua | kumwua | one spelling |
| 1Pe 2:18 | mabwana zenu | mabwana wenu | same |
| 1Pe 3:5 | waume wao | waume zao | same |
| 1Pe 4:15 | muuaji | mwuaji | one spelling |
| 3Jn 1:6 | vyema | vema | one spelling of the adverb (majority vema) |
| 3Jn 1:12 | vyema | vema | one spelling of the adverb (majority vema) |
| Jud 1:22 | Wahurumieni wale | Warehemuni wale | eleeo = rehemu (glossary) |
| Jud 1:23 | wengine wahurumieni kwa hofu | wengine warehemuni kwa hofu | as v. 22 |
| Rev 1:6 | utukufu na uwezo | utukufu na uweza | kratos, as 1Pe 4:11; Jud 25 |
| Rev 1:8 | “Mimi ni Alfa | “Mimi ndimi Alfa | ego eimi + predicate, as 1:17 |
| Rev 2:27 | naye atawachunga kwa | naye atayachunga kwa | mataifa: ya-, as 12:5; 19:15 |
| Rev 3:5 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Rev 3:20 | ninabisha hodi | ninapiga hodi | krouo |
| Rev 5:13 | utukufu na uwezo | utukufu na uweza | kratos |
| Rev 12:7 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake (twice) |
| Rev 12:9 | malaika zake | malaika wake | glossary 4: malaika animate, malaika wake |
| Rev 21:6 | Mimi ni Alfa | Mimi ndimi Alfa | same |
| Rev 22:13 | Mimi ni Alfa | Mimi ndimi Alfa | same |
| Rev 22:19 | mji mtakatifu, ambayo habari zake zimeandikwa | mji mtakatifu, ambavyo habari zake zimeandikwa | noun class: tree and city together |
| Rev 22:21 | Bwana Yesu na iwe pamoja | Bwana Yesu iwe pamoja | benediction formula |
