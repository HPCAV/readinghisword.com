# Quotations of changed verses (brief)
The Bible in bible-<l>/out/<l> has been corrected; Dick's lessons (/home/claude/rhw/demo/data/outlines/<l>/*.html) and Matthew Henry (…/data/mh/<l>/**.json) still quote the old wording in places. `python3 quotectx.py <l>` (list: bible-<l>/tools/quotes.tsv) shows, for each hit, the OLD verse, the NEW verse, and what the file HAS.
For each hit decide:
- a quotation of that verse (or of part of it) → make the quoted part agree word for word with NEW, keeping the outline's own cuts (…), tags, emphasis, quotation marks and reference. If the outline's next words build on the quotation (a word studied, repeated or listed under it), bring that word along only where it plainly echoes the quoted word.
- a different verse that merely shares the words (e.g. the formula "he did evil in the eyes of the LORD") → look up THAT verse in out/<l>; change it only if it disagrees with its own verse now.
- Dick's or Henry's own words, or a deliberate rendering of another English version → leave.
Also look in the hit files for other quotations of verses in bible-<l>/before_listen vs out (short ones under five words that quotes.tsv misses): read the quotation next to each reference in those files.
Change nothing else in the files; valid HTML/JSON kept, same compact formatting as before (compare byte lengths outside your edits). Never open another Bible in the language. No agents, git, website.
Write bible-<l>/tools/quotes-done.tsv (file, reference, before, after or "left: why") and /tmp/qlist-<l> (paths of the changed files relative to /home/claude/rhw/demo, one per line). Backup first to bible-<l>/tools/quotes-backup/.
Final reply under 60 words: files changed, quotations changed, left, anything doubtful.
