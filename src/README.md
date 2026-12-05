# src/ — inputs for the Study Tools data build

`scripts/build.py` builds `study/data/` (about 380 MB, not in git) from these sources. Only the
hand-made parts are kept here; the downloaded sources (about 2 GB) are fetched again by the build
scripts.

| Folder | What | Where it comes from |
|---|---|---|
| `gesenius/tx/` | Letter-by-letter transcriptions of Gesenius (Aleph, leaves 20–115), one JSON per scan leaf; `METHOD.md` explains the method, `tools/` the helpers | Transcribed from the archive.org scans |
| `gesenius/entries.json` | The transcriptions joined into entries (`scripts/gesenius_join.py`) | Built |
| `gesenius/cols.json`, `scanwin.json` | Column boxes and entry start positions for the page-scan images | Built by `gesenius_cols.py` and `gesenius_windows.py` |
| `step/`, `strongs/`, `bdb/`, `abbott/`, `hebrewlexicon/`, `morphgnt/` (not in git) | Lexicons and tagged texts | STEPBible (CC BY), Open Scriptures, public-domain lexicons |
| `helloao/`, `dl/` (not in git) | Commentaries | HelloAO and CrossWire (public domain) |
| `rashi/` (not in git) | Rashi (Hebrew and Dick's English) | data.rashicommentary.com (CC0) |
| `ebible/` (not in git) | Public-domain Bibles | eBible.org |

The other-language public-domain Bibles that `study/api.php` serves from the server are made by
`scripts/pd_bible.py` (eBible.org) and `scripts/sword_export.py` (CrossWire SWORD modules), which
align every Bible to KJV verse numbers. See `langpacks/bibles/MANIFEST.json`.

Public domain (CC0).
