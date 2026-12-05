# Integration to-do (site changes on hold per Dick, Dec 5 00:43 — design work in another chat)

Before wiring anything: download the LIVE study files (index.html, app.js, i18n.js, ref.js, api.php, style.css,
commentary.html) from readinghisword.com/study/ and diff them against /home/claude/rhw/demo, so the other chat's
design changes are kept. Then apply the following on top of the live files.

Packs ready (data only, in /home/claude/langpacks): sw, ht, hi (+ ar when done). Already live: fr de zh pt pt-PT it nl pl uk vi.

## Per language
- **sw (Kiswahili):** Bible ONEN 611f8eb23aec8f13-01 (Biblica Neno 2015; notice "Biblica® Open Kiswahili Contemporary Version (Neno) © Biblica, Inc."). Flag: neutral text badge "Kiswahili" (East Africa, several countries) or Tanzania/Kenya — ask Dick. ref.js: accept "Samweli wa Kwanza / wa Pili / wa Tatu" (ordinal after the name) — optional.
- **ht (Kreyòl):** Bibles BIBLA (Bib La 1985, PD, server-hosted from langpacks/bibles/hat → study/hat/, add to api.php $LOCAL) first, then BSA = hatbsa 496cafdffc23197b-01 (Bib Sen An, CC BY-SA, label as exception). Flag: Haiti.
- **hi (हिन्दी):** Bibles IRV (1e8ab327edbce67f-01, CC BY-SA 4.0, label as exception) first, then HCV (2133003bb8b5e62b-01, Biblica). Flag: India.
  - ref.js key(): keep combining marks so Devanagari vowel signs survive: `/[^\p{L}\p{M}\p{N}]/gu` (fold() already strips U+0300–036F Latin/Cyrillic accents first). Re-run every language's test refs afterwards.
  - ref.js: map Devanagari digits ०–९ (U+0966–096F) to 0–9 (also Arabic-Indic ٠–٩ U+0660–0669 and ۰–۹ U+06F0–06F9 for Arabic) in splitInput/parseCJK.
  - After the key() fix, the agent's 2-letter Hindi abbreviations (यहो, यूह, यहे, यहू, नहे, नहू, फिलि, फिले) could be added back.
- **ar (العربية):** Bibles AVD (Smith–Van Dyck, PD, fully vocalized; server-hosted from langpacks/bibles/avd → study/avd/, add to $LOCAL; 1Ti 6 and 3Jn have one extra verse vs KJV) first, then ONAV (b17e246951402e50-01, Biblica). Flag: neutral "عربي" badge (many countries).
  - RTL layout: dir="rtl" on <html> when lang is ar; mirror toolbar/columns; flag menu on the left; previous/next arrows and → in strings flip; wrap Latin names in <bdi>; keep Hebrew/Greek/English cells LTR; Arabic fallback font (e.g. Noto Naskh Arabic / system).
  - key(): if marks are kept (Hindi fix), still strip Arabic tashkeel U+064B–0652, U+0670, hamza marks U+0654–0655 and tatweel U+0640 for matching.
  - ref.js: Arabic comma "،" → ","; Arabic-Indic digits; optional: ordinal after an abbreviation ("صم الأول"), digit after the name ("صم1"), Egyptian spellings "الاولي"/"الثانيه".

## General
- Run `python3 /home/claude/rhw/scripts/langpacks.py fr de zh pt pt-PT it nl pl uk vi sw ht hi ar` and `alias_check.py` with all codes.
- Add each Bible to LIVE in app.js (lang code!) and to $BIBLE / $LOCAL in api.php; add trShort labels.
- Bump ?v= strings; test each language in an iframe and restore Dick's rhw.lang / rhw.tr afterwards (he lost his saved translations once).
- Update claude/bible-study-expansion.md.
