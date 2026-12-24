# Swahili New Testament: review (Dec 2026)
The draft (three translators) is complete. You did not write it. Assume it has errors and find them.
Reviewer 1: Mat, Mrk, Luk. Reviewer 2: Jhn, Act, 1Jn, 2Jn, 3Jn, Rev. Reviewer 3: Rom to Jud without 1-3Jn.
1. Read README.md, out/sw/_glossary.md (binding; its last section settles "right hand" = kulia and mighty works = matendo ya nguvu) and all three _glossary_NT-*.md.
2. Read EVERY verse against ORIG in source/<Book>/<ch>.txt (BSB and KJV as guides). Look for: omitted or added words; wrong sense, tense, person, number, negation or subject; wrong noun-class agreement (the commonest Swahili fault: check every subject and object prefix and every possessive); wrong or drifting key terms and names; English word order or idiom; unnatural or archaic Swahili; quotation marks; capitals. Fix each fault in the book file.
3. Where the three sections' own glossaries differ on a term, choose by _glossary.md, then the more literal and common word, and write the choice in out/sw/_review_NT-<1|2|3>.md so the final pass can unify.
4. Open no Swahili Bible. If out/sw/_overlap.tsv exists, it lists verses of your books that came out nearly identical to an existing Bible: reword those from the Greek where another accurate, natural wording exists; leave them where the Greek allows only one way of saying it.
5. Log every change of meaning (reference, old, new, why) in _review_NT-<n>.md, and count faults by kind: serious / moderate / minor. Save after each chapter. Run python3 tools/check.py <Book> after each book. Keep scratch files in tools/rev-<n>/.
6. Work alone, start no agents, publish nothing. If stopped, continue from your log. Final reply under 120 words: books done, faults by severity, main doubts.
