# Progress (ky)
- Done, check.py clean, translated with ORIG: the whole New Testament (Matthew – Revelation; reviewed), Genesis (1–50), Exodus (1–40), Leviticus (1–27).
- Numbers: all 36 chapters done.
- Deuteronomy: all 34 chapters done.
- Joshua: all 24 chapters done.
- Judges: all 21 chapters done.
- Ruth: all 4 chapters done.
- 1 Samuel, 2 Samuel, 1 Kings, 2 Kings done.
- 1 Chronicles done. 2 Chronicles, Ezra, Nehemiah done.
- Esther done. Section A (Genesis – Esther) is complete.
- Not done: a full second reading of Joshua – Esther against ORIG (only structure, quote, term and length checks and spot fixes).
Helpers: `tools/both.py Book ch [ch...]` prints BSB + ORIG glosses (2–3 chapters fit one output; pipe through `head -c 29900`); `tools/put.py Book ch` reads `verse|text` lines on stdin; `tools/putm.py Book` same for several chapters separated by `@ch` lines; `tools/fix.py Book` applies `ch:v|old|new` lines; `tools/show.py Book ch[:a-b]` prints finished text; `tools/pack.py` zips out/.
Note: tools/put.py and putm.py replace a whole chapter; for single verses use fix.py. BSB-empty verses are given as `15|`.

- Final pass done December 22, 2026: see _review_final.md and _reader-questions.md.
