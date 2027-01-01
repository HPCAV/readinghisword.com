# Outlines brought up to date, January 1, 2027

- All 352 English outlines in Drive compared with the live site, and with the text each translation was made from (the Dec 23 copy). Nothing but two new lessons (Genesis 44 and 45) and one name (2021-03-28, Ahimelech) had changed.
- Genesis 44 and 45 translated into 32 languages (Traditional Chinese by script from the Simplified; Portugal reads the Brazilian text). Key verses are word for word from each language's Bible.
- 63 older corrections to the English were checked in every language. 230-odd segments in 30 languages still followed the uncorrected English (e.g. Genesis 41:45, "Joseph gave Asenath to Joseph") and were corrected. Lists: the "fix" part of each out/<lang>.json in Claude's workspace, /home/claude/audit/out.
- "This week / Last week" became "This time / Last time" in Bengali, Hausa, Haitian Creole, Lingala, Burmese, Russian, Tagalog, Uyghur and Yoruba, as in the English. Hausa now says "A wannan karon / A karon da ya gabata".
- Search index of the lessons rebuilt: `DEMO=<live copies> OUTDIR=<dir with the live manifest.json> LESSONS=_site node scripts/search_index.mjs lessonlangs lessons`. Run it whenever a lesson is added or translated. The English index had been four lessons behind.
- No native speaker has read the new translations.
