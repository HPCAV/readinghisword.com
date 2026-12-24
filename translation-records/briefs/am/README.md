# Kit: the RHW Amharic Liberty Version (`am`)

ReadingHisWord.com (Dick Clark's free Bible-study site) is making a new translation of the whole Bible into Amharic, released to the public domain (CC0). You translate; you publish nothing.

## Sources (all public domain): `source/<Book>/<ch>.txt`
Each verse: `#n`, then `BSB:` Berean Standard Bible, `KJV:` King James, and `ORIG:` the Hebrew/Aramaic or Greek words, each with an English gloss and Strong's number. **Translate from ORIG.** The BSB and KJV are guides to meaning.

## Output
`out/am/<Book>.json`: `{"1": {"1": "verse text", "2": "..."}, "2": {...}}`. Every verse number in the source, none extra, UTF-8.

## Rules
1. **A fresh translation.** Never reproduce, adapt or look up any existing Amharic Bible (Bible Society, Biblica, Door43 or other), not even from memory and not even for famous verses: they are copyrighted or CC BY-SA, and one borrowed passage would spoil the CC0 dedication. Shared religious vocabulary and names are fine; shared sentences are not. Where your first wording of a famous verse is one you know from an existing Bible, go back to ORIG and phrase it yourself. Do not open the Amharic Bibles in this workspace.
2. **Emulate the ESV's decision-making**, never its wording: essentially literal, as word-for-word as natural Amharic allows. Keep the original's order of ideas, images, idioms that make sense, and repetitions. One key Hebrew or Greek term = one Amharic word wherever the sense allows (see the glossary). Keep theological vocabulary (justification, propitiation, sanctification, grace, covenant, "flesh", "seed/offspring", "fear of the LORD"). Generic masculines stay as in the original. Where ORIG and the BSB differ, lean to the more literal unless it would be unclear.
3. **Text:** the critical text, as in the BSB, plus the passages in kjv-passages/items.json: whole verses, and clauses or sentences, that are in the KJV but not in the critical text (Dick, Dec 24: "I don't care about missing words, but rather missing verses or passages"). Translate them from the KJV's Greek (add_greek) into the verse itself, unmarked, and write a footnote for each in your notes file. Leave out every other KJV-only word.
4. **Terms follow the prevailing usage of Baptist congregations where Amharic is spoken** (Dick, Dec 23, 2026), including the rendering of the divine name (YHWH, distinct from Adonai) and of "baptize".
5. **Capitals of reverence follow Amharic's own convention** in its published Christian literature (Dick, Dec 23, 2026: no dogmatic position).
6. "Son of God" and "Father" are always literal.
7. Ethiopic (Geʽez) script with Ethiopic punctuation (። ፣ ፤ ፦ and ? ! «» ‹›); words separated by ordinary spaces, never ፡; standard modern spelling; numbers written out in words. Natural modern literary Amharic, dignified, fit to be read aloud in Amharic-speaking Baptist and evangelical churches (Ethiopia).
8. God = እግዚአብሔር. All other key terms and every name: `out/am/_glossary.md` and `out/am/_names.tsv` are binding.
9. KJV verse numbering exactly as in the source. No line breaks inside a verse. Nothing added: no notes, brackets, headings or alternatives.
10. No machine-translation service.

## How to work
Read the glossary first. Save after each chapter. Run `python3 tools/check.py <Book>` after each book and fix what it reports. New decisions go in the glossary file you are told to use. Work alone, start no agents, publish nothing.
