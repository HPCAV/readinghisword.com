/* Reading His Word: the one service worker for the whole site (/, /lessons/, /series/, /study/ …).
 * Public domain (CC0). build/build.mjs copies this file to the site root and fills in VERSION and the
 * outline pages' asset list, so every build that changes them installs a new worker.
 *
 * Caches
 *   rhw-shell-<VERSION>  home, Lessons, the outline site's CSS/JS and icons; the Study Tools' page and scripts
 *   rhw-data-v1          Bible chapter, word-study and index JSON from /study/data/ (opened or saved)
 *   rhw-lessons-v1       lesson, series and resource pages, search.json, series.json
 *   rhw-pages-v1         other pages (about, commentators, verse.php answers, figures)
 *   rhw-fonts-v1         the site's fonts (self-hosted at /study/fonts/ since Dec 5, 2026; Google Fonts before)
 *   (rhw-data-v1 also holds the public-domain Bibles kept as /study/<dir>/<Book>.json and, when saved, the
 *    pronunciation recordings /study/audio/*.mp3, so the app works fully offline, e.g. for readers in China)
 *
 * NEVER CACHED: api.php (licensed translations: NIV, ESV, NASB, NLT) and the publishers' own servers. Their
 * terms forbid storing the text, so those requests are not even routed through this worker.
 *
 * Pages and scripts are network-first (a fresh copy whenever the network answers within a few seconds,
 * the saved copy otherwise), so a new deploy of /study/ shows up on the next visit with no version bump.
 * The outline site's CSS/JS carry a content hash (?v=…) and are cache-first.
 */
const VERSION = '__VERSION__';
const SHELL = 'rhw-shell-' + VERSION;
const DATA = 'rhw-data-v1';
const LESSONS = 'rhw-lessons-v1';
const PAGES = 'rhw-pages-v1';
const FONTS = 'rhw-fonts-v1';
const KEEP = [SHELL, DATA, LESSONS, PAGES, FONTS];

// Outline site: pages and hashed assets (filled in by the build)
const OUTLINE_SHELL = __OUTLINE_SHELL__;
// {lang: [site name, "couldn't reach the server", "Home"]}
const OFFLINE_WORDS = __OFFLINE_WORDS__;
// Study Tools (deployed separately to /study/): precached when present; a missing file doesn't stop the install
const STUDY_SHELL = ['/study/', '/study/app.js', '/study/ref.js', '/study/refpop.js', '/study/i18n.js', '/study/pwa.js', '/study/style.css', '/study/pwa.css',
  '/study/commentary.html', '/study/commentary.js', '/study/icons/favicon.svg', '/study/icons/apple-touch-icon.png', '/study/fonts/fonts.css'];
const STUDY_DATA = ['/study/data/meta.json', '/study/data/dick-index.json', '/study/data/dick-figures.json', '/study/data/sizes.json'];
const LESSON_INDEX = ['/search.json', '/series.json'];

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const shell = await caches.open(SHELL);
    await shell.addAll(OUTLINE_SHELL.map((u) => new Request(u, { cache: 'reload' })));
    const soft = (cache, list) => Promise.all(list.map((u) => cache.add(new Request(u, { cache: 'reload' })).catch(() => {})));
    await soft(shell, STUDY_SHELL);
    await soft(await caches.open(DATA), STUDY_DATA);
    await soft(await caches.open(LESSONS), LESSON_INDEX);
    // The first install takes over at once; later versions wait for the reader's "Update" (or the next visit).
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter((n) => n.startsWith('rhw-') && KEEP.indexOf(n) < 0).map((n) => caches.delete(n)));
    await self.clients.claim();
  })());
});

self.addEventListener('message', (event) => {
  const msg = event.data || {};
  if (msg.type === 'SKIP_WAITING') self.skipWaiting();
  if (msg.type === 'VERSION' && event.ports[0]) event.ports[0].postMessage({ version: VERSION });
});

function isLicensed(url) {
  return /\/api\.php$/i.test(url.pathname) || url.hostname === 'cdn.scripture.api.bible' || url.hostname.endsWith('api.bible') ||
    url.hostname === 'api.esv.org';
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (isLicensed(url)) return;                       // straight to the network, never stored
  if (url.protocol !== 'https:' && url.protocol !== 'http:') return;

  if (url.origin === self.location.origin) {
    const p = url.pathname;
    if (p === '/sw.js') return;
    if (p.startsWith('/study/data/')) { event.respondWith(staleWhileRevalidate(req, DATA, true)); return; }
    if (/^\/study\/[a-z0-9]+\/[1-3]?[A-Z][a-z]{1,2}\.json$/.test(p)) { event.respondWith(staleWhileRevalidate(req, DATA, true)); return; }
    if (p.startsWith('/study/fonts/')) { event.respondWith(cacheFirst(req, FONTS)); return; }
    if (p.startsWith('/study/audio/')) { event.respondWith(audio(req)); return; }
    if (/^(\/[a-z]{2}(-[a-z]{2})?)?\/(lessons|series|resources|l)\//.test(p) || /^(\/[a-z]{2}(-[a-z]{2})?)?\/(search|series)\.json$/.test(p)) {
      event.respondWith(networkFirst(req, LESSONS, 5000)); return;
    }
    // the outline site's hashed assets never change under the same URL; the Study Tools' ?v= stamps aren't hashes
    if (!p.startsWith('/study/') && req.mode !== 'navigate' && /\.(css|js|png|svg|ico|jpg)$/.test(p) && url.search) { event.respondWith(cacheFirst(req, SHELL)); return; }
    const inShell = OUTLINE_SHELL.indexOf(p) >= 0 || STUDY_SHELL.indexOf(p) >= 0 || (p === '/study/index.html');
    event.respondWith(networkFirst(req, inShell ? SHELL : PAGES, req.mode === 'navigate' ? 4000 : 3000, inShell));
    return;
  }
  if (url.hostname === 'fonts.googleapis.com') { event.respondWith(staleWhileRevalidate(req, FONTS)); return; }
  if (url.hostname === 'fonts.gstatic.com') { event.respondWith(cacheFirst(req, FONTS)); return; }
  // Anything else (third-party): leave it to the browser.
});

/* ---------- strategies ---------- */
function storable(res) {
  // Only full, readable answers; opaque (no-cors) responses can't be checked and cost quota in some browsers.
  return res && res.ok && res.status === 200 && (res.type === 'basic' || res.type === 'cors' || res.type === 'default');
}
function shellKey(req) {   // the Study Tools page and scripts are saved under their plain path (no ?v=)
  const u = new URL(req.url);
  return u.pathname === '/study/index.html' ? '/study/' : u.pathname;
}

// Pronunciations: from the saved copy when there is one (answering a media player's Range request with the part it
// asked for), otherwise from the network, keeping a copy.
async function audio(req) {
  const cache = await caches.open(DATA);
  const range = req.headers.get('range');
  const part = async (res) => {
    if (!range) return res;
    const buf = await res.arrayBuffer();
    const m = /bytes=(\d*)-(\d*)/.exec(range) || [];
    const start = m[1] ? +m[1] : 0, end = m[2] ? Math.min(+m[2], buf.byteLength - 1) : buf.byteLength - 1;
    return new Response(buf.slice(start, end + 1), { status: 206, headers: { 'Content-Type': 'audio/mpeg',
      'Content-Range': `bytes ${start}-${end}/${buf.byteLength}`, 'Content-Length': String(end - start + 1), 'Accept-Ranges': 'bytes' } });
  };
  const hit = await cache.match(req.url, { ignoreSearch: true });
  if (hit) return part(hit);
  try {
    const res = await fetch(req.url);
    if (storable(res)) cache.put(req.url, res.clone()).catch(() => {});
    return res.ok ? part(res) : res;
  } catch (e) { return new Response('', { status: 504 }); }
}

async function cacheFirst(req, name) {
  const cache = await caches.open(name);
  const hit = await cache.match(req) || await caches.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (storable(res)) cache.put(req, res.clone());
  return res;
}

async function staleWhileRevalidate(req, name, ignoreSearch) {
  const cache = await caches.open(name);
  const hit = await cache.match(req, { ignoreSearch: !!ignoreSearch });
  const net = fetch(req).then((res) => {
    if (storable(res)) cache.put(req, res.clone()).catch(() => {});
    return res;
  });
  if (hit) { net.catch(() => {}); return hit; }
  try { return await net; } catch (e) { return offlineResponse(req); }
}

async function networkFirst(req, name, timeoutMs, byPath) {
  const cache = await caches.open(name);
  const key = byPath ? shellKey(req) : req;
  const lookup = async () => (await cache.match(key, { ignoreSearch: !!byPath })) || (await caches.match(req, { ignoreVary: true })) ||
    (byPath ? await caches.match(key, { ignoreSearch: true }) : undefined);
  const net = fetch(req).then((res) => {
    if (storable(res)) cache.put(key, res.clone()).catch(() => {});
    return res;
  });
  let timer;
  const timeout = new Promise((resolve) => { timer = setTimeout(resolve, timeoutMs, null); });
  try {
    const res = await Promise.race([net, timeout]);
    if (res) { clearTimeout(timer); return res; }
    return (await lookup()) || await net;            // slow network: use the saved copy if there is one
  } catch (e) {
    clearTimeout(timer);
    const saved = await lookup();
    if (saved) return saved;
    if (req.mode === 'navigate') {   // a dropped connection is usually over in a moment: try twice more before giving up
      for (const ms of [500, 1500]) {
        await new Promise((resolve) => setTimeout(resolve, ms));
        try { const res = await fetch(req.url, { credentials: 'same-origin' }); if (res.redirected) return Response.redirect(res.url, 302); if (storable(res)) cache.put(key, res.clone()).catch(() => {}); return res; } catch (e2) { /* still no answer */ }
      }
    }
    return offlinePage(req);
  }
}

async function offlinePage(req) {
  if (req.mode === 'navigate') {
    const p = new URL(req.url).pathname;
    // The Study Tools page reads any passage it has saved, but only at its own address. Given in place of another page
    // (a commentator, a sermon) it finds neither its styles nor its data (Dick, Dec 31, 2026: a Korean page came up bare).
    const fallback = p === '/study/' || p === '/study/index.html' ? await caches.match('/study/', { ignoreSearch: true }) : null;
    if (fallback) return fallback;
  }
  return offlineResponse(req);
}

function offlineResponse(req) {
  if (req.mode === 'navigate') {
    // in the page's own language; the wording comes from build/islands/ (filled in by the build)
    const m = /^\/(?:study\/(?:commentators|preachers|sermons)\/)?([a-z]{2}(?:-[a-z]{2})?)\//.exec(new URL(req.url).pathname);
    const lang = m && OFFLINE_WORDS[m[1]] ? m[1] : 'en', [brand, text, home] = OFFLINE_WORDS[lang];
    return new Response('<!DOCTYPE html><html lang="' + lang + '"' + (lang === 'ar' || lang === 'ug' ? ' dir="rtl"' : '') + '><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' +
      '<title>' + brand + '</title><body style="font:17px/1.6 Georgia,serif;background:#f6f1e7;color:#23211d;padding:2rem;max-width:40rem;margin:auto">' +
      '<h1 style="color:#1f3a5f">' + brand + '</h1><p>' + text + '</p>' +
      '<p><button onclick="location.reload()" aria-label="Reload" style="font-size:1.6rem;line-height:1;padding:.5rem 1rem;border:0;border-radius:6px;background:#1f3a5f;color:#fff">↻</button></p>' +
      '<p><a style="color:#1f3a5f" href="' + (lang === 'en' ? '' : '/' + lang) + '/">' + home + '</a></p>' +
      '<script>addEventListener("online",function(){location.reload()})</script></body></html>',
      { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
  }
  return new Response('{"error":"offline"}', { status: 503, headers: { 'Content-Type': 'application/json' } });
}
