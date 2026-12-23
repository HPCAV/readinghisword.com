# Final pass on the whole Kyrgyz Bible (2026-12-22)

A further AI pass, not a native reader. No native Kyrgyz reader has checked this text yet.

362 different verses were changed. `tools/check.py` passes for 65 books. In Nehemiah it flags 10:16, 10:20, 10:26 and 12:2 as identical to the Russian; these verses are bare lists of names spelled the same in both languages, and were left.

## Settled between sections
- Arameans: арамей, арамейлер, as the Kazakh final pass did. арамдык also means "uncleanness". Aramaic was already арамей тили; Aram stays Арам.
- Wicked (rasha): кудайсыз everywhere. The Prophets had мыкаачы, against about 190 verses in Job, Psalms and Proverbs and Rom 4:5.
- God relents (nacham): кайтуу. өкүнүү is kept for regret (Gen 6, 1Sa 15).
- "Declares the LORD" (neum): – дейт ТЕҢИР, the form in about 340 verses.
- Ransom (padah) кун төлөп кутказуу; outstretched arm сунулган билек; the ruthless залим; hill дөбө; sackcloth аза кийими also in Matthew and Luke; foreign gods чоочун кудайлар; LORD God always Кудай-ТЕҢИР.
- Nations beside peoples: улуттар beside элдер where one sentence has both (Isa 2, Mic 4 and others). Elsewhere goyim is still элдер outside the Psalms, and in Ezekiel's formulas both words are still элдер.
- Table as furniture: үстөл. A дасторкон is a cloth or a laid meal, so "a дасторкон of acacia wood" was wrong.
- Names: every Hebrew name was compared by Strong's number; about 25 had two spellings and now have one.
- Parallel passages (2Ki 18-20, 24-25; 2Sa 22; 1Ch 16; Psa 14/53, 57/60/108, 40/70, 115/135; Mic 4; 2Sa 7, 8, 10) were compared by script; the wording matches where the Hebrew does.
- 313 New Testament verses were read beside their Old Testament sources; six verses were changed.
- Quotation marks: « », then „ “, then ‚ ‘. Balance was checked by script across all books; some speeches run over several chapters.
- Left as it is: сен to God and superiors; опасыз (Psalms, Proverbs) and чыккынчы (Prophets) for "treacherous"; сепил and сарай for "citadel"; Hebrew name variants that the ESV also keeps (Joash/Jehoash, Hiram/Huram).

## Blind quality check
Seed 20261222, 400 verses: 200 narrative and law, 100 poetry and prophets, 100 New Testament. Each was judged against the word-by-word glosses of the ORIG line; the Hebrew and Greek words themselves were not reread.

- Serious (wrong meaning or lost text): 0.
- Moderate (wrong term, loose or unclear wording): 5, or 1.3%: Exo 39:36 and 40:4 (table), 2Ch 18:22, Act 23:6, 2Th 2:3.
- Minor (grammar, clumsy or doubtful word): 4, or 1.0%: Gen 27:19, Job 3:5, Job 3:12, Rom 1:23.
- Total 9 of 400, or 2.3%. The judge is an AI of the same kind as the drafter, so faults of natural Kyrgyz style are probably undercounted.
- The sample was drawn after most of the term and name changes. The faults below were corrected after it.
- Repeats were looked for in all 66 books: table (35 verses), үрөйлөнүү (26 verses), and the awkward converb туруп отуруп. Numbers, very short or long verses, vowel harmony and foreign letters were checked by script.


## Arameans
| Verse | Old | New | Reason |
|---|---|---|---|
| Gen 25:20 | арамдык … арамдык | арамей … арамей | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| Gen 28:5 | арамдык | арамей | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| Gen 31:20 | арамдык | арамей | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| Gen 31:24 | арамдык | арамей | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| Deu 26:5 | арамдык | арамей | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 8:5 | арамдыктары … арамдыктардан | арамейлери … арамейлерден | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 8:6 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:6 | арамдыктарын … арамдыктарын | арамейлерин … арамейлерин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:8 | арамдыктары | арамейлери | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:9 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:11 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:13 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:14 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:15 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:16 | арамдыктарды | арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:17 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:18 | Арамдыктар … арамдыктардан | Арамейлер … арамейлерден | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Sa 10:19 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 20:20 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 20:21 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 20:26 | арамдыктарды | арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 20:27 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 20:28 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 20:29 | арамдыктардан | арамейлерден | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 22:11 | арамдыктарды | арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ki 22:35 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 5:2 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 5:20 | арамдык | арамей | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 6:9 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 6:23 | Арамдыктардын | Арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:4 | арамдыктардын | арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:5 | арамдыктардын … арамдыктардын | арамейлердин … арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:6 | арамдыктардын | арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:10 | арамдыктардын | арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:12 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:14 | арамдыктардын | арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:15 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 7:16 | арамдыктардын | арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 8:28 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 8:29 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 9:15 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 13:17 | арамдыктарды | арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 13:19 | арамдыктарды … арамдыктарды | арамейлерди … арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 24:2 | арамдыктардын | арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 7:14 | арамдык | арамей | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 18:5 | арамдыктары … арамдыктардан | арамейлери … арамейлерден | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 18:6 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:10 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:12 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:14 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:15 | арамдыктар | арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:16 | Арамдыктар … арамдыктарды | Арамейлер … арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:17 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:18 | Арамдыктар … арамдыктардан | Арамейлер … арамейлерден | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 1Ch 19:19 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ch 18:10 | арамдыктарды | арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ch 18:34 | арамдыктарга | арамейлерге | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ch 22:5 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ch 28:5 | Арамдыктар | Арамейлер | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| Isa 9:12 | арамдыктарды | арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| Jer 35:11 | арамдыктардын | арамейлердин | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| Amo 9:7 | арамдыктарды | арамейлерди | Aramean = арамей: арамдык is also the common word for "uncleanness" |
| 2Ki 6:18 | Арамдыктар ага | Арамейлер ага | Aramean = арамей |

## Names
| Verse | Old | New | Reason |
|---|---|---|---|
| Gen 23:2 | Кирият-Арба | Кириат-Арба | one spelling per name |
| Gen 35:27 | Кирият-Арба | Кириат-Арба | one spelling per name |
| Gen 14:7 | Хацецон-Тамар | Хацацон-Тамар | one spelling per name |
| 2Ch 20:2 | Эйн-Гед | Эн-Гед | one spelling per name |
| Jer 48:34 | Элалеге | Элеалеге | one spelling per name |
| Isa 15:4 | Элале | Элеале | one spelling per name |
| Isa 16:9 | Элале | Элеале | one spelling per name |
| 2Sa 3:7 | Аянын кызы | Аиянын кызы | Aiah = Аия, as Gen 36:24; аянын also reads as "of the vision" |
| 2Sa 21:8 | Аянын кызы | Аиянын кызы | Aiah = Аия, as Gen 36:24; аянын also reads as "of the vision" |
| 2Sa 21:10 | Аянын кызы | Аиянын кызы | Aiah = Аия, as Gen 36:24; аянын also reads as "of the vision" |
| 2Sa 21:11 | Аянын кызы | Аиянын кызы | Aiah = Аия, as Gen 36:24; аянын also reads as "of the vision" |
| 1Ki 4:15 | Басемат | Басмат | one spelling per name |
| 2Sa 23:34 | маахалык | маахаттык | one spelling per name |
| 2Ki 25:23 | маахалык | маахаттык | one spelling per name |
| 1Ch 4:19 | маахалык | маахаттык | one spelling per name |
| Jos 13:13 | Маахат ушул | Мааха ушул | one spelling per name |
| 1Ch 27:33 | архилик | аркилик | one spelling per name |
| 1Ch 27:20 | Хошеа | Хошея | one spelling per name |
| Neh 10:23 | Хошеа | Хошея | one spelling per name |
| Neh 10:17 | Аззур | Азур | one spelling per name |
| Ezr 10:22 | Эласа | Элеаса | one spelling per name |
| Jer 29:3 | Эласа | Элеаса | one spelling per name |
| Job 22:24 | Опир | Офир | one spelling per name |
| Job 28:16 | Опир | Офир | one spelling per name |
| Psa 45:9 | Опир | Офир | one spelling per name |
| Psa 120:5 | Мешекте | Мешехте | one spelling per name |
| Isa 8:2 | Урия | Урийя | one spelling per name |
| Jer 26:20 | Урия | Урийя | one spelling per name |
| Jer 26:21 | Урия | Урийя | one spelling per name |
| Jer 26:23 | Урия | Урийя | one spelling per name |
| Jer 6:1 | Бейт-Керемде | Бейт-Хаккеремде | one spelling per name |
| Jer 24:1 | Жекония | Жехония | one spelling per name |
| Jer 27:20 | Жекония | Жехония | one spelling per name |
| Jer 28:4 | Жекония | Жехония | one spelling per name |
| Jer 29:2 | Жекония | Жехония | one spelling per name |
| Jer 26:24 | Шапан | Шафан | one spelling per name |
| Jer 29:3 | Шапан | Шафан | one spelling per name |
| Jer 36:10 | Шапан | Шафан | one spelling per name |
| Jer 36:11 | Шапан | Шафан | one spelling per name |
| Jer 36:12 | Шапан | Шафан | one spelling per name |
| Jer 39:14 | Шапан | Шафан | one spelling per name |
| Jer 40:5 | Шапан | Шафан | one spelling per name |
| Jer 40:9 | Шапан | Шафан | one spelling per name |
| Jer 40:11 | Шапан | Шафан | one spelling per name |
| Jer 41:2 | Шапан | Шафан | one spelling per name |
| Jer 43:6 | Шапан | Шафан | one spelling per name |
| Ezk 8:11 | Шапан | Шафан | one spelling per name |
| Jer 29:22 | Ахабдай | Ахаптай | one spelling per name |
| Jer 29:21 | Ахаб | Ахап | one spelling per name |
| Jer 35:19 | Жонадапта | Жонадабда | one spelling per name |
| Jer 35:6 | Жонадап | Жонадаб | one spelling per name |
| Jer 35:8 | Жонадап | Жонадаб | one spelling per name |
| Jer 35:10 | Жонадап | Жонадаб | one spelling per name |
| Jer 35:14 | Жонадап | Жонадаб | one spelling per name |
| Jer 35:16 | Жонадап | Жонадаб | one spelling per name |
| Jer 35:18 | Жонадап | Жонадаб | one spelling per name |
| Jer 38:1 | Шепатия | Шефатия | one spelling per name |
| Ezk 27:22 | Раманын | Рааманын | one spelling per name |
| Hos 1:1 | Беэринин | Бееринин | one spelling per name |
| Hos 6:9 | Шехемге | Шекемге | one spelling per name |
| Amo 6:2 | Каннэге | Калнеге | Calneh as Gen 10:10 |
| Deu 4:3 | Баал-Пеорду ээрчиген | Пеордун Баалын ээрчиген | Baal of Peor as Num 25:3, 5 |
| 1Sa 1:1 | ал эфраимдик Цуфтун | ал эфраталык Цуфтун | Ephrathite |
| 1Ki 11:26 | эфраталык Небаттын | эфраимдик Небаттын | an Ephraimite is meant |
| Jer 35:16 | Жонадабтын | Жонадабдын | one spelling per name |
| Jer 35:18 | Жонадабтын | Жонадабдын | one spelling per name |
| Act 2:9 | мидиялыктар | мадайлыктар | Medes = мадайлыктар, as the Old Testament |

## Terms
| Verse | Old | New | Reason |
|---|---|---|---|
| Isa 3:11 | Мыкаачынын | Кудайсыздын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 5:23 | мыкаачыны | кудайсызды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 9:18 | мыкаачылык | кудайсыздык | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 11:4 | мыкаачыны | кудайсызды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 13:11 | мыкаачыларды | кудайсыздарды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 14:5 | мыкаачылардын | кудайсыздардын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 26:10 | Мыкаачыга | Кудайсызга | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 48:22 | Мыкаачыларга | Кудайсыздарга | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 53:9 | мыкаачылар | кудайсыздар | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 55:7 | Мыкаачы | Кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 57:20 | мыкаачылар | кудайсыздар | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 57:21 | Мыкаачыларга | Кудайсыздарга | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 58:4 | мыкаачылыктын | кудайсыздыктын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Isa 58:6 | мыкаачылыктын | кудайсыздыктын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Jer 5:26 | мыкаачылар | кудайсыздар | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Jer 12:1 | мыкаачылардын | кудайсыздардын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Jer 14:20 | мыкаачылыгыбызды | кудайсыздыгыбызды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Jer 23:19 | мыкаачылардын | кудайсыздардын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Jer 25:31 | мыкаачыларды | кудайсыздарды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Jer 30:23 | мыкаачылардын | кудайсыздардын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 3:18 | мыкаачыга … мыкаачынын … мыкаачы … мыкаачы | кудайсызга … кудайсыздын … кудайсыз … кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 3:19 | мыкаачыга … мыкаачылыгынан … мыкаачы | кудайсызга … кудайсыздыгынан … кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 5:6 | мыкаачылык | кудайсыздык | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 7:11 | мыкаачылыктын | кудайсыздыктын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 7:21 | мыкаачыларына | кудайсыздарына | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 13:22 | мыкаачынын | кудайсыздын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 18:20 | мыкаачынын … мыкаачылыгы | кудайсыздын … кудайсыздыгы | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 18:21 | мыкаачы | кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 18:23 | мыкаачынын | кудайсыздын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 18:24 | мыкаачы | кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 18:27 | мыкаачы … мыкаачылыгынан | кудайсыз … кудайсыздыгынан | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 21:3 | мыкаачыны | кудайсызды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 21:4 | мыкаачыны | кудайсызды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 21:25 | мыкаачы | кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 21:29 | мыкаачылардын | кудайсыздардын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 31:11 | Мыкаачылыгы | Кудайсыздыгы | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 33:8 | мыкаачыга … Мыкаачы … мыкаачыны … мыкаачы | кудайсызга … Кудайсыз … кудайсызды … кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 33:9 | мыкаачыны | кудайсызды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 33:11 | мыкаачынын … мыкаачы | кудайсыздын … кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 33:12 | Мыкаачы … мыкаачылыгынан … мыкаачылыгынан | Кудайсыз … кудайсыздыгынан … кудайсыздыгынан | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 33:14 | мыкаачыга | кудайсызга | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 33:15 | мыкаачы | кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Ezk 33:19 | Мыкаачы … мыкаачылыгынан | Кудайсыз … кудайсыздыгынан | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Dan 12:10 | мыкаачылар … мыкаачылык … Мыкаачылардын | кудайсыздар … кудайсыздык … Кудайсыздардын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Mic 6:10 | Мыкаачынын … мыкаачылыктын | Кудайсыздын … кудайсыздыктын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Hab 1:4 | Мыкаачы | Кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Hab 1:13 | мыкаачы | кудайсыз | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Hab 3:13 | мыкаачынын | кудайсыздын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Zep 1:3 | мыкаачылар | кудайсыздар | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Mal 3:18 | мыкаачынын | кудайсыздын | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| Mal 4:3 | мыкаачыларды | кудайсыздарды | wicked (rasha) = кудайсыз, as Genesis, Job, Psalms, Proverbs and Rom 4:5 |
| 1Sa 24:13 | Жамандардан жамандык чыгат | Кудайсыздардан кудайсыздык чыгат | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| 1Sa 2:9 | кыянаттар болсо | кудайсыздар болсо | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| 2Sa 4:11 | Жаман адамдар адил | Кудайсыз адамдар адил | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| 2Ch 19:2 | Сен жаманга жардам | Сен кудайсызга жардам | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Zec 5:8 | Бул – жамандык | Бул – кудайсыздык | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Mal 1:4 | жамандыктын жери | кудайсыздыктын жери | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Mal 3:15 | Жамандык кылгандар | Кудайсыздык кылгандар | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Mal 4:1 | жамандык кылгандардын | кудайсыздык кылгандардын | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Hos 10:13 | Силер жамандыкты айдадыңар | Силер кудайсыздыкты айдадыңар | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Deu 9:4 | кара ниеттиги | кудайсыздыгы | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Deu 9:5 | кара ниеттиги | кудайсыздыгы | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| Deu 9:27 | кара ниеттигине | кудайсыздыгына | wicked, wickedness (rasha, resha) = кудайсыз, кудайсыздык |
| 1Ki 8:32 | Жаманды айыптап | Айыптууну айыптап | the guilty, as Deu 25:1 |
| 2Ch 6:23 | Жаманга кайтарып | Айыптууга кайтарып | the guilty, as Deu 25:1 |
| Exo 32:12 | элиңе жамандык кылуудан баш тарт | элиңе жамандык кылуу оюңдан кайт | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Exo 32:14 | жамандыктан баш тартты | жамандыктан кайтты | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| 2Sa 24:16 | жамандыкка өкүнүп | жамандыктан кайтып | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| 1Ch 21:15 | жамандыкка өкүнүп | жамандыктан кайтып | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Amo 7:3 | буга өкүндү | бул оюнан кайтты | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Amo 7:6 | буга өкүндү | бул оюнан кайтты | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Jol 2:13 | кырсык жибергенине өкүнөт | кырсык жиберүү оюнан кайтат | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Jol 2:14 | кайрылып, өкүнүп, | кайрылып, оюнан кайтып, | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Jon 3:9 | Кудай кайрылып, өкүнүп, | Кудай кайрылып, оюнан кайтып, | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Jon 3:10 | кырсыкка өкүнүп | кырсыктан кайтып | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Jon 4:2 | кырсык жибергенине өкүнгөн | кырсык жиберүү оюнан кайткан | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Zec 8:14 | буга өкүнбөгөндөй эле | бул оюмдан кайтпагандай эле | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Jer 4:28 | өкүнбөйм жана андан кайтпайм | оюмду өзгөртпөйм жана андан кайтпайм | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Ezk 24:14 | өкүнбөйм | оюмду өзгөртпөйм | relent (nacham) of God before a disaster = кайтуу, as Jeremiah and Psalms; өкүнүү is kept for regret |
| Rut 1:1 | ачкачылык болду | ачарчылык болду | famine = ачарчылык |
| Isa 10:10 | Сөлөкөттөрү Иерусалим | Оюлган сүрөттөрү Иерусалим | carved image = оюлган сүрөт |
| Isa 21:9 | бардык сөлөкөттөрү | бардык оюлган сүрөттөрү | carved image = оюлган сүрөт |
| 1Sa 2:30 | – деп жарыялайт ТЕҢИР | – дейт ТЕҢИР | declares the LORD (neum) = дейт ТЕҢИР, as about 340 times in the prophets and in the New Testament |
| 2Ki 9:26 | – деп жарыялайт ТЕҢИР … – деп жарыялайт ТЕҢИР | – дейт ТЕҢИР … – дейт ТЕҢИР | declares the LORD (neum) = дейт ТЕҢИР, as about 340 times in the prophets and in the New Testament |
| 2Ki 19:33 | – деп жарыялайт ТЕҢИР | – дейт ТЕҢИР | declares the LORD (neum) = дейт ТЕҢИР, as about 340 times in the prophets and in the New Testament |
| 2Ki 22:19 | – деп жарыялайт ТЕҢИР | – дейт ТЕҢИР | declares the LORD (neum) = дейт ТЕҢИР, as about 340 times in the prophets and in the New Testament |
| 2Ch 34:27 | – деп жарыялайт ТЕҢИР | – дейт ТЕҢИР | declares the LORD (neum) = дейт ТЕҢИР, as about 340 times in the prophets and in the New Testament |
| Isa 37:34 | – деп жарыялайт ТЕҢИР | – дейт ТЕҢИР | declares the LORD (neum) = дейт ТЕҢИР, as about 340 times in the prophets and in the New Testament |
| 1Sa 2:30 | мындай деп жарыялайт | мындай дейт | declares the LORD (neum) = дейт ТЕҢИР, as about 340 times in the prophets and in the New Testament |
| Deu 4:27 | айдай турган элдердин | айдай турган улуттардын | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Deu 32:8 | Эң Жогорку элдерге | Эң Жогорку улуттарга | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Isa 2:2 | ага бардык элдер агылып | ага бардык улуттар агылып | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Isa 2:4 | Ал элдердин арасында | Ал улуттардын арасында | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Mic 4:2 | Көп элдер келип | Көп улуттар келип | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Mic 4:3 | күчтүү элдердин | күчтүү улуттардын | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Isa 11:10 | тамырын элдер издешет | тамырын улуттар издешет | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Isa 30:28 | Ал элдерди кыйроонун | Ал улуттарды кыйроонун | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Isa 49:22 | мен элдерге колумду көтөрөм, улуттарга туумду | мен улуттарга колумду көтөрөм, элдерге туумду | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Isa 61:9 | тукуму элдердин арасында, урпактары улуттардын арасында | тукуму улуттардын арасында, урпактары элдердин арасында | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Jol 2:17 | элдердин шылдыңына | улуттардын шылдыңына | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Hab 2:5 | бардык элдерди чогултуп | бардык улуттарды чогултуп | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Hab 2:8 | Сен көп элдерди | Сен көп улуттарды | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Zec 12:3 | жердин бардык элдери чогулат | жердин бардык улуттары чогулат | nations (goyim) = улуттар beside peoples (ammim) = элдер in the same sentence |
| Exo 6:6 | сунулган кол менен | сунулган билек менен | outstretched arm (zeroa) = сунулган билек |
| Psa 136:12 | сунулган кол менен | сунулган билек менен | outstretched arm (zeroa) = сунулган билек |
| Mat 11:21 | кап кийип | аза кийимин кийип | sackcloth = аза кийими |
| Luk 10:13 | кап кийип | аза кийимин кийип | sackcloth = аза кийими |
| 2Ch 29:31 | ыраазычылык курмандыктарын | шүгүр айтуу курмандыктарын | todah = шүгүр |
| 2Ch 33:16 | ыраазычылык курмандыктарын | шүгүр айтуу курмандыктарын | todah = шүгүр |
| Mat 11:21 | Сенин шорун кургур … Сенин шорун кургур | Сенин шоруң кургур … Сенин шоруң кургур | spelling |
| Isa 29:22 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Isa 35:10 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Isa 50:2 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Isa 51:11 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Jer 15:21 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Jer 31:11 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Hos 7:13 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Hos 13:14 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Mic 6:4 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Zec 10:8 | кун төлөп куткар | кун төлөп кутказ | ransom (padah) = кун төлөп кутказуу |
| Jer 38:19 | жүйүттөрден | жүйүттөрдөн | vowel harmony |
| 2Sa 7:25 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 13:6 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 15:26 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 17:16 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 17:17 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 22:1 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 22:19 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 28:20 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 1Ch 29:1 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 2Ch 1:9 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 2Ch 6:41 | Кудай ТЕҢИР … Кудай ТЕҢИР | Кудай-ТЕҢИР … Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 2Ch 6:42 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 2Ch 26:18 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| 2Ch 32:16 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| Neh 9:7 | Кудай ТЕҢИР | Кудай-ТЕҢИР | LORD God = Кудай-ТЕҢИР (one form) |
| Psa 69:6 | Эгем, Аскерлер | Теңир, Аскерлер | the Lord, the LORD of hosts = Теңир, Аскерлер ТЕҢИРи |
| Isa 3:15 | дейт Эгем, Аскерлер | дейт Теңир, Аскерлер | the Lord, the LORD of hosts = Теңир, Аскерлер ТЕҢИРи |
| Deu 8:10 | Кудай-ТЕҢИРиңди даңкта | Кудай-ТЕҢИРиңе алкыш айт | bless (barak) of God = алкыш айтуу |
| Isa 13:11 | зулумдардын | залимдердин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Isa 25:3 | зулум | залим | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Isa 25:4 | зулумдардын | залимдердин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Isa 25:5 | зулумдардын | залимдердин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Isa 29:5 | зулумдардын | залимдердин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Isa 29:20 | зулум | залим | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Isa 49:24 | зулумдун | залимдин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Isa 49:25 | зулумдун | залимдин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Jer 15:21 | зулумдардын | залимдердин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Ezk 28:7 | зулумдарын | залимдерин | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Ezk 30:11 | зулумдары | залимдери | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Ezk 31:12 | зулумдары | залимдери | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Ezk 32:12 | зулумдары | залимдери | the ruthless (aritsim) = залим, as Job and Psalms; зулум is "oppression" |
| Job 15:7 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Psa 50:10 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Psa 65:12 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Psa 72:3 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Psa 114:4 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Psa 114:6 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Psa 148:9 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Pro 8:25 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Sng 2:8 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| Sng 4:6 | дөңсөө | дөбө | hill (givah) = дөбө everywhere |
| 2Ch 14:3 | жат кудайлар | чоочун кудайлар | foreign gods = чоочун кудайлар |
| 2Ch 33:15 | жат кудайлар | чоочун кудайлар | foreign gods = чоочун кудайлар |

## Table
| Verse | Old | New | Reason |
|---|---|---|---|
| Exo 25:23 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 25:27 | Дасторконду | Үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 25:28 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 25:30 | Дасторконго | Үстөлгө | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 26:35 | Дасторконду … дасторкондун … дасторконду | Үстөлдү … үстөлдүн … үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 30:27 | дасторконду | үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 31:8 | дасторконду | үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 35:13 | дасторконду | үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 37:10 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 37:14 | Дасторконду | Үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 37:15 | Дасторконду | Үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 37:16 | Дасторкондун | Үстөлдүн | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 39:36 | дасторконду | үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 40:4 | Дасторконду | Үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 40:22 | Дасторконду | Үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Exo 40:24 | дасторкондун | үстөлдүн | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Lev 24:6 | дасторконго | үстөлгө | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Num 3:31 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Num 4:7 | дасторконунун | үстөлүнүн | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| 1Ki 7:48 | дасторконду | үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| 2Ki 4:10 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| 1Ch 28:16 | дасторкону … дасторкондор | үстөлү … үстөлдөр | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| 2Ch 4:8 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| 2Ch 4:19 | дасторкондорду | үстөлдөрдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| 2Ch 13:11 | дасторконго | үстөлгө | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| 2Ch 29:18 | дасторконду | үстөлдү | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Ezk 23:41 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Ezk 41:22 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Ezk 44:16 | дасторконума | үстөлүмө | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Heb 9:2 | дасторкон | үстөл | table as furniture = үстөл; дасторкон is a tablecloth or a laid meal, and is kept only for eating |
| Mat 21:12 | столдорун | үстөлдөрүн | table = үстөл (Russian loan replaced) |
| Mrk 11:15 | столдорун | үстөлдөрүн | table = үстөл (Russian loan replaced) |
| Jhn 2:15 | столдорун | үстөлдөрүн | table = үстөл (Russian loan replaced) |
| Jdg 1:7 | дасторконумдун астынан | үстөлүмдүн астынан | under the table |
| Mrk 7:28 | дасторкондун астындагы | үстөлдүн астындагы | under the table |

## NT and OT quotations
| Verse | Old | New | Reason |
|---|---|---|---|
| Rom 10:19 | силердин көрө албастыгыңарды | силердин кызганычыңарды | provoke to jealousy = кызганычын козгоо, as Deu 32:21 |
| Rom 11:11 | алардын көрө албастыгын | алардын кызганычын | provoke to jealousy = кызганычын козгоо, as Deu 32:21 |
| Rom 11:14 | өз этимдин көрө албастыгын | өз этимдин кызганычын | provoke to jealousy = кызганычын козгоо, as Deu 32:21 |
| Deu 32:43 | Элдер, анын эли менен | Улуттар, анын эли менен | goyim, as Rom 15:10 |
| 2Co 13:1 | оозу менен чечилет | оозу менен бекитилет | as Deu 19:15 and Mat 18:16 |
| Psa 95:9 | менин ишимди көрүштү да | менин ишимди көрүшсө да | broken syntax |

## Blind check and its repeats
| Verse | Old | New | Reason |
|---|---|---|---|
| 1Ki 22:23 | ТЕҢИР сен жөнүндө жамандык айтты | ТЕҢИР сенин башыңа кырсык келет деп айтты | "has spoken disaster"; the old wording read as "spoke ill of you" |
| 2Ch 18:22 | ТЕҢИР сен жөнүндө жамандык айтты | ТЕҢИР сенин башыңа кырсык келет деп айтты | "has spoken disaster"; the old wording read as "spoke ill of you" |
| 2Th 2:3 | адегенде баш тартуу болуп | адегенде козголоң болуп | apostasia = rebellion; "a refusal" was unclear |
| Act 23:6 | Мен өлгөндөрдүн тирилишине болгон үмүт үчүн | Мен үмүт жана өлгөндөрдүн тирилиши үчүн | "the hope and the resurrection" |
| Gen 27:19 | Туруп отуруп, мен атып келген кайберенден же, ошондо | Өйдө болуп отурчу, мен атып келген кайберенден жечи, ошондо | awkward converbs; "please" was missing |
| Job 3:12 | мен эмсин деп эмчектер | мен эмейин деп эмчектер | wrong person |
| Rom 1:23 | чирүүчү адамдын, куштардын, төрт буттуу жаныбарлардын жана сойлоочулардын сөлөкөтүнө окшоштукка алмаштырышты | чирүүчү адамга, куштарга, төрт буттуу жаныбарларга жана сойлоочуларга окшош сөлөкөткө алмаштырышты | clumsy syntax |
| Exo 1:12 | уулдарынан үрөйлөнө баштады | уулдарынан чочулай баштады | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Lev 26:32 | ага үрөйлөнүшөт | аны көрүп, үрөйү учат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| 2Sa 4:1 | бүт Ысрайыл үрөйлөндү | бүт Ысрайылдын үрөйү учту | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| 2Sa 22:5 | мени үрөйлөнттү | үрөйүмдү учурду | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 18:4 | мени үрөйлөнттү | үрөйүмдү учурду | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 3:5 | аны үрөйлөнтсүн | анын үрөйүн учурсун | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 4:5 | сен үрөйлөнүп калдың | сенин үрөйүң учту | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 7:14 | аяндар менен үрөйлөнтөсүң | аяндар менен үрөйүмдү учурасың | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 22:10 | коркунуч сени үрөйлөнтөт | коркунуч үрөйүңдү учурат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 23:15 | анын алдында үрөйлөнөм | анын алдында үрөйүм учат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 23:16 | мени үрөйлөнттү | үрөйүмдү учурду | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 31:34 | кордугунан үрөйлөнүп | кордугунан чочуп | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 32:15 | Алар үрөйлөнүп | Алар чочуп калып | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 33:7 | коркуу сени үрөйлөнтпөйт | коркуу үрөйүңдү учурбайт | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Job 39:22 | күлөт, үрөйлөнбөйт | күлөт, чочубайт | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 2:5 | аларды үрөйлөнтөт | алардын үрөйүн учурат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 6:2 | сөөктөрүм үрөйлөндү | сөөктөрүм калтырап жатат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 6:3 | Жаным да абдан үрөйлөндү | Жаным да абдан калтырап жатат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 6:10 | уялып, абдан үрөйлөнөт | уялып, абдан чочуйт | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 30:7 | мен үрөйлөндүм | менин үрөйүм учту | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 40:15 | өз уятынан үрөйлөнсүн | өз уятынан үрөйү учсун | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 48:5 | үрөйлөнүп, качып | үрөйү учуп, качып | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 83:15 | өз куюнуң менен үрөйлөнт | өз куюнуң менен алардын үрөйүн учур | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 83:17 | уялып, үрөйлөнсүн | уялып, үрөйү учсун | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 90:7 | сенин ачууңдан үрөйлөнөбүз | сенин ачууңдан үрөйүбүз учат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Psa 104:29 | алар үрөйлөнөт | алардын үрөйү учат | үрөйлөнүү is not a current word; replaced by the idiom үрөйү учуу, by чочуу, калтыроо |
| Luk 7:15 | туруп отуруп | өйдө болуп отуруп | awkward converbs |
