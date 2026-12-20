# The app feed (`/app/v1/`)

The Android app (HPCAV/readinghisword-android) never scrapes web pages. It reads a feed under
`https://readinghisword.com/app/v1/` that lists everything it can download as versioned **packs**. This is
Phase 0 of the app kit (`04-CONTENT-FEED.md`); this page describes what was actually built, where it differs
from the kit. Everything here is new paths only: no existing URL changed. Public domain (CC0).

## Two producers

1. **The site build** (`build/build.mjs` → `build/app-feed.mjs`, GitHub Actions, hourly at :23, uploaded by FTPS)
   writes what only the build knows:

   | File | What |
   |---|---|
   | `/app/v1/lessons/index.json` | Every lesson: `{id, series, seriesTitle, seriesOrder, order, date, passage, heading, url, updated, translated: {<lang>: {passage, heading}}}`, in the site's series order. `id` is the Google Doc id (stable; reader data uses `l:<id>`). `heading` is empty when it would only repeat the passage. `updated` is the Doc's modified time. |
   | `/app/v1/lessons/en/<docId>.html` | The outline as an HTML fragment: `<article class="card outline" id="outline" data-id="…">…</article>`, with the site's verse-reference links, **without** figures (place them from the `figures` pack, after the item whose text contains `near`, as the site does), every link absolute. |
   | `/app/v1/ui/index.json` | The 25 interface languages: `{code, name, dir, defaultBible, outlines, file}`. `outlines` is the outline language to use (`pt-PT` → `pt`); a language with no `outlines-<code>` pack in the manifest has no translations yet. |
   | `/app/v1/ui/strings-<lang>.json` | One language from `study/i18n.js`: `{code, name, dir, flag, psalm, defaultTr, defaultBible, books, strings}`. Missing strings fall back to English, as on the site. |
   | `/app/v1/bibles.json` | Every Bible the server stores as `/study/<dir>/<Book>.json` (65 today): `{id, dir, lang, name, short, notice, license, scope?, defaultFor[], bundled?}`. Licensed API-only versions are never listed. Show `notice` wherever the text is shown. |
   | `/app/v1/make-manifest.php`, `manifest.schema.json`, `.htaccess` | Copied from `server/app/`. |

2. **The server's cron job** (`/app/v1/make-manifest.php`, every hour at :45) hashes the files on the server and
   writes `/app/v1/packs/<id>.json`, `/app/v1/bundles/<id>-<version>.zip` and, last, `/app/v1/manifest.json`. It
   keeps a hash cache in `~/rhw-app-state/` (outside the docroot), so an hour with no changes hashes nothing and
   rewrites nothing (same bytes, same ETag). Pack lists and bundles reference the existing `/study/…` files;
   nothing is copied except into the bundles.

## Manifest

`GET /app/v1/manifest.json` (JSON Schema: `/app/v1/manifest.schema.json`, `server/app/manifest.schema.json`):

```json
{ "format": 1, "generated": "2026-12-20T02:45:03Z", "minAppVersion": 1, "site": "https://readinghisword.com",
  "packs": [ { "id": "bible-kjv", "kind": "bible", "lang": "en", "title": "King James Version (1769)",
               "version": "5f0c…(16 hex)", "bytes": 4372112, "files": 66, "list": "packs/bible-kjv.json",
               "base": "/study/kjv/", "default": "bundled", "requires": [], "license": "public-domain",
               "bundle": "bundles/bible-kjv-5f0c….zip", "bundleBytes": 1330000, "bundleHash": "<sha256>",
               "bibleId": "KJV", "short": "KJV", "defaultFor": ["en"] } ] }
```

- `version` = first 16 hex of SHA-256 over the pack list's lines `p<TAB>b<TAB>h` (sorted by `p`, joined with
  `\n`) followed by `\n` and `base`. `scripts/check-app-feed.mjs` recomputes it.
- `default`: `bundled` (ship in the APK, refresh from the feed), `auto` (download on first launch when it matches
  the reader's language: `outlines-<lang>`, the language's default Bible; also `sermons-index` and `bios`),
  `optional` (the reader chooses).
- Added to the kit's fields: `base` (so a client can work from the manifest alone), `bundleHash`, `bibleId`,
  `short`, `defaultFor`, `scope` (`nt` for New Testament-only Bibles), `book` (study packs), `machineTranslated`
  (translated outlines: show the AI-translation note), `retired`/`retiredAt`.
- `kind` adds `lessons`, `figures`, `plans`, `study-core`, `sermons-index`, `bios` to the kit's list.
- Gzip on the wire: the manifest is ~60–90 KB raw with every pack and bundle, ~10 KB compressed.

`GET /app/v1/packs/<id>.json`: `{ "id", "version", "base", "files": [ { "p": "Gen.json", "b": 208143, "h": "<sha256>" } ] }`.
A file's URL is `base + p`; `h` is the SHA-256 of its bytes as served (before any transfer encoding).

## Packs

| Pack id | Files | Default |
|---|---|---|
| `lessons-index` | `/series.json`, `/search.json`, `/app/v1/lessons/index.json` | bundled |
| `outlines-en` | `/app/v1/lessons/en/*.html` (350 lessons, ~3.3 MB) | bundled |
| `ui` | `/app/v1/ui/*.json`, `/app/v1/bibles.json` (~0.8 MB) | bundled |
| `figures` | `/study/data/dick-figures.json`, `/study/figures/**` | bundled |
| `plans` | `/study/data/extra/plans/*.json` (M'Cheyne; the existing JSON, so no new copy) | bundled |
| `study-core` | `/study/data/meta.json`, `/study/data/sizes.json` | bundled |
| `outlines-<lang>` | `/study/data/outlines/<lang>/*.html` + `index.json` (~3.1 MB each; e.g. `outlines-zh-tw`) | auto |
| `bible-<dir>` | `/study/<dir>/<Book>.json` (65 versions, 1–13 MB each) | KJV and BSB bundled; each language's default auto |
| `study-<book-slug>` | `/study/data/<slug>/<c>.json` (66 packs, 416 MB in all) | optional |
| `words` | `/study/data/words/*.json` (78 MB) | optional |
| `audio` | `/study/data/audio.json` + `/study/audio/*.mp3` (41 MB, 13,942 files; use the bundle) | optional |
| `dict` | `/study/data/dict/**/*.json` | optional |
| `topics` | `/study/data/topics/**/*.json`, `/study/data/extra/harmony.json` | optional |
| `images-<book-slug>` | `/study/data/images/bypassage/<slug>.json` + the thumbs it lists | optional |
| `sermons-index` | `/study/data/sermons/*.json` | auto |
| `sermons-by-<prefix>` | `/study/sermons/*.html`, grouped by the sermon id's prefix (`spurgeon-0660` → `sermons-by-spurgeon`), titled with the preacher's name from the passage indexes; no `lang` (many are in their original language) | optional |
| `sermons-<lang>` | `/study/sermons/<lang>/*.html` | optional |
| `bios` | `/study/commentators/**`, `/study/preachers/**` | auto |

Exact sizes for every pack: run `php ~/public_html/app/v1/make-manifest.php --report` on the server, or read
`bytes` in the manifest. Bundled in the APK: `lessons-index`, `outlines-en`, `ui`, `figures`, `plans`,
`study-core`, `bible-kjv`, `bible-bsb`: about 14 MB raw, about 5 MB zipped.

## Default Bible per language

The first version in each language's Study Tools default list (`defaultTr`) that the server stores as files and
that is a whole Bible. English bundles the KJV and the BSB.

| Lang | Default | | Lang | Default | | Lang | Default |
|---|---|---|---|---|---|---|---|
| en | KJV (+ BSB bundled) | | uk | OGI (Огієнко) | | ug | UMK |
| es | RVR1909 | | ru | SYN (Synodal) | | hi | IRV |
| pt, pt-PT | ALM1911 | | ht | BIBLA | | ta | TAIRV |
| fr | LSG | | sw | ONEN (Neno) | | te | TEIRV |
| it | RIV (Riveduta) | | am | OAB (ULB revised) | | zh | CUVS |
| de | LUT1912 | | yo | OYCB | | zh-TW | CUVT |
| nl | SV (Statenvertaling) | | ar | AVD (Van Dyck) | | ko | KRV |
| pl | UBG | | tl | ASD | | vi | VI1934 |

Portuguese (Brazil) lists BLT first, but BLT is New Testament only, so ALM1911 is the default whole Bible.
Spanish lists RVR1995 first, which is licensed (API-only), so RVR1909.

## `.rhwpack` (offline transfer) and bundles

A bundle is a `.rhwpack` holding one pack; the app's export makes the same layout with one or more packs:

```
rhwpack.json        {"format": 1, "app": "readinghisword", "created": ISO, "packs": [<manifest entry>, …]}
packs/<id>.json     each pack's list, exactly as served
<id>/<p>            every file of the pack, at its list path
```

A zip (JSON and HTML deflated, MP3 and images stored). Import verifies every file against `packs/<id>.json`; the
file may be older than the live manifest. Bundle names carry the pack version, so a bundle never changes; a
superseded bundle is deleted two days after it leaves the manifest.

## Versioning

- `format` changes only with incompatible manifest changes; the app refuses newer formats.
- Pack ids never change. A pack whose files disappear stays in the manifest for a year with `"retired": true`.
- Content URLs are permanent, as on the rest of the site.

## Checks

- `node scripts/test-app-feed.mjs`: end-to-end test on a small docroot (CI on every change to the feed's code).
- `node scripts/check-app-feed.mjs [--all] [--bundles]`: checks the live feed against the schema and downloads
  files to verify sizes and hashes (CI daily on a sample, Sundays every file).

## Deep links: `/.well-known/assetlinks.json`

`server/app/assetlinks.json` is the template (package `com.readinghisword.app`). The FTPS deploy never touches
`/.well-known/` (the certificate renewal files live there), so upload it through cPanel once the Play App Signing
and upload key fingerprints exist (Play Console › Test and release › App integrity), then check it with Google's
Digital Asset Links tester.
