# Brief: classic sermons, pack 1 (ru, uk, zh)
Kit: /home/claude/sermkit/sermons-<l>-pack1. Read its README.md first: its rules are binding. Differences here:
- Work only on the ids of your batch: `python3 -c "import json;print(json.load(open('batches.json'))[N-1])"`. Other helpers do the other batches at the same time. Touch no one else's files. No zip, no _progress.md, no website, no git.
- Paragraph numbers may skip (page furniture was taken out): copy the numbers that are there.
- out/<l>/_glossary.md: batch 1 writes it BEFORE translating (terms, forms of address, book names as written in a reference, preachers' names, capitals and quotation marks, the sermon-delivery line). Everyone else reads and follows it, adding only a term truly missing, one line at the end.
- Translate yourself, sentence by sentence. No scripts or services that translate. Read the whole sermon first, then write it in chunks. Never shorten: compare the length of long paragraphs.
- Scripture: copy it from source/en/<id>.verses.txt or tools/l.py, character for character.
- Aim for a text that sounds spoken by a great preacher in the language. Hebrew/English idioms go into natural idiom; watch false friends, gender and case agreement, and who "you" is. When a sermon is written, read it once more in the target language alone and mend what a listener would stumble on.
- Scan errors in the English: translate what the preacher evidently said.
- tools/check.py <id> must report no problems. A file in out/<l>/ is a finished sermon; keep partial ones in out/<l>/_partial/.
- If you run low, stop after a finished sermon.
- True doubts: one line each in out/<l>/_doubts-<N>.md.
Final reply, under 60 words: ids done, ids left, anything serious.
- Do not skip the read-through in the target language: earlier batches did only spot checks. At least reread the title, first page, every numbered head and the closing appeal of each sermon.
- check.py "too short" on a paragraph that is one complete Bible verse is fine.
- uk only: `_quotes.py` can change capitals and abbreviations inside «…» («В. і П.»): reread short quotations after running it.
- Scratch files: only in /tmp/srm-<l>-<N>/ (helpers have overwritten each other in /tmp).
- Never delete or empty out/<l>/_partial/ itself, only your own files in it.
- A source title that is only "NO. nnn": keep «№ nnn» in @title and note it; the lead fills in the real title.
