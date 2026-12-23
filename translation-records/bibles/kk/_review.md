# Review of the Kazakh New Testament draft (2026-12-21)

Reviewer: a second AI pass, not the drafter. No native Kazakh reader has checked this text yet.

## What was read
- All 27 books, every chapter, in this order: Ephesians to Revelation, John, Romans, 1-2 Corinthians, Galatians, Matthew, Mark, Luke, Acts.
- "Greek" in the table: each verse was read with the Greek beside it.
- (First review only; see the second pass at the end.) "Kazakh" in the table (Matthew, Mark, Luke, Acts): the Kazakh was read straight through and the original was looked up only for doubtful verses. This is a lighter check, so small omissions there could have been missed.
- To test that, five of those chapters were then reread with the Greek beside them (Matthew 12, Mark 9, Luke 12, Acts 13 and 27; about 250 verses). One more error turned up (Acts 13:36), or about 0.4 per 100 verses.

## Result
- 7941 verses with text. 387 corrections, or 4.9 per 100 verses.
- 107 were errors in the verse itself (sense, wrong word, addition, omission, grammar), or 1.3 per 100 verses.
- 280 were consistency changes: one term for one Greek word, matching parallels, names, capitals. The old wording was usually defensible on its own.
- Separate from both counts: 3110 capitalized pronouns for God and Christ were lower-cased by script, as in the ESV.
- By type: term 234, grammar 30, word 29, sense 25, parallel 23, addition 18, name 13, punct 10, omission 2, number 1, person/mood 1, tense 1.
- `tools/check.py` passes for all 27 books.

## Counts by book and chapter
"Errors" is part of "Fixes". The last column gives chapter:fixes; chapters not listed had none.

| Book | Ch. | Read with | Verses | Fixes | Errors | Fixes/100 | Errors/100 | Pronouns | Fixes by chapter |
|---|---|---|---|---|---|---|---|---|---|
| Eph | 1-6 | Greek | 155 | 6 | 4 | 3.9 | 2.6 | 52 | 2:2, 4:3, 6:1 |
| Php | 1-4 | Greek | 104 | 2 | 1 | 1.9 | 1.0 | 14 | 3:2 |
| Col | 1-4 | Greek | 95 | 6 | 4 | 6.3 | 4.2 | 28 | 1:4, 2:1, 4:1 |
| 1Th | 1-5 | Greek | 89 | 2 | 2 | 2.2 | 2.2 | 13 | 4:1, 5:1 |
| 2Th | 1-3 | Greek | 47 | 2 | 1 | 4.3 | 2.1 | 11 | 2:1, 3:1 |
| 1Ti | 1-6 | Greek | 113 | 6 | 1 | 5.3 | 0.9 | 9 | 1:4, 4:1, 6:1 |
| 2Ti | 1-4 | Greek | 83 | 3 | 3 | 3.6 | 3.6 | 15 | 1:1, 4:2 |
| Tit | 1-3 | Greek | 46 | 1 | 1 | 2.2 | 2.2 | 8 | 2:1 |
| Phm | 1-1 | Greek | 25 | 0 | 0 | 0.0 | 0.0 | 0 | none |
| Heb | 1-13 | Greek | 303 | 9 | 2 | 3.0 | 0.7 | 147 | 3:2, 4:1, 7:2, 10:2, 12:1, 13:1 |
| Jas | 1-5 | Greek | 108 | 6 | 1 | 5.6 | 0.9 | 8 | 2:3, 4:2, 5:1 |
| 1Pe | 1-5 | Greek | 105 | 4 | 2 | 3.8 | 1.9 | 26 | 1:1, 4:2, 5:1 |
| 2Pe | 1-3 | Greek | 61 | 3 | 1 | 4.9 | 1.6 | 11 | 1:1, 2:2 |
| 1Jn | 1-5 | Greek | 105 | 5 | 0 | 4.8 | 0.0 | 61 | 2:2, 3:1, 5:2 |
| 2Jn | 1-1 | Greek | 13 | 0 | 0 | 0.0 | 0.0 | 1 | none |
| 3Jn | 1-1 | Greek | 14 | 0 | 0 | 0.0 | 0.0 | 1 | none |
| Jud | 1-1 | Greek | 25 | 2 | 1 | 8.0 | 4.0 | 4 | 1:2 |
| Rev | 1-22 | Greek | 404 | 7 | 4 | 1.7 | 1.0 | 121 | 2:3, 3:1, 6:1, 12:1, 19:1 |
| Jhn | 1-21 | Greek | 878 | 40 | 9 | 4.6 | 1.0 | 945 | 1:2, 2:3, 3:5, 5:2, 6:2, 7:1, 8:5, 9:1, 10:1, 11:1, 12:2, 13:1, 14:1, 15:2, 17:6, 18:4, 19:1 |
| Rom | 1-16 | Greek | 432 | 36 | 10 | 8.3 | 2.3 | 84 | 1:5, 2:3, 3:1, 4:1, 5:2, 6:6, 7:3, 8:2, 9:2, 10:2, 11:2, 12:1, 13:2, 15:2, 16:2 |
| Mat | 1-28 | Kazakh | 1068 | 72 | 13 | 6.7 | 1.2 | 483 | 1:1, 2:4, 5:8, 6:1, 7:1, 8:3, 9:2, 10:5, 11:3, 12:2, 13:5, 14:4, 15:1, 16:3, 17:2, 18:4, 19:3, 21:4, 23:1, 24:2, 25:6, 26:3, 27:3, 28:1 |
| Mrk | 1-16 | Kazakh | 673 | 33 | 6 | 4.9 | 0.9 | 352 | 1:2, 3:2, 4:4, 5:1, 6:4, 7:1, 8:2, 9:4, 10:2, 11:2, 12:1, 13:2, 14:3, 15:2, 16:1 |
| Luk | 1-24 | Kazakh | 1149 | 47 | 6 | 4.1 | 0.5 | 490 | 1:3, 2:5, 3:1, 4:4, 8:4, 9:5, 10:1, 11:3, 12:2, 13:2, 17:2, 19:1, 20:2, 21:5, 22:1, 23:3, 24:3 |
| Act | 1-28 | Kazakh | 1003 | 52 | 11 | 5.2 | 1.1 | 154 | 1:2, 2:4, 3:2, 4:2, 5:4, 6:2, 7:4, 8:1, 9:3, 10:5, 13:4, 15:3, 18:1, 19:5, 21:2, 22:3, 24:1, 26:3, 27:1 |
| 1Co | 1-16 | Greek | 437 | 32 | 19 | 7.3 | 4.3 | 38 | 1:4, 6:2, 8:1, 9:2, 10:1, 11:1, 12:1, 13:1, 14:13, 15:3, 16:3 |
| 2Co | 1-13 | Greek | 257 | 6 | 4 | 2.3 | 1.6 | 26 | 7:1, 12:3, 13:2 |
| Gal | 1-6 | Greek | 149 | 5 | 1 | 3.4 | 0.7 | 8 | 2:1, 3:2, 4:1, 5:1 |
| **NT** | all | | 7941 | 387 | 107 | 4.9 | 1.3 | 3110 | |

## Examples of errors
- Rom 6:2, 6:10-11, 7:4: "died for sin / for the Law" is now "died to".
- Rom 8:10: "your spirits are alive" is now "the Spirit is life".
- Rom 8:17: the condition "if indeed we suffer with him" had been lost.
- Eph 4:21: "if indeed you heard" had become "because you heard".
- 1Co 12:30 and ch. 14, Act 10:46, 19:6: "other" tongues, where the Greek has only "tongues" (kept in Act 2:4).
- Mrk 3:21: the word used meant "fainted"; now "out of his mind".
- Act 19:3: the question could be read "why were you baptized?"; now "with what baptism?".
- Act 4:2: "in the example of Jesus" was an interpretation; now "through Jesus".
- Mat 7:23: "I never knew (a fact)" is now "I never knew (a person)".
- Jas 2:1: "our Lord" was missing.
- Rev 19:6: past tense "reigned" is now "reigns".

## Terms made uniform
- the evil one Зұлым; adultery зинақорлық; rebuke тыю; persecute қудалау; prison түрме; obey бойсұну; sinner күнәкар; witness куә; shepherd бақташы; yoke мойынтұрық; from the dead өлгендерден; the foundation of the world дүниенің негізі; God's or Christ's name есім; Canaan Қанан (as in Genesis).

## Still open
1. Genesis still capitalizes pronouns for God. The New Testament no longer does, so the Old Testament needs the same change.
2. A native reader should judge these choices first: тыю for "rebuke", жасақ for "cohort", Зұлым for "the evil one", парызшылдар for "Pharisees", and "Мен — сомын" for "I am he".
3. Done: Matthew, Mark, Luke and Acts have now been read against the Greek; see the second pass below.

## Second pass: Matthew, Mark, Luke and Acts against the Greek (2026-12-21)
A further AI pass, with no native reader involved. Every verse of the 91 chapters not yet compared was read with the Greek beside it (the other five were done in the first review). The Greek was also compared by script across the four books, to find verses where the Greek agrees and the Kazakh does not.

- 3640 verses with text, 53 corrections, or 1.5 per 100 verses.
- 32 were errors in the verse itself, or 0.9 per 100 verses; 21 were consistency changes (term, parallel).
- By type: term 17, grammar 13, sense 10, word 5, parallel 4, omission 3, addition 1.
- `tools/check.py` passes for all four books.

"Errors" is part of "Fixes". The last column gives chapter:fixes; chapters not listed had none. Mat 12:27 was changed only to agree with Luk 11:19.

| Book | Ch. read | Verses | Fixes | Errors | Fixes/100 | Errors/100 | Fixes by chapter |
|---|---|---|---|---|---|---|---|
| Mat | 27 | 1018 | 17 | 12 | 1.7 | 1.2 | 1:2, 2:1, 3:2, 5:1, 7:1, 9:1, 10:1, 11:1, 12:1, 13:2, 21:1, 22:1, 24:1, 27:1 |
| Mrk | 15 | 625 | 7 | 6 | 1.1 | 1.0 | 1:1, 4:1, 7:1, 10:1, 12:2, 15:1 |
| Luk | 23 | 1090 | 9 | 7 | 0.8 | 0.6 | 3:1, 7:1, 8:1, 9:1, 11:1, 13:1, 20:2, 23:1 |
| Act | 26 | 907 | 20 | 7 | 2.2 | 0.8 | 3:1, 7:2, 8:1, 9:2, 14:1, 17:2, 19:4, 21:1, 22:2, 23:1, 26:1, 28:2 |
| **All** | 91 | 3640 | 53 | 32 | 1.5 | 0.9 | |

### Examples
- Act 23:3: "whitewashed wall" used ақталған, the word for "justified"; now әктелген.
- Mrk 10:21: "loved him" (сүйіп) could be read "kissed him"; now жақсы көріп.
- Mrk 4:12, Luk 8:10: "so that they may not see" had become "therefore" or "thus"; the purpose is restored.
- Mat 27:3: Judas saw that Jesus was condemned; the word could mean only "accused".
- Mat 3:10, Luk 3:9: "already" was missing. Mat 24:31: "loud" trumpet was missing.
- Act 14:28, 17:4, 17:12: "not a little / not a few" had become "some".
- Mat 7:16: thistles were tumbleweed (қаңбақ); now ошаған, as in Genesis and Hebrews.
- Mat 10:35: "a man" against his father had become "a son".
- Luk 13:24: "strive" and "seek" used the same verb.
- Mrk 15:44: Pilate wondered that he was already dead, not that he died so quickly.
- Act 8:27: queen (патшайым), not princess (ханшайым).
- Grammar: ешкімнің ... батылы бармады (Mat 22:46, Mrk 12:34, Luk 20:40); диқандарға жалға беріп (the vineyard parable, three books).
- Terms: төреші for a human judge, жаман рух for "evil spirit" in Acts as in Luke, нәпсіқұмарлық for aselgeia, Ием in address.

### Questions for a native reader
1. емдеу renders therapeuō ("heal") in most healing stories. Does it read as "healed", or only "treated"? If only "treated", сауықтыру should replace it throughout.
2. "Мен туралы сүріну" (stumble because of me: Mat 11:6, 26:31, Luk 7:23) and "оған сүрінді" (Mat 13:57, Mrk 6:3): are they clear?
3. сәлем "Қуаныңдар!" (Mat 28:9) but "Сәлем" (Mat 26:49, 27:29) for the same Greek greeting: is the difference right?
4. "Оған сендерге қандай алғыс?" (Luk 6:32-34) for "what credit is that to you": is it natural?
5. Act 23:16: апасының ұлы makes Paul's sister the older one; the Greek does not say.
6. "Tribe" is ру in the New Testament but тайпа in the Genesis glossary. One of them should be used in both Testaments.
