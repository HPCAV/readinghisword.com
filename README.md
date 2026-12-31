# ReadingHisWord.com

A free library of Sunday School lesson outlines (public domain, CC0), pre-built as static pages. Works by others keep their own terms: see LICENSE.

- **Outlines** live in Google Drive (Southview Baptist Church › Sunday School Lessons). The Apps Script backend (`backend/Code.gs`) indexes them and serves them as JSON. It also handles reading-plan emails, sign-up, confirmation and unsubscribe.
- **The build** (`build/build.mjs`, Node 20+, no dependencies) fetches the library and every outline, then writes the whole site to `_site/`. Outlines are cached in `.cache/` and re-fetched only when the Google Doc has changed.
- **Deploys** run in GitHub Actions (`.github/workflows/build.yml`):
  - on every push to `main`
  - every hour at :23, to pick up new or edited outlines
  - on demand from Actions › Build and deploy site › Run workflow
  - The site is uploaded by FTPS to Namecheap (public_html). GitHub Pages was retired Dec 5, 2026.
- **Static files** are `style.css`, `site.js` (search, sign-up, print, and redirects for old `#/` links), `config.js` (backend URL), the icons, `dick-clark.jpg` and `LICENSE`. They're copied as-is. CSS/JS cache-busting is automatic.
- **Study resources** (for example, the Rulers of Israel chart) are defined in `build/resources.mjs`.

- **Languages:** the home, Lessons, Reading plan and About pages are built in every interface language the Study Tools offer (`build/i18n.mjs`, `build/langs.json`), at `/`, `/es/`, `/fr/` … `/pt-pt/`. Lessons, series and emails stay in English. A reader's choice is shared with the Study Tools (`rhw.lang`).
- **Share images** (`/og/*.png`) are drawn by `build/og.mjs` with headless Chrome and cached in `.cache/og`.
- **Plain-text outlines:** every lesson also has `outline.txt` (the "Download as text" button).
- **Study Tools source** is in `study/` (see `study/README.md`); `node scripts/check-study.mjs` checks it.
- **App feed** (`/app/v1/`, for the Android app): the build writes the lesson files and catalogs (`build/app-feed.mjs`), and a cron job on the server (`server/app/make-manifest.php`, deployed to `/app/v1/`) writes the pack lists, bundles and `manifest.json`. See `docs/app-feed.md`.

Build locally: `node build/build.mjs`, then serve `_site/` (for example, `python3 -m http.server -d _site`).

## URLs

| Page | URL |
|---|---|
| Home | `/` |
| Series | `/series/<slug>/` |
| Lesson | `/lessons/<yyyy-mm-dd>-<passage>/` |
| Stable lesson link used in emails | `/l/<docId>/` (redirects to the lesson) |
| Reading plan sign-up | `/subscribe/?start=<series-slug or docId>` |
| Email confirmation and opt-out | `/confirm/?t=…` and `/unsubscribe/?t=…` |
| Study resources | `/resources/<id>/` |

Old `/#/…` links redirect automatically.

### Small wording in every language (Dec 30, 2026)

`build/islands/en.json` holds the site's remaining small wording (confirmation and unsubscribe pages, privacy, the Android page, the Rulers of Israel chart, the confirmation and "series finished" emails, and the Study Tools' search, harmony, M'Cheyne and single-commentator pages); `build/islands/<code>.json` holds each translation with the same keys. The build uses them directly; `scripts/pages_data.mjs` turns them into `study/data/pages/<code>.json` for `study/pages.js`, and the build writes `/email/words/<code>.json` for the backend. Commentators' names: `build/commentators-i18n.json`. Series names: `build/series-i18n.json`. The search index for every language: `scripts/search_index.mjs langs`.
