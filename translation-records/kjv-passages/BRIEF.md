# Passages in the KJV but not in the critical text: brief for one language <L>
Dick's rule (Dec 24, 2026): every passage that is in the KJV but not in the critical Greek text goes into our Bibles, with a footnote. (This replaces README rules that such verses stay blank.)

Read first: /home/claude/agents/bible-<L>/README.md, out/<L>/_glossary.md and any other _ files there about terms, names or style (for uz kk ky also the capitals decisions in /home/claude/agents/caps/BRIEF.md). Do NOT read or copy any copyrighted Bible in <L>. Translate freshly.

Input: /home/claude/tr/work-<L>.json, 138 entries in Bible order. Each has: ref; kind (V = whole verse missing now, W = words missing inside a verse); add_greek / add_kjv (the words to add; for V see kjv, and the Greek in /home/claude/agents/bible-sw/source/<Book>/<ch>.txt when it is there, otherwise the Textus Receptus as you know it); kjv; `current` = the live text of the verse; `before`/`after` = neighbours.

For each entry:
- W: write the whole verse with the missing words added, translated from the Greek behind the KJV, in the style, terms, capitals and quotation marks of the live text. Leave the rest of the verse word for word as it is, except the punctuation and capitals at the join, or a small change the added words make unavoidable (then give the reason in "why"). Match parallel passages already in this Bible (e.g. Mat 27:35 with Psa 22:18; Luk 11:2 with Mat 6:10; Mrk 15:28 with Isa 53:12; Act 9:5 with 26:14; Heb 7:21 with 7:17; Mrk 9:44/46/48 identical wording; full Bible in /home/claude/rhw/demo/<L>lv/, or /home/claude/sw_stage/swlv/ for sw). Close and open quotation marks correctly: if the speech ends now where words are added, move the closing mark, and check `after`.
- 1Jn 5:7–8 is rearranged by the longer text: write both verses naturally as the KJV has them ("why" is fine).
- If the live verse already has the words (or a proper equivalent, e.g. Luk 23:34, some smoothed phrases), keep the text and put the words that stand there in "added".
- V: the whole verse, no "-". "added": [].
- "added": the exact string(s), copied character for character from your text, without surrounding quotation marks or a final full stop/comma where possible. Usually one string; two or three only if the words are really apart. These strings are quoted in the footnote.
- No brackets, asterisks, italics or notes inside the text.

Also seven footnote templates in <L>, short, plain and natural, as in a printed Bible:
 V_early "Some early manuscripts do not have this verse." · V_most "Most Greek manuscripts do not have this verse." · W_early "Some early manuscripts do not have the words {X}." · W_most "Most Greek manuscripts do not have the words {X}." ({X} is replaced by the added words already in quotation marks; two strings are joined with " … "; build the sentence so no case ending has to attach to {X}) · Mrk16 "Some of the earliest manuscripts do not have 16:9–20." · Jhn8 "The earliest manuscripts do not have 7:53–8:11." · Luk22 "Some early manuscripts do not have verses 43 and 44."

Output /home/claude/tr/out/<L>.json (write it with a script in stages):
{"templates":{...7...},"verses":{"Mat 5:22":{"text":"…","added":["…"],"why":"only if needed"}, …138…}}
Then run python3 /home/claude/tr/check.py <L> until it says problems: 0. Then reread every verse once, slowly, against the Greek and the KJV, as a careful native editor: grammar, sense, reverential capitals as the glossary says, quotation marks. Fix what you find and run the check again.
Use your own scratch folder /home/claude/tr/scratch-<L>/ and change nothing outside it and out/<L>.json. Work alone; start no other agents. Finish with 5 lines or fewer: done, doubts by reference.
