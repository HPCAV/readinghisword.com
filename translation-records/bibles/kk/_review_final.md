# Final pass on the whole Kazakh Bible (2026-12-22)

A further AI pass, not a native reader. No native Kazakh reader has checked this text yet.

255 different verses were changed. `tools/check.py` passes for all 66 books.

## Settled between sections
- Redeemer (goel) of God: Азат етуші everywhere (Job, Psalms, Proverbs now as Isaiah, Jeremiah, Rom 11:26). Savior stays Құтқарушы.
- Drink offering сусын құрбандығы; guilt offering айып үшін құрбандық; peace offering тыныштық құрбандығы; atsarah салтанатты жиналыс; vineyard жүзімдік; Ashera pole Ашера діңгегі; sacred pillar plain бағана; outstretched arm созылған қол; children of man адам балалары.
- Relent (niham) of God before a disaster: райынан қайту. Regret stays өкіну (Gen 6, Num 23:19, 1Sa 15).
- Arameans арамейлер (арамдықтар also means "impurities"); Aramaic арамей тілі. Raven құзғын.
- Heal: сауықтыру (of a disease: емдеп жазу), as in Acts and the Old Testament; емдеу means only "treat".
- Servant of the LORD қызметші (Abraham, Moses, Caleb, Zerubbabel, the prophets).
- Parallel passages (2Ki 18-20, 25; 2Sa 22; 1Ch 16; Psa 14/53, 57/60/108; Mic 4) compared by script, and every verse it flagged was read: they already match where the Hebrew does. 229 pairs of New Testament quotation and Old Testament source were read side by side; two were changed (Heb 7:21, Rev 1:7).
- Quotation marks: « », then „ “, then ‘ ’. Balance checked by script across all books.
- Left as it is: polite сіз in Genesis and Exodus 5, сен elsewhere (see _reader-questions.md).

## Blind quality check
Seed 20261222, 400 verses: 200 narrative and law, 100 poetry and prophets, 100 New Testament. Each was judged against the word-by-word glosses of the ORIG line; the Hebrew and Greek words themselves were not reread.

- Serious (wrong meaning or lost text): 0.
- Moderate (term, small addition, loose or unclear wording): 6, or 1.5%: Gen 26:24, 2Ch 18:22, Isa 32:17, Act 23:6, 2Co 7:6, Col 1:11.
- Minor (grammar, clumsy syntax): 3, or 0.8%: Jos 8:35, 1Ki 11:36, Pro 6:25.
- Total 9 of 400, or 2.3%. The judge is an AI of the same kind as the drafter, so faults of natural Kazakh style are probably undercounted.
- The sample was drawn after the term, name and quotation-mark changes. The faults below and the last open questions were corrected after it.
- Repeats were looked for in all 66 books. Large numbers, unusually short or long verses and rare spellings were also checked by script.

## Names
| Verse | Old | New | Reason |
|---|---|---|---|
| 2Sa 13:37 | Аммихудтың | Аммиһудтың | one spelling per name |
| Ezk 25:9 | Бет-Ешимоттан, | Бет-Йешимоттан, | one spelling per name |
| Hos 4:15 | Бет-Авенге | Бет-Ауенге | one spelling per name |
| Hos 5:8 | Бет-Авенде | Бет-Ауенде | one spelling per name |
| Hos 10:5 | Бет-Авеннің | Бет-Ауеннің | one spelling per name |
| Jos 15:25 | Хацор-Хадатта, Кериот-Хесрон, яғни Хацор, | Хацор-Хадатта, Қериот-Хесрон, яғни Хацор, | one spelling per name |
| Amo 2:2 | Кериоттың | Қериоттың | one spelling per name |
| Jos 15:39 | Лахиш, Бозқат, Еглон, | Лахиш, Боцқат, Еглон, | one spelling per name |
| 1Sa 1:1 | Елихудың | Елиһудың | one spelling per name |
| 2Ki 21:18 | Ұззаның | Уззаның | one spelling per name |
| 2Ki 21:26 | Ұззаның | Уззаның | one spelling per name |
| Jer 31:40 | Қидрон | Кедрон | one spelling per name |
| Jhn 18:1 | Қидрон | Кедрон | one spelling per name |
| Psa 88:1 | Һеманның | Хеманның | one spelling per name |
| 1Ch 3:20 | тағы Хашуба, Охел, Берехия, Хасадия және Юшаб-Хесед — бесеу. | тағы Хашуба, Охел, Берекия, Хасадия және Юшаб-Хесед — бесеу. | one spelling per name |
| 1Ch 6:39 | Берехияның | Берекияның | one spelling per name |
| 1Ch 9:16 | Берехия. | Берекия. | one spelling per name |
| 1Ch 15:17 | Берехияның | Берекияның | one spelling per name |
| 1Ch 15:23 | Берехия мен Елқана сандықтың қақпашылары болды. | Берекия мен Елқана сандықтың қақпашылары болды. | one spelling per name |
| 2Ch 28:12 | Берехия, | Берекия, | one spelling per name |
| Neh 3:4 | Берехияның | Берекияның | one spelling per name |
| Neh 3:30 | Берехияның | Берекияның | one spelling per name |
| Neh 6:18 | Берехияның | Берекияның | one spelling per name |
| Gen 14:7 | Хацецон-Тамарда | Хацацон-Тамарда | one spelling per name |
| Exo 6:17 | Гершонның рулары бойынша ұлдары: Либни мен Шими. | Гершонның рулары бойынша ұлдары: Либни мен Шимей. | one spelling per name |
| Num 3:18 | Гершонның рулары бойынша ұлдарының есімдері: Либни мен Шими. | Гершонның рулары бойынша ұлдарының есімдері: Либни мен Шимей. | one spelling per name |
| 1Sa 14:49 | Ишви | Ишуи | one spelling per name |
| Jer 37:15 | Йонатанның | Жонатанның | one spelling per name |
| Jer 37:20 | Йонатанның | Жонатанның | one spelling per name |
| Jer 38:26 | Йонатанның | Жонатанның | one spelling per name |
| Jer 40:8 | Йонатан, | Жонатан, | one spelling per name |
| Jon 1:3 | Яфоға | Яфаға | one spelling per name |
| Zec 6:10 | Йедаядан | Едаядан | one spelling per name |
| Zec 6:14 | Йедаяға | Едаяға | one spelling per name |
| Act 16:14 | Тиятира | Тиатира | one spelling per name |

## Quotation marks
| Verse | Old | New | Reason |
|---|---|---|---|
| Rev 3:17 | „Мен баймын, байыдым, маған ештеңе керек емес“ | ‘Мен баймын, байыдым, маған ештеңе керек емес’ | quotation nesting |
| 1Ch 15:26 | Құдай левиліктерге Жаратқан Иенің келісім сандығын көтерген левиліктерге | Жаратқан Иенің келісім сандығын көтерген левиліктерге Құдай | the God / YHWH apart; subject clear |
| Exo 21:1 | Сен олардың | «Сен олардың | speech runs 21:1-23:33 |
| Exo 21:5 | «Мен қожайынымды, әйелім мен балаларымды сүйемін, азат болып шықпаймын» | „Мен қожайынымды, әйелім мен балаларымды сүйемін, азат болып шықпаймын“ | quotation nesting |
| Exo 22:9 | «Бұл — менікі» | „Бұл — менікі“ | quotation nesting |

## Terms left open between sections
| Verse | Old | New | Reason |
|---|---|---|---|
| Job 19:25 | Құтқарушымның | Азат етушімнің | God as Redeemer (goel) = Азат етуші, as Isaiah, Jeremiah and Rom 11:26 |
| Psa 19:14 | Құтқарушым! | Азат етушім! | God as Redeemer (goel) = Азат етуші, as Isaiah, Jeremiah and Rom 11:26 |
| Psa 78:35 | Құтқарушысы | Азат етушісі | God as Redeemer (goel) = Азат етуші, as Isaiah, Jeremiah and Rom 11:26 |
| Psa 4:2 | адам ұлдары | адам балалары | children of man |
| Psa 45:2 | адам ұлдарының | адам балаларының | children of man |
| Psa 136:12 | созылған білегімен | созылған қолымен | outstretched arm = созылған қол |
| Psa 106:45 | мол адал мейірімі бойынша аяды | мол адал мейірімі бойынша райынан қайтты | niham of God |
| Psa 110:4 | ол өкінбейді | ол райынан қайтпайды | niham; Heb 7:21 |
| Pro 23:11 | Құтқарушысы | Азат етушісі | God as Redeemer (goel) = Азат етуші, as Isaiah, Jeremiah and Rom 11:26 |
| Php 2:17 | сусын тартуындай | сусын құрбандығындай | drink offering, glossary |
| 2Ti 4:6 | сусын тартуындай | сусын құрбандығындай | drink offering, glossary |
| Deu 16:8 | салтанатты жиын | салтанатты жиналыс | atsarah, glossary |
| Gen 11:5 | адам ұлдары | адам балалары | children of man, glossary |
| Mrk 3:28 | адам ұлдарына | адам балаларына | children of man, as OT |
| Eph 3:5 | адам ұлдарына | адам балаларына | children of man, as OT |
| Jon 4:6 | Құдай Жаратқан Ие | Жаратқан Ие Құдай | YHWH Elohim |
| 1Sa 6:20 | Осы киелі Құдай Жаратқан Иенің | Осы киелі Құдайдың, Жаратқан Иенің, | YHWH, this holy God |
| 1Ch 15:26 | Құдай Жаратқан Иенің келісім | Құдай левиліктерге Жаратқан Иенің келісім | x |
| 1Ch 21:15 | бұл апатқа өкініп | бұл апаттан райынан қайтып | niham of God |
| Neh 9:7 | деген есім берген Құдай Жаратқан Ие — сен | деген есім берген Жаратқан Ие Құдай — сен | YHWH Elohim |
| Neh 8:6 | ұлы Құдай Жаратқан Иені | Жаратқан Иені, ұлы Құдайды, | the LORD, the great God |
| Exo 23:24 | киелі бағаналарын | бағаналарын | matstsevah = бағана everywhere else |
| Exo 32:12 | жамандықтан бас тарта гөр | жамандықтан райыңнан қайта гөр | niham of God = райынан қайту |
| Exo 32:14 | жамандықтан бас тартты | жамандықтан райынан қайтты | niham |
| Mic 5:14 | Ашера бағаналарыңды | Ашера діңгектеріңді | Asherah pole = Ашера діңгегі |
| Isa 17:8 | Ашераларға да | Ашера діңгектеріне де | Asherah pole |
| Isa 27:9 | Ашералар мен | Ашера діңгектері мен | Asherah pole |
| Jer 17:2 | Ашераларын | Ашера діңгектерін | Asherah pole |
| 2Sa 24:16 | бұл апатқа өкініп | бұл апаттан райынан қайтып | niham of God, as the prophets |
| Heb 7:21 | және шешімін өзгертпейді | және райынан қайтпайды | quotes Psa 110:4 |
| Gen 8:7 | қарғаны жіберді. Ол жердегі су кепкенше ары-бері ұшып жүрді. | құзғынды жіберді. Ол жердегі су кепкенше ары-бері ұшып жүрді. | raven = құзғын (қарға is a crow) |
| Lev 11:15 | барлық қарға түрлері, | барлық құзғын түрлері, | raven = құзғын (қарға is a crow) |
| Deu 14:14 | барлық қарға түрлері, | барлық құзғын түрлері, | raven = құзғын (қарға is a crow) |
| 1Ki 17:4 | қарғаларға | құзғындарға | raven = құзғын (қарға is a crow) |
| 1Ki 17:6 | Қарғалар | Құзғындар | raven = құзғын (қарға is a crow) |
| Job 38:41 | Қарғаның | Құзғынның | raven = құзғын (қарға is a crow) |
| Psa 147:9 | Ол малға, айқайлаған қарғаның балапандарына тамағын береді. | Ол малға, айқайлаған құзғынның балапандарына тамағын береді. | raven = құзғын (қарға is a crow) |
| Pro 30:17 | қарғалары | құзғындары | raven = құзғын (қарға is a crow) |
| Sng 5:11 | Оның басы — таза алтын, бұйралары толқынды, қарғадай қара. | Оның басы — таза алтын, бұйралары толқынды, құзғындай қара. | raven = құзғын (қарға is a crow) |
| Isa 34:11 | қарға | құзғын | raven = құзғын (қарға is a crow) |
| Luk 12:24 | Қарғаларға | Құзғындарға | raven = құзғын (қарға is a crow) |
| Lev 5:16 | құрбандығының | үшін құрбандықтың | guilt offering = айып үшін құрбандық, one term |
| 1Sa 6:3 | құрбандығын | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| 1Sa 6:4 | құрбандығын | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| Lev 5:6 | құрбандығы | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| Lev 5:7 | құрбандығы | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| Lev 5:15 | құрбандығы | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| Lev 6:6 | құрбандығы | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| Lev 19:21 | құрбандығы | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| 1Sa 6:8 | құрбандығы | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| 1Sa 6:17 | құрбандығы | үшін құрбандық | guilt offering = айып үшін құрбандық, one term |
| 2Ki 18:32 | жүзім бақтарының | жүзімдіктердің | vineyard = жүзімдік |
| Isa 36:17 | жүзім бақтарының | жүзімдіктердің | vineyard = жүзімдік |
| 2Ki 19:29 | жүзім бақтарын | жүзімдіктер | vineyard = жүзімдік |
| Isa 37:30 | жүзім бақтарын | жүзімдіктер | vineyard = жүзімдік |
| Isa 65:21 | жүзім бақтарын | жүзімдіктер | vineyard = жүзімдік |
| Jer 31:5 | жүзім бақтарын | жүзімдіктер | vineyard = жүзімдік |
| Ezk 28:26 | жүзім бақтарын | жүзімдіктер | vineyard = жүзімдік |
| Hos 2:15 | жүзім бақтарын | жүзімдіктер | vineyard = жүзімдік |
| Jer 32:15 | жүзім бақтары | жүзімдіктер | vineyard = жүзімдік |
| Jer 39:10 | жүзім бақтары | жүзімдіктер | vineyard = жүзімдік |
| Amo 5:22 | бордақыланған малдан берген татулық құрбандықтарыңа | бордақыланған малдан берген тыныштық құрбандықтарыңа | peace offering = тыныштық құрбандығы |
| Hag 2:3 | бұрынғы салтанатын | бұрынғы ұлылығын | kavod = ұлылық |
| Hag 2:7 | бұл үйді салтанатқа толтырамын | бұл үйді ұлылыққа толтырамын | kavod = ұлылық |
| Hag 2:9 | кейінгі салтанаты бұрынғысынан ұлы болады | кейінгі ұлылығы бұрынғысынан артық болады | kavod = ұлылық |
| 2Ch 33:22 | Манасса жасаған барлық пұттарға | Манасса жасаған барлық ойма бейнелерге | pesilim |
| 2Ch 33:19 | Ашера діңгектері мен пұттарды | Ашера діңгектері мен ойма бейнелерді | pesilim |

## Arameans
| Verse | Old | New | Reason |
|---|---|---|---|
| Gen 25:20 | арамдық Бетуелдің қызы, арамдық | арамей Бетуелдің қызы, арамей | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| Gen 28:5 | арамдық | арамей | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| Gen 31:20 | Жақып арамдық Лабанға өзінің қашатынын айтпай, оны алдап кетті. | Жақып арамей Лабанға өзінің қашатынын айтпай, оны алдап кетті. | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| Gen 31:24 | арамдық | арамей | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| Deu 26:5 | арамдық | арамей | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 8:5 | арамдықтары Цобаның патшасы Хададезерге көмекке келгенде, Дәуіт арамдықтардың | арамейлері Цобаның патшасы Хададезерге көмекке келгенде, Дәуіт арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 8:6 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:6 | арамдықтары мен Цобаның арамдықтарынан | арамейлері мен Цобаның арамейлерінен | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:8 | арамдықтары, | арамейлері, | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:9 | арамдықтарға | арамейлерге | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:11 | арамдықтар | арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:13 | арамдықтармен | арамейлермен | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:14 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:15 | Арамдықтар Исраилдің алдында жеңілгенін көріп, бірге жиналды. | Арамейлер Исраилдің алдында жеңілгенін көріп, бірге жиналды. | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:16 | арамдықтарды | арамейлерді | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:17 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:18 | Арамдықтар Исраилдің алдынан қашты. Дәуіт арамдықтардың | Арамейлер Исраилдің алдынан қашты. Дәуіт арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Sa 10:19 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 20:20 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 20:21 | арамдықтарға | арамейлерге | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 20:26 | арамдықтарды | арамейлерді | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 20:27 | арамдықтар | арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 20:28 | „Арамдықтар: | „Арамейлер: | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 20:29 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 22:11 | „Арамдықтарды | „Арамейлерді | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ki 22:35 | арамдықтарға | арамейлерге | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 5:2 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 5:20 | арамдық | арамей | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 6:9 | арамдықтар | арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:4 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:5 | арамдықтардың қосына бару үшін іңірде тұрды. Арамдықтардың | арамейлердің қосына бару үшін іңірде тұрды. Арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:6 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:10 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:12 | «Арамдықтардың | «Арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:14 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:15 | арамдықтар | арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 7:16 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 8:28 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 8:29 | арамдықтар | арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 9:15 | арамдықтар | арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 13:5 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 13:17 | арамдықтарды | арамейлерді | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ki 13:19 | арамдықтарды құртып біткенше соғар едің. Ал енді арамдықтарды | арамейлерді құртып біткенше соғар едің. Ал енді арамейлерді | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 7:14 | арамдық | арамей | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 18:5 | арамдықтары Цобаның патшасы Хададезерге көмекке келгенде, Дәуіт арамдықтардың | арамейлері Цобаның патшасы Хададезерге көмекке келгенде, Дәуіт арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 18:6 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:10 | арамдықтарға | арамейлерге | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:12 | арамдықтар | арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:14 | арамдықтармен | арамейлермен | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:15 | арамдықтардың | арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:16 | Арамдықтар Исраилдің алдында жеңілгенін көріп, хабаршылар жіберіп, өзеннің арғы жағындағы арамдықтарды | Арамейлер Исраилдің алдында жеңілгенін көріп, хабаршылар жіберіп, өзеннің арғы жағындағы арамейлерді | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:17 | арамдықтарға | арамейлерге | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:18 | Арамдықтар Исраилдің алдынан қашты. Дәуіт арамдықтардың | Арамейлер Исраилдің алдынан қашты. Дәуіт арамейлердің | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 1Ch 19:19 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ch 18:10 | „Арамдықтарды | „Арамейлерді | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ch 18:34 | арамдықтарға | арамейлерге | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ch 22:5 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| 2Ch 28:5 | Арамдықтар | Арамейлер | Aramean = арамей (арамдық is also the common word for "filth, evil") |
| Isa 9:12 | арамдықтар, | арамейлер, | Aramean = арамей (арамдық is also the common word for "filth, evil") |

## "Heal" and Aramaic
| Verse | Old | New | Reason |
|---|---|---|---|
| Mat 4:23 | емдеді. | емдеп жазды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 4:24 | емдеді. | сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 8:7 | Иса оған: «Мен барып, оны емдеймін», — деді. | Иса оған: «Мен барып, оны сауықтырамын», — деді. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 8:16 | емдеді. | сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 9:35 | емдеді. | емдеп жазды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 10:1 | емдеуге | емдеп жазуға | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 10:8 | емдеңдер, | сауықтырыңдар, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 12:10 | емдеуге | сауықтыруға | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 12:15 | емдеді, | сауықтырды, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 12:22 | емдеді, | сауықтырды, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 14:14 | емдеді. | сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 15:30 | емдеді. | сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 17:16 | Мен оны шәкірттеріңе алып келдім, бірақ олар оны емдей алмады». | Мен оны шәкірттеріңе алып келдім, бірақ олар оны сауықтыра алмады». | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 19:2 | Оның соңынан көп халық ерді, ол оларды сол жерде емдеді. | Оның соңынан көп халық ерді, ол оларды сол жерде сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mat 21:14 | Ғибадатханада оған соқырлар мен ақсақтар келді, ол оларды емдеді. | Ғибадатханада оған соқырлар мен ақсақтар келді, ол оларды сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mrk 1:34 | емдеп, | сауықтырып, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mrk 3:2 | емдер ме | сауықтырар ма | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mrk 3:10 | емдеді, | сауықтырды, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mrk 6:5 | емдегеннен | сауықтырғаннан | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Mrk 6:13 | Көп жынды қуып шығарды, көп науқасқа май жағып, емдеді. | Көп жынды қуып шығарды, көп науқасқа май жағып, сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 4:40 | емдеді. | сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 5:15 | емделуге | сауығуға | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 5:17 | Емдеу | Сауықтыру | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 6:7 | емдер ме | сауықтырар ма | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 6:18 | емделуге келген еді. Арам рухтар мазалағандар да емделді. | сауығуға келген еді. Арам рухтар мазалағандар да сауықты. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 6:19 | емдеп | сауықтырып | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 7:21 | емдеп, | сауықтырып, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 8:2 | емделген | сауықтырылған | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 8:43 | емдей | сауықтыра | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 9:1 | емдеу | емдеп жазу | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 9:2 | емдеуге | сауықтыруға | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 9:6 | емдеп | сауықтырып | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 9:11 | емделуге мұқтаждарды емдеді. | сауығуға мұқтаждарды сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 9:42 | емдеп, | сауықтырып, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 10:9 | емдеп, | сауықтырып, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 13:14 | емдегеніне ашуланып, халыққа: «Жұмыс істеу керек алты күн бар. Сол күндері келіп, емделіңдер, | сауықтырғанына ашуланып, халыққа: «Жұмыс істеу керек алты күн бар. Сол күндері келіп, сауығыңдар, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 13:32 | емдеймін, | сауықтырамын, | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 14:3 | емдеуге | сауықтыруға | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 14:4 | Бірақ олар үндемеді. Ол әлгі адамды ұстап, емдеп, жіберді. | Бірақ олар үндемеді. Ол әлгі адамды ұстап, сауықтырып, жіберді. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Luk 22:51 | емдеді. | сауықтырды. | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Jhn 4:47 | емдеуін | сауықтыруын | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| Jhn 5:10 | емделген | сауықтырылған | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| 2Ki 2:21 | суды емдедім | суды сауықтырдым | heal: the healing succeeded; емдеу alone means "treat", and Acts, the Epistles and the Old Testament have сауықтыру |
| 2Ki 6:18 | Арамдықтар оған түскенде | Арамейлер оған түскенде | Aramean |
| 2Ki 18:26 | арамша сөйлесейік | арамей тілінде сөйлесейік | Aramaic |
| 2Ch 24:25 | Арамдықтар оны | Арамейлер оны | Aramean |
| Isa 36:11 | арамша сөйлесейік | арамей тілінде сөйлесейік | Aramaic |
| Ezr 4:7 | арам жазуымен жазылып, арамшаға | арамей жазуымен жазылып, арамей тіліне | Aramaic |
| Dan 2:4 | патшаға арамша былай | патшаға арамей тілінде былай | Aramaic |

## Grammar
| Verse | Old | New | Reason |
|---|---|---|---|
| Mat 1:3 | Яһудадан Тамардан Перес пен Зерах | Яһуда мен Тамардан Перес пен Зерах | double ablative; "by Tamar" |
| Mat 1:5 | Салмоннан Рахабтан Боғаз туды, Боғаздан Руттан Обед | Салмон мен Рахабтан Боғаз туды, Боғаз бен Руттан Обед | double ablative |
| Mat 1:6 | Дәуіт патшадан Урияның әйелінен Сүлеймен | Дәуіт патша мен Урияның әйелінен Сүлеймен | double ablative |

## Faults from the 400-verse sample and their repeats
| Verse | Old | New | Reason |
|---|---|---|---|
| Gen 26:24 | Құлым Ыбырайым | Қызметшім Ыбырайым | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Num 12:7 | Ал құлым | Ал қызметшім | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Num 12:8 | менің құлым | менің қызметшім | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Num 14:24 | Ал құлым | Ал қызметшім | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Hag 2:23 | сені, құлым, | сені, қызметшім, | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Zec 1:6 | құлдарым пайғамбарларға | қызметшілерім пайғамбарларға | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Zec 3:8 | мен құлымды, Өскінді | мен қызметшімді, Өскінді | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Mal 4:4 | Құлым Мұсаның | Қызметшім Мұсаның | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Exo 14:31 | оның құлы Мұсаға | оның қызметшісі Мұсаға | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Amo 3:7 | құлдары пайғамбарларға | қызметшілері пайғамбарларға | servant of the LORD = қызметші, as Joshua, Psalms, Isaiah |
| Amo 1:11 | бүкіл жанашырлықты | жанашырлықты | addition: "all" is not in the Hebrew |
| 2Ch 18:22 | осы барлық пайғамбарларыңның | осы пайғамбарларыңның | addition: "all" is not in the Hebrew |
| 2Ch 12:13 | таңдаған қала Иерусалимде | таңдаған қалада, Иерусалимде, | grammar |
| Isa 8:8 | бүкіл кеңдігін | кеңдігін | addition: "all" is not in the Hebrew |
| Isa 33:17 | патшаны бүкіл көркімен | патшаны көркімен | addition: "all" is not in the Hebrew |
| Isa 32:17 | мәңгі бейбіт өмір мен сенім | мәңгі тыныштану мен қауіпсіздік | "quietness and security"; өмір added |
| Psa 108:1 | мен бүкіл ұлылығыммен | мен ұлылығыммен | addition: "all" is not in the Hebrew |
| 1Ki 11:36 | таңдаған қала Иерусалимде | таңдаған қалада, Иерусалимде | grammar: case agreement in apposition |
| 1Ki 14:21 | таңдаған қала Иерусалимде | таңдаған қалада, Иерусалимде, | grammar |
| Neh 11:1 | киелі қала Иерусалимде | киелі қалада, Иерусалимде, | grammar |
| Pro 6:25 | оның сұлулығын құмартпа | оның сұлулығына құмартпа | grammar: құмарту takes the dative |
| Jos 8:35 | Ешуаның Исраилдің бүкіл жиынының | Ешуа Исраилдің бүкіл жиынының | stacked genitives |
| Jos 8:35 | бірде-бір сөз болмады | бірде-бір сөз қалмады | natural |
| Act 23:6 | Мен өлгендердің қайта тірілуіне деген үмітім үшін | Мен үміт пен өлгендердің қайта тірілуі үшін | "the hope and the resurrection of the dead" |
| 2Co 7:6 | төмендерді жұбататын | жабырқағандарды жұбататын | "downcast"; төмендер reads as "the low ones" |
| Rom 12:16 | төмендермен араласыңдар | қарапайым адамдармен араласыңдар | төмендер alone is unclear |
| Col 1:11 | Оның ұлы қуаты бойынша | Оның ұлылығының қуаты бойынша | doxa = ұлылық |

## Spelling
| Verse | Old | New | Reason |
|---|---|---|---|
| Jhn 1:29 | күнәсын | күнәсін | spelling, glossary |

## Open questions from the reviews
| Verse | Old | New | Reason |
|---|---|---|---|
| Mat 11:6 | Мен туралы сүрінбейтін адам бақытты». | Мен себепті сүрінбейтін адам бақытты». | "because of me": мен туралы means "about me" |
| Mat 26:31 | туралы | себепті | "because of me": мен туралы means "about me" |
| Luk 7:23 | Мен туралы сүрінбейтін адам бақытты». | Мен себепті сүрінбейтін адам бақытты». | "because of me": мен туралы means "about me" |
| Luk 6:32 | оған сендерге қандай алғыс? | бұл үшін сендерге қандай алғыс болмақ? | natural: "what thanks is that to you" |
| Luk 6:33 | оған сендерге қандай алғыс? | бұл үшін сендерге қандай алғыс болмақ? | natural: "what thanks is that to you" |
| Luk 6:34 | оған сендерге қандай алғыс? | бұл үшін сендерге қандай алғыс болмақ? | natural: "what thanks is that to you" |
| Mrk 13:6 | „Мен — сомын“ | „Ол — менмін“ | сомын also means a loaf or a nut; "I am he" |
| Luk 21:8 | „Мен — сомын“ | „Ол — менмін“ | "I am he" |
| Mat 26:33 | Сен туралы бәрі сүрінсе де | Бәрі сен себепті сүрінсе де | "because of you" |
| 1Th 3:9 | Құдайға сендер туралы қандай | Құдайға сендер үшін қандай | natural government |

## Quotations
| Verse | Old | New | Reason |
|---|---|---|---|
| Rev 1:7 | шаншығандар | түйрегендер | pierced: as Zec 12:10 and Jhn 19:37 |
