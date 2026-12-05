# Gesenius transcription: method

This covers re-transcribing Gesenius' *Hebrew and Chaldee Lexicon* (Tregelles, 1857) from the page scans. It replaces the bad OCR in `../pages.json`. The pilot covered leaves 21–30 (pp. 2–11). Follow these steps exactly. You need no other context.

## 0. Setup (once per agent)

```bash
mkdir -p /home/claude/scans /home/claude/crops
T=/home/claude/rhw/src/gesenius/tx/tools        # helper scripts (no dependencies beyond Pillow/numpy)
```

Scripts in `tools/`:

| script | purpose |
|---|---|
| `layout.py` | finds the text block and the column gutter of a scan (projection profile) |
| `crop.py LEAF [bands=3] [scale=1.75]` | crops each column into overlapping bands → `$WORK/<leaf>{L,R}{1..n}.png`; records boxes in `$WORK/meta.json`. **Always set `WORK=/home/claude/w<your first leaf>`** so parallel agents never share files. Set `GUTTER=<x>` to override a wrong column split. |
| `zoom.py BAND[@DW] x0 y0 x1 y1 [BAND[@DW] …]` | re-crops a region **from the original scan** at 3× and stacks regions → `$WORK/zoom.png` (same `WORK` as crop.py). Coordinates are those you saw when you Read the band; give each band's displayed width as `BAND@DW` (the "displayed at WxH" note), or one env `DW` for all |
| `strongs.py HEAD …` | lists Strong's candidates whose consonants match (EXACT = pointing also matches) |
| `build_json.py LEAF` | converts `drafts/NNN.txt` → `leaf-NNN.json`, validates tags and Strong's syntax |

## 1. Per page procedure

1. **Download.** `curl -sL -o /home/claude/scans/n$L.jpg https://archive.org/download/hebrewchaldeelex00geseuoft/page/n$L.jpg`. The **`-L` is required**, because the URL redirects. Without it you get a 0-byte file. Printed page = leaf − 19.
2. **Crop.** `WORK=/home/claude/w$L python3 $T/crop.py $L 3 1.75`. That makes 3 bands per column, overlapping by 70 px, autocontrasted, sharpened, about 2000×1950 px. This is the sweet spot: the Read tool shows them nearly full size, and the pointing is legible. Using 4 bands at 2× gives no gain and costs 33% more Reads. Check the printed boxes: the gutter is usually at x≈1200–1270. If `layout.py` ever puts it outside 1100–1350, or a column looks cut off, re-run with `GUTTER=<x>` set to the real gap.
3. **Read** L1, L2, L3, then R1, R2, R3. Column order is left column top→bottom, then right column. The running head (e.g. `אבנט—אברהם`) and the page/Roman numeral are **not** transcribed.
4. **Transcribe** into `drafts/NNN.txt` (format below). Use the old OCR (`pages.json[leaf]`) only to cross-check English words and numbers. It is useless for Hebrew, Arabic and Syriac.
5. **Proofread (second pass).** Re-read the band images, looking only at Hebrew pointing and at numbers. For every Hebrew word where you hesitated, run `zoom.py` on it, several regions per call, and fix the draft. Typically you need 1–2 zoom sheets per page.
6. **Strong's.** Run `strongs.py` on all headwords in one call, then fill in the `@@` lines (rules in §4).
7. `python3 $T/build_json.py $L` must succeed. It asserts balanced `p/i/b/span/table/tr/td` tags and valid H-numbers.

## 2. Draft format (`drafts/NNN.txt`)

```
@@ cont|new | H0001,H0002 or - | exact|probable|none | <pointed headword>
<p>…html…</p>
<p>…</p>
@@ new | …
```

* The first block on a page is `cont` if the page starts mid-entry (no headword at the top of the left column). Its html holds only the continuation text. If an entry breaks mid-sentence at the foot of a page, end the html there without closing punctuation. The next page's `cont` block picks it up.
* A column break inside an entry needs no marker. Just keep writing; left→right column flow is continuous.

## 3. HTML conventions

| printed | markup |
|---|---|
| bold headword at the start of an entry | `<b>אָב</b>` (with a roman homograph number before it as printed: `I. <b>אָבַל</b>`) |
| italic (English glosses, Latin, *a*, *b* sub-letters) | `<i>…</i>` |
| letter-s p a c e d type (glosses inside quotations, e.g. “the m i g h t y one”) | `<span class="sp">…</span>` (**new class, see note**) |
| SMALL CAPITALS (root meanings, KAL/PIEL/HIPHIL…) | `<span class="sc">…</span>`, written in normal case: `<span class="sc">to mourn</span>`, `<span class="sc">Hiphil</span>` |
| paragraph / numbered sense on a new line `(2) …` | new `<p>` |
| genealogy tree / figure | `<table class="tree">…</table>`; pictures → `<span class="fig">[figure]</span>` |
| German in Fraktur | plain roman (no markup), with umlauts as printed: wälzen |
| `&c.` | `&amp;c.` |

* Hebrew is full Unicode with points and dagesh, as printed. Do not add or "correct" pointing. **Do** copy the printer's oddities (e.g. Gesenius writes `אֵבֻס`, `Job. 28:2`, `Deut 15:4`, `2 Macc. 26:6`).
* Maqqef is `־`. Write Ketiv/Qere notes like `(כ׳)` as printed.
* Arabic goes in Arabic script, with the harakat you can see. Syriac goes in Syriac script (U+0700 block): an unpointed transcription of the consonants is acceptable. Ethiopic goes in Ethiopic script (`አብን፡`).
* Greek is polytonic, as printed (ἅπαξ λεγόμ., κατ’ ἐξοχὴν).
* References: write `Gen. 28:13; 31:42` exactly as printed, abbreviations unchanged. Add a space after `i. q.`, `i. e.`, `pr. n.`, `comp.`, and use thin punctuation as printed.
* Typographic quotes: “ ” ‘ ’. Use an em-dash — for the printed dash.
* Bracketed American-edition / Tregelles additions `[ … ]` are part of the text. Keep them.
* Truly illegible: `[?]`. Do not guess silently.

## 4. Strong's mapping

* Compare the headword (consonants and pointing) with `strongs.py` output.
  * `exact`: the consonants and pointing match a Strong's lemma, and the gloss agrees.
  * `probable`: the consonants match, but the pointing differs (e.g. `אֲבַטִּיחִים` vs Strong's `אֲבַטִּחִים`), or it is a cross-reference stub (`אֻבָל see אוּבָל` → H0180), or it is a variant spelling treated by Strong's under another number (`אֲבִינֵר` → H0074).
  * `none` with `-`: roots marked "unused root" / "a root not used in Kal" that have no Strong's verb, and any entry with no match.
* Homographs: use the language (Chald./Ch. → `arc` lemma) and the gloss to choose. Strong's numbers run in nearly the same order as Gesenius, so the previous/next numbers on the page are a strong tie-breaker.
* Several numbers are allowed when Gesenius treats under one head what Strong's splits:
  * `אֶבֶן` → H0068, H0072 (Eben-ezer), H0237 (Ezel).
  * `אָבֵל` II → H0058, H0059 and the Abel-… place names H0062–H0067.
  * `אַבְרָהָם` → H0085, H0087 (Abram).
* Watch for Strong's lemmas that use U+05C7 qamets qatan. `strongs.py` normalizes this to qamets.
* Two Gesenius heads may legitimately share a number (`אֲבִיָּה` and `אֲבִיָּהוּ` are both H0029; `אֲבִיהַיִל`/`אֲבִיחַיִל` are both H0032).

## 5. JSON schema (`leaf-NNN.json`)

```json
{"leaf": 23, "page": 4,
 "entries": [
   {"head": "אֲבַדּוֹן", "strongs": ["H0011"], "match": "exact", "cont": false,
    "html": "<p><b>אֲבַדּוֹן</b> m.—(1) <i>destruction</i>, Job 31:12.</p>\n<p>(2) …</p>"}]}
```

`head` is the pointed headword as printed. For `cont` entries it repeats the head of the entry being continued, so that the join can be checked. All text is NFC.

## 6. Pitfalls found in the pilot

Hebrew letters (at this type size):
* **ב/כ** and **ג/נ**: the base stroke of ב and the foot of ג are tiny. Zoom when in doubt (e.g. `גַּרְטָל` misread as `נַּרְטָל`).
* **ד/ר**: check the corner. **ה/ח**: check the gap at the top left. **ו/ז/ן**: check the head. **ט/מ**, **ס/ם**: easy to swap in small type.
* Final forms (ך ם ן ף ץ) are easy to miss at the end of a line.

Vowels:
* **Patah/qamets**: the commonest error. In the pilot it caused `אַבִי` vs `אָבִי`, `אִבַּד` vs `אִבֵּד`, and `קַטָּל` vs `קְטָל`.
* **Segol/tsere**, **hireq vs. a speck of dirt**.
* Dagesh in begadkefat after a vowel is easily lost.
* Holem on ו vs shureq: zoom to check.
* **Do not normalize** to the Masoretic text you remember. Gesenius sometimes prints non-standard pointing or Kethiv forms. Transcribe what is printed.

Other scripts:
* Arabic vowel signs sit high above the line, and the crop can split them from their letters. Read the band whose overlap contains the whole line.
* Syriac words are frequently mis-shaped in the scan. Give the consonants. If unsure of a letter, use `[?]`.

Layout:
* The page often starts mid-entry (`cont`). The bottom-right of a page often ends mid-word: join the hyphenated word on the next page.
* German words are set in Fraktur (ſ, long-s ligatures): transcribe as modern roman letters.
* Letter-spaced emphasis is easy to mistake for italic. Italic slants; spaced type is upright roman with gaps.
* Diagrams (genealogy tree on p. 5, potter's-wheel figure on p. 8) are rare. Use the table/figure markup above.

Tooling:
* `curl` without `-L` silently saves an empty file.
* Reading band images costs context. Six band Reads plus 1–2 zoom sheets per page keeps an agent within budget for about 10–12 pages. Start a fresh agent after that.
