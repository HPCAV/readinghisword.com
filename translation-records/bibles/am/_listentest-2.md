# Final test, tester 2 (Amharic)
Chapters: tools/listentest/sample2.txt (16 chapters, 404 verses), heard blind, then every verse compared with ORIG and the BSB. Suspicions: tools/listentest/j2.tsv. Written before any change.

**Totals (verses):** serious 0, moderate 5, minor 2, without fault 397.

|Ref|Severity|Now|Should be|Why|
|---|---|---|---|---|
|2Ch 17:1|moderate|በእስራኤልም ላይ በረታ|እስራኤልንም ለመቋቋም ራሱን አጠናከረ|Heard "he prevailed over Israel": the same words are used of the battle that went against Saul (1Sa 31:3) and of Midian's hand (Jdg 6:2). BSB: strengthened himself against Israel. Not serious: the Hebrew preposition is itself open, and verse 2 (garrisons) points the right way|
|Ezk 18:14|moderate|ተመልክቶ ፈራ|ያያል፤ ልብ ይላል|"was afraid" is not in ORIG ("and he saw") nor in the BSB ("considers"); the same verb is ልብ ብሎ in verse 28. The past ፈራ also breaks the row of presents|
|Luk 12:8|moderate|የሚመሰክርልኝን ሁሉ ... ይመሰክርለታል|ለሚመሰክርልኝ ሁሉ ... ይመሰክርለታል|Object -ን with a verb that takes ለ-: the sentence stumbles. Mat 10:32 has it right|
|Act 9:12|moderate|ሐናንያ የሚባል ሰውም ገብቶ ... በራእይ አይቷል|እርሱም በራእይ፣ ሐናንያ የሚባል ሰው ገብቶ ... አይቷል|Ananias is the only subject heard, so the vision can be taken as his, not Saul's. The nearest to serious in the sample; judged moderate because "lays his hand on him" and verse 11 let most hearers recover|
|Act 23:6|moderate|የሚፈረድብኝ|ለፍርድ የቀረብሁት|Heard "I am being condemned"; he is on trial, not sentenced. Glossary 9: neutral "judge" is ለፍርድ ቀረበ, as Act 25:9, 10, 20|
|Act 23:3|minor|ልትፈርድብኝ|ልትዳኘኝ|"to condemn me according to the law"; ORIG judge|
|Act 23:23|minor|ሁለት መቶ ጦረኞች|ጦር የያዙ ሁለት መቶ ሰዎች|spearmen; ጦረኛ is any warrior (Isa 3:2; Jol 3:9)|

Suspected and found right: Exo 30:33 በሌላ ሰው ላይ (zar is ሌላ ሰው throughout the Law); 2Ch 24:25 "son" (BSB); Psa 24:9; Psa 87:1; Pro 13:24; Isa 3:10 (number changes in ORIG); Isa 3:24 በክት ልብስ (the row of ፈንታ makes it plain); the rest of j2.tsv.

## Fixed (Dec 25)
All seven verses above, as in the column "Should be". Ezk 18:14 now ends ነገር ግን እንደዚያ አያደርግም.

## Repeats found in the whole Bible and fixed
|Ref|Severity|Before|After|Why|
|---|---|---|---|---|
|Act 24:21|moderate|የሚፈረድብኝ|ለፍርድ የቀረብሁት|as Act 23:6|
|Act 26:6|moderate|የቆምሁትና የሚፈረድብኝ|ለፍርድ ቀርቤ የቆምሁት|as Act 23:6|
|Mrk 2:14|moderate|የእልፍዮስ ልጅ ሌዊ ... ተቀምጦ አየና|የእልፍዮስን ልጅ ሌዊን|Levi heard as the one who saw and said "Follow me" (as Act 9:12)|
|Mat 9:9|minor|ማቴዎስ የሚባል ሰው|ማቴዎስ የሚባለውን ሰው|same; Jesus is named, so less|
|Luk 5:27|minor|ሌዊ የሚባል ቀራጭ|ሌዊ የሚባለውን ቀራጭ|same|
|Act 10:3|minor|የእግዚአብሔር መልአክ ... አየ|የእግዚአብሔርን መልአክ|same: the angel heard as the seer|
|1Sa 17:28|minor|ሲነጋገር ሰማ|ሲነጋገር ሰማው|Eliab heard as the one talking with the men|
|Mat 3:16|minor|የእግዚአብሔርም መንፈስ ... አየ|የእግዚአብሔርንም መንፈስ|same: the Spirit heard as the seer|
|Mrk 1:10|minor|መንፈስም ... አየ|መንፈስንም|same|

No repeats of 2Ch 17:1, Ezk 18:14, Luk 12:8 or Act 23:23. Left as right: Rom 3:7; Mat 12:37; Act 16:37 (condemnation is meant).
Checks: notes.json quotations all match; like.py on changed chapters, none too close but Ezk 18:1 (the fixed formula, not changed here); check.py reports only 3Jn 15 and Rev 12:18, which the KJV numbering puts in 3Jn 14 and Rev 13:1 (the text is there).
