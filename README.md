# ReadingHisWord.com

A public-domain library of Sunday School lesson outlines, pre-built as static pages.

- **Outlines** live in Google Drive (Southview Baptist Church › Sunday School Lessons). The Apps Script backend (`backend/Code.gs`) indexes them and serves them as JSON. It also handles reading-plan emails, sign-up, confirmation and unsubscribe.
- **The build** (`build/build.mjs`, Node 20+, no dependencies) fetches the library and every outline, then writes the whole site to `_site/`. Outlines are cached in `.cache/` and re-fetched only when the Google Doc has changed.
- **Deploys** run in GitHub Actions (`.github/workflows/build.yml`):
  - on every push to `main`
  - every hour at :23, to pick up new or edited outlines
  - on demand from Actions › Build and deploy site › Run workflow
  - Pages source is set to "GitHub Actions".
- **Static files** are `style.css`, `site.js` (search, sign-up, print, and redirects for old `#/` links), `config.js` (backend URL), the icons, `dick-clark.jpg`, `LICENSE` and `CNAME`. They're copied as-is. CSS/JS cache-busting is automatic.
- **Study resources** (for example, the Rulers of Israel chart) are defined in `build/resources.mjs`.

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
