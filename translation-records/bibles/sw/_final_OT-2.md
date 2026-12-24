# Consistency pass, agent 2: parallel passages and quotations (OT-FINAL.md step 4; Dec 24, 2026)
224 edits in 206 verses; every one is listed below. The text before this pass: tools/finalot/snap/a2-start/. Scripts: tools/finalot/a2/ (par.py sets two passages side by side; gfind.py finds parallels by itself; q.py lists quotations; eq.py is the final check).

## Method
Verses were paired by the Strong's numbers of the Hebrew, and the Swahili of each pair was shown word against word beside the differences of the Hebrew. Where the Hebrew is the same, the Swahili is now the same; where it differs, the Swahili keeps the difference.
1. All pairs named in step 4, and also: 2Ki 25 = Jer 39-41; 2Sa 23 = 1Ch 11; Jos 21 = 1Ch 6; 1Ch 9 = Neh 11; Lev 23 = Num 28-29; Exo 25-31 = 35-40; Exo 29 = Lev 8; Exo 23 = 34 = Deu 7; Num 20-21 = Jdg 11 and Deu 1-3; Jos = Jdg 1-2; Isa 15-16 = Jer 48; doublets within Jeremiah, Ezekiel, Psalms, Proverbs and Song.
2. A search of the whole Old Testament for verses that share five or more Hebrew words in a row (9,454 pairs). Read: the pairs between different sections and those within a section whose Swahili differed most.
3. About 190 sets of Old Testament passages with their New Testament quotations and echoes.

## Settled wordings
| Hebrew | Swahili | Places |
|---|---|---|
| chazaq ve'emats | Uwe imara na mwenye moyo wa ujasiri | Deu 31; Jos 1; 10:25; 1Ch 22:13; 28:20; 2Ch 32:7 |
| naqqeh lo yenaqqeh | hatamwachilia kamwe mwenye hatia bila adhabu | Exo 34:7; Num 14:18; Nah 1:3 |
| nicham al hara'ah, of God | -ghairi maafa | Exo 32; 2Sa 24:16 = 1Ch 21:15; Jer 18; 26; 42; Joe 2:13; Jon 3:10; 4:2 |
| ozzi vezimrat Yah | Nguvu zangu na wimbo wangu ni BWANA | Exo 15:2; Psa 118:14; Isa 12:2 |
| shaphakh chemah, of God | -mimina ghadhabu | Psalms, Jer, Lam, Ezk, Hos |
| zekher ledor dor | kumbukumbu ... kizazi hata kizazi | Exo 3:15; Psa 102:12; 135:13 |
| har Efrayim, har Yehudah | nchi ya milima ya | all books |
| miphoh umiphoh, mizzeh umizzeh | upande huu na upande ule | all books |
| sachaq before the ark | -shangilia (kirker: cheza) | 2Sa 6; 1Ch 13; 15 |
| the reign formula "his son reigned in his place" | X mwanawe akatawala mahali pake | Kings and Chronicles |
| parts of a death penalty law, Deu 24:16 | wasiuawe kwa sababu ya (not kwa ajili ya) | Deu 24:16; 2Ki 14:6; 2Ch 25:4 |

## New Testament
The quotations already agreed with the Old Testament where Greek and Hebrew agree. One change: Act 4:26, "juu ya" (over, about) to "dhidi ya" (against), as Psa 2:2.

## Checks
tools/check.py on all 66 books: only the verses empty on purpose. tools/overlap.py while the three agents were still at work: 1,062 near-identical verses, 1,054 before; three verses of this pass were reworded for that reason (2Sa 5:7; Psa 113:8; Psa 105:3, each with its parallel). A last run belongs to the end of all three passes.

## Left as it is
- Small Hebrew differences ("and", singular or plural, a missing title) are kept, so 2Sa 22 and Psa 18, Kings and Isaiah, Kings and Chronicles are not word for word the same.
- "mpaka" and "hadi", "alipanda" and "akapanda" still vary between books: both are right.
- "How long": Hata lini (about 40 times), hadi lini and mpaka lini (about 20). Harmless; a native reader may prefer one.
- Psa 41:9 = Jhn 13:18 "ameinua kisigino chake juu yangu": both alike; "juu yangu" here is for "against me". For a native reader.
- Gen 12:3; 28:14 and Act 3:25 "jamaa zote za dunia": the three agree; jamaa can be heard as relatives.
- The reviewers judged ESV practice from memory; nothing here was checked in a printed ESV.

## All edits
| Ref | Old | New | Why |
|---|---|---|---|
| Act 4:26 | juu ya Bwana na juu ya mpakwa mafuta wake | dhidi ya Bwana na dhidi ya mpakwa mafuta wake | = Psa 2:2; kata = against; "juu ya" heard as over or about (NT change) |
| Rev 22:2 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Gen 10:16 | na Myebusi, na Mwamori, na Mgirgashi, | na Wayebusi, na Waamori, na Wagirgashi, | = 1Ch 1:14, same Hebrew: peoples |
| Gen 10:17 | na Mhivi, na Mwarki, na Msini, | na Wahivi, na Waarki, na Wasini, | = 1Ch 1:15 |
| Gen 10:18 | na Mwarvadi, na Msemari, na Mhamathi. | na Waarvadi, na Wasemari, na Wahamathi. | = 1Ch 1:16 |
| Exo 3:15 | na huu ndio ukumbusho wangu kwa vizazi vyote | na hili ndilo kumbukumbu langu kizazi hata kizazi | = Psa 102:12; 135:13, same Hebrew (zekher ledor dor) |
| Exo 18:21 | wakuu wa kumi | wakuu wa makumi | = Deu 1:15; groups of ten |
| Exo 18:25 | wakuu wa kumi | wakuu wa makumi | = Deu 1:15 |
| Exo 18:25 | kuwa vichwa juu ya watu | kuwa viongozi juu ya watu | = Deu 1:15; vichwa heard as physical heads |
| Exo 32:8 | Wamegeuka upesi kutoka katika njia niliyowaamuru | Wamegeuka upesi na kuiacha njia niliyowaamuru | = Deu 9:12, same Hebrew |
| Exo 32:12 | ughairi ubaya huu juu | ughairi maafa haya juu | God relents of the disaster: maafa, as Jer, Joe 2:13, Jon 3:10 |
| Exo 32:14 | akaghairi ubaya aliokuwa amesema | akaghairi maafa aliyokuwa amesema | = Jon 3:10, same Hebrew |
| Exo 34:7 | lakini hamhesabu kamwe mwenye hatia kuwa hana hatia | lakini hatamwachilia kamwe mwenye hatia bila adhabu | one form for naqqeh lo yenaqqeh (Num 14:18; Nah 1:3) |
| Lev 11:4 | msile hawa katika wale wacheuao, au katika wale wenye | hawa msiwale miongoni mwa wacheuao, au miongoni mwa wenye | = Deu 14:7, same Hebrew |
| Lev 11:14 | aina zake | aina yake | = Deu 14:13; leminah singular; "kwa aina yake" (glossary 4) |
| Lev 11:16 | aina zake | aina yake | = Deu 14:15 |
| Lev 11:19 | aina zake | aina yake | = Deu 14:18 |
| Lev 11:22 | nzige kwa aina zake, na parare kwa aina zake, na senene kwa aina zake, na panzi kwa aina zake | nzige kwa aina yake, na parare kwa aina yake, na senene kwa aina yake, na panzi kwa aina yake | same |
| Lev 11:29 | aina zake | aina yake | same |
| Num 6:10 | au makinda mawili ya njiwa | au njiwa wachanga wawili | = Lev 15:14, 29 and the rest |
| Num 14:18 | lakini hakika hatamwachilia mwenye hatia | lakini hatamwachilia kamwe mwenye hatia | = Exo 34:7 |
| Num 21:29 | Umeangamia, enyi watu wa Kemoshi! | Mmeangamia, enyi watu wa Kemoshi! | = Jer 48:46; verb agrees with watu |
| Deu 7:22 | wakaongezeka juu yako | wakaongezeka dhidi yako | = Exo 23:29; juu ya for against |
| Deu 9:12 | wamejitengenezea sanamu | wamejifanyia sanamu | = Exo 32:8 |
| Deu 14:4 | mtakaokula | mtakaowala | animals: animate object, as Lev 11:2 |
| Deu 14:9 | Hivi ndivyo mtakavyokula katika vyote vilivyo majini: kila kilicho na mapezi na magamba mtakila. | Mnaweza kula hawa katika wote waliomo majini: kila mwenye mapezi na magamba mnaweza kumla. | = Lev 11:9, same Hebrew |
| Deu 14:10 | Lakini chochote kisicho na mapezi na magamba msikile; hicho ni najisi kwenu. | Lakini yeyote asiye na mapezi na magamba msimle; huyo ni najisi kwenu. | = Lev 11:10, 12, animate |
| Deu 14:19 | Na kila mdudu mwenye mabawa ni najisi | Na wadudu wote wenye mabawa ni najisi | = Lev 11:20; agreement with wasiliwe |
| Deu 24:16 | Baba wasiuawe kwa ajili ya wana, wala wana wasiuawe | Baba wasiuawe kwa ajili ya watoto, wala watoto wasiuawe | = 2Ki 14:6, which quotes it |
| Deu 24:16 | baba; kila mtu | baba; bali kila mtu | = 2Ki 14:6; 2Ch 25:4 |
| Deu 24:16 | Baba wasiuawe kwa ajili ya watoto, wala watoto wasiuawe kwa ajili ya baba; bali kila mtu atauawa kwa ajili ya dhambi | Baba wasiuawe kwa sababu ya watoto, wala watoto wasiuawe kwa sababu ya baba; bali kila mtu atauawa kwa sababu ya dhambi | al = on account of, not "for the sake of"; one form in the three places |
| Jos 15:17 | ndugu yake Kalebu | ndugu ya Kalebu | = Jdg 1:13; heard as "his brother Caleb" |
| Jdg 2:7 | kazi yote kubwa ya BWANA | kazi yote kuu ya BWANA | = Deu 11:7 |
| 1Sa 12:22 | BWANA hatawaacha watu wake | BWANA hatawatupilia mbali watu wake | = Psa 94:14, same Hebrew |
| 1Sa 31:3 | vikali juu ya Sauli | vikali dhidi ya Sauli | = 1Ch 10:3; juu ya for against |
| 1Sa 31:4 | “Uchomoe upanga | “Chomoa upanga | = 1Ch 10:4, same Hebrew |
| 2Sa 3:3 | Maaka binti Talmai | Maaka binti ya Talmai | = 1Ch 3:2 |
| 2Sa 5:7 | akaitwaa ngome ya Sayuni, ambayo ndiyo | akaiteka ngome ya Sayuni, ndiyo | = 1Ch 11:5, same Hebrew (lakad) |
| 2Sa 5:7 | Hata hivyo Daudi akaiteka ngome ya Sayuni, ndiyo Mji wa Daudi | Lakini Daudi akaiteka ngome ya Sayuni, yaani Mji wa Daudi | independent wording, with 1Ch 11:5 |
| 2Sa 5:10 | na BWANA, Mungu wa majeshi | naye BWANA, Mungu wa majeshi | = 1Ch 11:9 |
| 2Sa 5:24 | mwendo juu ya vilele | mwendo katika vilele | = 1Ch 14:15, same Hebrew |
| 2Sa 6:5 | walikuwa wakicheza mbele | walikuwa wakishangilia mbele | = 1Ch 13:8; sachaq (6:16 kucheza is another word) |
| 2Sa 6:7 | ikawaka juu ya Uza | ikawaka dhidi ya Uza | juu ya for against |
| 2Sa 6:8 | alikuwa amemfurikia Uza kwa ghadhabu; na mahali hapo pakaitwa Peres-Uza hata leo | alikuwa amefurika kwa hasira dhidi ya Uza; naye akapaita mahali hapo Peres-Uza, kama paitwavyo hata leo | = 1Ch 13:11, same Hebrew |
| 2Sa 6:21 | Kwa hiyo nitacheza mbele | Kwa hiyo nitashangilia mbele | sachaq, as 6:5 and 1Ch 13:8; 15:29 |
| 2Sa 7:7 | Mahali pote nilipokwenda | Popote nilipokwenda | = 1Ch 17:6, same Hebrew |
| 2Sa 7:8 | kutoka katika kuwafuata | kutoka kuwafuata | = 1Ch 17:7 |
| 2Sa 7:17 | alivyomwambia Daudi | alivyosema na Daudi | = 1Ch 17:15, same Hebrew |
| 2Sa 7:25 | juu ya mtumishi wako na juu ya nyumba yake | kuhusu mtumishi wako na kuhusu nyumba yake | = 1Ch 17:23; juu ya for about |
| 2Sa 8:5 | Waaramu watu elfu | Waaramu elfu | = 1Ch 18:5 |
| 2Sa 10:7 | Yoabu pamoja na mashujaa wote wa jeshi | Yoabu na jeshi lote la mashujaa | = 1Ch 19:8, same Hebrew |
| 2Sa 10:12 | naye BWANA atafanya lililo | naye BWANA na afanye lililo | = 1Ch 19:13, same Hebrew; a wish, as ESV |
| 2Sa 21:21 | ndugu yake Daudi | ndugu ya Daudi | = 1Ch 20:7 |
| 2Sa 22:44 | mashindano ya watu | magomvi ya watu | = Psa 18:43; mashindano = contests |
| 2Sa 23:18 | ndugu yake Yoabu | ndugu ya Yoabu | = 1Ch 11:20; heard as "his brother Joab" |
| 2Sa 23:24 | ndugu yake Yoabu | ndugu ya Yoabu | = 1Ch 11:26 |
| 2Sa 24:16 | akaghairi kuhusu ubaya huo | akaghairi maafa hayo | same |
| 1Ki 9:5 | kama nilivyosema juu ya Daudi baba yako, nikisema | kama nilivyomwambia Daudi baba yako, nikisema | dibber al David = promised to; juu ya for about |
| 1Ki 10:19 | mikono upande huu na upande huu | mikono upande huu na upande ule | two sides (as Exo 32:15) |
| 1Ki 10:20 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| 2Ki 14:6 | “Baba wasiuawe kwa ajili ya watoto, wala watoto wasiuawe kwa ajili ya baba; bali kila mtu atauawa kwa ajili ya dhambi | “Baba wasiuawe kwa sababu ya watoto, wala watoto wasiuawe kwa sababu ya baba; bali kila mtu atauawa kwa sababu ya dhambi | = Deu 24:16 |
| 2Ki 14:20 | Maiti yake ikaletwa juu ya farasi | Wakamleta juu ya farasi | = 2Ch 25:28, same Hebrew (no "corpse") |
| 2Ki 14:22 | aliyeujenga Elathi, akaurudisha | aliyeijenga Elathi, na kuirudisha | = 2Ch 26:2; a town is class 9 |
| 1Ch 1:44 | kutoka Bosra | wa Bosra | = Gen 36:33 |
| 1Ch 1:45 | kutoka nchi ya Watemani | wa nchi ya Watemani | = Gen 36:34 |
| 1Ch 1:47 | kutoka Masreka | wa Masreka | = Gen 36:36 |
| 1Ch 1:48 | kutoka Rehobothi iliyo kando ya Mto | wa Rehobothi iliyo karibu na Mto | = Gen 36:37 |
| 1Ch 6:57 | miji ya kukimbilia | miji ya makimbilio | = Jos 21:13 |
| 1Ch 6:61 | waliobaki | waliosalia | = Jos 21:5 |
| 1Ch 6:67 | miji ya kukimbilia | miji ya makimbilio | = Jos 21:21 |
| 1Ch 6:67 | nchi ya vilima ya Efraimu | nchi ya milima ya Efraimu | har: one form (24 places) |
| 1Ch 6:70 | waliobaki | waliosalia | = Jos 21:26 |
| 1Ch 6:77 | waliobaki | waliosalia | = Jos 21:34 |
| 1Ch 10:2 | Wafilisti wakamfuata Sauli na wanawe kwa karibu sana, nao | Wafilisti wakamfuatia kwa karibu Sauli na wanawe, nao | = 1Sa 31:2, same Hebrew |
| 1Ch 10:4 | hakukubali, kwa maana | hakutaka, kwa maana | = 1Sa 31:4, same Hebrew |
| 1Ch 10:4 | akautwaa upanga, akauangukia | akautwaa upanga wake, akauangukia | = 1Sa 31:4, same Hebrew |
| 1Ch 10:5 | Naye mbeba silaha wake, alipomwona Sauli amekufa, yeye naye akajiangusha juu ya upanga | Mbeba silaha wake alipoona kwamba Sauli amekufa, yeye naye akauangukia upanga | = 1Sa 31:5, same Hebrew |
| 1Ch 10:7 | nao Wafilisti wakaja wakakaa ndani yake | nao Wafilisti wakaja, wakakaa humo | = 1Sa 31:7 |
| 1Ch 10:8 | Kesho yake Wafilisti walipokuja kuwavua waliouawa, walimkuta | Siku iliyofuata Wafilisti walipokuja kuwavua waliouawa nguo zao, wakamkuta | = 1Sa 31:8, same Hebrew |
| 1Ch 10:9 | kupeleka habari njema | kutangaza habari njema | = 1Sa 31:9, same Hebrew |
| 1Ch 11:2 | na wewe utakuwa mtawala | nawe utakuwa mtawala | = 2Sa 5:2 |
| 1Ch 11:3 | wakamwendea mfalme huko | wakaja kwa mfalme huko | = 2Sa 5:3, same Hebrew |
| 1Ch 11:5 | Hata hivyo Daudi akaiteka ngome ya Sayuni, ndiyo Mji wa Daudi | Lakini Daudi akaiteka ngome ya Sayuni, yaani Mji wa Daudi | = 2Sa 5:7 |
| 1Ch 13:7 | Wakalisafirisha sanduku | Wakaliweka sanduku | = 2Sa 6:3, same Hebrew |
| 1Ch 13:10 | ikamwakia Uza | ikawaka dhidi ya Uza | = 2Sa 6:7, same Hebrew |
| 1Ch 14:2 | amemthibitisha awe mfalme | amemthibitisha kuwa mfalme | = 2Sa 5:12, same Hebrew |
| 1Ch 14:10 | nipande kupigana na Wafilisti | nipande dhidi ya Wafilisti | = 2Sa 5:19 |
| 1Ch 14:11 | kama maji yanavyofurika | kama mafuriko ya maji yabomoayo | = 2Sa 5:20, same Hebrew |
| 1Ch 15:29 | alichungulia dirishani, akamwona | alitazama chini kutoka dirishani, akamwona | = 2Sa 6:16, same Hebrew |
| 1Ch 16:1 | katikati ya hema ambalo Daudi alikuwa amelipigia | ndani ya hema ambalo Daudi alikuwa amelipiga kwa ajili yake | = 2Sa 6:17, same Hebrew |
| 1Ch 16:10 | Jisifuni katika jina lake takatifu; moyo wao wamtafutao BWANA na ufurahi. | Jisifuni kwa jina lake takatifu; mioyo ya wale wamtafutao BWANA na ifurahi. | = Psa 105:3, same Hebrew |
| 1Ch 16:10 | mioyo ya wale wamtafutao BWANA na ifurahi | na ifurahi mioyo yao wamtafutao BWANA | Hebrew order; independent wording, with Psa 105:3 |
| 1Ch 16:17 | Akalithibitisha | Alilithibitisha | = Psa 105:10, same Hebrew |
| 1Ch 16:20 | hadi taifa, na kutoka | hadi taifa, kutoka | = Psa 105:13 |
| 1Ch 16:21 | awaonee; naye aliwakemea | awaonee; aliwakemea | = Psa 105:14, same Hebrew |
| 1Ch 16:24 | mataifa, maajabu yake kati ya watu wote. | mataifa, na maajabu yake kati ya makabila yote ya watu. | = Psa 96:3, same Hebrew |
| 1Ch 16:25 | Kwa maana BWANA ni mkuu, wa kusifiwa sana; | Kwa kuwa BWANA ni mkuu, naye astahili kusifiwa sana; | = Psa 96:4, same Hebrew |
| 1Ch 16:26 | miungu yote ya mataifa ni | miungu yote ya makabila ya watu ni | = Psa 96:5; ammim |
| 1Ch 16:26 | BWANA alizifanya mbingu | BWANA ndiye aliyezifanya mbingu | = Psa 96:5 |
| 1Ch 16:27 | Fahari na adhama | Fahari na enzi | = Psa 96:6; hod vehadar (Psa 21, 45, 96, 104, 111) |
| 1Ch 16:28 | koo za mataifa | koo za makabila ya watu | = Psa 96:7; ammim |
| 1Ch 16:30 | umethibitishwa, hautatikisika | umewekwa imara, hautatikisika | = Psa 96:10; 93:1, same Hebrew |
| 1Ch 16:31 | zifurahi, dunia na ishangilie | zifurahi, na dunia ishangilie | = Psa 96:11, same Hebrew |
| 1Ch 16:33 | itaimba kwa furaha mbele za BWANA, kwa maana anakuja | itaimba kwa shangwe mbele za BWANA, kwa kuwa anakuja | = Psa 96:12-13, same Hebrew |
| 1Ch 16:35 | kutoka kwa mataifa | kutoka kati ya mataifa | = Psa 106:47, same Hebrew |
| 1Ch 17:6 | hamjanijengea | hamkunijengea | = 2Sa 7:7, same Hebrew |
| 1Ch 17:7 | Mimi nilikutoa malishoni, kutoka kuwafuata kondoo, ili uwe | Mimi nilikutwaa kutoka malishoni, kutoka kuwafuata kondoo, uwe | = 2Sa 7:8, same Hebrew |
| 1Ch 17:8 | Nimekuwa pamoja nawe kila ulikokwenda, nami nimewakatilia mbali adui zako wote mbele yako. Nami nitakufanyia jina kama jina la watu wakuu walioko duniani. | Nami nimekuwa pamoja nawe popote ulipokwenda, na kuwakatilia mbali adui zako wote kutoka mbele yako; nami nitakufanyia jina kama jina la wakuu walio duniani. | = 2Sa 7:9, same Hebrew |
| 1Ch 17:9 | wapate kukaa mahali pao wenyewe wala wasisumbuliwe tena; wala watu wadhalimu hawatawaangamiza tena | wakae mahali pao wenyewe, wasisumbuliwe tena, wala wadhalimu wasiwaangamize tena | = 2Sa 7:10, same Hebrew |
| 1Ch 17:16 | mimi ni nani, nayo nyumba yangu ni kitu gani, hata ukanifikisha hapa? | mimi ni nani, na nyumba yangu ni nini, hata umenileta mpaka hapa? | = 2Sa 7:18, same Hebrew |
| 1Ch 17:19 | umelitenda jambo hili kuu lote, ili | umeufanya ukuu huu wote, ili | = 2Sa 7:21, same Hebrew |
| 1Ch 17:20 | yote tuliyosikia | yote tuliyoyasikia | = 2Sa 7:22 |
| 1Ch 17:21 | Tena ni nani | Na ni nani | = 2Sa 7:23 |
| 1Ch 17:26 | jambo hili jema | mema haya | = 2Sa 7:28, same Hebrew |
| 1Ch 18:2 | wakaleta ushuru | wakileta ushuru | = 2Sa 8:2, same Hebrew |
| 1Ch 18:4 | akawakata mishipa ya miguu farasi wote wa magari, lakini | akawakata farasi wote wa magari ya vita mishipa ya miguu, lakini | = 2Sa 8:4 |
| 1Ch 18:6 | wakaleta ushuru | wakileta ushuru | = 2Sa 8:6 |
| 1Ch 18:6 | kila alikokwenda | popote alipokwenda | = 2Sa 8:6 |
| 1Ch 18:7 | akazichukua ngao | akazitwaa ngao | = 2Sa 8:7 |
| 1Ch 18:10 | Hadoramu mwana wake | Hadoramu mwanawe | = 2Sa 8:10 |
| 1Ch 18:10 | kumwuliza hali na kumbariki | kumsalimu na kumbariki | = 2Sa 8:10, same Hebrew |
| 1Ch 18:10 | alikuwa na vita na Toi | alikuwa mara kwa mara akipigana vita na Toi | = 2Sa 8:10, same Hebrew |
| 1Ch 18:11 | Hivyo navyo mfalme | Hivyo pia mfalme | = 2Sa 8:11 |
| 1Ch 18:13 | kila alikokwenda | popote alipokwenda | = 2Sa 8:14 |
| 1Ch 18:14 | naye aliwatendea watu | naye alikuwa akiwatendea watu | = 2Sa 8:15 |
| 1Ch 18:15 | alikuwa msimamizi wa jeshi | alilisimamia jeshi | = 2Sa 8:16; 1Ki 4:4 |
| 1Ch 18:17 | alikuwa msimamizi wa Wakerethi na Wapelethi | aliwasimamia Wakerethi na Wapelethi | = 2Sa 8:18 |
| 1Ch 19:1 | na mwana wake akatawala | na mwanawe akatawala | = 2Sa 10:1 |
| 1Ch 19:3 | “Je, wadhani Daudi anamheshimu baba yako kwa kuwa ametuma wafariji kwako? | “Je, unadhani Daudi anamheshimu baba yako, kwa sababu amekutumia wafariji? | = 2Sa 10:3, same Hebrew |
| 1Ch 19:4 | akawaacha waende. | akawaacha waende zao. | = 2Sa 10:4 |
| 1Ch 19:5 | akatuma wajumbe kuwalaki | akatuma watu kuwalaki | = 2Sa 10:5 |
| 1Ch 19:9 | peke yao uwandani | peke yao kondeni | = 2Sa 10:8, same Hebrew |
| 1Ch 19:10 | watu wateule wote wa Israeli | watu wote waliochaguliwa wa Israeli | = 2Sa 10:9 |
| 1Ch 19:11 | Na watu wengine akawatia mkononi | Na watu waliosalia akawaweka mkononi | = 2Sa 10:10, same Hebrew |
| 1Ch 19:12 | wakinizidi nguvu, wewe utanisaidia; na wana wa Amoni wakikuzidi nguvu, mimi nitakusaidia | wakinishinda nguvu, wewe utaniokoa; na wana wa Amoni wakikushinda nguvu, mimi nitakuokoa | = 2Sa 10:11, same Hebrew (yasha) |
| 1Ch 19:13 | hodari, nasi tujitie | hodari, na tujitie | = 2Sa 10:12 |
| 1Ch 19:16 | ng'ambo ya Mto, wakiongozwa na Shofaki, jemadari wa jeshi la Hadadezeri. | ng'ambo ya Mto, na Shofaki, jemadari wa jeshi la Hadadezeri, akiwatangulia. | = 2Sa 10:16, same Hebrew |
| 1Ch 19:19 | hawakutaka kuwasaidia wana wa Amoni tena | hawakutaka kuwaokoa tena wana wa Amoni | = 2Sa 10:19 (yasha) |
| 1Ch 20:1 | Daudi alikaa Yerusalemu | Daudi alibaki Yerusalemu | = 2Sa 11:1, same Hebrew |
| 1Ch 20:2 | akalichukua taji la mfalme wao kutoka kichwani pake | akalitwaa taji la mfalme wao kutoka kichwani mwake | = 2Sa 12:30 |
| 1Ch 20:2 | likawekwa kichwani pa Daudi. Naye akatoa nyara nyingi sana katika mji huo. | likawekwa juu ya kichwa cha Daudi. Akatoa nyara nyingi sana za mji huo. | = 2Sa 12:30, same Hebrew |
| 1Ch 20:3 | waliokuwamo | waliokuwa humo | = 2Sa 12:31 |
| 1Ch 21:10 | “Nenda, useme na Daudi, ukisema, | “Nenda, umwambie Daudi, ukisema, | = 2Sa 24:12, same Hebrew |
| 1Ch 21:15 | akaghairi kuhusu ubaya huo | akaghairi maafa hayo | = 2Sa 24:16 |
| 1Ch 22:13 | Uwe hodari na mwenye moyo mkuu | Uwe imara na mwenye moyo wa ujasiri | chazaq ve'emats, as Deu 31; Jos 1 |
| 1Ch 28:20 | “Uwe hodari na mwenye moyo mkuu, uifanye kazi | “Uwe imara na mwenye moyo wa ujasiri, uifanye kazi | same |
| 1Ch 28:20 | Hatakupungukia wala hatakuacha | Hatakuacha wala hatakutupa | = Deu 31:6, 8; Jos 1:5 |
| 1Ch 29:28 | Sulemani mwana wake akatawala mahali pake | Sulemani mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 5:3 | Wanaume wote wa Israeli wakamkusanyikia mfalme kwa ajili | Watu wote wa Israeli wakakusanyika kwa mfalme kwa ajili | = 1Ki 8:2, same Hebrew |
| 2Ch 6:36 | (kwa maana hakuna mtu asiyetenda dhambi), | kwa maana hakuna mtu asiyetenda dhambi, | = 1Ki 8:46, same Hebrew; no brackets |
| 2Ch 9:18 | mikono upande huu na upande huu | mikono upande huu na upande ule | same |
| 2Ch 9:19 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| 2Ch 9:31 | Rehoboamu, mwana wake, akatawala mahali pake | Rehoboamu mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 12:16 | Abiya, mwana wake, akatawala mahali pake | Abiya mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 13:4 | nchi ya vilima ya Efraimu | nchi ya milima ya Efraimu | same |
| 2Ch 14:1 | Asa, mwana wake, akatawala mahali pake | Asa mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 14:2 | akafanya lililo jema na la haki machoni | akatenda yaliyo mema na sawa machoni | = Deu 12:28; yashar = sawa (terms 9) |
| 2Ch 15:8 | nchi ya vilima ya Efraimu | nchi ya milima ya Efraimu | same |
| 2Ch 16:4 | makamanda wa majeshi yake | wakuu wa majeshi yake | = 1Ki 15:20, same Hebrew |
| 2Ch 17:1 | Yehoshafati, mwana wake, akatawala mahali pake | Yehoshafati mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 19:4 | nchi ya vilima ya Efraimu | nchi ya milima ya Efraimu | same |
| 2Ch 21:1 | Yehoramu, mwana wake, akatawala mahali pake | Yehoramu mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 23:10 | silaha yake mkononi | silaha zake mkononi | = 2Ki 11:11 |
| 2Ch 24:27 | Amasia, mwana wake, akatawala mahali pake | Amasia mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 25:4 | “Baba wasife kwa ajili ya watoto, wala watoto wasife kwa ajili ya baba; bali kila mtu atakufa kwa ajili ya dhambi | “Baba wasife kwa sababu ya watoto, wala watoto wasife kwa sababu ya baba; bali kila mtu atakufa kwa sababu ya dhambi | = Deu 24:16 |
| 2Ch 26:1 | Kisha Yuda yote wakamchukua Uzia, naye alikuwa na umri | Watu wote wa Yuda wakamtwaa Uzia, mwenye umri | = 2Ki 14:21, same Hebrew; agreement |
| 2Ch 26:1 | wakamfanya awe mfalme | wakamfanya mfalme | = 2Ki 14:21 |
| 2Ch 26:23 | Yothamu, mwana wake, akatawala mahali pake | Yothamu mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 27:4 | nchi ya vilima ya Yuda | nchi ya milima ya Yuda | same |
| 2Ch 27:9 | Ahazi, mwana wake, akatawala mahali pake | Ahazi mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 28:27 | Hezekia, mwana wake, akatawala mahali pake | Hezekia mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 32:7 | “Iweni hodari na wenye moyo mkuu | “Iweni imara na wenye moyo wa ujasiri | = Deu 31:6; Jos 10:25 |
| 2Ch 32:33 | Manase, mwana wake, akatawala mahali pake | Manase mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 33:6 | akawaendea aitaye wafu na | akawaendea waitao wafu na | = 2Ki 21:6; plural after -wa- |
| 2Ch 33:20 | Amoni, mwana wake, akatawala mahali pake | Amoni mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 33:25 | Yosia, mwana wake, kuwa mfalme mahali pake | Yosia mwanawe kuwa mfalme mahali pake | = Kings: the reign formula, same Hebrew |
| 2Ch 34:10 | mikononi mwa wafanyakazi waliowekwa | mikononi mwa watenda kazi waliowekwa | = 2Ki 22:5, same Hebrew |
| 2Ch 34:10 | na wafanyakazi waliofanya kazi katika | na watenda kazi waliofanya kazi katika | same |
| 2Ch 34:17 | mikononi mwa wafanyakazi | mikononi mwa watenda kazi | = 2Ki 22:9 |
| 2Ch 34:22 | mtunza mavazi (naye alikaa Yerusalemu katika Mtaa wa Pili), wakasema | mtunza mavazi; naye alikaa Yerusalemu katika Mtaa wa Pili; wakasema | = 2Ki 22:14, same Hebrew |
| 2Ch 36:8 | Yehoyakini, mwana wake, akatawala mahali pake | Yehoyakini mwanawe akatawala mahali pake | = Kings: the reign formula, same Hebrew |
| Job 12:24 | kuwatangatangisha jangwani pasipo na njia | kuwatangatangisha katika nyika isiyo na njia | = Psa 107:40, same Hebrew |
| Psa 69:24 | Uimwage ghadhabu | Uimimine ghadhabu | pour out wrath: mimina, as Jer, Lam, Ezk |
| Psa 79:6 | Imwage ghadhabu | Imimine ghadhabu | = Jer 10:25, same Hebrew |
| Psa 105:3 | mioyo ya wale wamtafutao BWANA na ifurahi | na ifurahi mioyo yao wamtafutao BWANA | = 1Ch 16:10 |
| Psa 105:13 | wakienda kutoka | wakitangatanga kutoka | = 1Ch 16:20, same Hebrew (hithallekh) |
| Psa 113:8 | pamoja na waungwana, pamoja na waungwana wa watu wake | pamoja na wakuu, pamoja na wakuu wa watu wake | = 1Sa 2:8, same Hebrew (nedivim) |
| Psa 113:8 | apate kumketisha pamoja na wakuu, pamoja na | ili kumketisha pamoja na wakuu, naam, pamoja na | as 1Sa 2:8; independent wording |
| Psa 118:14 | BWANA ni nguvu zangu na wimbo wangu; | Nguvu zangu na wimbo wangu ni BWANA; | = Exo 15:2, same Hebrew |
| Isa 2:3 | Na watu wa kabila nyingi watakwenda, wakisema | Na makabila mengi ya watu yatakwenda, yakisema | same |
| Isa 2:4 | ya watu wa kabila nyingi | ya makabila mengi ya watu | ammim rabbim; class of kabila; = Mic 4:3 |
| Isa 12:2 | kwa maana BWANA, BWANA ndiye nguvu zangu na wimbo wangu, | kwa maana nguvu zangu na wimbo wangu ni BWANA, BWANA; | = Exo 15:2 |
| Isa 41:18 | bwawa la maji, na nchi kavu kuwa vijito vya maji | ziwa la maji, na nchi kavu kuwa chemchemi za maji | = Psa 107:35, same Hebrew |
| Isa 48:12 | mimi ni wa kwanza, naam, mimi ni wa mwisho | mimi ndimi wa kwanza, naam, mimi ndimi wa mwisho | = Isa 44:6; Rev 1:17 |
| Isa 59:7 | nao hufanya haraka | nayo hufanya haraka | = Pro 1:16; miguu |
| Jer 18:8 | nitaghairi mabaya niliyokusudia | nitaghairi maafa niliyokusudia | same formula |
| Jer 26:3 | nikaghairi mabaya ninayokusudia | nikaghairi maafa ninayokusudia | = Jer 26:13, 19 |
| Jer 31:35 | mawimbi yake yavume | mawimbi yake yangurume | = Isa 51:15, same Hebrew |
| Jer 46:1 | Yeremia juu ya mataifa | Yeremia kuhusu mataifa | = 47:1; 49:34; juu ya for about |
| Jer 48:43 | juu yako, ee ukaaye Moabu | juu yako, ewe ukaaye Moabu | = Isa 24:17, same Hebrew |
| Jer 49:9 | wasingeacha masazo | wasingebakiza masazo | = Oba 1:5, same Hebrew |
| Jer 49:9 | kadiri ya kuwatosha tu | kiasi cha kuwatosha tu | = Oba 1:5, same Hebrew |
| Jer 49:15 | nimekufanya mdogo kati ya mataifa, uliyedharauliwa | nitakufanya kuwa mdogo kati ya mataifa, wa kudharauliwa | = Oba 1:2, same Hebrew verb; ESV future |
| Jer 50:39 | wala haitakaliwa tena milele, wala haitakuwa na watu kizazi hata kizazi | wala haitakaliwa tena kamwe, wala hakuna atakayeishi humo kizazi hata kizazi | = Isa 13:20, same Hebrew |
| Jer 52:1 | naye akatawala | naye alitawala | = 2Ki 24:18, same Hebrew |
| Jer 52:1 | binti Yeremia | binti ya Yeremia | = 2Ki 24:18 |
| Jer 52:3 | hata alipokuwa | mpaka alipokuwa | = 2Ki 24:20, same Hebrew |
| Jer 52:5 | ukazingirwa hadi | ukazingirwa mpaka | = 2Ki 25:2, same Hebrew |
| Jer 52:17 | hadi Babeli | mpaka Babeli | = 2Ki 25:13 |
| Jer 52:21 | na kamba ya dhiraa kumi na mbili iliizunguka | na uzi wa dhiraa kumi na mbili uliizunguka | = 1Ki 7:15, same Hebrew (chut) |
| Ezk 1:23 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 40:34 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 40:37 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 41:15 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 41:26 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 45:7 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 47:7 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 47:12 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Ezk 48:21 | upande huu na upande huu | upande huu na upande ule | two sides are not both 'huu' (as Exo 32:15) |
| Hos 5:10 | nitaimwaga ghadhabu | nitaimimina ghadhabu | same |
| Hos 8:13 | BWANA hazikubali | BWANA hapendezwi nao | = Jer 14:10, same Hebrew |
| Mic 4:1 | na watu wa kabila zote watautiririkia | na makabila ya watu yatautiririkia | ammim, not "all" (that is Isa 2:2); class of kabila |
| Mic 4:3 | kati ya watu wa kabila nyingi | kati ya makabila mengi ya watu | ammim rabbim; class of kabila; = Isa 2:4 |
| Nam 1:3 | wala BWANA hatamhesabu mwenye hatia kuwa hana hatia kamwe | wala BWANA hatamwachilia kamwe mwenye hatia bila adhabu | = Exo 34:7 |
