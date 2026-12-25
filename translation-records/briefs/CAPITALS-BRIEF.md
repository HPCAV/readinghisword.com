# Capital pronouns for God in the Liberty Versions (uz, kk, ky)
Dick's ruling (Dec 23, 2026): follow the language's own convention for reverential capitals. Published Christian literature in Uzbek, Kazakh and Kyrgyz capitalizes pronouns that refer to God. Our three Bibles were made in lower case; only the letter case changes now, never a word.

**Capitalize** every personal, possessive or reflexive pronoun (he, you, I, we, own/self) whose referent is God the Father, the LORD, Jesus Christ (at every point of the Gospels, whoever is speaking, friend or enemy, and in Old Testament words the New Testament or the passage itself plainly applies to the Messiah: Isa 9:6-7; 11:1-5; 42:1-7; 49:1-7; 50:4-9; 52:13-53:12; Psa 2:7-9; 110:1-4; Dan 7:13-14; Mic 5:2-5; Zec 9:9-10), or the Holy Spirit. Includes God or Christ speaking of himself ("Men", "Мен") and being addressed ("Sen", "Сен"), and "we/us" when God speaks (Gen 1:26, 3:22, 11:7, Isa 6:8).
**Don't capitalize:** people, angels (the angel of the LORD only where the text itself calls him the LORD or God), idols and false gods, Satan, false christs, Israel as servant; the psalmist's or prophet's own "I"; "ul/that" used to point at a thing; plural "themselves"; demonstratives.

Files in <lang>/parts/: `pN.txt` = verses to judge: reference, the verse with every pronoun numbered `[n]`, then the BSB, which capitalizes deity pronouns (helpful, not always right, and useless at the start of a sentence). `aN.txt` = verses already settled by script: `[n+]` = will be capitalized, `[n]` = will not; correct mistakes only.

Output: `<lang>/out/pN.txt`, one line per verse that has at least one capital: `Jhn 3:16|1,3` (numbers of the pronouns to capitalize); leave out verses with none. `<lang>/out/aN.txt`: one line for each verse you correct, giving the full right list (`Jon 2:8|` with nothing after the bar = none). Judge every verse yourself by reading it; don't decide by script. Unsure who is meant? Look at the chapter: /home/claude/agents/bible-<lang>/source/<Book>/<ch>.txt and out/<lang>/<Book>.json. Truly ambiguous: follow the BSB, and list the reference in `<lang>/out/unsure_N.txt`.
Work through the file in order with Read (offset/limit), appending results as you go, so nothing is lost if you are stopped. Change no Bible file. Start no agents, publish nothing. Final reply under 60 words.

## Added after Uzbek and Kazakh (consistency)
- Also capitalize: Psa 45:6-7 (the king addressed as God), Isa 61:1-3 (the one anointed), Psa 2:12.
- Leave lower case: Deu 18:15, 18:18 (the prophet), Num 24:17, 2Sa 7:14, Psa 22, Psa 72.
- Kyrgyz traps: "анда" = "then/there" and "ал" = "that" are not pronouns for God; "менен" is "with" (never listed); "ал жер/ал күн" = "that place/that day"; "ага" = "to him" only (also "elder brother").

## Tajik (tg), Dec 25
Same rules; read "Tajik" for "Uzbek, Kazakh and Kyrgyz". The Bible so far has every pronoun in lower case. Pronouns numbered: ӯ/вай, ту, ман/маро, худ, мо, and `он` before `ки` ("the One who": capital only where it is God or Christ himself, never for "whoever").
Traps: *худ* belongs to the subject of its clause: "Худо Писари худро фиристод" capital, "ҳар кас худро инкор кунад" not; *худи ӯ*: both alike. *мо* "we" of Christians stays small. The psalmist's *ман* and *маро* stay small beside *Ту* of God. "ҷони ман" said by God or Christ: capital. Suffixes (-аш, -ат, -ам) are never capitalized.
