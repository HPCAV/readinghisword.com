# Study Tools (/study/)

The source of the Bible study tool served at https://readinghisword.com/study/. Public domain (CC0),
except where a file or folder says otherwise (the Bible texts in alm/, kp/ and sv/ are public domain;
licensed translations are never stored here or on the server).

**This folder is not deployed by GitHub Actions.** The outline site's build ignores it, and its FTPS
deploy never touches /study/ on the server. The Study Tools are uploaded to
`/home/readqrbm/public_html/study` through cPanel. Before every upload:

1. Copy the changed files here and commit them, so GitHub always matches the live site.
2. Run `node scripts/check-study.mjs` (GitHub runs it too, on every push). Don't deploy if it fails.
3. Bump the `?v=` stamps in `index.html` and `commentary.html` for any changed JS or CSS.

## What's here (copied from the live site, Dec 5, 2026)

- `index.html`, `app.js`, `ref.js`, `i18n.js`, `pwa.js`, `pwa.css`, `style.css`: the app
- `commentary.html`, `commentary.js`: a commentary read on its own
- `commentators/`: the commentator pages and their portraits and title pages
- `icons/`, `favicon.ico`
- `alm/`, `kp/`, `sv/`: READMEs for the public-domain Bibles stored on the server (Almeida 1911,
  Kulish–Puluj 1905, Statenvertaling). The per-book JSON files are data and aren't kept here.
- `.htaccess`: cache rules for /study/

## Not here yet (to add)

- **Server scripts:** `api.php` (fetches the licensed translations, reading the keys from
  `/home/readqrbm/rhw-keys.php`, which must never be committed), `verse.php` (single verse without
  JavaScript) and `gscan/make.php` (Gesenius page-scan images).
- **The other server rules:** `data/.htaccess`, `figures/.htaccess`, `gscan/.htaccess`.
- **The data build:** `scripts/build.py` and its helpers, `src/` (Gesenius transcription and its tools),
  and `langpacks/` (interface language packs and `flags.json`). They live in the Claude workspace that
  built the Study Tools. Generated data (`data/`, `audio/`, `gscan/*.webp`, `figures/`, the Bible JSON)
  stays out of git; the scripts rebuild it.

## Decisions to keep

- English default translations: KJV, NIV, NASB, CSB (CSB replaced ESV, Dick, Dec 5, 2026), then BSB.
- No communist flags and no Russian flag anywhere on the site. Vietnamese uses the heritage flag
  (yellow with three red stripes); Chinese uses the red 中文 badge, not a national flag.
- No ads, ever (the ESV and API.Bible terms forbid them; Dick, Dec 5, 2026). A small donate link may be
  added later.
