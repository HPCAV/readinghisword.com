# Final test: whole chapters, heard blind (Swahili)
Your chapters are in tools/listentest/sample<n>.txt, drawn at random. Whole chapters, because single verses hide the commonest fault: a "he" that falls on the wrong person.
Read LISTENER.md (step 1, "Listen especially for", and the severity scale), README.md, out/sw/_glossary.md, _ot-terms.md. Open NO log (_review*, _final*, _blind*, tools/listen) and don't look at before_listen/.
1. Hear every verse of your chapters in Swahili only, as step 1 says, 3-4 chapters at a time; write suspicions to tools/listentest/j<n>.tsv after each batch before printing the next.
2. Then compare EVERY verse, not only the suspected ones, with ORIG and the BSB: omission, addition, wrong sense, wrong term, name or number. A choice bound in the glossary or terms file is no fault.
3. Before changing anything write out/sw/_listentest-<n>.md: every fault with reference, severity, now, should be, why. Serious = a hearer would believe something false or opposite in doctrine, fact or event. Moderate = meaning blurred or partly wrong, wrong term, or a grammar fault that stumbles. Minor = the rest. Neither soften nor pad. State the totals of verses by severity.
4. Then fix them (load fresh, change one verse, save at once) and search the whole Bible for repeats, fixing those too; log both. notes.json quotations must still match. tools/check.py at the end.
No other Swahili Bible, no agents, git or website. Final reply under 120 words: verses heard, serious/moderate/minor, serious references, sections where they cluster, repeats fixed.
