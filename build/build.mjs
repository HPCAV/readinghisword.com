// Static site generator for ReadingHisWord.com.
//
// Fetches the lesson library and rendered outlines from the Apps Script web app,
// then writes every page as plain HTML into _site/. Outlines are cached in .cache/
// and only re-fetched when the Google Doc has changed.
//
// Usage: node build/build.mjs   (Node 20+, no dependencies)

import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile, rm, copyFile, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { esc, dash, slugify, prettyDate, plainText } from './util.mjs';
import { RESOURCES, resourcesFor } from './resources.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, '_site');
const CACHE = join(ROOT, '.cache', 'lessons');
const SITE = 'https://readinghisword.com';
const SITE_NAME = 'Reading His Word';
const STATIC_FILES = ['style.css', 'site.js', 'config.js', 'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png',
  'icon-512.png', 'site.webmanifest', 'dick-clark.jpg', 'LICENSE', 'CNAME'];

/* ------------------------------------------------------------------ */
/* Fetching                                                            */
/* ------------------------------------------------------------------ */

async function apiUrl() {
  const cfg = await readFile(join(ROOT, 'config.js'), 'utf8');
  const m = cfg.match(/RHW_API\s*=\s*['"]([^'"]+)['"]/);
  if (!m) throw new Error('RHW_API not found in config.js');
  return m[1];
}

async function getJson(url, tries = 4) {
  let last;
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(url, { redirect: 'follow', signal: AbortSignal.timeout(90000) });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const d = await res.json();
      if (d && d.ok === false) throw new Error(d.error || 'API error');
      return d;
    } catch (e) {
      last = e;
      await new Promise((r) => setTimeout(r, 2000 * (i + 1)));
    }
  }
  throw new Error(`Fetch failed for ${url}: ${last && last.message}`);
}

async function mapLimit(items, limit, fn) {
  const out = new Array(items.length);
  let i = 0;
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (i < items.length) { const k = i++; out[k] = await fn(items[k], k); }
  }));
  return out;
}

async function loadLibrary(API) {
  const lib = await getJson(API + '?action=library');
  if (!lib.series || !lib.series.length) throw new Error('Library is empty; refusing to build.');
  const used = new Set();
  for (const s of lib.series) {
    s.lessons = s.lessons.map((l) => {
      const [id, date, passage, heading, modified] = l;
      let slug = slugify((date ? date + ' ' : '') + passage) || id;
      if (used.has(slug)) { let n = 2; while (used.has(slug + '-' + n)) n++; slug += '-' + n; }
      used.add(slug);
      return { id, date, passageRaw: passage, passage: dash(passage), heading: heading || '', modified: modified || '',
        series: s.title, seriesSlug: s.slug, url: `/lessons/${slug}/` };
    });
  }
  return lib;
}

async function loadOutlines(API, lessons) {
  await mkdir(CACHE, { recursive: true });
  let fetched = 0, reused = 0;
  await mapLimit(lessons, 6, async (l) => {
    const file = join(CACHE, l.id + '.json');
    if (existsSync(file)) {
      try {
        const c = JSON.parse(await readFile(file, 'utf8'));
        const fresh = l.modified ? c.modified === l.modified : process.env.REUSE_CACHE === '1'; // REUSE_CACHE: local testing only
        if (fresh && c.html) { l.html = c.html; reused++; return; }
      } catch { /* refetch */ }
    }
    const d = await getJson(API + '?action=lesson&id=' + encodeURIComponent(l.id));
    l.html = d.html || '';
    await writeFile(file, JSON.stringify({ modified: l.modified, html: l.html }));
    fetched++;
  });
  // Drop cache entries for lessons that no longer exist.
  const keep = new Set(lessons.map((l) => l.id + '.json'));
  for (const f of await readdir(CACHE)) if (!keep.has(f)) await rm(join(CACHE, f));
  console.log(`Outlines: ${fetched} fetched, ${reused} from cache`);
}

/* ------------------------------------------------------------------ */
/* Page shell                                                          */
/* ------------------------------------------------------------------ */

let ASSET_V = '';

function layout({ path, title, description, nav = '', body, type = 'website', noindex = false, head = '' }) {
  const fullTitle = title ? `${title} — ${SITE_NAME}` : `${SITE_NAME} — Sunday School Lesson Outlines`;
  const desc = description || 'A library of verse-by-verse Sunday School lesson outlines, free and in the public domain, with optional daily or weekly lesson emails.';
  const url = SITE + path;
  const navLink = (href, label, key) => `<a href="${href}"${nav === key ? ' class="active" aria-current="page"' : ''}>${label}</a>`;
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${esc(fullTitle)}</title>
  <meta name="description" content="${esc(desc)}">
  ${noindex ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${esc(url)}">`}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <meta name="theme-color" content="#1f3a5f">
  <meta property="og:site_name" content="${SITE_NAME}">
  <meta property="og:type" content="${type}">
  <meta property="og:title" content="${esc(title || SITE_NAME)}">
  <meta property="og:description" content="${esc(desc)}">
  <meta property="og:url" content="${esc(url)}">
  <meta property="og:image" content="${SITE}/icon-512.png">
  <meta name="twitter:card" content="summary">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/style.css?v=${ASSET_V}">
  ${head}
</head>
<body>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="/" aria-label="Reading His Word home">
        <img class="brand-mark" src="/favicon.svg" alt="" width="38" height="38">
        <span class="brand-text"><span class="wordmark">Reading His Word</span><span class="tagline">Sunday School outlines, verse by verse</span></span>
      </a>
      <nav class="nav">
        ${navLink('/', 'Library', 'home')}
        ${navLink('https://study.readinghisword.com/', 'Study', 'study')}
        ${navLink('/subscribe/', 'Subscribe', 'subscribe')}
        ${navLink('/about/', 'About', 'about')}
      </nav>
    </div>
  </header>

  <main id="app" class="wrap">
${body}
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p>“Thy word is a lamp unto my feet, and a light unto my path.” — Psalm 119:105 (KJV)</p>
      <p class="muted">ReadingHisWord.com and all of its content are released into the public domain (<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener">CC0</a>). Copy, share, adapt and distribute freely, no permission or credit needed.</p>
    </div>
  </footer>

  <script src="/config.js?v=${ASSET_V}"></script>
  <script src="/site.js?v=${ASSET_V}" defer></script>
</body>
</html>
`;
}

/* ------------------------------------------------------------------ */
/* Components                                                          */
/* ------------------------------------------------------------------ */

function lessonRow(l, showSeries) {
  return `<li><a class="lesson-row" href="${l.url}">` +
    `<span class="date">${esc(prettyDate(l.date, true))}</span>` +
    `<span class="title">${showSeries ? `<span class="series-name">${esc(l.series)}</span>` : ''}` +
    `<strong>${esc(l.passage)}</strong>${l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? ` <span>— ${esc(l.heading)}</span>` : ''}</span>` +
    '<span class="arrow" aria-hidden="true">→</span></a></li>';
}

function subscribeBlock(lib, selectedSlug) {
  const opts = lib.series.filter((s) => s.order < 1000).map((s, i) => {
    const sel = selectedSlug ? s.slug === selectedSlug : i === 0;
    return `<option value="${esc(s.slug)}"${sel ? ' selected' : ''}>${s.order < 900 ? esc(s.order) + '. ' : ''}${esc(s.title)} (${s.lessons.length} lessons)</option>`;
  }).join('');
  return '<section class="card subscribe" id="subscribe">' +
    '<div><span class="eyebrow">Free reading plan by email</span><h2>Work through the outlines at your own pace</h2>' +
    '<p>Choose a series and how often. You’ll get its outlines one at a time, in order, one a day or one a week. Your first lesson arrives as soon as you confirm. When you finish a series, we’ll invite you to pick your next one.</p></div>' +
    '<form class="sub-form" novalidate>' +
    '<input type="email" name="email" placeholder="you@example.com" autocomplete="email" required aria-label="Email address">' +
    `<label class="field"><span>Reading plan</span><select name="start">${opts}</select></label>` +
    '<div class="freq">' +
    '<label><input type="radio" name="frequency" value="weekly" checked>Weekly<small>One outline each week</small></label>' +
    '<label><input type="radio" name="frequency" value="daily">Daily<small>One outline each morning</small></label>' +
    '</div>' +
    '<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">' +
    '<button class="btn" type="submit">Start my reading plan</button>' +
    '<div class="form-msg" role="status"></div>' +
    '<noscript><p class="form-msg err">Sign-up needs JavaScript. Please enable it to start a reading plan.</p></noscript>' +
    '</form></section>';
}

function resourceLinks(seriesSlug, heading) {
  const rs = resourcesFor(seriesSlug);
  if (!rs.length) return '';
  return `<div class="card resources-card"><h4>${esc(heading)}</h4>` + rs.map((r) =>
    `<a class="resource-link" href="/resources/${esc(r.id)}/"><strong>${esc(r.title)}</strong><span>${esc(r.blurb)}</span></a>`).join('') + '</div>';
}

/* ------------------------------------------------------------------ */
/* Pages                                                               */
/* ------------------------------------------------------------------ */

function homePage(lib, all) {
  const dated = all.filter((l) => l.date).sort((a, b) => (a.date < b.date ? 1 : -1));
  const latest = dated[0];
  const current = lib.series[0];
  let body = '<section class="hero">' +
    '<div class="hero-text"><span class="eyebrow">Free to read · Free to share · Public domain</span>' +
    '<h1>Reading His Word,<br>verse by verse</h1>' +
    '<p>A growing library of Bible study outlines that walk through Scripture one verse at a time, with the original-language notes and cross-references used in class.</p>' +
    '<a class="btn" href="/subscribe/">Get the outlines by email</a></div>';
  if (latest) {
    body += `<a class="card feature" href="${latest.url}">` +
      `<div><span class="badge">Latest lesson</span><h2>${esc(latest.heading || latest.passage)}</h2>` +
      `<div class="passage">${esc(latest.passage)}</div>` +
      `<div class="muted" style="margin-top:6px;font-size:14px">${esc(latest.series)} · ${esc(prettyDate(latest.date))}</div></div>` +
      '<div class="go">Read the outline →</div></a>';
  }
  body += '</section>';
  body += '<div class="toolbar"><h2>The Library</h2>' +
    '<label class="search" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>' +
    '<input type="search" id="q" placeholder="Search lessons, books, passages…" aria-label="Search lessons"></label></div>' +
    '<div id="results" aria-live="polite"></div>';
  const yearRange = (s) => {
    const d = s.lessons.filter((l) => l.date);
    return d.length ? d[0].date.slice(0, 4) + (d[d.length - 1].date.slice(0, 4) !== d[0].date.slice(0, 4) ? '–' + d[d.length - 1].date.slice(0, 4) : '') : '';
  };
  const numbered = lib.series.filter((s) => s.order < 900);
  const extras = lib.series.filter((s) => s.order >= 900);
  body += '<div id="series-grid"><div class="grid">' + numbered.map((s) => {
    const range = yearRange(s);
    return `<a class="card series-card" href="/series/${esc(s.slug)}/">` +
      (s === current ? '<span class="badge">Current</span>' : '') +
      `<div class="num">${esc(s.order)}</div>` +
      `<h3>${esc(s.title)}</h3>` +
      `<div class="meta">${s.lessons.length} lesson${s.lessons.length === 1 ? '' : 's'}${range ? ' · ' + range : ''}</div></a>`;
  }).join('') + '</div>' +
    // Unnumbered groups (e.g. "Other Lessons") sit below the series as a slim strip.
    extras.map((s) => `<a class="card series-strip" href="/series/${esc(s.slug)}/">` +
      `<span><strong>${esc(s.title)}</strong><span class="meta">Stand-alone lessons outside the numbered series</span></span>` +
      `<span class="meta">${s.lessons.length} lesson${s.lessons.length === 1 ? '' : 's'}${yearRange(s) ? ' · ' + yearRange(s) : ''} <span aria-hidden="true">→</span></span></a>`).join('') +
    '</div>';
  body += subscribeBlock(lib);
  return layout({ path: '/', title: '', nav: 'home', body });
}

function seriesPage(s) {
  const body = `<div class="page-head"><div class="crumbs"><a href="/">Library</a>${s.order < 900 ? ' › Series ' + esc(s.order) : ''}</div>` +
    `<h1>${esc(s.title)}</h1><p>${s.lessons.length} lesson${s.lessons.length === 1 ? '' : 's'}</p></div>` +
    resourceLinks(s.slug, 'Study resources') +
    (s.lessons.length ? '<ul class="card lesson-list">' + s.lessons.map((l) => lessonRow(l, false)).join('') + '</ul>' : '<div class="card empty">No lessons yet.</div>');
  return layout({
    path: `/series/${s.slug}/`, title: s.title, body,
    description: `${s.title}: ${s.lessons.length} verse-by-verse Sunday School lesson outline${s.lessons.length === 1 ? '' : 's'}, free and in the public domain.`,
  });
}

function lessonPage(l, prev, next) {
  let pn = '';
  if (prev) pn += `<a href="${prev.url}"><small>← Previous</small>${esc(prev.passage)}</a>`;
  if (next) pn += `<a href="${next.url}"><small>Next →</small>${esc(next.passage)}</a>`;
  const title = l.passage + (l.heading && l.heading !== l.passageRaw ? ' — ' + l.heading : '');
  const body = `<div class="page-head"><div class="crumbs"><a href="/">Library</a> › <a href="/series/${esc(l.seriesSlug)}/">${esc(l.series)}</a></div>` +
    `<h1>${esc(l.passage)}</h1><p><time datetime="${esc(l.date)}">${esc(prettyDate(l.date))}</time></p></div>` +
    `<div class="reader"><article class="card outline">${l.html}</article>` +
    '<aside class="side">' +
    (pn ? `<div class="card pn"><h4>In this series</h4>${pn}</div>` : '') +
    resourceLinks(l.seriesSlug, 'Study resource') +
    '<div class="card js-only"><h4>Use this lesson</h4><button class="btn ghost block" type="button" data-print>Print outline</button></div>' +
    '<div class="card"><h4>Reading plan</h4><p style="margin:0 0 12px;font-size:14px" class="muted">Read the rest of this series by email, starting here, one a day or one a week.</p>' +
    `<a class="btn block" href="/subscribe/?start=${esc(l.id)}">Start from this lesson</a></div>` +
    '</aside></div>';
  const head = `<script type="application/ld+json">${JSON.stringify({
    '@context': 'https://schema.org', '@type': 'LearningResource', name: title, datePublished: l.date || undefined,
    isPartOf: { '@type': 'CreativeWorkSeries', name: l.series, url: `${SITE}/series/${l.seriesSlug}/` },
    author: { '@type': 'Person', name: 'Dick Clark' }, license: 'https://creativecommons.org/publicdomain/zero/1.0/',
    inLanguage: 'en', url: SITE + l.url,
  }).replace(/</g, '\\u003c')}</script>`;
  return layout({ path: l.url, title, type: 'article', body, head, description: plainText(l.html) || `${l.passage}: a Sunday School lesson outline.` });
}

function subscribePage(lib) {
  const body = '<div class="page-head"><div class="crumbs"><a href="/">Library</a> › Reading plan</div><h1>Outlines by email</h1>' +
    '<p>Free, and you can unsubscribe with one click from any email.</p></div>' +
    subscribeBlock(lib).replace('class="card subscribe"', 'class="card subscribe" style="margin-top:0"');
  return layout({ path: '/subscribe/', title: 'Reading plan', nav: 'subscribe', body,
    description: 'Get Sunday School lesson outlines by email, one a day or one a week, starting with any series or lesson. Free.' });
}

function tokenPage(action) {
  const title = action === 'confirm' ? 'Confirm subscription' : 'Unsubscribe';
  const body = `<div class="card notice" data-token-action="${action}"><h1>${esc(title)}</h1>` +
    `<p class="token-msg">${action === 'confirm' ? 'Confirming your reading plan…' : 'Processing your request…'}</p>` +
    '<noscript><p>This page needs JavaScript to finish. Please enable it and reload.</p></noscript>' +
    '<p style="margin-top:22px"><a class="btn" href="/">Browse the library</a></p></div>';
  return layout({ path: `/${action}/`, title, body, noindex: true });
}

function aboutPage() {
  const body = '<article class="card prose"><h1>About</h1>' +
    '<p>Reading His Word is a library of Sunday School lesson outlines written for an adult class at Southview Baptist Church in Lincoln, Nebraska. Each outline works through a passage verse by verse, noting the verse references along the way, with occasional Hebrew and Greek word studies and cross-references.</p>' +
    '<p>The series run through Genesis, the history of Israel, the Minor Prophets, the Gospels, and the Epistles. New lessons appear here automatically as they’re written.</p>' +
    '<p>To study along, <a href="/subscribe/">start a reading plan</a>: choose a series, and its outlines come to your inbox one at a time, daily or weekly. When you finish, you’ll be invited to choose another.</p>' +
    '<h2 class="about-h">About the author</h2>' +
    '<div class="author"><img src="/dick-clark.jpg" alt="Dick Clark" width="220" height="220">' +
    '<div><p><strong>Dick Clark</strong> trusted Christ as his Savior on January 27, 1986, shortly before his fifth birthday. He grew up in Slidell, Louisiana, the oldest of five sons of two New Orleans Baptist Theological Seminary graduates who raised their children to be active in the life of the church.</p>' +
    '<p>His first ministry was playing violin for special music at a small country church, and music has remained part of his service ever since. For years he and his family led monthly worship services for the residents of a Lincoln nursing and rehabilitation center.</p>' +
    '<p>At Southview Baptist Church he served as a deacon, led the church’s safety and security ministry, and taught an adult Sunday School class. The outlines in this library come from that class, and he continues to write them each week. He is a co-author of <em>Faith Seeking Freedom: Updated &amp; Expanded</em> (Libertarian Christian Institute, 2026), available on <a href="https://www.amazon.com/dp/B0GZV4J2FS" target="_blank" rel="noopener">Amazon</a>.</p>' +
    '<p>Dick and his wife have been married nearly nineteen years and have three children.</p></div></div>' +
    '<h2 class="about-h">Public domain</h2>' +
    '<p>Everything on this site, including every lesson outline and the site itself, is released into the public domain. You are free to use, copy, print, adapt, translate and distribute it, for any purpose, without asking permission or giving credit. Where a public-domain dedication isn’t legally recognized, the <a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener">CC0 1.0 Universal</a> waiver applies.</p>' +
    '</article>';
  return layout({ path: '/about/', title: 'About', nav: 'about', body,
    description: 'About Reading His Word, a public-domain library of Sunday School outlines from Southview Baptist Church in Lincoln, Nebraska, and its author, Dick Clark.' });
}

function resourcePage(id, r, lib) {
  const s = lib.series.find((x) => r.series.includes(x.slug));
  const crumbs = '<a href="/">Library</a>' + (s ? ` › <a href="/series/${esc(s.slug)}/">${esc(s.title)}</a>` : '') + ' › Study resource';
  const body = `<div class="page-head"><div class="crumbs">${crumbs}</div><h1>${esc(r.title)}</h1><p>${esc(r.blurb)}</p></div>` +
    `<article class="card resource">${r.render()}` +
    '<p class="no-print js-only" style="margin-top:28px"><button class="btn ghost" type="button" data-print>Print chart</button></p></article>';
  return layout({ path: `/resources/${id}/`, title: r.title, body, description: r.blurb });
}

function notFoundPage() {
  const body = '<div class="card notice"><h1>Page not found</h1><p>That page isn’t here. It may have moved when the site was reorganized.</p>' +
    '<p style="margin-top:22px"><a class="btn" href="/">Browse the library</a></p></div>';
  return layout({ path: '/404.html', title: 'Page not found', body, noindex: true });
}

/** Stable link for emails and old bookmarks: /l/<docId>/ → the lesson's page. */
function redirectPage(to) {
  return `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Redirecting…</title>` +
    `<meta name="robots" content="noindex"><link rel="canonical" href="${SITE}${to}">` +
    `<meta http-equiv="refresh" content="0; url=${to}"><script>location.replace(${JSON.stringify(to)}+location.search+location.hash)</script>` +
    `</head><body><p><a href="${to}">Continue to the lesson</a></p></body></html>`;
}

/* ------------------------------------------------------------------ */
/* Main                                                                */
/* ------------------------------------------------------------------ */

async function write(path, content) {
  const file = join(OUT, path.endsWith('/') ? path + 'index.html' : path);
  await mkdir(dirname(file), { recursive: true });
  await writeFile(file, content);
}

async function main() {
  const API = await apiUrl();
  const lib = await loadLibrary(API);
  const all = lib.series.flatMap((s) => s.lessons);
  await loadOutlines(API, all);

  const missing = all.filter((l) => !l.html);
  if (missing.length) throw new Error(`${missing.length} outlines came back empty; refusing to build.`);

  // Cache-busting version for CSS/JS from their contents.
  const h = createHash('sha256');
  for (const f of ['style.css', 'site.js', 'config.js']) h.update(await readFile(join(ROOT, f)));
  ASSET_V = h.digest('hex').slice(0, 10);

  await rm(OUT, { recursive: true, force: true });
  await mkdir(OUT, { recursive: true });
  for (const f of STATIC_FILES) await copyFile(join(ROOT, f), join(OUT, f));

  await write('/', homePage(lib, all));
  await write('/about/', aboutPage());
  await write('/subscribe/', subscribePage(lib));
  await write('/confirm/', tokenPage('confirm'));
  await write('/unsubscribe/', tokenPage('unsubscribe'));
  await write('/404.html', notFoundPage());

  for (const s of lib.series) {
    await write(`/series/${s.slug}/`, seriesPage(s));
    for (let i = 0; i < s.lessons.length; i++) {
      const l = s.lessons[i];
      await write(l.url, lessonPage(l, s.lessons[i - 1], s.lessons[i + 1]));
      await write(`/l/${l.id}/`, redirectPage(l.url));
    }
  }
  for (const [id, r] of Object.entries(RESOURCES)) await write(`/resources/${id}/`, resourcePage(id, r, lib));

  // Search index and old-link lookup (used by site.js).
  await write('/search.json', JSON.stringify(all.map((l) => ({
    id: l.id, u: l.url, p: l.passage, h: l.heading !== l.passageRaw ? l.heading : '', s: l.series, ss: l.seriesSlug, d: l.date,
  }))));

  // Sitemap and robots.
  const lastmod = (l) => (l.modified ? new Date(Number(l.modified)).toISOString().slice(0, 10) : l.date);
  const newest = all.map(lastmod).filter(Boolean).sort().pop();
  const urls = [['/', newest], ['/about/'], ['/subscribe/']]
    .concat(lib.series.map((s) => [`/series/${s.slug}/`, s.lessons.map(lastmod).filter(Boolean).sort().pop()]))
    .concat(all.map((l) => [l.url, lastmod(l)]))
    .concat(Object.keys(RESOURCES).map((id) => [`/resources/${id}/`]));
  await write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    urls.map(([u, d]) => `  <url><loc>${SITE}${u}</loc>${d ? `<lastmod>${d}</lastmod>` : ''}</url>`).join('\n') + '\n</urlset>\n');
  await write('/robots.txt', `User-agent: *\nAllow: /\nDisallow: /l/\nDisallow: /confirm/\nDisallow: /unsubscribe/\n\nSitemap: ${SITE}/sitemap.xml\n`);

  console.log(`Built ${all.length} lessons in ${lib.series.length} series → _site/`);
}

main().catch((e) => { console.error(e); process.exit(1); });
