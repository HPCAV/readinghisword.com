# New Testament review 2: John, Acts, 1-3 John, Revelation (Dec 23, 2026)
Every verse read against ORIG (critical text). Books done: Jhn, Act, 1Jn, 2Jn, 3Jn, Rev, all chapters. Progress: complete.

Faults: serious 0; moderate 10; minor 46 edits. Overlap: 205 verses reworded from the Greek.
The full log of every edit (book, reference, kind, old, new, reason) is tools/rev-2/log.tsv: M moderate, m minor, o overlap. Some verses were edited twice; the last entry stands. The draft as received is in tools/rev-2/<Book>.json.
Not in that log: kuume changed to kulia wherever it stood (Jhn 2, Act 8, Rev 9 places), by the settled rule.

| Book | moderate | minor | overlap edits |
|---|---|---|---|
| Jhn | 5 | 13 | 93 |
| Act | 3 | 18 | 51 |
| 1Jn | 0 | 2 | 15 |
| 2Jn | 0 | 1 | 1 |
| 3Jn | 0 | 0 | 2 |
| Rev | 2 | 12 | 55 |

## Changes of meaning
| Ref | Old | New | Why |
|---|---|---|---|
| Jhn 2:3 | ilipopungua | ilipowaishia | hysterēsantos: the wine ran out, not merely "decreased" |
| Jhn 4:31 | Wakati huo wanafunzi wake walikuwa wakimsihi, wakisema, “Rabi, kula.” | Katika muda huo wanafunzi walikuwa wakimsihi, wakisema, “Rabi, kula chakula.” | "wake" is not in the Greek; also overlap |
| Jhn 4:36 | Mvunaji anapokea ujira wake na kukusanya matunda kwa ajili ya uzima wa milele, ili yeye apandaye na yeye avunaye wafurahi pamoja. | Avunaye hupokea ujira na kukusanya matunda kwa ajili ya uzima wa milele, ili mpandaji na mvunaji wafurahi pamoja. | "wake" added; also overlap |
| Jhn 18:13 | Wakampeleka kwanza kwa Anasi, kwa maana alikuwa mkwewe Kayafa, aliyekuwa kuhani mkuu mwaka ule. | Kwanza wakampeleka kwa Anasi, maana huyo alikuwa baba mkwe wa Kayafa, kuhani mkuu wa mwaka ule. | pentheros: "mkwewe Kayafa" left the relation unclear; also overlap |
| Jhn 20:23 | na wowote mtakaowafungia dhambi zao, zimefungwa | na wowote mtakaowashikilia dhambi zao, zimeshikiliwa | krateō is hold/retain, not bind (deō, Mat 16:19) |
| Act 2:29 | juu ya baba wa taifa Daudi | juu ya babu mkuu Daudi | patriarchēs; "Baba wa Taifa" is a fixed title of J. Nyerere; babu mkuu matches Heb 7:4 |
| Act 7:42 | akawatia mikononi mwa ibada ya jeshi la mbinguni | akawaacha walitumikie jeshi la mbinguni | latreuein is a verb; the old wording was unidiomatic (paredōken as Rom 1:24) |
| Rev 12:11 | Nao wamemshinda kwa damu ya Mwana-Kondoo, na kwa neno la ushuhuda wao; wala hawakuupenda uhai wao, hata mauti. | Wamemshinda kwa sababu ya damu ya Mwana-Kondoo, na kwa sababu ya neno la ushuhuda wao; wala hawakuupenda uhai wao hata kufikia kufa. | dia + accusative: "because of", not "by means of"; also overlap |
| Rev 19:8 | kitani safi, ing'aayo, iliyo nyeupe | kitani safi, ing'aayo na iliyotakata | katharon is "pure, clean", not "white" |
| Act 13:48 | waliokuwa wameamriwa uzima wa milele | waliokuwa wamewekwa kwa ajili ya uzima wa milele | tetagmenoi eis: "appointed for"; "wameamriwa uzima" reads "commanded life" |

## Minor faults: the kinds found
- Noun class: *hema* "tent" is class 5 (hema la ..., as in the glossary's Hema la Kukutania): Act 7:43-45; 15:16; Rev 15:5. *mataifa* "nations" (lower case) takes ya-: Act 15:17; Rev 11:2, 18; 14:8; 18:3, 23; 21:24. Capital *Mataifa* (Gentiles as people) keeps wa-. Also mana, mkate, tanga (Jhn 6:31, 58; Act 27:17).
- Terms: *utauwa, mtauwa* became uchaji wa Mungu, mwenye uchaji (Act 3:12; 10:2, 7), as section C. *dynamis* in the hymns of Rev was now uweza, now nguvu: nguvu throughout, uwezo for ischys and kratos (Rev 7:12; 11:17; 19:1). *krabattos* mkeka (Act 9:33). *paideuo* adibisha (Rev 3:19).
- Small additions, tense, word order: see the log.

## For the final pass to unify
1. *hema*: Hebrews (chapters 8, 9, 11) still has class 9 (hema ya, hema iitwayo). Class 5 is suggested.
2. "always": sikuzote in John, Acts and most epistles; siku zote in places in Mat, Mrk, Luk, Rom. One spelling is needed.
3. Mat 13:14-15 and Act 28:26-27 agree. Rom 10:13 and Act 2:21 agree. Psa 2:7 and Psa 110:1 agree with Hebrews.
4. *patriarches*: babu mkuu (Act 2:29, with Heb 7:4), but "baba wa makabila" in Act 7:8.
5. Verses left empty because the source has no BSB line: Jhn 5:4; Act 8:37; 15:34; 24:7; 28:29; 3Jn 15; Rev 12:18. The words of the last two stand in the verse before.

## Doubts
- Jhn 20:23 *krateo*: "mtakaowashikilia dhambi zao, zimeshikiliwa" is literal (retain); a native reader should judge it.
- Act 13:48 *tetagmenoi*: "wamewekwa kwa ajili ya uzima wa milele" (appointed for).
- Rev 19:8, 14 *byssinos katharos*: "kitani safi ... iliyotakata", since "kitani safi" already means fine linen.
- Jhn 1:12 and Rev 22:14 have *haki* for "the right to"; the glossary reserves haki for righteousness, but no other word is as clear.
- Overlap: measured again with tools/overlap.py's method (output kept in tools/rev-2/overlap-after.tsv; the shared _overlap.tsv is unchanged). What remains is mostly short formulas, name lists and lines with one natural wording (Rev 22:13; 21:20; Jhn 20:28; 16:16; 12:38).
