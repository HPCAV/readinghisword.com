# RHW Uzbek Bible glossary: brief for writers

You are writing an ORIGINAL Bible dictionary in Uzbek (Latin script) for ReadingHisWord.com, a free, public-domain (CC0) Bible study site run by a Baptist layman. Readers: ordinary Uzbek-speaking Christians and seekers in Central Asia, many from a Muslim background, few with any training.

## Independence (strict)
- Write from the Bible itself, general knowledge, and the public-domain dictionaries in the kit (`bg.py`). Do not search the web. Do not reproduce or recall wording from the Institute for Bible Translation's Uzbek Bible or its glossary (Lugʻat), or any other modern dictionary or study Bible.
- Do not translate Easton/ISBE/Smith sentence by sentence; use them to check facts. They date from 1863-1915: leave out anything now doubtful.

## Tools (run from /home/claude/uzdict/kit)
- `python3 v.py "Jhn 3:16" "Rom 3:21-26"`: our Uzbek Liberty Version text. `python3 v.py -g "kafforat"`: search it (first 12 hits and the count).
- `python3 bg.py Achan`: public-domain background in English (long ones are cut).
- `python3 check.py ../out/<yourfile>.txt`: the checker. It must end with 0 errors.
- `_glossary.md`: the spellings and terms of our Bible. Follow them exactly.
- `heads.tsv`: id, section, headword, what the entry is about (all 797; useful for cross-links).

## Format of your file (plain UTF-8 text)
```
=== 24 | Qoʻzi | Xudoning Qoʻzisi
First paragraph.

Second paragraph with a reference {Jhn 1:29} and a link to [[Fisih]] or [[Fisih|Fisih bayramida]].
```
- Header: id, headword exactly as in heads.tsv, then optional other words a reader might look up or that the Bible text uses for the same thing, separated by commas (synonyms; Uzbek terms used in other circles such as Tavrot for Qonun). No explanations there.
- If a headword is wrong or misspelled against our Bible text, keep the id, use the right form, and say so in your final report.
- References ONLY in braces with the 3-letter codes used by v.py: {Gen 3:15}, {Rom 3:21-26}, {Exo 12:1-13:16}, {Psa 110} for a whole chapter. Several: {Gen 12:1-3; 15:6; Rom 4:3}. They are turned into Uzbek book names and links; never write a book name with numbers yourself. Put them at the end of the clause they support, before the full stop, without parentheses (the program adds them).
- Bible quotations: exactly our Uzbek text, in « », followed at once by its reference: «...» {Jhn 1:29}. Quote whole words in order, no ellipsis; part of a verse is fine. The checker compares them. Use « » only for Bible quotations or a word being explained (max 4 words); never for anything else.
- No headings, bullets, bold, HTML or English.

## Content
- Length: small subjects 50-90 words; ordinary ones 90-150; major doctrines, great people and Bible books 170-280. Say more only if it helps. No padding, no filler closings, no sermonising in every entry.
- First sentence: plainly what or who it is. Then what Scripture says, in order; the most important passages; where it matters, how it points to Christ. Name meanings only when Scripture gives them or they are certain.
- If a name belongs to several people or places, cover the main one and then name the others briefly.
- Every entry needs at least 2 references that really support what is said (open them with v.py; do not trust memory). Every entry should have 1-4 links to related headwords, on the first mention.
- Dates: only well-established ones, with «taxminan» in plain words (taxminan miloddan avvalgi 1000-yilda). Write miloddan avvalgi / milodiy. Leave out what is disputed, or say briefly that opinions differ.
- Teaching: historic evangelical Baptist. God is one in three Persons; Jesus is fully God and fully man; "Son of God" does not mean physical begetting (say it plainly and positively where relevant); Scripture is without error; salvation by grace alone through faith alone, not works, not baptism; the believer is kept by God; baptism is immersion of believers; the Supper is a memorial; two offices, pastor/overseer/elder and deacon; each congregation governs itself under Christ; all believers are priests. On matters where Baptists differ (Calvinism and Arminianism, the millennium and the order of end events, the age of the earth, continuation of the sign gifts) state what the text says and, in one sentence, that believers understand it differently. Do not take a side.
- No comparison with or criticism of Islam, the Quran, the Orthodox Church or any living group; no politics. Where a Muslim-background reader will stumble, explain the biblical meaning clearly.
- Never mention a translation, translators, "this dictionary", AI, or readers' review.

## Language
- Natural, clear, dignified modern Uzbek; short sentences; fit to be read aloud. Think in Uzbek; do not calque English or Russian. Avoid bureaucratic nouns.
- Orthography: oʻ gʻ with ʻ (U+02BB); the tutuq belgisi ʼ (U+02BC), as in maʼbad, vaʼz. Never ' ` ‘ ’. No em or en dashes at all: use commas, colons or a new sentence. Number ranges with a hyphen.
- God, Christ and the Spirit: pronouns with capitals (U, Uning, Unga, Oʻzi, Men, Sen, Zot), as in our Bible. God's name in the Old Testament is Egamiz; Rabbiy for Adonai and Kyrios. Never Alloh, Tangri or Xudovand.
- Keep our Bible's word for each term (jamoat = church, choʻmdirish = baptism, inoyat = grace...). If another word is common, put it in the header list.

## Before you finish
Run check.py until 0 errors. Then read your whole file once as an Uzbek reader and once as a Bible teacher: facts (who is whose son, which king did what), references, grammar, repetition. Fix. Work in portions of 15-25 entries, appending to your file, so nothing is lost. Do not work outside /home/claude/uzdict. Do not start other agents.

Final report (under 150 words): number of entries, headwords you changed and why, facts or terms you doubt. No sample text.
