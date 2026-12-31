# Translation methodology: the permanent record

Started Dec 23, 2026, at Dick's request: "Make sure good records of the translation methodology are kept in the permanent project files." This is the reference for how every AI translation on ReadingHisWord.com was made. Update it whenever a method, rule or decision changes. Dates are 2026.

**Related records:** claude/liberty-versions-plan.md (the next ten Bibles) · the glossaries, review logs and reader questions, in liberty-versions-archive-dec23.zip (Part 3) · claude/central-asian-bibles.md (status) · public statement: https://readinghisword.com/translations/ (build/translations-note.json).

---

# Part 1. The Liberty Version Bibles

## 1.1 What exists
| Bible | Id | Finished | Verses | License |
|---|---|---|---|---|
| RHW Uzbek Liberty Version | UZLV | Dec 22 | 31,102 | CC0 |
| RHW Kazakh Liberty Version | KKLV | Dec 22 | 31,102 | CC0 |
| RHW Kyrgyz Liberty Version | KYLV | Dec 22 | 31,102 | CC0 |
| RHW Tajik Liberty Version | TGLV | Dec 22 | 31,102 | CC0 |
| RHW Turkmen Liberty Version | TKLV | Dec 22 | 31,102 | CC0 |
| RHW Swahili Liberty Version | SWLV | Dec 24 | 31,102 | CC0 |
| RHW Amharic Liberty Version | AMLV | Dec 24 | 31,102 | CC0 |

Drafting began about 7:45 p.m. on Dec 21 and the last final pass ended about 7:15 a.m. on Dec 22, with the five running side by side. No native speaker has read any of them. Drafting, reviewing and checking were all done by AI (Claude).

## 1.2 Dick's rulings
- **Why:** "There has to be a free bible in every language." (Dec 21)
- **Name:** "RHW <Language> Liberty Version". (Dec 21)
- **Philosophy:** "The bibles should be translated to emulate ESV decisionmaking." (Dec 21)
- **License:** CC0, no exceptions.
- **Publication:** "Publish all translated works. A general note on AI translated versions should state the general principles followed in preparing the translation and that it is in the public domain." (Dec 22)
- No translator's notes in the text, and no "not reviewed by a fluent reader" notices on the site. The general note says plainly that AI did both the drafting and the checking.
- No reader gets a Bible by default that isn't in their language. (Dec 23)
- **Terms, including the divine name:** "Use prevailing conventions in local Baptist congregations." (Dec 23)
- **Capitals for God:** "Follow local language conventions for reverential capitalization. We do not have a dogmatic position on this." (Dec 23) This replaces the earlier lower-case rule. Clarified the same evening: "I like reverential capitalization, but only where it is reasonably common in that language." The test is what published Christian texts in the language do. Swahili: lower case (the open Swahili Bible capitalizes a pronoun for God mid-sentence 24 times against about 19,000 in lower case).
- **Swahili key terms:** approved, with *mwangalizi* for "overseer". (Dec 23)
- **Passages in the KJV but not in the critical text:** "All those passages that are in the KJV but not in the critical text should be included but with a footnote. This is the rule for all translations across the site." (Dec 24) This replaces the earlier rule that left 16 verses blank. **Narrowed the same day:** "I don't care about missing words, but rather missing verses or passages" (2:49 p.m. Central); "We don't need a footnote for every little word, only for whole verses or passages" (4:21 p.m.); "remove footnotes on single words unless they are of major doctrinal significance, which should be close to none ... too many notes are too distracting" (6:30 p.m.). The settled list is 119 notes: 16 whole verses, 100 verses lacking a clause or full phrase, 3 long passages. 34 to 35 shorter notes were removed from each of the first six Bibles; the words stay in the text.

## 1.3 Sources
Each chapter file (source/<Book>/<ch>.txt) gives four things for every verse:
1. **ORIG:** the Hebrew, Aramaic or Greek words in order, each with an English gloss and Strong's number. This is what is translated.
2. **BSB** (Berean Standard Bible, public domain): guide to meaning, and it decides the New Testament text.
3. **KJV** (public domain): traditional readings and verse numbering.
4. **SYN** (Russian Synodal, public domain): only to see which religious terms readers in the region know. *Central Asia only; other languages need a different regional source.*

**Never used:** any copyrighted or CC BY-SA Bible in the target language, and the ESV's wording. The ESV's *decisions* are imitated; its text was not in the kit.

## 1.4 Translation rules
1. **Fresh.** Never reproduce or adapt an existing Bible in the language, even from memory.
2. **Essentially literal.** As word-for-word as natural grammar allows. Keep the original's order of ideas, images, idioms that make sense, and repetitions. Where the original's gloss and the BSB differ, lean to the more literal unless it would be unclear.
3. **Concordant.** One key Hebrew or Greek term, one word in the language, wherever the sense allows, as recorded in the glossary.
4. **Theological words kept:** justification, propitiation, sanctification, grace, covenant, "flesh", "seed/offspring", "fear of the LORD".
5. **Divine name:** YHWH has one fixed rendering, distinct from Adonai ("Lord") in the Old Testament.
6. **Generic masculines** ("brothers") stay where the original has them, as in the ESV.
7. **Text:** the modern critical text, as in the BSB, **plus every passage that is in the KJV but not in that text, each with a footnote** (Dick, Dec 24). See 1.10. KJV numbering.
8. **KJV versification** throughout.
9. **Nothing added:** no brackets, headings or alternatives, and no notes except the footnotes in 1.10, which are kept in a separate file. No line breaks inside a verse.
10. **Register:** natural, modern, dignified, fit to be read aloud, with terms friendly to evangelical Baptists.
11. **Names:** one spelling each, recorded in the glossary.
12. **No machine-translation service.**

## 1.5 Steps
| Step | What was done | Brief |
|---|---|---|
| 1. Kit | biblekit/make_bible.py <lang> builds sources, README and checker | README.md in each kit |
| 2. New Testament draft | One translator, Matthew to Revelation, setting the glossary as it went | README.md |
| 3. New Testament review | A second agent read it against the Greek and logged each change | _review.md |
| 4. Old Testament draft | Three translators: A Genesis–Esther, B Job–Song of Songs, C Isaiah–Malachi. Each first read the glossary, the finished New Testament and sample chapters. | BIBLE-SPLIT.md |
| 5. Old Testament review | Every verse read against the Hebrew or Aramaic data. The reviewer was told to assume the draft had errors. | OT-REVIEW.md |
| 6. Final pass | Differences between sections settled; names unified by Strong's number; parallel passages and New Testament quotations set side by side; numbers, very short or long verses, spelling and quotation marks checked by script | BIBLE-FINAL.md |
| 7. Blind check | 400 verses drawn at random (seed 20261222: 200 law and history, 100 poetry and prophets, 100 New Testament), judged strictly, with every fault fixed and its repeats searched for | BIBLE-FINAL.md |
| 8. Reader questions | 40–60 doubtful words or verses listed for a native Christian reader | _reader-questions.md |
| 9. Publishing | Compact files in study/<lang>lv/, app.js entries, data/sizes.json, the general note | claude/central-asian-bibles.md |

**Parallels compared:** 2 Kings 18–20 = Isaiah 36–39; 2 Kings 24–25 = Jeremiah 52; 2 Samuel 22 = Psalm 18; 1 Chronicles 16 = Psalms 96, 105, 106; Psalm 14 = 53; 40 = 70; 57 and 60 = 108; 115 = 135; Isaiah 2 = Micah 4.

**Automatic checker (tools/check.py):** missing or empty verses, English left in, brackets or notes, text identical to the Russian, wrong script.

## 1.6 Measured quality
Faults found in the 400-verse blind check, before they were fixed:

| | Serious | Moderate | Minor | Total | Rate |
|---|---|---|---|---|---|
| Kazakh | 0 | 6 | 3 | 9 | 2.3% |
| Kyrgyz | 0 | 5 | 4 | 9 | 2.3% |
| Turkmen | 0 | 2 | 6 | 8 | 2.0% |
| Tajik | 0 | 2 (meaning), 2 (term) | 3 | 7 | 1.8% |
| Uzbek | not separated: 2 touched meaning, 7 lesser | | | 9 | 2.3% |

**What this means:** about 2% of 31,104 verses is roughly 600 verses per Bible that probably had some fault when the sample was drawn, nearly all of them small. Fixing the repeats removed some, but we don't know how many remain.

**Uzbek after proofreading (Dec 24):** 1,364 corrections in 1,281 verses, then a blind check of 1,000 new verses (seed 20261224): 0 serious, 7 moderate (0.7%), 38 minor. The judges were stricter than on Dec 22, so the totals can't be compared. Method, decisions and usage: claude/handoff-liberty-proofreading.md.

**Swahili (Dec 24):** New Testament, 400 verses: 0 serious, 7 moderate (1.75%), 30 minor. Old Testament, 1,000 verses: 0 serious, 22 moderate (2.2%), 49 minor, then mended and not measured again. Both miss the 0.5% mark; Dick approved publishing.

**Limits, stated by the checkers themselves:**
- The judge was the same kind of AI as the translator, so unnatural wording is probably undercounted.
- The check used the word-by-word English glosses. It did not reread the Hebrew and Greek independently.
- A verse read alone does not show inconsistency between books, which was the commoner fault.

## 1.7 Choices that differ among the five
| Question | uz | kk | ky | tg | tk |
|---|---|---|---|---|---|
| God | Xudo | Құдай | Кудай | Худо | Hudaý |
| YHWH | Egamiz | Жаратқан Ие | ТЕҢИР (capitals) | Парвардигор | Reb |
| Adonai | Rabbiy | Ие | Теңир | Худованд | Hojaýyn |
| Lord (Christ) | Rabbiy | Ие | Теңир | Худованд | Reb |
| Baptize | suvga choʻmdirmoq (immerse) | шомылдыру (immerse) | чөмүлдүрүү (immerse) | таъмид додан | suwa çümdürmek (immerse) |
| Church | jamoat | қауым | Жыйын | ҷамоат | ýygnak |
| Pronouns for God | **capitals** | **capitals** | **capitals** | **capitals** (since Dec 25) | **capitals** |

The first instructions called for lower case, as in the ESV. Dick's ruling of Dec 23 is to follow each language's convention. The published Bibles in all five languages capitalize, so Uzbek (about 4,800 verses), Kazakh (5,519) and Kyrgyz (5,985) were changed that day; Turkmen already had capitals. **Correction (Dec 23, about 8:15 p.m. Central):** this record had said Tajik had them too. The live Tajik text does not (John 3:16 "худро", "ба ӯ"); its glossary was switched to lower case during the New Testament review. Tajik is to be changed during the proofreading (claude/handoff-liberty-proofreading.md). How it was done: a script numbered every pronoun, readers (six for each of Kazakh and Kyrgyz) judged which ones refer to God, and a second script changed letter case only and proved that nothing else changed. The rules are in the capitals brief: pronouns for Father, Son and Spirit, and the messianic Psalms 2 and 45 and Isaiah 61, take capitals; Deuteronomy 18 (the prophet), Numbers 24:17, 2 Samuel 7:14 and Psalms 22 and 72 do not; words spoken by people who did not believe in Christ still take capitals. Bible quotations in the outlines and Matthew Henry followed by script, and the rest of that text was judged the same way (about 6,450 capitals: uz 2,164, kk 2,038, ky 2,248), finished about 9:10 p.m. A second reading covered 2,825 verses the script had skipped because the English had no pronoun to go by (Hebrews 2:10); 232 of them needed capitals. **Lesson:** never let the English decide which verses are read; also search for joined forms (Uzbek sendadir, udir; Kazakh оныкі; Kyrgyz анданмын).

## 1.8 Lessons for next time
1. Names and terms drifted between the three Old Testament sections. Settle the name list and key terms **before** the split.
2. Common words that sound like names, or like something improper, caused errors (Kyrgyz арамдык, "Aramean" and "uncleanness"). Screen the glossary for them.
3. Rare Hebrew words were the main source of real mistakes ("lattice" for "honeycomb", Song 5:1).
4. Quotation marks need one written convention from the first day.
5. When a fault is found, search the whole Bible for it.
6. The five were not compared with the copyrighted Bibles in their languages. The next ones should be, where a text can lawfully be consulted, to prove independence.
7. We did not record the usage each Bible took. Record it from now on.

## 1.9 Correcting a verse
Edit agents/bible-<lang>/out/<lang>/<Book>.json, rebuild the compact file in <lang>lv/, update data/sizes.json, upload with real file dates, and note the change in the language's glossary.

## 1.10 Passages in the KJV but not in the critical text (Dec 24)
- **The list:** 141 entries (kjv-passages/items.json in translation-records/): the 16 whole verses, 122 verses with extra words, and three passages that were already in the text but had no note (Mark 16:9–20, John 7:53–8:11, Luke 22:43–44). It was made by comparing the Greek behind the KJV (Scrivener's text) with Tischendorf by script, then choosing by hand with the BSB beside it.
- **What counts:** words that add something a reader would notice, usually three Greek words or more, and the well-known shorter ones (Matthew 5:22, Mark 9:29). Single-word variants, names supplied for "he", and changes of wording or order were left out. Known omissions from the list: Matthew 27:24 "just", Luke 4:5 "the devil", Luke 8:45 "and they that were with him", John 8:9 "even unto the last", Revelation 5:14 "four and twenty", Revelation 21:24 "and honour".
- **The note:** "Some early manuscripts do not have…" or "Most Greek manuscripts do not have…". The second is used for 26 entries whose words are also missing from the Robinson–Pierpont Byzantine text (Acts 8:37, 1 John 5:7–8, for example). It names the words.
- **Method:** one translator per language, from the Greek, following that Bible's glossary; a script (check.py) proved that the rest of each verse was unchanged or the reason was given. Each was reread once by its own translator. **No second reviewer or blind check has read these verses.**
- **Where it lives:** the text in <lang>lv/<Book>.json; the notes in <lang>lv/notes.json ({book: {"17:21": note}}). app.js shows the note under the verse, refpop.js in the pop-ups, and pwa.js saves it for offline reading.
- **Other people's Bibles** on the site were not changed. Their text belongs to their translators, and altering it would misstate what they published.

---

# Part 2. The other translations

**Rules shared by all:** complete, nothing shortened or softened; the original on the site stays the authority; Scripture quoted from a published Bible in the language, unless the author's point depends on words that Bible lacks; no translator's notes; every reference checked.

## 2.1 Sunday School outlines
- **Source:** the live English outlines from Drive, 350 per language.
- **Method:** a kit per language (mkoutl.py) with the English, the Bible text for quotations and a style file; one agent per batch; assemble.py joins and checks; outlqa.py finds wording variants; livecmp.py compares the kit's English with the live site, because the outlines change.
- **Special rules:** eight song lines in the 2025-09-28 John 21 outline stay in English. The 2025-11-11 note carries no street address and no wife's name. Corrected misspellings and references go into every translation.
- **Order:** one language at a time (Dick, Dec 23).

## 2.2 Matthew Henry's commentary
- **Source:** the repaired English text (missing and cut-off sections restored from CCEL and the 1828 printing).
- **Method:** a kit per language and book, a style file, chapter agents, then a script check that all paragraphs, references and Latin lines are there. Briefs: MH-BRIEF.md, MH-BRIEF-MATTHEW.md, MH-BRIEF-BOOK.md.
- **Rule:** published uncut, harsh remarks included (Dick, Dec 22). The same goes for Gavazzi's sermon.

## 2.3 Word glosses for the interlinear
- **Source:** every distinct pair of Strong's number and English gloss: 100,353 pairs, covering all 1,189 chapters. About 96,400 are translated, and duplicates share a result.
- **Method:** one agent settles the grammar terms, a style file and the 2,000 commonest pairs. Twelve agents then do the rest, grouped by lemma so one word gets one rendering. tools/w.py checks each batch; glqa.py flags wrong negatives, singular or plural "you", missing question marks and over-long glosses; the flagged rows are read.
- **"You":** tags from the Hebrew and Greek parsing say whether "you" is one person or several. Where a pair occurs both ways, the commoner wins, so a few places will show the other.
- **Not** is glossed on its own word, so the verb beside it stays positive.
- **Central Asian set (Dec 23):** uz, kk, ky, tg, tk. No native speaker has checked them.

## 2.4 Sermons
A complete translation from the public-domain English (Spurgeon and others) with the same rules. Native-language sermons are transcriptions, not translations: see claude/native-sermons-plan.md.

---

# Part 3. Where the working files are
- **Kits, drafts, reviews and scripts:** Claude's workspace (/home/claude/agents, /home/claude/biblekit). **That workspace is temporary.** The archive "liberty-versions-archive-dec23.zip", sent to Dick on Dec 23, holds the briefs, scripts, glossaries, review logs, reader questions and the full text of all five Bibles. Keep a copy in Drive.
- **Published text:** the live site, study/<lang>lv/.
- **Permanent copy:** translation-records/ in the public GitHub repository HPCAV/readinghisword.com (added Dec 23 with Dick's approval): briefs, scripts, glossaries, review logs, reader questions and gloss style files. Add each new Bible's records there.

# Change log
- Dec 23: record created from the kits, briefs and review logs. Later the same day: rulings on local terms and capitals; records added to the repository.
- Dec 24: Uzbek proofread, corrected and uploaded. Uzbek terms changed: Hebrew pesha is now "isyon" (rebellion), not "xato", except in 9 verses about offenses between people; emet beside hesed is "sodiqlik"; "all flesh" is "butun insoniyat" or "barcha jonzot"; "zot" takes a capital for God.
- Dec 24, afternoon: whole Swahili Bible published; KJV passages and footnotes added to all six Liberty Versions.
- Dec 24, evening: whole RHW Amharic Liberty Version published; short footnotes removed.

## Amharic (AMLV), December 24
Same method as Swahili, with three changes: key terms and five trial chapters approved by Dick first; a test after every chapter that the wording is not too close to the older Amharic Bible (translators never opened it); and a **listener reading**: a reader who sees only the Amharic, every verse, marking whatever is unclear, wrong or contradictory, before anything is checked against the source.

| Check | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| New Testament, blind sample | 500 | 0 | 6 | 27 |
| New Testament, listener reading | all | 12 | 24 | 17 |
| Old Testament, listener reading | all | 28 | 147 | 139 |
| Old Testament, final blind sample | 1,000 | 0 | 16 (1.6%) | 74 |

- **Lesson:** the sample found no serious fault in the New Testament, but the listener reading of every verse then found 12. A sample measures the rate; it does not clear a Bible. Every new Bible should get a listener reading before its final sample. Swahili had its own the same evening (below).
- The 0.5% target for moderate faults was missed (1.6%). Everything found was fixed, with repeats elsewhere, except a few small points left on purpose.
- About 0.4% of verses are nearly identical to the older Amharic Bible (four words in five the same, in order); median likeness 0.40.
- No Amharic speaker has read it. 60 questions for one: translation-records/bibles/am/_reader-questions.md. The word for "oak" (በሉጥ) needs confirming.
- Records: translation-records/bibles/am/ and briefs/am/.

## Swahili (SWLV): listener reading, December 24, evening
Dick approved it at 7:32 p.m. Central. Twelve listeners read every verse in Swahili only, then checked their suspicions against the Hebrew and Greek; a second listener repeated Jeremiah and Ezekiel. Three agents then judged every change, searched the whole Bible for "na" ("from" heard as "and") and for the other repeats.

| Check | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| Listener reading | all | 63 | 192 | 128 |
| Second reading, Jeremiah and Ezekiel | 2,637 | 3 | 19 | 12 |
| Final test: 63 random whole chapters (seed 20261228), heard blind, then compared | 1,612 | 5 (0.3%) | 28 (1.7%) | 20 (1.2%) |

- 668 verses changed in all; live since late evening, Dec 24.
- **Earlier blind checks of 1,400 single verses found no serious fault.** Single verses hide the commonest one: a "he" that falls on the wrong person. Test whole chapters from now on.
- **One listener is not enough.** The second one in Jeremiah and Ezekiel found more than the first. The final test implies that very roughly 100 serious faults may remain in the whole Bible (anywhere from about 30 to 220).
- **Added names:** only where a hearer would take the wrong person; not at chapter openings where the Greek and the ESV have "he".
- Commonest kinds, to search for in every language: unnamed subject; swapped subject and object; "from" heard as "and/with"; words with two senses (pepo wind/demon; kumwangukia strike/fall at the feet; msiiche fear/abandon; mtupu empty/naked; chungu heap/pot).
- Usage: about 6.9 million tokens (estimate had been 3 to 4 million).
- Records: LISTENER.md, LISTEN-FINAL.md, LISTEN-TEST.md and the logs, in translation-records/.

### Second reading (approved by Dick at 8:39 p.m. Central)
Eleven new readers, with the books split differently; a twelfth reread Romans, Galatians and Ephesians and compared every verse. Smaller batches, doubts written down before printing more, and one question for every pronoun: whom would a hearer take it to mean? One judge then checked every change and searched the whole Bible for repeats.

| Check | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| Second reading (all but Jeremiah and Ezekiel, already read twice) | about 28,500 | 43 | 115 | 16 |
| Judge's search for repeats | whole Bible | 7 | 42 | 17 |
| Second test: 65 new random chapters (seed 20261229) | 1,636 | 2 (0.12%) | 22 (1.3%) | 21 (1.3%) |

- 296 verses changed; 953 since the first reading began.
- Serious faults in the tests: 5 in 1,612, then 2 in 1,636. That suggests roughly 40 left in the whole Bible, anywhere from 5 to 140. The samples are too small to prove the drop, but the readings point the same way.
- **A correction can do harm.** "Wa kweli" (heard as "true") became "tumetoka katika kweli" in 1 John 3:19, heard as "we have left the truth". Every change needs a second pair of eyes that hears it fresh.
- Usage: about 5.7 million tokens (12.6 million for both readings).
- Briefs: LISTENER2.md, HEAR2-FINAL.md, LISTEN-TEST2.md in translation-records/briefs/sw/.

## Amharic (AMLV): second reading, December 25
Dick approved it at 1:11 a.m. Central. Fourteen readers, all 66 books, Amharic only, then checked against the Hebrew and Greek; Romans, Galatians, Ephesians and Colossians were compared verse by verse. Two judges, one for each Testament, then weighed every change, searched for repeats and read every verse where Swahili had had a serious fault.

| Check | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| Second reading | all | 55 | 229 | 66 |
| Judges' searches | whole Bible | 26 | 73 | 11 |
| Final test: 63 random whole chapters (seed 20261230), heard blind, then compared | 1,611 | 0 | 26 (1.6%) | 26 (1.6%) |

- 545 verses changed.
- No serious fault in 1,611 verses doesn't mean none are left: up to about 60 in the whole Bible would still fit that result. The two tests in Swahili found 5 and then 2.
- **Pace matters.** Nearly every reader first printed too many chapters at once. Sent back to hear them again 3 or 4 at a time, they found many more faults, among them serious ones (Jeremiah 23:6, Genesis 29:23, John 10:40). Say so in the brief, and check it in the first report.
- **Formulas multiply a fault.** "Not wholly true, as David's was" heard as "like David, not true" (Kings, Chronicles); "as the LORD had said, he did not listen" heard of the LORD (Exodus 7-9); "he who has an ear" heard of the Spirit (Revelation 2-3); the third commandment. Read each repeated formula once with great care.
- **The same verses trip hearers in both languages** (Genesis 29 and 34:27; Deuteronomy 33:5; 2 Chronicles 24:22, 36:4, 36:10; Hosea 12:7; Mark 15; Hebrews 7:1). The list is in HEAR2-FINAL.md, item 3: use it for every Bible.
- Ezekiel 36:1 and Jeremiah 2:1 were too near the older Amharic Bible and were translated afresh.
- Usage: about 10 million tokens counted, probably nearer 11.
- Briefs: LISTENER2.md, HEAR2-FINAL.md, LISTEN-TEST.md in translation-records/briefs/am/.

## Kazakh (KKLV): hearing the whole text, December 25
Dick asked at 9:24 a.m. Central for the readers to go through Kazakh, Kyrgyz, Tajik and Turkmen, one after another. Kazakh, 10:03 a.m. Central (live 11:03 a.m. Eastern):
| Step | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| Fourteen readers, Kazakh only, then checked against the Hebrew and Greek | all | 91 | 381 | 325 |
| Three judges (Gen–Est, Job–Mal, NT) | changes, repeats, patterns | 55 | 584 | 228 |
| Test: whole random chapters, fresh hearers | 1,663 | 2 | 44 | 52 |

1,759 verses changed; quotations of them corrected in 34 lessons and 10 chapters of Matthew Henry.
- **Wordings decided from Dick's standing rules:** virgin (пәк қыз) at Isa 7:14 and Mat 1:23; "I have begotten You" at Psa 2:7, Act 13:33, Heb 1:5, 5:5; God is "one" (бір, not біреу "somebody"); Syria as the Arameans (Арам sounds like арам, unclean); revelation (аян, since ашылу sounded like anger or opening); God's reproof (сөгу, not "expose"); company of the prophets; mankind for "all flesh"; the full list is bibles/kk/hearing/_patterns.md.
- **"Fell asleep"** of believers (12 New Testament verses) is now "went to the sleep of death": the bare word means dozing off. One word more than the ESV; Dick has been told.
- Where Matthew Henry explains the literal word ("no flesh", Rom 3:20; "fear", Lev 19:3) his quotation keeps the literal wording.
- Old helper scripts from before December 23 lower-cased God's pronouns. Two readers ran one; every book was compared with the copy taken before, the damage undone, and the scripts removed from all kits.
- Left for a Kazakh speaker or Dick: bibles/kk/hearing/_for-dick.md.
- **A last check against the Hebrew and Greek** (1,514 changed verses) found 31 of our own corrections wrong or weaker than before, one passage seriously (Job 42:7-8). 32 follow-up verses went live at 11:56 a.m. Eastern.

## The source check (new, December 25)
Judges correct for the ear, and several admitted they had not opened the Hebrew or Greek each time. So every verse changed by readers, judges and testers is now set beside the original once more by an agent that took no part (briefs/CHECK-SRC.md, scripts/srccheck.py). About 1 to 2% of our own corrections turned out wrong, a few of them seriously. Do this for every Bible before it goes live.

## Kyrgyz (KYLV): hearing the whole text, December 25
Live 11:56 a.m. Eastern.
| Step | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| Fourteen readers | all | 101 | 350 | 264 |
| Three judges (Gen–Est, Job–Mal, NT) | changes, repeats, patterns | 297 | 1,265 | 173 |
| Test: whole random chapters, fresh hearers | 1,637 | 3 | 41 | 39 |

- 2,459 verses changed in 65 books; quotations and terms in 113 lessons and 16 chapters of Matthew Henry. The judges' figures include one fault repeated many times (бут, "idol", also means leg; now буркан).
- Source check of 1,917 changed verses: 59 corrected.
- God as "awesome": айбаттуу in 18 verses, since үрөй учурат means "horrifies".
- 2 Samuel 13:34: the watchman's report, a Greek addition found in neither the KJV nor the ESV, removed (also in Kazakh and Tajik).

## Tajik (TGLV): capitals for God and hearing the whole text, December 25
Live 12:12 p.m. Eastern.
- **Capitals:** 5,973 verses in the Bible; 3,135 capitals in 283 files of lessons and Henry. The script missed about 130 small letters for Jesus and joined forms (мананд, туанд); readers and judges found them.

| Step | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| Fifteen readers | all | 100 | 489 | 451 |
| Four judges (three for the OT, one for the NT) | changes, repeats, patterns | 99 | 1,514 | 208 |
| Test: whole random chapters, fresh hearers | 1,620 | 5 | 37 | 50 |

- 8,354 verses changed, mostly capitals; 304 lesson and Henry files.
- "Transgression" was таҷовуз, which today is also the word for rape; now исён (121 verses).
- Matthew 6:2 had lost its "not" since the first edition.
- Source checks: 71 of our own corrections corrected again.

## Turkmen (TKLV): hearing the whole text, December 25
Live 12:29 p.m. Eastern.
| Step | Verses | Serious | Moderate | Minor |
|---|---|---|---|---|
| Readers | all | 91 | 364 | 185 |
| Four judges (three for the OT, one for the NT) | changes, repeats, patterns | 95 | 688 | 311 |
| Test: whole random chapters, fresh hearers | 1,616 | 3 | 42 | 33 |

- 1,917 verses changed in 64 books; 115 lessons and 16 chapters of Henry.
- Source checks: 42 corrected (Matthew 26:50 and 1 Thessalonians 2:16 seriously), then 21 more among the 223 verses the testers changed.
- **Purpose after a finished deed:** goý … -syn is heard as a wish ("let Him taste death", Hebrews 2:9). About 80 verses reworded, John 3:16 among them.

## What the four tests say together
13 serious faults in 6,536 verses heard blind: about 0.2%, or roughly 60 in each Bible, anywhere from 10 to 170 for any one of them. All that were found are corrected. A fluent reader in each language is still the next real improvement.


## Three wordings settled by Dick, December 25 (Kazakh, Kyrgyz, Tajik, Turkmen)
"Yes to all three." Live 2:03 p.m. Eastern; 156 verses and 8 lesson pages. Every old and new verse: translation-records/bibles/term-changes-dec25-evening.json.
- **"Afflict your souls"** (Leviticus 16 and 23, Numbers 29 and 30, Psalm 35, Isaiah 58) is "humble yourselves": kk өздеріңді кішірейтіңдер, ky өзүңөрдү төмөндөткүлө, tg худро фурӯтан созед, tk özüňizi kiçeldiň. The literal words were heard as torturing oneself.
- **"Jubilee"** is "year of liberty": kk азаттық жылы, ky эркиндик жылы, tg соли озодӣ, tk azatlyk ýyly. The borrowed word means an anniversary party.
- **Turkmen names:** Cyrus is Kiros, and a Cushite is efiopiýaly (as in Acts 8), because the old spellings were heard as other words. The country stays Kuş.

## Doctrinal review and corrections, December 30
The review (claude/liberty-doctrinal-review.md) read 228 proof-texts in each of the seven Bibles and found no heretical rendering. Its group A was applied and is live since 9:47 p.m. Eastern; a fresh reader in each language heard the new wording first.
- **Kazakh, "greater":** of God, ұлы, not үлкен ("older"): Jhn 10:29, 14:28; 1Jn 3:20, 4:4. Of a servant or messenger, артық: Jhn 13:16, 15:20 (the reader found ұлы too lofty there).
- **Tajik:** Tit 2:13 "зуҳури ҷалоли Исои Масеҳ, Худои бузург ва Наҷотдиҳандаи мо"; 2Pe 1:1 "адолати Исои Масеҳ, ки Худо ва Наҷотдиҳандаи мост". Both titles belong to Jesus.
- **Ruled by Dick, 11:04 p.m. ("follow our rule on the translation questions"), live 11:29 p.m.; 34 verses, old and new text in translation-records/bibles/text-rulings-dec30.json.** The rule: the Hebrew, except where the ESV and the BSB both leave it.
  - 1Sa 10:1 (sw, uz, tg, am) and 13:15 (sw, tg, am): the shorter Hebrew. 1Sa 13:5 (tg): 30,000 chariots.
  - Jdg 14:15 (tg): fourth day. Ezk 45:1 (uz, kk, ky, tk): 20,000 wide. 1Ch 18:16 (tk): Ahimelech.
  - Haggai 1-2, Zechariah 3, 6:11 (uz): Yoshua; Ezra and Nehemiah keep Yeshua. 2Ch 25:23 (uz, sw, am): Jehoahaz.
  - Rev 3:14 "Beginning": Kyrgyz changed from Башаты (source) to Башталышы. Kazakh keeps Бастауы, the same word it has for "Beginning" in Rev 21:6 and 22:13.
  - Col 1:15 "firstborn of": uz and tk changed from "over".
