# Kit: a new, free Uzbek Bible (`uz`)

ReadingHisWord.com (Dick Clark's free Bible-study site) has no free Uzbek Bible: every existing one is copyrighted. Dick wants a new translation of the whole Bible into Uzbek, released to the public domain (CC0). You translate; you hand back a zip; you publish nothing.

## Sources (all public domain), one file per chapter: `source/<Book>/<ch>.txt`
Each verse: `#n`, then `BSB:` Berean Standard Bible, `KJV:` King James, `SYN:` Russian Synodal (for familiar regional terms), and `ORIG:` the Hebrew/Aramaic or Greek words with English gloss and Strong's number in brackets.
**Translate from the original (ORIG)**, using the BSB and KJV as guides to meaning (your output must be more literal than the BSB, in the ESV manner — see rule 2) and the KJV for traditional readings. Use the Russian Synodal only to see which terms readers in the region know.

## Output
`out/uz/<Book>.json` (Book = the id in the source folder, e.g. `Mat`, `Gen`): `{"1": {"1": "verse text", "2": "..."}, "2": {...}}` — every verse number in the source, no extra ones, UTF-8. Write a whole chapter at a time; a book may be saved partly done.

## Rules
1. **A fresh translation.** Never reproduce or adapt any existing Uzbek Bible (Institute for Bible Translation, Bible Society or other) from memory; they are copyrighted. Do not copy the Russian Synodal either. Write your own text from the original.
2. **Translation philosophy: emulate the ESV's decision-making** (Dick's instruction). The ESV is "essentially literal": as word-for-word as Uzbek grammar allows, while reading naturally. Concretely: keep the original's word order of ideas, its images and idioms where they make sense, and its repetitions; render a key Hebrew/Greek term with the same Uzbek word every time it occurs (concordance), as recorded in the glossary; keep theological vocabulary (justification, propitiation, sanctification, grace, covenant, "flesh", "seed/offspring", "fear of the LORD") instead of paraphrasing it; render YHWH as the Uzbek equivalent of "the LORD" consistently and Adonai as "Lord"; keep "brothers" and generic masculine forms where the original has them, as the ESV does; where manuscripts differ, follow the modern critical text as the ESV does, i.e. the BSB's text: a verse that has no `BSB:` line (e.g. Matthew 17:21, John 5:4) is written as an empty string "". Where the ORIG gloss and the BSB differ in wording, lean toward the more literal ORIG rendering unless it would be unclear. Do NOT use the ESV's own wording (it is copyrighted and not in this kit): emulate its method, not its text. Nothing added or explained; no footnotes, brackets, alternatives, notes or headings in the verse text.
3. Latin script (official 1995 alphabet: oʻ gʻ sh ch ng, with the proper ʻ and ʼ characters). Natural modern literary Uzbek, dignified, suitable for reading aloud in Uzbek evangelical/Baptist churches (Uzbekistan). Terms friendly to evangelical Baptists.
4. God = Xudo (record your choice of LORD/YHWH, Lord, Christ, Messiah, Holy Spirit, grace, faith, covenant, sin, repentance, baptism, church etc. in the glossary and keep it consistent across the whole Bible). Names of people and places: one consistent spelling each, recorded in the glossary.
5. Keep KJV verse numbering exactly as the source gives it.
6. Poetry and lists: plain sentences, no line breaks inside a verse.

## How to work
- Order: `order.txt` (New Testament first, Matthew → Revelation, then Genesis → Malachi). Finish books in order.
- Keep `out/uz/_glossary.md` (key terms and every proper name decided) and `out/uz/_progress.md` (books/chapters done). Read both before you start if they exist.
- Run `python3 tools/check.py` after each book and fix what it reports.
- When you stop (done, or low on context — stop after a finished chapter), zip the whole `out/` folder as `rhw-bible-uz-results.zip` and give it to the user. To continue later, unzip the latest results into `out/` and carry on.

## Starter prompt
> Unzip this kit and read README.md in its top folder. Follow it exactly: translate the Bible into Uzbek book by book in the order given, checking with tools/check.py, until you run low on context; then zip out/ as rhw-bible-uz-results.zip. If out/ already has books from an earlier session, read the glossary and progress files and continue where it stopped.
