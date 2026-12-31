// The Android app's content feed, part 1 of 2 (Phase 0 of the app kit; see docs/app-feed.md).
//
// The site build writes the files the app needs that only the build knows how to make:
//   /app/v1/lessons/index.json         every lesson, with its translated passage and heading
//   /app/v1/lessons/en/<docId>.html    the clean outline fragment (no page chrome, no figures, absolute links)
//   /app/v1/ui/strings-<lang>.json     interface strings, book names and default Bibles from study/i18n.js
//   /app/v1/ui/index.json              the interface languages
//   /app/v1/bibles.json                every free Bible the server stores, with its language, licence and notice
//   /app/v1/make-manifest.php          part 2: the cron job on the server that hashes the files and writes
//                                      the pack lists, the bundles and manifest.json (server/app/make-manifest.php)
//   /app/v1/manifest.schema.json       the manifest's JSON Schema
//   /app/v1/.htaccess                  cache rules, and no web access to the PHP script
//
// Nothing here changes an existing URL. Plain Node, no dependencies. Public domain (CC0).

import { readFile, writeFile, mkdir, copyFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import vm from 'node:vm';

const SITE = 'https://readinghisword.com';
const RTL = ['ar', 'ug'];

/* ------------------------------------------------------------------ */
/* Lessons                                                             */
/* ------------------------------------------------------------------ */

/** Root-relative links and images → absolute, so the fragment works inside the app. */
export function absolutize(html) {
  return String(html).replace(/\b(href|src)="\/(?!\/)/g, `$1="${SITE}/`);
}

/** The outline as the app shows it: the site's own outline HTML with its reference links, without the figures
    (the app places them from the figures pack by the same "near" rule) and with every link absolute. */
export function lessonFragment(l, linkRefs) {
  return `<article class="card outline" id="outline" data-id="${l.id}">${absolutize(linkRefs(l.html, l))}</article>\n`;
}

/** /app/v1/lessons/index.json: one entry per lesson, in series order (as the site lists them). */
export function lessonIndex(lib, { trMain, trHeading }) {
  const out = [];
  for (const s of lib.series) {
    s.lessons.forEach((l, i) => {
      const heading = l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? l.heading : '';
      const e = {
        id: l.id, series: s.slug, seriesTitle: s.title, seriesOrder: s.order, order: i + 1,
        date: l.date || '', passage: l.passage, heading, url: l.url,
        updated: l.modified ? new Date(Number(l.modified)).toISOString() : '',
      };
      const tr = {};
      for (const lang of Object.keys(l.tr || {}).sort()) tr[lang] = { passage: trMain(l, lang), heading: trHeading(l, lang) };
      if (Object.keys(tr).length) e.translated = tr;
      out.push(e);
    });
  }
  return out;
}

/* ------------------------------------------------------------------ */
/* Languages and Bibles, read from the Study Tools' own source          */
/* ------------------------------------------------------------------ */

/** Run study/i18n.js in a sandbox (no DOM) and read every language's strings, book names and default Bibles. */
export function loadI18n(src, enBooks = {}) {
  const store = {};
  const sandbox = {
    navigator: { languages: ['en'], language: 'en' },
    localStorage: { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } },
    document: { readyState: 'complete', documentElement: {}, querySelectorAll: () => [], getElementById: () => null, addEventListener() {} },
  };
  sandbox.window = sandbox;
  vm.runInNewContext(src, sandbox, { filename: 'study/i18n.js' });
  const I = sandbox.RHWI18N;
  const langs = [];
  for (const l of I.LANGS) {
    I.set(l.code);
    const books = {};
    for (const id of BOOK_IDS) books[id] = I.bookName(id, enBooks[id] || '');
    langs.push({ code: l.code, name: l.name, flag: l.flag, dir: RTL.includes(l.code) ? 'rtl' : 'ltr',
      strings: I.STR[l.code], books: Object.fromEntries(Object.entries(books).filter(([, v]) => v)), psalm: I.psalm(), defaultTr: I.defaultTr() });
  }
  return langs;
}

const BOOK_IDS = ('Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol Amo ' +
  'Oba Jon Mic Nam Hab Zep Hag Zec Mal Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev').split(' ');

/** A JavaScript literal that starts at `start` in `src` (an array or object), by bracket matching. */
function literalAt(src, start) {
  const open = src[start], close = open === '[' ? ']' : '}';
  let d = 0, q = null;
  for (let j = start; j < src.length; j++) {
    const c = src[j];
    if (q) { if (c === '\\') j++; else if (c === q) q = null; continue; }
    if (c === '"' || c === "'") q = c;
    else if (c === '/' && src[j + 1] === '/') j = src.indexOf('\n', j);
    else if (c === open) d++;
    else if (c === close && --d === 0) return vm.runInNewContext('(' + src.slice(start, j + 1) + ')');
  }
  throw new Error('Unclosed literal at ' + start);
}
function varLiteral(src, name) {
  const m = new RegExp(`var ${name}\\s*=\\s*`).exec(src);
  if (!m) throw new Error(`study/app.js: var ${name} not found`);
  return literalAt(src, m.index + m[0].length);
}

// Names of the eight English Bibles built into the chapter data (app.js has no LIVE entry for them).
const BUILTIN_NAMES = {
  KJV: ['King James Version (1769)', 'The King James Version (Authorized Version, 1769 Blayney text): public domain (Crown copyright in the UK).'],
  BSB: ['Berean Standard Bible', 'The Berean Standard Bible (BSB) was dedicated to the public domain on April 30, 2023.'],
  WEB: ['World English Bible', 'The World English Bible (WEB): public domain.'],
  ASV: ['American Standard Version (1901)', 'American Standard Version (1901): public domain.'],
  YLT: ["Young's Literal Translation (1898)", "Young's Literal Translation (1898): public domain."],
  Darby: ['Darby Translation (1890)', 'The Darby Translation (1890): public domain.'],
  Geneva: ['Geneva Bible (1599)', 'The Geneva Bible (1599): public domain.'],
  DRC: ['Douay-Rheims (Challoner)', 'Douay-Rheims Bible, Challoner revision (1752): public domain. Verse numbers aligned to the KJV here.'],
};

/** An SPDX-style licence id from a Bible's notice. */
export function licenseOf(notice) {
  const n = String(notice || '');
  if (/CC BY-SA 4\.0/.test(n)) return 'CC-BY-SA-4.0';
  if (/CC BY-ND 4\.0/.test(n)) return 'CC-BY-ND-4.0';
  if (/CC BY 4\.0/.test(n)) return 'CC-BY-4.0';
  return 'public-domain';
}


/** Bibles handed out as public domain whose status we could not confirm under US law: first published abroad after 1930
    (US copyright may have been restored in 1996), listed apart on /licenses/ and never labeled public domain. */
export const PD_UNCONFIRMED = ['MENGE', 'ZUR1931', 'PCV1939', 'PLATENSE', 'OGI', 'KRV', 'BBE', 'VI1934'];

/** Every Bible in the Study Tools with its class: pd, chk (unconfirmed), cc (open licence) or perm (by permission). */
export function bibleLicenses(appSrc) {
  const LIVE = varLiteral(appSrc, 'LIVE'), LOCALDIR = varLiteral(appSrc, 'LOCALDIR');
  const out = Object.entries(BUILTIN_NAMES).map(([id, [name]]) => ({ id, name, lang: 'en', cls: 'pd' }));
  for (const t of LIVE) {
    const cc = /CC BY(?:-SA|-ND)? 4\.0/.exec(t.notice || '');
    out.push({ id: t.id, name: t.name.replace(/ \((?:Spanish|French|German|Portuguese|Italian|Dutch|Polish|Ukrainian|Vietnamese|Swahili|Haitian Creole)\)$/, ''), lang: t.lang || 'en',
      cls: cc ? 'cc' : !LOCALDIR[t.id] ? 'perm' : PD_UNCONFIRMED.includes(t.id) ? 'chk' : 'pd', lic: cc ? cc[0] : '' });
  }
  return out;
}

/** /app/v1/bibles.json: every Bible the server stores as /study/<dir>/<Book>.json. Licensed (API-only) versions
    are left out; the app never stores them. `defaultFor` lists the interface languages whose default it is: the
    first stored version in that language's default list (the Study Tools' own order). English also gets the BSB
    as its bundled modern translation (Dick, Dec 20, 2026: "a modern free English Bible alongside the KJV"). */
export function bibleCatalog(appSrc, langs) {
  const LIVE = varLiteral(appSrc, 'LIVE'), LOCALDIR = varLiteral(appSrc, 'LOCALDIR'), BUILTINDIR = varLiteral(appSrc, 'BUILTINDIR');
  const dirOf = (id) => LOCALDIR[id] || BUILTINDIR[id] || null;
  const shortRe = /var TR_SHORT = (\{[^}]*\})/.exec(appSrc);
  const SHORT = shortRe ? literalAt(appSrc, shortRe.index + shortRe[0].indexOf('{')) : {};
  const list = [];
  for (const [id, [name, notice]] of Object.entries(BUILTIN_NAMES)) list.push({ id, dir: BUILTINDIR[id], lang: 'en', name, short: id, notice });
  for (const t of LIVE) {
    if (!LOCALDIR[t.id]) continue;
    list.push({ id: t.id, dir: LOCALDIR[t.id], lang: t.lang || 'en', name: t.name, short: SHORT[t.id] || t.id, notice: t.notice || `${t.name}: public domain.` });
  }
  const NT_ONLY = new Set(['BLT', 'OPLNT', 'ONPU', 'FEB']);
  for (const b of list) {
    b.license = licenseOf(b.notice);
    if (NT_ONLY.has(b.id) || /New Testament only/.test(b.name)) b.scope = 'nt';
    b.defaultFor = [];
  }
  const byId = Object.fromEntries(list.map((b) => [b.id, b]));
  for (const l of langs) {
    // A full Bible: a New Testament-only default (Portuguese BLT) passes to the next in the list.
    const first = (l.defaultTr || []).find((id) => dirOf(id) && byId[id] && !byId[id].scope);
    if (first) byId[first].defaultFor.push(l.code);
  }
  byId.BSB.bundled = true;
  byId.KJV.bundled = true;
  return list;
}

/* ------------------------------------------------------------------ */
/* Writing                                                             */
/* ------------------------------------------------------------------ */

/** Write every file of the app feed that the build makes into `out` (the _site folder). */
export async function writeAppFeed({ out, root, lib, all, linkRefs, trMain, trHeading, enBooks }) {
  const W = async (p, s) => { const f = join(out, 'app', 'v1', p); await mkdir(dirname(f), { recursive: true }); await writeFile(f, s); };

  for (const l of all) await W(`lessons/en/${l.id}.html`, lessonFragment(l, linkRefs));
  await W('lessons/index.json', JSON.stringify(lessonIndex(lib, { trMain, trHeading })));

  const langs = loadI18n(await readFile(join(root, 'study', 'i18n.js'), 'utf8'), enBooks);
  const bibles = bibleCatalog(await readFile(join(root, 'study', 'app.js'), 'utf8'), langs);
  const defaultBible = (code) => (bibles.find((b) => b.defaultFor.includes(code)) || {}).id || 'KJV';
  // Translated outlines: Portugal readers get the Brazilian Portuguese outlines (as on the site).
  const outlines = (code) => (code === 'en' ? 'en' : code === 'pt-PT' ? 'pt' : code);
  await W('ui/index.json', JSON.stringify({ format: 1, langs: langs.map((l) => ({ code: l.code, name: l.name, dir: l.dir,
    defaultBible: defaultBible(l.code), outlines: outlines(l.code), file: `strings-${l.code}.json` })) }));
  for (const l of langs) {
    await W(`ui/strings-${l.code}.json`, JSON.stringify({ format: 1, code: l.code, name: l.name, dir: l.dir, flag: l.flag,
      psalm: l.psalm, defaultTr: l.defaultTr, defaultBible: defaultBible(l.code), books: l.books, strings: l.strings }));
  }
  await W('bibles.json', JSON.stringify({ format: 1, bibles }, null, 1));

  for (const [from, to] of [['server/app/make-manifest.php', 'make-manifest.php'], ['server/app/manifest.schema.json', 'manifest.schema.json'],
    ['server/app/htaccess', '.htaccess']]) await copyFile(join(root, from), join(out, 'app', 'v1', to));
  console.log(`App feed: ${all.length} lesson fragments, ${langs.length} languages, ${bibles.length} Bibles → _site/app/v1/`);
}
