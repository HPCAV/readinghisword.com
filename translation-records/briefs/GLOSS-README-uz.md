# Interlinear word glosses in Uzbek (`uz`)
ReadingHisWord.com (free, CC0) shows every Greek and Hebrew word of the Bible with a short gloss. You write the Uzbek gloss for each (Strong's number + English gloss) pair, so readers see it in Uzbek. Uzbek is written in the 1995 Latin alphabet (oʻ, gʻ with ʻ; ʼ for the tutuq belgisi).

## Files
- `parts/p01.txt … p12.txt`: the work, grouped by word. A header `# H7200 רָאָה Gen 1:4` gives the Strong's number, the lemma and one place it occurs; for names it also gives that verse in the site's Uzbek Bible, so you can copy the spelling. Below it, one row per English gloss: `id gloss`. Where the English has "you/your", the original word follows in {braces}, so you can tell singular from plural (Hebrew ־ךָ ־ךְ / ־כֶם ־כֶן; Greek σ- / ὑμ-, verb endings).
- `first/morph.tsv`, `first/b001.txt`: grammar terms and the 2,000 commonest pairs (done first; results in `out/morph.tsv`, `out/p00.tsv`).
- `out/_style.md`: the style decided for this language. **Binding for everyone.** `out/_style_p<n>.md`: later decisions by the others; read those that exist.
- `glossary.md`: the Uzbek Bible's own glossary (names, key terms). Follow it. Search it with grep rather than reading all of it.
- `tools/v.py <part> [rows]` shows the next unfinished rows; `tools/w.py <part> < file` saves lines `id|gloss` and flags problems; `tools/l.py "Jhn 3:16" …` looks up Uzbek verses; `python3 tools/f.py "word"` searches finished glosses by English gloss or Strong's number.

## What to write
- Same meaning and same grammatical shape as the English gloss: what this word means in this form, 1–4 words. Person, number and tense as the English shows them.
- Write what a Uzbek reader would call a natural small phrase for that ONE word: case endings, possessive endings and postpositions attach as the language requires ("in house his" = the Uzbek for "in his house"; "to David"; "and he said").
- Words in [brackets] are implied: keep brackets round the Uzbek equivalent, or drop them with the word if Uzbek needs no word there (e.g. "[the]", "[is]"). Never add brackets the English lacks. `<obj.>` stays exactly `<obj.>`. Other <angle> words (<the>, <to>, <of>) are drops unless the style file says otherwise. Keep "/" alternatives and ? !. Drop trailing commas and stops.
- "not" standing on its own row: the verb beside it is positive in English, so keep it positive.
- Names as the Uzbek Bible spells them. Key terms as in the Bible's glossary.
- Some English glosses are damaged ("icials" = officials, "icers" = officers, stray verse numbers): give the evident sense.
- No notes, no doubts, no translator's comments. Every id gets a gloss.

## How to work
Do about 400–600 rows at a time: `v.py`, write `id|gloss` lines to a file in `scratch/p<n>/` with the Write tool, `w.py`, fix what it flags, go on. Because the rows are grouped by word, settle the Uzbek word for the lemma once and then run through its forms; keep one lemma to one word unless the sense differs. Write the glosses yourself (no translation service); don't generate them by a script that glues pieces together. Save often: the session may be stopped at any moment. If rows of your part are already saved, carry on with the rest. Put new decisions other parts need in `out/_style_p<n>.md` (short), and rows you are truly unsure of in `out/_unsure_p<n>.md` (short). Publish nothing; start no agents. Finish your whole part. Final reply under 80 words.
