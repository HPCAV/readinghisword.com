# Translating Dick Clark's Sunday School outlines: two new lessons, and a check of old corrections

Folder: /home/claude/audit. For each of your languages <l>, read `kit/<l>.md` in full, then write `out/<l>.json`:
`{"gen44": {"0": "...", "1": "..."}, "gen45": {...}, "fix": {"<number>": "<whole corrected segment HTML>"}}`
Write it with a small Python script kept in `scratch/<l>/` (json.dump, ensure_ascii=False). Then run `python3 check_out.py <l>` and fix what it reports. Touch nothing else. Don't spawn agents; don't deploy or commit.

## Parts C (translate all segments of gen44 and gen45)
- Translate what is there. Never change, add, soften or correct the substance; no translator's notes. Natural, warm register of a Baptist Sunday School teacher, as in the model (part B). Match its fixed labels ("Key verse", "Read", "See", "Cf.", verse-number style "(v. 3)", number forms, quotation marks) and its spelling of names. EXCEPT: "This time:" / "Last time:" must be the word for *time/occasion*, never "week", even if the model says "week" (use the model's "last time" form and its counterpart).
- Key verses: use the exact wording of Genesis 44:8 and 45:4 from part A (the portion quoted), never from memory, and put the Bible name/label the model uses in place of "Berean Standard Bible". Adapt nothing inside the quotation but quotation marks.
- Names and key terms (silver cup, steward, divination, Goshen, Pharaoh, surety, sack) follow the Bible in part A.
- Paraphrases in Dick's own words are translated, not replaced with Bible text.
- Keep inline HTML tags exactly (balanced, same tags), every Hebrew word unchanged, every digit/reference, and his transliterations as the model treats them. Where he glosses an English idiom ("standing in my wedding"), keep the English phrase and add a gloss in the language in parentheses. "ruler/potentate/overseer/governor" in Genesis 44 means Joseph. Tenses in gen44 segments on Judah's speech are pluperfect (he is recounting).
- Gen 45 segment beginning "Do not fight with each other" is a command to the brothers (plural).
- Reverential capitals, divine names: as the model and Bible do.

## Part D (check)
Each item shows English that was corrected after some translations were made. Compare the published translation with the CURRENT English. If the translation still reflects the OLD English (wrong person's name, wrong fact, missing words), put the whole corrected segment in "fix", changing only what is needed and keeping its HTML. If it already agrees, or the difference doesn't show in translation (a spelling slip in English only), leave it out. Wrong names matter most (Jacob/Isaac/Joseph/Pharaoh/Terah, son/daughter, Chronicles/Kings, Gratus/Tiberius). Any Hebrew/Greek word must equal the CURRENT English.

## Before you finish
Re-read each translation once straight through as a native reader would, and compare each segment with the English for dropped or reversed meaning.
Final report, under 120 words: languages done, number of fixes in each, anything doubtful. No recap of steps.
