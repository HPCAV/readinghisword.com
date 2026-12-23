# Review, section B: Job, Psalms, Proverbs, Ecclesiastes, Song of Songs (2026-12-21)

Reviewer: a second AI pass, not the drafter. No native Kazakh reader has checked this text yet.

## Method
- Every verse of the five books was read beside the word-by-word glosses of the Hebrew in the ORIG line. The Hebrew words themselves, the BSB and the KJV were not read line by line; they were not opened again for most verses.
- By script, over all five books: YHWH, Adonai and Selah against Strong's numbers, about 75 key terms, quotation marks, doubled words, stray Latin letters; New Testament quotations; 1 Chronicles 16 with Psalms 96 and 105; 2 Samuel 22 with Psalm 18.
- `tools/check.py` passes for all five books.

| Book | Verses read | Corrections |
|---|---|---|
| Job | 1070 | 8 |
| Psa | 2461 | 15 |
| Pro | 915 | 21 |
| Ecc | 222 | 1 |
| Sng | 117 | 1 |
| All | 4785 | 46 |

## Job: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 3:3 | „Ұл жүкті болды“ деген түн | „Құрсаққа ұл бітті“ деген түн | wrong subject: read "a boy became pregnant"; Heb. "a man is conceived" |
| 4:2 | сен шыдамың таусыла ма | сенің шыдамың таусыла ма | grammar: genitive with possessed noun |
| 6:28 | бетіңе қарап өтірік | беттеріңе қарап өтірік | number: "your faces" (plural addressees) |
| 19:25 | оның соңында топырақтың | ақырында оның топырақтың | "at the last he will stand"; old wording read "at its/his end" |
| 30:29 | шибөрілерге | шиебөрілерге | spelling, as in Isaiah and Jeremiah |
| 32:4 | өйткені олар одан жасы үлкен еді | өйткені олардың жасы одан үлкен еді | grammar |
| 38:37 | Топырақ құймадай қатып, кесектер бір-біріне жабысқанда, | Бұлттарды даналықпен кім санай алады, көктің торсықтарын кім төңкере алады, | verses 37 and 38 had each other's contents |
| 38:38 | бұлттарды даналықпен кім санай алады, көктің торсықтарын кім төңкере алады? | топырақ құймадай қатып, кесектер бір-біріне жабысқанда? | verses 37 and 38 had each other's contents |

## Psa: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 1:2 | Ол Жаратқан Иенің Заңынан | Қайта, ол Жаратқан Иенің Заңынан | "but" (ki im) had been dropped |
| 18:26 | ал қыңырға қарсы шығасың | ал қыңырға қитұрқы етіп көрсетесің | literal: "show yourself tortuous"; matches 2 Samuel 22:27 |
| 19:14 | менің жартасым әрі құтқарушым | менің жартасым әрі Құтқарушым | title of God capitalized (glossary, Job 19:25) |
| 35:20 | жердегі момындарға қарсы | жердегі тыныш адамдарға қарсы | "the quiet of the land"; момын is kept for anavim |
| 44:19 | шибөрілер | шиебөрілер | spelling |
| 51:4 | жамандық істедім. Сондықтан сен сөздеріңде әділсің, соттағанда мінсізсің. | жамандық істедім — сен сөздеріңде әділ болып шығуың, соттағанда мінсіз болуың үшін. | purpose clause (lemaan) had become "therefore"; wording as Rom 3:4 |
| 68:14 | Салмонға | Цалмонға | Zalmon as in Judges 9:48 (Салмон is Ruth's Salmon) |
| 72:1 | Сүлейменнің жыры. | Сүлейменнікі. | title has only "Of Solomon" |
| 78:35 | өз құтқарушысы екенін | өз Құтқарушысы екенін | title of God (goel), glossary B |
| 78:47 | інжір ағаштарын | сикомор ағаштарын | sycamore, as 1 Kings 10:27, 1 Chronicles 27:28, Luke 19:4 |
| 80:11 | Өзенге дейін | өзенге дейін | "the River" is lower case elsewhere (72:8, glossary) |
| 106:15 | азғындататын дерт | жүдететін дерт | "wasting disease"; old word meant "morally corrupting" |
| 119:99 | Мен барлық ұстаздарымнан түсініктімін | Менің түсінігім барлық ұстаздарымнан артық | түсінікті means "intelligible", not "having insight" |
| 127:1 | Сүлейменнің әні. | Сүлейменнікі. | title has only "Of Solomon" |
| 37:30 | оның тілі әділдікті сөйлейді | оның тілі әділ сотты айтады | mishpat (justice), not tsedeq |

## Pro: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 1:5 | түсінікті адам | түсінігі бар адам | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 10:13 | Түсінікті адамның | Түсінігі бар адамның | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 10:23 | түсінікті адамға | түсінігі бар адамға | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 11:12 | түсінікті адам | түсінігі бар адам | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 14:6 | түсінікті адамға | түсінігі бар адамға | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 14:33 | түсінікті адамның | түсінігі бар адамның | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 15:14 | Түсінікті жүрек | Түсінігі бар жүрек | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 15:21 | түсінікті адам | түсінігі бар адам | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 16:21 | түсінікті деп аталады | түсінігі бар деп аталады | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 17:10 | түсінікті адамға | түсінігі бар адамға | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 17:24 | түсінікті адамның | түсінігі бар адамның | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 17:27 | рухы салқын адам түсінікті | рухы салқын адамның түсінігі бар | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 17:28 | түсінікті саналады | түсінігі бар деп саналады | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 18:15 | Түсінікті жүрек | Түсінігі бар жүрек | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 19:25 | түсінікті адамды | түсінігі бар адамды | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 20:5 | түсінікті адам | түсінігі бар адам | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 28:2 | түсінікті әрі білімді адам | түсінігі бар әрі білімді адам | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 28:7 | түсінікті ұл | түсінігі бар ұл | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 28:11 | түсінікті кедей | түсінігі бар кедей | "man of understanding": түсінікті means "intelligible"; as Job 34:10 |
| 23:2 | Егер жанашыл болсаң | Егер ашқарақ болсаң | "given to appetite"; жанашыл is not a word in this sense |
| 23:11 | олардың құтқарушысы күшті | олардың Құтқарушысы күшті | Redeemer (goel) = God, title capitalized |

## Ecc: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 9:11 | түсініктілердікі | түсінігі барлардікі | түсінікті means "intelligible", not "having understanding" |

## Sng: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 6:4 | Тирсадай | Тирцадай | name as in 1 and 2 Kings and the glossary |

## Harp and lyre
- Settled: kinnor лира, nevel арфа. The two words often stand in one verse (Ps 33:2, 57:8, 71:22; 1Sa 10:5; 2Sa 6:5; 1Ki 10:12), so Hebrew needs two. No verse in this section had to change.
- To change by whoever has the books: арфа to лира in Gen 4:21, Gen 31:27, 1Sa 16:16, 1Sa 16:23. All other finished books already agree.
- The New Testament keeps арфа for Greek kithara (1Co 14:7, Revelation).

## For other sections (not edited here)
- 2Sa 22 is worded quite differently from Ps 18 where the Hebrew agrees, and has «Аса Жоғары Құдай» (22:14) against the glossary's «Аса Биік Құдай».
- түсінікті for a person ("having understanding") also stands in 1Ki 3:12 and 1Ch 27:32 and Deu 4:6; here it is now «түсінігі бар».
- shaphan is даман in Lev 11:5 and Deu 14:7 but суыр (marmot) in Ps 104:18 and Pro 30:26. One word should be chosen; left as it is.

## Doubtful, for a native reader
- «түсінігі бар адам» for "man of understanding" (Proverbs): is it natural? Was түсінікті really wrong?
- Job 3:3 «Құрсаққа ұл бітті»; Pro 23:2 ашқарақ; Ps 106:15 жүдететін дерт.
- Ps 2:12 «Ұлды сүйіңдер» means "kiss the Son", but can be heard as "love".
- Ps 18:26 қитұрқы said of God ("show yourself tortuous").
- Ps 25:21: the source's Hebrew line has YHWH; the BSB and the draft do not. Left out.
- Readings kept from the draft: Ps 2:2 Мәсіх, Ps 8:5 "angels", Ps 22:16 "pierced", Job 19:25-27, Ps 68, Pro 8:22 иеленді, Pro 26:10, Ecc 5:9, Sng 6:12, Sng 8:6 "flame of the LORD".
