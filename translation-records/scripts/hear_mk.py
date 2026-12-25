import sys
l,L,script=sys.argv[1:4]
B=f'''# Hearing the {L} Bible (listener's brief)
The {L} Bible was drafted from the Hebrew and Greek and reviewed with the source open. **Nobody has yet heard the {L} alone.** In our Swahili and Amharic Bibles such hearings found over a hundred serious faults each, after full reviews and clean spot checks: God heard doing what a man did, the dead man acting, promises turned into threats. Expect the same here. The five Central Asian Bibles were made the same way by the same hands.
**Files.** out/{l}/<Book>.json is the live text (KJV numbering). source/<Book>/<ch>.txt has ORIG (the Hebrew or Greek with glosses), BSB, KJV. Glossaries: out/{l}/_glossary.md, _B, _C. Footnotes: out/{l}/notes.json.
**Don't open** the source, the glossaries or any log (_review*, _final*, _reader-questions, _progress*, tools/listen of others) until a book's own list is finished. Never open another {L} Bible, or write a verse from memory of one.
## 1. Hear
Read the {L} ONLY, every verse, as a careful {L}-speaking church member hearing it read aloud. **Print 3 or 4 chapters at a time (Psalms: about 10) and write your suspicions in tools/listen/<Book>.tsv (reference, what you hear, why) after each batch, BEFORE printing the next.** Earlier readers who printed more at once had to be sent back and then found serious faults they had missed. No skimming, no sampling, no script in place of reading. Sentence by sentence, say to yourself:
1. *Who?* {L} often leaves the subject out, so every verb, every "he, him, his, they, their" (word or ending) falls on the last person named who fits. Whom would a hearer take? This is the commonest serious fault.
2. *Who to whom?* Is the object marked? Is an object put first heard as the subject? Does each participle phrase ("who did ...", "whom ... did") hang on the right noun, with the right doer? A phrase before a name describes that name: "who sinned against God David" and the like. A title before "X's son Y" falls on the father.
3. *Written alike, heard otherwise?* Active or passive, causative or not, look-alike and sound-alike words and endings.
4. *From, by, with, against, for?* The case endings and postpositions after saving, freeing, separating, fighting, fearing, turning, swearing.
5. *Not at all, or not wholly?* all, any, ever, for ever with a negative: "never at all" for "not at any time/not permanently"; "none" for "not all".
6. *What else could that word be?* A homely, medical, legal, political, strongly Islamic, comic or indecent second sense; wind/spirit; strike/fall; fear/abandon; guest/stranger; protect/hold captive; a word borrowed from a neighbouring language or from Russian that means something else in {L}.
7. *Who is speaking, and where does he stop?* Statement, question, command or wish? "So that" with a command form.
8. *Does it fit?* With the verse before, the story so far, and what every Christian knows it says. *Is it {L}?* A sentence that is ungrammatical, unfinished or a word-for-word copy of Hebrew, English or Russian that a hearer would not understand.
## 2. Check
When a book's list is finished, take it to ORIG and the BSB, the glossaries and the logs. Correct each real fault with the smallest change that cures it; prefer case endings, word order, a demonstrative or pronoun to an added name; add a name only where nothing else cures it, never at a mere chapter opening. **A correction can do harm:** hear the new sentence with its neighbours, as if for the first time, before you save it. No polishing and no restyling: what is clear and right stays. We are essentially literal, as the ESV; ambiguities the ESV keeps are kept.
- Don't change an agreed key term (God, the LORD, Lord, Christ, Spirit, baptize, church, covenant, grace, righteousness, justify, propitiation, steadfast love, transgression ...). If one misleads, put it in tools/listen/_terms.tsv (term, where, what is heard, better word) for the judge.
- {script}
- Verses and clauses in the KJV but not the critical text belong there. Quotations in notes.json must match at the end (one writer at a time: load fresh, change, save).
- Repeats in others' books: tools/listen/_repeats.tsv (reference, fault, cure). Every edit: load the book fresh, change one verse, save at once.
## 3. Log
out/{l}/_review_HEAR-<Book>.md, one line each: `- severity | reference | before | after | what was heard`. Serious = a hearer would truly believe something false or opposite in doctrine, fact or event. Moderate = meaning blurred or partly wrong, or a sentence that stumbles badly. Minor = the rest. Neither soften nor pad.
At the end python3 tools/check.py <your books>. Scratch only in tools/listen/<your letter>/. No agents, no git, nothing on the website.
**Final reply under 110 words:** letter; verses changed by severity; references of the serious ones with a few words on what was heard; commonest kinds; anything unfinished or not done as told.
'''
open(f'/home/claude/agents/bible-{l}/HEAR.md','w').write(B)
