# Check of changed verses against the Hebrew and Greek
The Bible in bible-<l>/out/<l> has been corrected by listeners, judges and testers. A correction can do harm, and some were weighed against the English only. bible-<l>/tools/hearfinal/check-<part>.txt has every changed verse of your part: OLD, NEW, the source with glosses (ORIG) and the BSB. Read bible-<l>/HEAR.md, HEAR-FINAL.md (rulings) and tools/hearfinal/_patterns.md, then the whole file in order. For every verse:
- does NEW say what the source says: nothing lost, added or turned round, nobody else doing the deed?
- does it say it in good, natural language, and is the change no larger than needed? The rulings and patterns are settled.
- words of the KJV that stand in the text belong there.
Correct what isn't right in out/<l>/<Book>.json (load fresh, change one verse, save at once; the text may have moved on since the file was made), and look for the same slip elsewhere. Keep notes.json quotations matching. Log out/<l>/_check_<part>.md: severity | reference | before | after | why. python3 tools/check.py at the end. No agents, git or website. Never open another Bible in the language. Final reply under 60 words: verses read, corrected, the serious ones.
Scratch files only in bible-<l>/tools/scratch-<part>/, never in /tmp: other agents work there.
