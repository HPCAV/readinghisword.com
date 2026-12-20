// The Android app's beta download (Dec 20, 2026): /app/ (the download page) and /app/beta/ (the files).
//
// Each beta is a GitHub Release of HPCAV/readinghisword-android with the assets latest.json,
// readinghisword-<version>.apk, readinghisword-beta.apk and readinghisword-<version>.apk.sha256
// (see the app repo's "Beta release" workflow). This module mirrors the newest one into the site, so readers
// download from readinghisword.com itself, and builds the page from its latest.json.
//
// - The app repo may be private: set the repository secret APP_RELEASES_TOKEN (fine-grained, read-only
//   Contents on readinghisword-android) and the build passes it in. With a public repo no token is needed.
// - The APK is checked against latest.json (size, SHA-256, application id, signing certificate) before it is
//   published. The last good beta is kept in .cache/appbeta/ (the build's cache), so the hourly build doesn't
//   download 25 MB each time, and a failed or missing release never breaks the site: the page keeps the last
//   good beta, or says "coming soon" if there has never been one.
// - /app/v1/ (the content feed, build/app-feed.mjs) is separate; nothing here touches it.
// Public domain (CC0).

import { mkdir, readFile, writeFile, copyFile, readdir, rm } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

const REPO = 'HPCAV/readinghisword-android';
const APP_ID = 'com.readinghisword.app';
const CERT = '29:8F:15:CF:75:40:76:AF:A4:98:E2:E6:F0:DB:7C:72:F8:45:69:73:F2:04:EB:22:C2:90:B9:93:C4:BF:85:4B';
const SITE = 'https://readinghisword.com';

const sha256 = (buf) => createHash('sha256').update(buf).digest('hex');

async function get(url, accept, ms) {
  const token = process.env.APP_RELEASES_TOKEN;
  const headers = { Accept: accept, 'User-Agent': 'readinghisword.com-build', 'X-GitHub-Api-Version': '2022-11-28' };
  if (token && url.startsWith('https://api.github.com/')) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(url, { headers, redirect: 'follow', signal: AbortSignal.timeout(ms) });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText} for ${url}`);
  return Buffer.from(await res.arrayBuffer());
}

/** The cached beta, if a good one has been mirrored before: { meta, apk } or null. */
async function cached(dir) {
  try {
    const meta = JSON.parse(await readFile(join(dir, 'latest.json'), 'utf8'));
    const apk = await readFile(join(dir, meta.file));
    return sha256(apk) === meta.sha256 ? { meta, apk } : null;
  } catch { return null; }
}

/** Fetch the newest release (or keep the cached one). Never throws. */
async function newestBeta(dir) {
  const have = await cached(dir);
  try {
    const rel = JSON.parse(await get(`https://api.github.com/repos/${REPO}/releases/latest`, 'application/vnd.github+json', 30000));
    const asset = (name) => (rel.assets || []).find((a) => a.name === name);
    const la = asset('latest.json');
    if (!la) throw new Error(`release ${rel.tag_name} has no latest.json`);
    const meta = JSON.parse(await get(la.url, 'application/octet-stream', 30000));
    if (meta.format !== 1) throw new Error(`latest.json format ${meta.format} (expected 1)`);
    if (meta.applicationId !== APP_ID) throw new Error(`applicationId ${meta.applicationId}`);
    if (String(meta.certSha256).toUpperCase() !== CERT) throw new Error('signing certificate changed; not publishing');
    if (!/^[a-z0-9._-]+\.apk$/i.test(meta.file || '') || !/^[0-9a-f]{64}$/.test(meta.sha256 || '')) throw new Error('bad file or sha256 in latest.json');
    if (have && have.meta.versionCode === meta.versionCode && have.meta.sha256 === meta.sha256) return have;
    const aa = asset(meta.file);
    if (!aa) throw new Error(`release ${rel.tag_name} has no ${meta.file}`);
    const apk = await get(aa.url, 'application/octet-stream', 300000);
    if (apk.length !== meta.size) throw new Error(`APK is ${apk.length} bytes, latest.json says ${meta.size}`);
    if (sha256(apk) !== meta.sha256) throw new Error('APK SHA-256 does not match latest.json');
    await rm(dir, { recursive: true, force: true });
    await mkdir(dir, { recursive: true });
    await writeFile(join(dir, meta.file), apk);
    await writeFile(join(dir, 'latest.json'), JSON.stringify(meta, null, 2) + '\n');
    console.log(`App beta: mirrored ${meta.versionName} (${meta.file}, ${apk.length} bytes)`);
    return { meta, apk };
  } catch (e) {
    console.log(`App beta: ${e.message}${have ? `; keeping ${have.meta.versionName}` : '; page shows "coming soon"'}`);
    return have;
  }
}

const HTACCESS = `# Android beta downloads (written by build/app-beta.mjs).
AddType application/vnd.android.package-archive .apk
<IfModule mod_headers.c>
  <FilesMatch "\\.apk$">
    Header set Content-Disposition "attachment"
    Header set Cache-Control "no-cache"
  </FilesMatch>
  <Files "latest.json">
    Header set Cache-Control "no-cache"
    Header set Access-Control-Allow-Origin "*"
  </Files>
</IfModule>
`;

/** Writes /app/ and /app/beta/ into the build output. `layout` and `esc` are the site's own (build.mjs). */
export async function writeAppBeta({ out, cacheDir, layout, esc }) {
  const beta = await newestBeta(join(cacheDir, 'appbeta'));
  const dir = join(out, 'app', 'beta');
  await mkdir(dir, { recursive: true });
  await writeFile(join(dir, '.htaccess'), HTACCESS);
  let m = null;
  if (beta) {
    m = beta.meta;
    const pub = { ...m, url: `${SITE}/app/beta/${m.file}` };
    await writeFile(join(dir, m.file), beta.apk);
    await writeFile(join(dir, 'readinghisword-beta.apk'), beta.apk);
    await writeFile(join(dir, m.file + '.sha256'), `${m.sha256}  ${m.file}\n`);
    await writeFile(join(dir, 'latest.json'), JSON.stringify(pub, null, 2) + '\n');
  }
  await mkdir(join(out, 'app'), { recursive: true });
  await writeFile(join(out, 'app', 'index.html'), page(m, layout, esc));
  return m;
}

function page(m, layout, esc) {
  const date = (iso) => new Date(iso).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'America/Chicago' });
  const h2 = (t) => `<h2 class="about-h">${t}</h2>`;
  const download = m
    ? `<p style="margin:26px 0 8px"><a class="btn" href="/app/beta/readinghisword-beta.apk" download>Download the beta for Android</a></p>` +
      `<p class="muted">Version ${esc(m.versionName)} · ${esc(date(m.published))} · ${(m.size / 1e6).toFixed(1)} MB · Android 7.0 or newer</p>` +
      (m.notes ? `<p><b>What’s new:</b> ${esc(m.notes)}</p>` : '') +
      h2('How to install') +
      '<ol><li>Tap <b>Download the beta for Android</b>. If your browser warns that this type of file can be harmful, tap <b>Download anyway</b>.</li>' +
      '<li>Open the downloaded file (from the notification, or from the <b>Downloads</b> app).</li>' +
      '<li>If Android says your browser isn’t allowed to install apps, tap <b>Settings</b>, turn on <b>Allow from this source</b>, and go back.</li>' +
      '<li>Tap <b>Install</b>, then <b>Open</b>.</li></ol>' +
      '<p>To update, download the newest beta here and install it over the old one. Your notes and downloads stay. (The app will also tell you when a newer beta is available.)</p>'
    : '<div class="card notice" style="margin:22px 0"><p><b>The Android beta is coming soon.</b> Check back here, or use readinghisword.com in your phone’s browser in the meantime.</p></div>';
  const body = '<article class="card prose"><h1>Reading His Word for Android (beta)</h1>' +
    '<p>Read the Bible, the outlines and your notes on your Android phone or tablet, even without internet. This is an early test version, before the app comes to Google Play.</p>' +
    download +
    h2('This is a beta') +
    '<p>Some things are still missing or may not work. If something goes wrong, write to <a href="mailto:play@readinghisword.com">play@readinghisword.com</a> and tell us what phone you have and what happened.</p>' +
    h2('Your data stays on your phone') +
    '<p>The app has no accounts and sends nothing about you anywhere. See our <a href="/privacy/">privacy page</a>.</p>' +
    h2('Coming to Google Play') +
    '<p>The app will also be on Google Play. You won’t need to uninstall the beta: the Play version updates it and keeps your notes.</p>' +
    h2('iPhone and iPad') +
    '<p>There is no iPhone app yet. Open readinghisword.com in Safari, tap <b>Share</b>, then <b>Add to Home Screen</b>, and it works like an app, offline too.</p>' +
    (m ? h2('Check the download (optional)') +
      `<p class="muted" style="overflow-wrap:anywhere">SHA-256: <code>${esc(m.sha256)}</code><br>Signing certificate SHA-256: <code>${CERT}</code></p>` : '') +
    '</article>';
  return layout({ path: '/app/', title: 'Android app (beta)', body,
    description: 'Download the beta of the Reading His Word app for Android: the Bible, the Sunday School outlines and your notes, even without internet.' });
}
