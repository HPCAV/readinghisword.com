# Blind quality check, Old Testament, judge 2 (Dec 24, 2026)
250 verses, tools/blindot/sample2.tsv. For every verse the sense heard was written down before the source was opened (tools/blindot/heard2.txt), then compared with ORIG. Read besides: README, _glossary.md, _ot-terms.md. Recorded before any change.

**Result: serious 0, moderate 2, minor 21 (5 of them correct but unnatural). 227 of 250 without fault.**

|Verse|Section|Severity|Fault|Correction|
|---|---|---|---|---|
|Num 12:5|B|moderate|ሁለቱም ቀርበው ወጡ is heard "both came near and went away"; they step forward, and God then speaks to them|ሁለቱም ወደ ፊት ወጡ|
|Jer 28:3|H|moderate|"to this place" left out; "I will bring back" made "will be returned by my hand"; "looted", "not one missing" added|God as doer, all the vessels, to this place|
|Exo 15:15|A|minor, unnatural|እንቅጥቅጥ ያዛቸው; elsewhere the word is መንቀጥቀጥ|መንቀጥቀጥ|
|Lev 27:30|A|minor|"from the seed, from the fruit" lost: all seed and fruit seems to be the tithe|ከምድሪቱ ዘርም ሆነ ከዛፍ ፍሬ|
|Deu 28:50|B|minor, unnatural|ለሽማግሌ የማያፍር (wrong case, odd idiom)|ሽማግሌን የማያከብር|
|1Sa 17:38|C|minor|after የራሱን ልብስ, በራሱም ላይ is heard "on himself": Saul puts on the helmet|በዳዊትም ራስ ላይ|
|2Ki 2:24|C|minor|the bears "broke in pieces" (ሰባበሯቸው), said of pots and pillars|ቦጫጨቋቸው|
|2Ch 8:11|D|minor|places called ቅዱሳን, heard "saints"|የተቀደሱ ናቸውና|
|Job 19:17|E|minor, unnatural|ለእናቴም ሆድ ልጆች, an awkward calque|ለእናቴም ልጆች|
|Job 33:9|E|minor|የጠራሁ ነኝ is first heard "I am the one who called"|ጥፋት የሌለብኝ ነኝ|
|Psa 21:13|F|minor|"arise" added beside "be exalted"; "we will sing" made ቅኔ, the church poem|ከፍ ከፍ በል፤ እንዘምራለን|
|Pro 28:20|E|minor|ሳይቀጣ አይቀርም is in today's speech "will probably be punished"; the Hebrew is certain|ያለ ቅጣት አያልፍም (as Jer 30:11)|
|Pro 30:18|E|minor|አራቱንም "all four of them"; the Hebrew counts three, then four|የማላውቃቸውም አራት ናቸው|
|Isa 1:18|G|minor|crimson dye made "blood"; brings in the blood of v. 15|እንደ ደማቅ ቀይ ቀለም|
|Isa 8:11|G|minor|"For thus" (ki koh) left out, link with v. 10 lost|ተናግሮኛልና|
|Isa 45:6|G|minor|"so that they may know" made a new command with "therefore"; purpose of v. 5 lost|ይህም ... እንዲያውቁ ነው|
|Jer 50:19|H|minor|"his soul" lost; har Efrayim against the glossary; "grass" added|ነፍሱም በኤፍሬም ተራራማ አገር|
|Jer 51:21|H|minor|"with you I shatter", twice in the Hebrew, once here|repeated|
|Ezk 6:7|H|minor|"in your midst" made "around you"; "will fall" sunk into a time clause, ሲረግፉ (as leaves)|በመካከላችሁ የተገደሉ ሰዎች ሬሳ ይወድቃል|
|Ezk 33:15|H|minor|"the wicked man" left out|ክፉው ሰው|
|Dan 11:6|G|minor, unnatural|የክንዷን ኃይል አትጠብቅም, heard "will not wait for (or guard)"; meant "will not retain"|ይዛ አትዘልቅም|
|Hos 4:13|G|minor|terebinth made ግራር, acacia (glossary: ግራር only acacia); ወርካ already used for the oak beside it|open, see below|
|Zec 10:10|G|minor, unnatural|ስፍራም እስኪጠባቸው ድረስ ይሆናል, limping|ስፍራም አይበቃቸውም|

By section: A 2 · B 2 · C 2 · D 1 · E 4 · F 1 · G 6 · H 5.
Considered and not counted: Jer 7:9 (the question comes in v. 10); Jer 9:25 "circumcised only in flesh"; Psa 22:10 "entrusted" for "cast"; Exo 17:1 በየጉዟቸው; ከእርሱ ጋር የነበሩት ሕዝብ, plural relative with ሕዝብ (10 times; a native reader should say); Pro 25:17 እግርህን አታብዛ.

## Fixed afterwards
All above except Hos 4:13. Whole Old Testament searched; 12 repeats fixed in other verses: ሳይቀጣ አይቀርም Pro 6:29; 11:21; 16:5; 17:5; 19:5, 9 · የጠራሁ ነኝ Job 11:4 · ቅዱሳን of places and animals Num 18:17; Jer 51:51; Ezk 7:24 · the dropped "with you I shatter" Jer 51:22, 23.
**Settled in _final_marks.md (allon በሉጥ, elah ወርካ). Was open: terebinth (elah).** Hos 4:13 and Isa 6:13 have ግራር (acacia) because the glossary gives ወርካ for both oak and terebinth. A second word must be settled first (ባሉጥ for the oak is one candidate; not yet used anywhere).
check.py: no problems in the 15 books changed.
