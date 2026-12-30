# Tagalog sermons: fresh review of 60 paragraphs

Sample: serious 0, moderate 9, minor 6. All corrected in tl-fix.json, with the same faults found elsewhere by grep.
"(grep)" = outside the sample.

## Moderate (9 in sample)
- 0408 #23: "tungkod ng buhay" for "staff of life" (heard as a walking stick) -> "tinapay na bumubuhay sa tao"; also 0373 #2 (grep)
- 0408 #23: "biglang putulin" for "cut off" (heard as chopped up) -> "biglang kunin ng kamatayan" (recurring, A)
- 0054 #5: "ni parang walang kakayahang gumanti" (double negative, reverses the sense) -> "at parang walang kakayahang gumanti"
- chrysostom-4015 #14: "tayong mga alang-alang sa kanila" (us / them mixed up) -> "tayo na alang-alang sa atin"
- chrysostom-0050 #36: "na siya mismo ang dumulog" (broken relative clause) -> "na siya mismo ay dumulog doon"
- 0182 #21: "paglilingkod ngayong umaga" for the morning service -> "pagsamba"
- 1199 #6: "kasihan ng Diyos" for "inspired" (heard as "pitied") -> "patnubayan ng pagkasi ng Diyos"
- 2558 #44: "Hindi mo ito kailangang ipagyabang, kung hindi ay mawawala..." (says the opposite: lost if you do not boast) -> "kapag ipinagyabang mo ito, mawawala..."
- 0369 #26: "nakaupo sa ilalim ng gayong ministeryo" -> "laging nakikinig sa gayong ministeryo" (recurring, B)

## Minor (6 in sample)
- 0034 #13: "kutsara" alone for a trowel (= spoon) -> "kutsara ng kantero"
- 0228 #17: "bahaging-Tagapagligtas" -> "katulong na Tagapagligtas"
- 0349 #6: "natin" inside a prayer to God -> "namin"
- 0411 #30: "pagbabatian" (= greeting one another) -> "kagalakan"
- 0460 #1: "Ibigay natin ang ating mga tainga" -> "Pakinggan nating mabuti"
- 1910 #6: "ganap" (= perfect) for "just" -> "makatarungan"

## Items under "Also check"
- 0060 #21: added question and answer about coming by looking: removed. The paragraph still says "sa akin kayo tumingin" in the preacher's own words.
- 0139 #12: gloss "ang payak na wika ng ating bayan" removed.
- "Chief of sinners": no "pinuno / puno / pangulo ng mga makasalanan" anywhere; all say "pinakamasama sa mga makasalanan" or "pinakamakasalanan sa lahat".
- 0411 #2: the Tagalog does say "Knox". The English file prints "Omit", a scan error; Calvin's letter to John Knox fits, but this was not checked against a printed copy.
- whitefield-0021 and -0023 were finished while this review ran. Both pass check.py; only parts were read (about nine paragraphs of 0021; #5, #13, #15 of 0023). One correction: 0021 "nakumbinsi sa kasalanan" (can be heard as "talked into sin").

## Found by grep, outside the sample
- 1910 #3: added sentence "Sa buong lakas ng salita ng apostol..." removed. #6 gives the "made sin" wording in the preacher's own words.
- 0844 #12: "bituka ng ebanghelyo" (intestines of the gospel) -> "kaibuturan"; "masakit siyang lumabag" -> "lumabag siya nang nakapanlulumo". 0442 #7: "bituka ng lupa" -> "loob ng lupa"
- 0034 #19, 0066 #26: "multong pinahihirapan" (haunting ghosts) for the lost in hell -> "kaluluwang"
- 0530 #21: "mataas na kamay at nakaunat na bisig" (sin with a high hand) -> "lantaran at buong kapangahasan"
- 0060 #16: "nakabitin sa kanyang mga labi" (hung on his lips) -> "sabik na nakikinig sa bawat salita niya"

## Recurring faults
- A. "putulin" for people "cut off". Fixed: 0060 #1, 0077 #6, 0207, 0408 (3). Left where a tree, branch or limb is the picture.
- B. "sa ilalim ng" for "sit under" a preacher. Fixed: 0178, 0182, 0207 (2), 0369, 0530, 0592.

## Left alone, for information
- maclaren-1097 #28 has a short added link, "Tumingin lamang kayo sa kanya", because the ASD verse says "come", not "look". Without it the next sentence ("a look is a swift act") has nothing to refer to.
- 0279 #32 adds "Sa Bibliyang Ingles", needed because the point turns on the English word "let".
- 1006 #31 ("ang aking awit") and ryle-0411 #56 ("Ibig mo bang malaman kung nasa iyo ang Espiritu?") supply words missing from damaged English scans; check them against a printed copy.

## Last sermons (whitefield-0021, whitefield-0023)
Read: title, text, opening, middle paragraphs, close, against the English. Serious 0, moderate 0, minor 2. "Chief of sinners" as "pinuno ng mga makasalanan": none.
- minor 0023 ¶8: "Kung nakumbinsi ang mga magulang..., hindi ninyo kailanman" (jumps from "they" to "you") -> "hindi nila kailanman"
- minor 0023 ¶11: "na isang dapat pumasok sa paaralan" (broken joining) -> "bilang isang dapat pumasok sa paaralan"
