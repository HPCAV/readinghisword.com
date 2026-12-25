# Blind check of the Amharic Old Testament, judge 4 (250 verses, tools/blindot/sample4.tsv)
Heard first without the original (tools/blindot/j4/heard.txt), then compared with ORIG. Recorded before any change. Section letters as in OT-SPLIT.md.

**Counts out of 250: serious 0, moderate 4, minor 22; 224 without fault.** Of the 22 minor, 3 are correct but unnatural (Gen 41:20, Exo 30:6, 1Ki 10:20). Not counted: 2Ch 20:25 "much wealth and corpses" is odd to hear but is what the Hebrew says.

|Ref|Sec.|Severity|Fault|Correction|
|---|---|---|---|---|
|Jos 1:13|B|moderate|venatan after the participle is a promise ("will give"); the Amharic says "has given you this land"|ይህችን ምድርም ይሰጣችኋል|
|2Ki 5:7|C|moderate|Three relatives in one chain, with a new subject: "this man who sends to me ... who kill and give life, am I God?" The question is lost|Question first, then a second sentence: ይህ ሰው ... ወደ እኔ ይልካልና|
|Isa 65:16|G|moderate|በእውነት አምላክ ይባረካል / ይምላል is heard "truly God is blessed / truly God swears", not "by the God of truth"|የእውነት አምላክ በሆነው ራሱን ይባርካል ... ይምላል|
|Amo 6:12|G|moderate|"plows the sea": a corrected text (BSB only); the rule keeps the Hebrew|በዚያስ በበሬዎች የሚያርስ አለን?|
|Gen 41:20|A|minor|ክፉዎቹ ላሞች: "the wicked cows"; the sense is ill-looking (41:3, 4)|መልካቸው ክፉ የሆነው ላሞች|
|Exo 30:6|A|minor|Order tangled: long relative before the main place, three times ፊት; unnatural|Curtain first, then the mercy seat in its own clause|
|Lev 4:35|A|minor|ካህኑም ስለ ሠራው ኃጢአት: can be heard as the priest's own sin|ካህኑም ሰውየው ስለ ሠራው ኃጢአት|
|Lev 27:16|A|minor|ከፍሎ is also "having paid", next to a price|ከርስቱ እርሻ ከፊሉን|
|Jos 12:3|B|minor|Sea of the Arabah and Salt Sea sound like two places|የጨው ባሕር እስከሚባለው እስከ ዓረባ ባሕር ድረስ|
|Jos 13:21|B|minor|መታ alone is "hit"; the kings were killed (terms, section 2)|መትቶ ገደለ|
|Jos 13:23|B|minor|"on this side" added; "was the border" recast|የሮቤል ልጆች ወሰን ዮርዳኖስና ዳርቻው ነበረ|
|1Ki 10:20|C|minor|በዚያ twice; clumsy|second በዚያ out|
|1Ki 18:9|C|minor|Two objects: ባሪያህን ... የምትሰጠኝ|የምትሰጥ|
|Pro 30:4|E|minor|"if you know, speak!" for "surely you know" (Job 38:5 has the same words right)|በእርግጥ ታውቃለህ!|
|Isa 8:1|G|minor|"iron" pen added|በተለመደ ብዕር|
|Isa 35:10|G|minor|"on their heads" turned into "will be their crown"|በራሳቸው ላይ ይሆናል|
|Isa 48:3|G|minor|ወጥቶ (it) hangs on አስታወቅሁት (I); plural things made one|separate verbs, plural|
|Isa 59:16|G|minor|"for him" left out; "upheld him" became "became his strength"|ድነትን ያመጣለት የገዛ ክንዱ ነው፤ የደገፈውም የገዛ ጽድቁ ነው|
|Jer 2:35|H|minor|"having heard you say" for "because you say"|ስላልሽ|
|Jer 42:11|H|minor|One Hebrew verb, "fear", three times; three different Amharic verbs, the first ("makes you tremble") too strong|የምትፈሩትን ... አትፍሩ፤ አትፍሩት|
|Jer 46:25|H|minor|የተባለችውን ከተማ አምላክ: genitive broken, city and god run together|የኖን ከተማ አምላክ አሞንን|
|Ezk 11:11|H|minor|"cannot shelter you as a pot" paraphrases "will not be your pot"; one verb for two subjects, wrong person for the city|አትሆንላችሁም ... አትሆኑም|
|Amo 2:3|G|minor|Closing amar YHWH is ብሏል እግዚአብሔር in the terms file, not ይላል|ብሏል|
|1Sa 17:52|C|minor|"corpses fell": the slain fell|የተገደሉት ፍልስጥኤማውያን ... ወደቁ|
|Nam 3:13|G|minor|"are like women": simile added to the metaphor|ሴቶች ሆነዋል|
|2Ki 14:10|C|minor|መትተሃል of a defeated nation (terms, section 2: ድል አደረገ)|ድል አድርገሃል|

By section (faults in the sample): A 4, B 4, C 5, D 0, E 1, F 0, G 8, H 4.
Withdrawn after a search: Gen 25:16 ስማቸው ይህ ነው (singular) is the usual form throughout this text.

## Fixed afterwards (tools/blindot/j4/fix.py), all 26 above, and repeats found in the whole Old Testament: 56
- Closing amar YHWH ይላል → ብሏል (terms, section 1), checked against the Hebrew, neʾum and "koh amar" left alone: 48 more verses. Isa 22:14; 45:13; 48:22; 54:1, 6; 57:19, 21; 59:21; 65:7, 25; 66:9, 20, 23; Jer 30:3; Amo 1:5, 8, 15; 5:17, 27; 9:15; Zep 3:20; Hag 1:8; 2:7, 9; Zec 1:3; 4:6; 7:13; 8:14; Mal 1:2, 8–11, 13, 14; 2:2, 4, 8; 3:1, 5, 7, 10–13, 17; 4:1, 3.
- Whose sin: Lev 5:10, 13; 19:22. Wicked cows: Gen 41:27. Two seas: Deu 3:17. በዚያ twice: 2Ch 9:19. Crown: Isa 51:11. Edom: 2Ch 25:19.
- Not changed: መታ for a defeated army stands in many other places (mostly "with the edge of the sword") and is understood.
