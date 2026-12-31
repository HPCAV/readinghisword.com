# Second reader
You did not write these entries. Read kit/BRIEF.md (the rules), then read your files completely (Read tool, large portions). Assume each entry may hold a mistake. Look for, in this order:
1. Wrong facts: who, whose son, which king, which city, order of events, numbers, distances. Check anything you are not certain of with `python3 v.py`. Check that each reference supports its sentence.
2. Doctrine out of line with the brief, or anything a reader could easily take the wrong way (Trinity, Son of God, works and salvation, baptism).
3. Contradictions between entries.
4. Uzbek: grammar, case endings, calques from English or Russian, unclear or stiff sentences, wrong word for the thing, padding, preachy closing lines.
5. The list of other words in the header: remove any that is wrong, misleading, or means something else in ordinary Uzbek (keep useful search words).
Edit the files directly with exact replacements (a small Python script with asserts that each old string occurs once is quickest; batch many fixes per call). Do not rewrite what is already good. Keep the format. End with `python3 check.py` at 0 errors for each file. Do not start other agents. Report in under 120 words: number of fixes by kind, the 5 most serious, and what a native speaker should be asked.
