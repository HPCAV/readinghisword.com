# Russian sermons: fresh review of 60 paragraphs

Format: sermon #paragraph, wrong text -> corrected text. "(grep)" = found outside the sample.

## Serious (1)
- chrysostom-1027 #10: "причину распятия и спасение от него?" (reads "salvation from the Crucifixion") -> "причину распятия и спасение, которое через него?"

## Moderate (12 in sample, plus 1 by grep)
- 0095 #2: "за две недели до того он обязан был приходить" (one visit, not a fortnight of preparation) -> "в течение двух недель перед тем он обязан был приходить"
- 0026 #2: "не вышло бы и малой доли зла" (heard as "not even a little evil") -> "не вышло бы хоть немного зла"
- 0003 #15: "Неужели вам ничего, что Иисус умер? ... «Ничего»." -> "Неужели для вас ничего не значит, что Иисус умер? ... «Ничего не значит»."
- 0084 #3: "одной внешностью" (= looks) -> "одной внешней формой"
- 0084 #3: "ходят в часовню"; "в церковь или часовню" -> "молитвенный дом" (recurring, A)
- 0531 #24: "вольной благодатью" -> "даровой благодатью" (recurring, B)
- maclaren-0914 #3: "моего стиха" (= "my poem") -> "моего текста" (recurring, C)
- wesley-0005 #35: "Так и мы, если начнем..., то следует опасаться" (broken syntax) -> "Так и о нас, если начнем..., следует опасаться"
- whitefield-0021 #18: "клянущийся язык" (= oath-taking) -> "сквернословящий язык"
- 1503 #23: "И, о, тысячу раз поможет" (calque of "And, oh") -> "И тысячу раз поможет"
- 0530 #32: "сидит под ревностной проповедью" (calque of "sit under") -> "постоянно слушает ревностную проповедь"
- 0005 #14: "запер себя в кандалы ... отомкнуть" -> "заковал себя в кандалы ... освободить"
- whitefield-0021 (grep): "И, о, как страшны они" -> "И как страшны они"

## Minor (not in the fix file)
- 0084 #3: "общее исповедание" (heard as "creed") -> "общее исповедание грехов"
- 1503 #23: "еще много драгоценнее" -> "еще намного драгоценнее"
- 0131 #21: "не будете недоверчивы" -> "не будете маловерны"
- 0619 #12: "У слишком многих, исповедующих веру," -> no first comma: "У слишком многих исповедующих веру"
- 1896 #13: "что «Богу же все возможно»" (quotation's "же" jars after "что") -> "постигаем: «Богу же все возможно»"
- wesley-0005 #35: "Вторая проповедь о страстях Господних." (stray source note) -> put in parentheses
- chrysostom-4015 #15: "жеребцов" (stallions) -> "жеребят"
- 0844 #16: "веры с широкой ладонью" -> "веры с щедрой рукой"

## Recurring faults
- A. Chapel as "часовня", which to a Russian is a small Orthodox shrine and loses "parish church or Dissenting chapel". Pattern: `[Чч]асов(н[а-я]+|ен)\b`. Fixed where paired with "церковь": maclaren-1236, ryle-0512 (2), 0039, 0084 (2), 0130, 0181, 0182, 0251, 0964. NOT changed: the venue "в часовне на Нью-Парк-стрит" and other single mentions (about 60 lines), since the venue name should be decided once for all; the Catholic chapels in 0350 are correct as they are.
- B. Free grace/mercy/love as "вольная" (loose, unbridled; "вольная любовь" suggests free love). Pattern: `[Вв]ольн(ая|ой|ую)`. Changed to "даровая", already used in 0501, 0592 and mcheyne-0001: 0084, 0207, 0279, 0531 (6), 0582 (3), 1064 (2), wesley-0005, wesley-0043, whitefield-0021. Not changed: ordinary uses (вольный воздух, вольная мысль).
- C. "My text" as "мой стих". Pattern: `\b[Мм](ой|оего|оем|оему) стих`. Fixed: maclaren-0914 (3), maclaren-1144, maclaren-1236 (3), 0710. "Наш стих" is acceptable.
