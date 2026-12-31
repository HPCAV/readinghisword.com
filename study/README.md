# Study Tools (/study/)

The source of the Bible study tool served at https://readinghisword.com/study/. The code and the site's
own texts are public domain (CC0). Bibles, notes, dictionaries and word data by others keep their own terms:
see ../LICENSE and https://readinghisword.com/licenses/.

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

## Server scripts and rules (added Dec 5, 2026)

- `api.php` fetches the licensed translations (keys read from `/home/readqrbm/rhw-keys.php`, which must
  never be committed) and serves the public-domain Bibles stored on the server (`$LOCAL`).
- `verse.php` (a single verse without JavaScript) and `gscan/make.php` (Gesenius page-scan images).
- `data/.htaccess`, `figures/.htaccess`, `gscan/.htaccess`.
- Public-domain Bibles on the server, one folder each with a README here (the per-book JSON stays out
  of git): `alm/`, `kp/`, `sv/`, and since Dec 5 `lsg/`, `ost/`, `pgr/`, `sbl/` (French), `cuvs/`, `cuvt/`,
  `wcb/` (Chinese), `riv/` (Italian), `ogi/`, `ufb/` (Ukrainian), `tkw/` (German), `ov/` (Dutch), `bpm/`
  (Portuguese), `bes/`, `blm/`, `bll/` (Spanish). They are made by `scripts/pd_bible.py` and
  `scripts/sword_export.py`; see `langpacks/bibles/MANIFEST.json`.
- The data build is in `scripts/` (`build.py` and helpers), `src/` and `langpacks/`.
