# Review, section A: Genesis to Deuteronomy (2026-12-21)

Reviewer: a second AI pass, not the drafter. No native Kazakh reader has checked this text yet.

## Method
- Every verse of the five books was read beside the word-by-word English glosses of the Hebrew in the ORIG line. The Hebrew words themselves, the BSB and the KJV were not read line by line; they were opened only for doubtful verses.
- Quotations in the New Testament (Acts 7, Romans, Galatians, Hebrews and others) were compared with these books. Census and booty totals in Numbers 1-4, 26 and 31 were added up.
- `tools/check.py` passes for all five books.

| Book | Verses read | Corrections |
|---|---|---|
| Gen | 1533 | 9 |
| Exo | 1213 | 5 |
| Lev | 859 | 7 |
| Num | 1288 | 4 |
| Deu | 959 | 12 |
| All | 5852 | 37 |

## Gen: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 2:2 | Құдай жетінші күнге дейін өзі жасаған ісін аяқтап | Құдай жетінші күні өзі жасаған ісін аяқтап | Heb. "on the seventh day", not "by" |
| 4:21 | Ол арфа мен | Ол лира мен | kinnor = лира (glossary B) |
| 18:26 | олар үшін бүкіл жерді кешіремін | олар үшін сол жерді түгел кешіремін | "all the place"; old wording read "the whole earth" |
| 19:9 | енді сот болғысы келеді | енді төреші болғысы келеді | human judge = төреші (glossary) |
| 24:61 | Ребека мен оның қыздары тұрып | Ребека мен оның қызметші қыздары тұрып | "her maids"; old wording read "her daughters" |
| 31:27 | дауылпазбен және арфамен | дауылпазбен және лирамен | kinnor = лира (glossary B) |
| 38:14 | бетперде жамылып, оранып алып | жамылғы жамылып, оранып алып | tsaif = жамылғы as in 24:65; бетперде also means a mask |
| 38:19 | бетпердесін шешіп | жамылғысын шешіп | same word as 38:14 |
| 48:7 | әлі біраз жол қалғанда, қайғыма қарай, Рахиля өлді | әлі біраз жол қалғанда, Рахиля мені қайғыға қалдырып өлді | "to my sorrow"; old wording read "according to my sorrow" |

## Exo: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 2:5 | ал оның қыздары Ніл жағасында | ал оның қызметші қыздары Ніл жағасында | her attendants; old wording read "her daughters" |
| 2:14 | басшы әрі сотшы етіп | басшы әрі төреші етіп | quoted in Act 7:27, 35; human judge = төреші |
| 4:18 | олардың әлі тірі екенін көрейін | олар әлі тірі ме екен, көрейін | "whether they are still alive"; old wording took it as known |
| 15:25 | жарлық пен заң қойып | жарлық пен үкім қойып | mishpat = үкім (glossary) |
| 20:24 | Маған жерден құрбандық үстелін | Маған топырақтан құрбандық үстелін | earth as material; old wording read "from the ground/place" |

## Lev: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 9:6 | Мұса: «Жаратқан Иенің ұлылығы сендерге көрінуі үшін, сендерге істеуді бұйырған ісі осы», — деді. | Мұса: «Жаратқан Ие сендерге істеуді бұйырған іс осы, сонда сендерге Жаратқан Иенің ұлылығы көрінеді», — деді. | grammar: "commanded" had lost its subject, the LORD; Heb. order restored |
| 14:4 | самырсын | балқарағай | cedar = балқарағай (glossary, Samuel, Kings, Psalms) |
| 14:6 | самырсын | балқарағай | cedar = балқарағай (glossary, Samuel, Kings, Psalms) |
| 14:49 | самырсын | балқарағай | cedar = балқарағай (glossary, Samuel, Kings, Psalms) |
| 14:51 | самырсын | балқарағай | cedar = балқарағай (glossary, Samuel, Kings, Psalms) |
| 14:52 | самырсын | балқарағай | cedar = балқарағай (glossary, Samuel, Kings, Psalms) |
| 26:26 | сендердің нан таяқтарыңды сындырғанда | сендердің нан тіректеріңді сындырғанда | "staff of bread" = нан тірегі as in Ezekiel (glossary C) |

## Num: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 19:6 | самырсын | балқарағай | cedar = балқарағай (glossary, Samuel, Kings, Psalms) |
| 23:10 | Менің жаным әділдердің өлімімен өлсін | Менің жаным жолы туралардың өлімімен өлсін | yesharim = тура, as Psa 37:14; әділ is kept for tsaddiq |
| 24:6 | самырсын | балқарағай | cedar = балқарағай (glossary, Samuel, Kings, Psalms) |
| 33:55 | бүйірлеріңде бөгелек болып | бүйірлеріңде шөңге болып | "thorns/pricks"; бөгелек is a gadfly |

## Deu: corrections
| Verse | Old | New | Reason |
|---|---|---|---|
| 1:13 | дана, түсінікті, белгілі | дана, түсінігі бар, белгілі | nevonim, same term as 4:6 |
| 1:15 | тайпаларыңа қызметшілер етіп | тайпаларыңа басқарушылар етіп | "officers" (shoterim) is басқарушылар elsewhere in Deu and Joshua; қызметшілер is "servants" |
| 1:16 | төрешілеріңе | билеріңе | "judges" is билер in the rest of Deuteronomy (16:18, 19:17, 21:2, 25:1) |
| 4:6 | дана әрі түсінікті халық | дана әрі түсінігі бар халық | navon: түсінікті means "understandable" (glossary B) |
| 5:24 | бізге өз ұлылығы мен зорлығын көрсетті | бізге өз ұлылығын және өзінің қандай ұлы екенін көрсетті | зорлық means "violence"; Heb. "his glory and his greatness" |
| 10:16 | жүректеріңнің сүнетін сүндеттеңдер | жүректеріңнің сүндет терісін сүндеттеңдер | "foreskin" is сүндет терісі elsewhere in the Law |
| 10:18 | әділ үкім шығарады | әділ сот жасайды | "does justice" (mishpat), same wording as Gen 18:19, Psa 103:6 |
| 22:19 | Исраил қызының | Исраилдің пәк қызының | "virgin" (betulah) had been dropped; as Gen 24:16 |
| 22:23 | атастырылған қыз болып | атастырылған пәк қыз болып | "virgin" (betulah) had been dropped |
| 22:28 | атастырылмаған қызды | атастырылмаған пәк қызды | "virgin" (betulah) had been dropped |
| 32:8 | Аса Жоғары Құдай | Аса Биік Құдай | "Most High" (Elyon) is Аса Биік Құдай in the glossary, Genesis, Numbers, Psalms and the New Testament |
| 33:17 | Оның тұңғыш бұқасының салтанаты бар | Оның тұңғыш бұқаныкіндей салтанаты бар | the majesty is Joseph's, "like a firstborn bull"; old wording gave it to his bull |

## Two verses outside this section (allowed by the coordinator)
Psa:

| Verse | Old | New | Reason |
|---|---|---|---|
| 104:18 | суырлардың панасы | дамандардың панасы | shaphan = даман, as Lev 11:5, Deu 14:7 |

Pro:

| Verse | Old | New | Reason |
|---|---|---|---|
| 30:26 | суырлар — | дамандар — | shaphan = даман, as Lev 11:5, Deu 14:7 |

## For other sections (not edited here)
- Cedar is балқарағай in the Law now; самырсын still stands in 2 Kings, Isaiah, Jeremiah and Ezekiel.
- 1Ki 3:12 still has «түсінікті жүрек» ("intelligible heart"); compare Pro 15:14 «Түсінігі бар жүрек».
- 1Sa 18:25, 18:27 and 2Sa 3:14 have «сүнет» for "foreskin"; the Law has «сүндет терісі».
- "Outstretched arm" is «созылған қол» in Exodus, Deuteronomy, Kings and Jeremiah but «созылған білек» in Ezekiel.
- "Relent" (niham) of God is rendered in more than one way across the books (бас тарту, өкіну, райынан қайту).

## Doubtful, for a native reader
- Deu 4:48 «Сион тауына, яғни Хермонға»: Heb. Siyon, a name for Hermon, not Zion, but the Kazakh is spelled like Zion.
- Animals and birds: қарға for "raven" (or құзғын?), даман, and тұйғын, сақалтай, жұртшы, суқұзғын in Lev 11 and Deu 14.
- Materials: балқарағай "cedar", асыл былғары (tahash), бдолах шайыры.
- жаны ашығыш "compassionate" (or жанашыр?); қасарысқан "stiff-necked".
- «айып құрбандығы» and «айып үшін құрбандық» both stand for the guilt offering.
- Gen 6:3 күреспейді "contend" (or "abide"); Gen 49:10 Шило kept as a name; Num 24:22 Қабыл for Kain (the Kenites).
- Deu 5:21 «көз салма» for "desire", beside «қызықпа» for "covet".
- Deu 10:16 «сүндет терісін сүндеттеңдер» said of the heart: is it natural?
- Deu 32:43 follows the longer text of the BSB (with "heavens" and "angels"), as in Heb 1:6; the Hebrew line has the shorter text. Deu 32:8 "sons of God" likewise.
