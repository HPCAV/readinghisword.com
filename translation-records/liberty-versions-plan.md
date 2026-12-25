# Plan: ten more RHW Liberty Versions (Dec 23, 2026)

**Status, Dec 24, 7:30 p.m. Eastern: the whole Amharic Bible (AMLV) is live too (Dick: "roll out live versions of the bibles that you have translated"); figures in claude/translation-methodology.md. No later language has been started.**

**Status, Dec 24, about 1:30 p.m. Eastern: the whole Swahili Bible is live (Dick: "Go ahead and publish"), although both Testaments miss the pass mark. Passages in the KJV but not in the critical text are in all six Liberty Versions, with footnotes. Amharic was next if Dick says so.** Method: claude/translation-methodology.md.

**The need:** Swahili, Amharic, Yoruba, Hausa, Lingala, Hindi, Tamil, Telugu, Bengali and Uyghur readers have only CC BY-SA Bibles on the site. (Checked Dec 23 against the license lines in app.js.) Those may be copied, but adaptations must keep the same license and give credit. A CC0 Bible removes both conditions.

## Recommendation in brief
1. Make a **fresh** CC0 translation in each language, by the same ESV-style method as the first five. Don't revise an old missionary Bible.
2. Start with **Swahili as a pilot**, New Testament first, and measure cost and quality before committing to the rest.
3. Then go **one language at a time**.
4. Treat the old missionary Bibles as a separate, later project: publish the good ones as historic Bibles in their own right.

## Why fresh rather than revised
| | Fresh translation | Revising an old missionary Bible |
|---|---|---|
| License | CC0, clean | Public domain, once the edition's date is proved |
| Language | Modern | 100–200 years old; spelling reforms in several languages |
| Text and accuracy | Critical text plus the KJV's extra passages (with footnotes), checked against Hebrew and Greek | Varies; often follows older texts |
| Starting material | Ready now for all ten | Mostly page scans needing transcription |
| Trust among readers | Must be earned | Often high: Yoruba and Tamil churches still read descendants of theirs |

## What the old Bibles offer
From a first survey on Dec 23. Dates come from Bible-society, library and encyclopedia pages. **Prove each edition's date and rights before using it.**

| Language | Old translation | Usable? |
|---|---|---|
| Yoruba | Crowther: whole Bible 1884, 1900 edition | Best candidate. An 1887 printing is scanned at Emory, marked no US copyright. The Old Testament still in print is the 1900 one. |
| Hindi | Kellogg, Hooper and Lambert, 1890s; New Testament 1913 | Scans at archive.org, the whole Bible with machine-read text |
| Tamil | Union Version, 1871 | The Bible Society of India claims rights in today's "Old Version". Use only an old printing. |
| Telugu | Jewett's version, 1880s | Same caution as Tamil |
| Bengali | Carey, 1801–09; Yates and Wenger, to 1873; Bible Society edition, 1909 | Carey's language is very dated; 1909 is the better text |
| Swahili | Krapf, New Testament portions, about 1850; Steere's Zanzibar Bible, 1891 | Krapf is on eBible as public-domain text, in the Mombasa dialect. The well-known Union Version is from 1952: don't use it. |
| Amharic | Abu Rumi and Krapf, printed 1886 | A scan of the New Testament exists. See claude/amharic-bible.md. |
| Uyghur | Avetaranian and Raquette, New Testament 1914 | Alphabet reformed since; readers today would struggle. The 1950 Cairo Bible needs a rights check. |
| Hausa | Schön, New Testament 1880; Miller, whole Bible 1932 | 1880 is dated. Miller's Bible is probably under US copyright through 2027; check in January 2028. |
| Lingala | Portions from 1908; New Testament 1942 | Nothing complete is old enough |

## Order
| # | Language | Id | Why here |
|---|---|---|---|
| 1 | Swahili | SWLV | Pilot: Latin script, wide readership, a language the AI handles well |
| 2 | Amharic | AMLV | Most urgent on rights. Parts of the open text looked copied from the 1962 Bible and had to be redone; a clean CC0 Bible ends the doubt. |
| 3 | Hindi | HILV | Largest readership of the ten |
| 4 | Bengali | BNLV | Very large; the current text needed 2,119 repairs |
| 5 | Tamil | TALV | Strong Christian readership |
| 6 | Telugu | TELV | Same family of work as Tamil |
| 7 | Yoruba | YOLV | Tone marks and under-dots need their own checker |
| 8 | Hausa | HALV | Hooked letters (ɓ ɗ ƙ); Muslim-background readers |
| 9 | Lingala | LNLV | Less written material for the AI to have learned from, so more checking |
| 10 | Uyghur | UGLV | Same reason; Arabic script, with a Latin copy made by script |

The order is my judgment of need and risk. It is easy to change.

## Method: what stays and what improves
**Stays:** sources, ESV-style rules, New Testament first, three Old Testament sections, full review, final pass, blind check, reader questions, CC0, the general note.

**Improvements over the first five:**
1. **Term sheet first.** Before drafting, settle about 150 key terms and every proper name (by Strong's number), and screen them for unfortunate meanings. Dick sees the 15 or so that matter to doctrine.
2. **A trial of five chapters** before the full draft: Genesis 1, Psalm 23, Isaiah 53, John 3, Romans 3.
3. **Better regional source.** Replace the Russian line with a public-domain Bible in or near the language where a usable text exists; otherwise leave the line out. **Never put the CC BY-SA Bibles in the kit.** Copying from them would taint the CC0 claim.
4. **Independence test.** After drafting, compare every verse by script with the open Bibles we host. Review any verse at least 80% the same, and any chapter where that is common. (Short or formulaic verses will match honestly.) Do the same with copyrighted Bibles where they can lawfully be consulted.
5. **Two different checks.** One reviewer works from the Hebrew and Greek. A second, who has not seen the source, translates sample chapters back into English; that version is then compared with the original.
6. **More script checks:** numbers, names, negatives, missing phrases by length, and spelling rules for each script.
7. **Bigger blind check:** 1,000 verses instead of 400. **Pass mark:** no serious faults and no more than 0.5% moderate ones. If it fails, the weak section gets another full review.
8. **Records:** term sheet, review logs, fault table and usage saved to this project as each Bible finishes.

## Rules each language must settle first
| Question | Proposed rule |
|---|---|
| YHWH | A fixed rendering, distinct from Adonai, using what evangelical churches in the language already say |
| Pronouns for God | The language's own convention for reverential capitals (Dick, Dec 23) |
| "Son of God" | Always literal, with no softening for Muslim readers |
| Baptize | The word Baptist churches in the language use |
| God | The churches' normal word: Mungu, እግዚአብሔር, Ọlọrun, Allah (Hausa), Nzambe, परमेश्वर, தேவன், దేవుడు, ঈশ্বর, خۇدا. To be confirmed on each term sheet. |

**The divine name:** "Use prevailing conventions in local Baptist congregations." (Dick, Dec 23) For Hindi and Telugu that is expected to be the name itself (यहोवा, యెహోవా); confirm on each term sheet. The same ruling decides "baptize" and similar words.

## Work and time
- **Size:** 1,189 chapters, 31,102 verses per language.
- **Time:** the first five took about 11½ hours running together. One language, with the added checks, should fit in roughly a day of running time if usage allows.
- **Usage is the real limit.** We didn't measure the first five. An earlier estimate for Amharic was 30–40 million tokens, unmeasured. Indian and Ethiopic scripts take more than Latin. The pilot will give a real figure.
- **Money:** none beyond the Claude plan.

## Stages for each language
1. Term sheet, name list, five trial chapters → **Dick approves**
2. New Testament draft and review
3. Old Testament draft (three sections) and review
4. Final pass, independence test, back-translation, 1,000-verse check
5. Publish: Study Tools, the general note, license lines, app feed; records saved
6. Reader questions sent to a native-speaking pastor, if one can be found; corrections made as they come

**After the pilot, stop and report:** usage, fault rate, and whether to go on.

## Pilot result: Swahili New Testament (Dec 23, 2026)
| Step | Tokens | Found and fixed |
|---|---|---|
| Terms, names, five trial chapters | 0.35 million | |
| Draft, three translators (23 minutes) | 2.02 million | |
| First review, from the Greek | 1.90 million | 3 serious, 53 moderate, 223 minor |
| Consistency pass | 0.61 million | 106 verses |
| Blind check 1, 200 verses | 0.26 million | 0 serious, 4 verses moderate (2.0%), 16 minor (8%) |
| Second review, by reading the Swahili back | 1.59 million | 0 serious, about 26 moderate, about 59 minor |
| Blind check 2, 400 new verses | 0.29 million | 0 serious, 7 moderate (1.75%), 30 minor (7.5%) |
| **Total** | **7.0 million, about an hour** | |

- **Against the pass mark** (no serious faults; 0.5% moderate): serious passes, moderate fails. 1.75% of 400 means a true rate somewhere between about 1% and 3.5%. The second review did not measurably lower it, so another review of the same kind probably won't either; a native reader is the next real gain. The first five Bibles were published with 0.5% to 1.5% moderate faults on their own checks.
- **Own wording:** 3.3% of verses are nearly the same as the open Swahili Bible (10.3% before rewording). English pairs on the same test: BSB and ASV 8.6%, BSB and KJV 6.1%.
- **Projection:** the Old Testament is 2.9 times as long, so a whole Swahili Bible comes to about 26 million tokens with both reviews (about 20 million with one). Other scripts will probably cost more.
- **For every later Bible:** search for object relatives heard with the wrong subject; read the draft back without the source; check likeness before the first review.
- Reader questions (40): translation-records/bibles/sw/_reader-questions.md.

## Swahili Old Testament (Dec 24, 2026)
| Step | Tokens counted | Result |
|---|---|---|
| Term list for the Old Testament, from the faults found in Uzbek | 0.5 million | about 100 idioms, all lists |
| Draft, seven translators (about 35 minutes) | 2.8 million counted, probably about 5 | 23,145 verses |
| One full review, seven reviewers | 4.8 million | verses with faults: 10 serious, 160 moderate, 483 minor |
| Consistency pass, three agents | 2.0 million | 1,058 verses changed |
| Blind check, 1,000 verses, five judges (seed 20261225) | 1.1 million | 0 serious, 22 moderate (2.2%), 49 minor (4.9%) |
| Mending those faults and their repeats | 0.6 million | 763 verses changed |
| **Total** | **about 12 million counted, probably 14** | about 1 hour 40 minutes |

- **Pass mark missed** (22 moderate against 5). The mending came after the check, so the rate now is unmeasured but should be lower.
- **The count is too low** for agents whose context was compacted: it restarts. Use the account's usage page.
- **Own wording:** about 3.4% of verses nearly the same as the open Swahili Bible, mostly names and formulas.
- **Text rule used:** the Hebrew, except where the ESV and the BSB both leave it. ESV readings were judged from memory; a check against a printed ESV would be good (lists in translation-records/bibles/sw/_glossary_OT-*.md and _review_OT-*.md).
- **For Dick, if he wants the ESV's reading in all six Liberty Versions:** Dan 9:25 (one period or two), Mal 2:16 (who hates divorce).
- Reader questions: 60 (35 Old Testament, 25 New).

## How they will appear on the site
- In the reader's own language group, marked public domain.
- **Second in line at first.** The existing Bible stays first for now, because the outlines and Henry already quote it. Dick can move the Liberty Version to first place at any time.
- Existing translations are not requoted. New outlines or commentary could use the Liberty Version later.

## Main risks
| Risk | Answer |
|---|---|
| Echoing a Bible the AI has read | Rule 1, the independence test, and redoing any chapter that fails |
| Unnatural wording nobody notices | Back-translation and native readers. This is the weakest point: only fluent readers can settle it. |
| Errors in Lingala, Uyghur, Hausa, Yoruba | Last in line, with more review |
| Readers distrust a new AI Bible | The general note says plainly how it was made; the familiar Bible stays |
| Uyghur readers' safety | No accounts, no tracking by the Bible; nothing new needed |

## Later: historic Bibles (separate project)
Yoruba (Crowther) first, then Hindi 1890s, Bengali 1909, Tamil 1871, Telugu 1880s. Each needs a dated scan, transcription from page images, and proofreading. The current rule is not to transcribe material that has no text layer, so this needs Dick's decision.

## Dick's decisions (Dec 23)
1. Swahili pilot: yes.
2. Divine name: prevailing conventions in local Baptist congregations.
3. Capitals for God: "Follow local language conventions for reverential capitalization. We do not have a dogmatic position on this."
4. Working records may go in the public repository: yes (translation-records/, commit 66e8982).

5. Passages in the KJV but not in the critical text: "should be included but with a footnote. This is the rule for all translations across the site." (Dec 24)

Capitals: Uzbek, Kazakh and Kyrgyz were changed on Dec 23. Turkmen had them. Tajik still needs them (proofreading chat).

## Kit
/home/claude/biblekit/make_bible.py <lang> with README.tmpl (the rules above are written into it); names.tsv lists 3,045 names by Strong's number to settle before drafting.

## Sources for the survey
Bible Society (UK) Yoruba page · Emory digital library 7719kd5305-cor · bible.com version 339 (Tamil) · Wikipedia: Bible translations into Telugu, Bengali, Uyghur, Hindi and Urdu · eBible swh1850 · archive.org holybibleinhindi00alla · Gaiya, "A History of the Hausa Bible" (1993) · worldscriptures.org (Lingala), quoted at ln.wikipedia · claude/amharic-bible.md
