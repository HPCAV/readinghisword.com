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
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { esc, dash, slugify, prettyDate, plainText } from './util.mjs';
import { RESOURCES, resourcesFor } from './resources.mjs';
import { PREACHERS, PREACHERS_I18N, TRANSLATED, NATIVE, WRITINGS_UI } from './sermons.mjs';
import { goodNewsBody } from './gospel.mjs';
import { LANGS, strings, prefix, htmlLang, countLessons, fmt, dateIn, exampleRefs, locale } from './i18n.mjs';
import { outlineText } from './outline-text.mjs';
import { buildOgImages } from './og.mjs';
import { loadBible, bibleIndexPage, bibleBookPage, bibleChapterPage } from './bible.mjs';
import { writeAppFeed, bibleLicenses } from './app-feed.mjs';
import { writeAppBeta } from './app-beta.mjs';
const RHWPop = createRequire(import.meta.url)('../study/refpop.js');

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, '_site');
const CACHE = join(ROOT, '.cache', 'lessons');
const TR_CACHE = join(ROOT, '.cache', 'outlines-tr');
const OG_CACHE = join(ROOT, '.cache', 'og');
const SITE = 'https://readinghisword.com';
const SITE_NAME = 'Reading His Word';
const STATIC_FILES = ['style.css', 'site.js', 'config.js', 'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png',
  'icon-512.png', 'favicon.ico', 'manifest.json', 'dick-clark.jpg', 'LICENSE',
  'icons/icon-96.png', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-192.png', 'icons/maskable-512.png',
  // email header graphics, one per language (backend/Code.gs EMAIL_HEADERS_)
  'email/header-en.png', 'email/header-es.png', 'email/header-fr.png', 'email/header-de.png', 'email/header-zh.png', 'email/header-zh-tw.png', 'email/header-pt.png', 'email/header-pt-pt.png', 'email/header-it.png', 'email/header-nl.png', 'email/header-pl.png', 'email/header-uk.png', 'email/header-ru.png', 'email/header-vi.png', 'email/header-sw.png', 'email/header-ht.png', 'email/header-hi.png', 'email/header-ta.png', 'email/header-te.png', 'email/header-ko.png', 'email/header-am.png', 'email/header-yo.png', 'email/header-ar.png', 'email/header-tl.png', 'email/header-ug.png', 'email/header-bn.png', 'email/header-ha.png', 'email/header-ln.png', 'email/header-my.png', 'email/header-tk.png', 'email/header-tg.png', 'email/header-ky.png', 'email/header-kk.png', 'email/header-uz.png'];
// The whole site is one installable app: /manifest.json and /sw.js (scope /) cover /, /lessons/, /series/ and
// /study/ (the Study Tools, deployed separately to the same docroot; nothing here writes or deletes /study/).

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

/** The classic sermon pages in the Study Tools (built and uploaded separately, not in this repo), read from
    each preacher's live index so the sitemap lists them. A preacher whose index can't be read is skipped. */
async function sermonUrls() {
  const all = PREACHERS.concat(PREACHERS.filter((p) => p.more).map((p) => ({ id: p.more.idx, href: p.more.href })), NATIVE.map((n) => ({ id: n.id, href: `/study/sermons/${n.id}.html` })));
  const ids = new Set(all.map((p) => p.id));
  const out = new Set();
  for (const p of all) {
    try {
      const r = await fetch(SITE + p.href);
      if (!r.ok) continue;
      out.add(p.href);
      for (const m of (await r.text()).matchAll(/href="([a-z0-9-]+\.html)"/g)) if (!ids.has(m[1].slice(0, -5))) out.add('/study/sermons/' + m[1]);
    } catch (e) { console.warn('Sermon index unreadable:', p.href, e.message); }
  }
  console.log(`Sitemap: ${out.size} sermon pages`);
  return [...out].sort();
}

/** The Study Tools' commentator and preacher bios and the translated sermons (all built and uploaded separately),
    found by reading their live index pages so the sitemap lists them. An index that can't be read is skipped. */
async function studyUrls() {
  const out = new Set(), seen = new Set();
  const queue = ['/study/commentators/', '/study/preachers/'].concat(LANGS.filter((l) => l.code !== 'en').map((l) => `/study/sermons/${l.code.toLowerCase()}/`));
  const ok = /^\/study\/(commentators\/([a-z]{2,3}(-[a-z]+)?\/)?|preachers\/([a-z]{2,3}(-[a-z]+)?\/)?|sermons\/[a-z]{2,3}(-[a-z]+)?\/)([a-z0-9-]+\.html)?$/;
  while (queue.length) {
    const dir = queue.shift();
    if (seen.has(dir)) continue;
    seen.add(dir);
    try {
      const r = await fetch(SITE + dir);
      if (!r.ok) continue;
      out.add(dir);
      for (const m of (await r.text()).matchAll(/href="([^"#?]+)"/g)) {
        let u;
        try { u = new URL(m[1], SITE + dir); } catch { continue; }
        if (u.origin !== SITE || !ok.test(u.pathname)) continue;
        if (u.pathname.endsWith('/')) { if (!seen.has(u.pathname)) queue.push(u.pathname); } else out.add(u.pathname);
      }
    } catch (e) { console.warn('Study index unreadable:', dir, e.message); }
  }
  console.log(`Sitemap: ${out.size} Study Tools bio and translated-sermon pages`);
  return [...out].sort();
}

/** Spell out the few book abbreviations used in outline file names ("Gen 10" → "Genesis 10"), so titles,
    headings and descriptions match what people search for. Slugs keep the original wording, so URLs don't change. */
function fullBooks(p) {
  return String(p || '').replace(/\bGen\b\.?/g, 'Genesis').replace(/\bChron\b\.?/g, 'Chronicles').replace(/\bMatt\b\.?/g, 'Matthew');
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
      return { id, date, passageRaw: passage, passage: dash(fullBooks(passage)), heading: heading || '', modified: modified || '',
        series: s.title, seriesSlug: s.slug, slug, url: `/lessons/${slug}/` };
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

/** The translated outlines (TR_LANGS) from the Study Tools server: l.tr[lang] = the outline's HTML.
    A missing translation just means no translated page for that lesson. If the index can't be read at all,
    the build stops rather than deploy a site that has lost its translated pages. */
async function loadTranslations(lessons) {
  for (const lang of TR_LANGS) {
    // Portugal readers get the Brazilian Portuguese outlines (Dick, Dec 18, 2026)
    const base = `${SITE}/study/data/outlines/${TR_SRC[lang] || lang}/`;
    let idx;
    try { idx = await getJson(base + 'index.json'); }
    catch (e) {
      // A language whose translations aren't published yet (a 404, and none ever cached) just gets no pages;
      // any other failure still stops the build.
      const dir = join(TR_CACHE, lang);
      if (/HTTP 404/.test(e.message) && !(existsSync(dir) && (await readdir(dir)).length)) {
        console.log(`Translated outlines (${lang}): none published yet`); continue;
      }
      throw e;
    }
    const have = new Set(idx);
    await mkdir(join(TR_CACHE, lang), { recursive: true });
    let n = 0;
    await mapLimit(lessons.filter((l) => have.has(l.url)), 8, async (l) => {
      const key = l.url.replace(/^\/|\/$/g, '').replace(/\//g, '~');
      // Cached with the server's Last-Modified, so hourly builds mostly get a short "304 Not Modified".
      const file = join(TR_CACHE, lang, key + '.json');
      let c = null;
      if (existsSync(file)) { try { c = JSON.parse(await readFile(file, 'utf8')); } catch { c = null; } }
      for (let t = 0; t < 4; t++) {
        try {
          const r = await fetch(base + key + '.html', { headers: c && c.lm ? { 'If-Modified-Since': c.lm } : {} });
          if (r.status === 304 && c) { (l.tr = l.tr || {})[lang] = c.html; n++; return; }
          if (r.ok) {
            const h = await r.text();
            if (h.includes('outline')) {
              (l.tr = l.tr || {})[lang] = h; n++;
              await writeFile(file, JSON.stringify({ lm: r.headers.get('last-modified') || '', html: h }));
            }
            return;
          }
          if (r.status === 404) return;
        } catch { /* retry */ }
        await new Promise((res) => setTimeout(res, 1500 * (t + 1)));
      }
      throw new Error(`Could not fetch the ${lang} outline for ${l.url}`);
    });
    console.log(`Translated outlines (${lang}): ${n} of ${lessons.length}`);
  }
}

/* ------------------------------------------------------------------ */
/* Figures: maps, charts, pictures and lexicon notes made for the      */
/* outlines (study/data/dick-figures.json, built with the Study Tools). */
/* Each is placed after the outline item whose text contains "near",   */
/* the same rule the Study Tools use for Dick's commentary.            */
/* ------------------------------------------------------------------ */
let FIGURES = {};
async function loadFigures() {
  try { FIGURES = await getJson(SITE + '/study/data/dick-figures.json', 2); }
  catch (e) { FIGURES = {}; console.log('Figures: not loaded (' + e.message + '); lessons are built without them'); return; }
  console.log(`Figures: ${Object.values(FIGURES).reduce((n, v) => n + v.length, 0)} for ${Object.keys(FIGURES).length} lessons`);
}
const decodeText = (h) => h.replace(/<[^>]+>/g, '').replace(/&nbsp;|&#160;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
  .replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&#(\d+);/g, (m, n) => String.fromCodePoint(+n))
  .replace(/&#x([0-9a-f]+);/gi, (m, n) => String.fromCodePoint(parseInt(n, 16))).replace(/\s+/g, ' ');
/** Figures waiting for a lesson that isn't written yet are keyed by passage ("passage:gen-49") and carry {verse, word} in
    place of "near": they go to the item on that verse in whatever lesson covers the chapter. The Study Tools have the same
    rule (waitingFigures in study/app.js). */
function waitingFigures(html, url) {
  const u = /^\/lessons\/\d{4}-\d\d-\d\d-([a-z0-9]*[a-z]+)-(\d+)(?:-(\d+))?/.exec(url), out = [];
  if (!u) return out;
  for (const key of Object.keys(FIGURES)) {
    const k = /^passage:(.+)-(\d+)$/.exec(key);
    if (!k || k[1] !== u[1] || !(+k[2] === +u[2] || (+u[3] > +u[2] && +k[2] > +u[2] && +k[2] <= +u[3]))) continue;
    for (const f of FIGURES[key]) {
      const items = [...html.matchAll(/<(?:li|p)\b[^>]*>([\s\S]*?)(?=<(?:ol|ul)\b|<\/li>|<\/p>)/gi)].map((m) => decodeText(m[1]).trim()).filter(Boolean);
      const near = figureItem(items, f);
      if (near) out.push({ near, html: f.html });
    }
  }
  return out;
}
function figureItem(items, f) {
  const cites = (t) => [...t.matchAll(/\bvv?\.\s*(\d+)[a-z]?(?:\s*[–—-]\s*(\d+))?/g)].some((m) => +m[1] <= f.verse && f.verse <= +(m[2] || m[1]) && +(m[2] || m[1]) - m[1] < 5);
  const on = items.filter(cites), named = (t) => t.includes(f.word);
  return on.find(named) || on[on.length - 1] || items.filter(named).pop() || '';
}
function withFigures(html, url) {
  const figs = (FIGURES[url] || []).concat(waitingFigures(html, url));
  if (!figs.length) return html;
  for (const f of figs) {
    const near = f.near.replace(/\s+/g, ' ').trim();
    const fig = f.html.replace(/src="figures\//g, 'src="/study/figures/');
    const re = /<(li|p)\b[^>]*>/gi;
    let m, done = false;
    while (!done && (m = re.exec(html))) {
      const start = m.index + m[0].length;
      // the item's own text: up to its nested list or its end tag
      const stop = m[1].toLowerCase() === 'li' ? /<(?:ol|ul)\b|<\/li>/i : /<\/p>/i;
      const rest = html.slice(start), k = rest.search(stop);
      if (k < 0 || decodeText(rest.slice(0, k)).indexOf(near) < 0) continue;
      let at = start + k;
      if (m[1].toLowerCase() === 'p') at += 4;   // after </p>
      html = html.slice(0, at) + fig + html.slice(at);
      done = true;
    }
  }
  return html;
}

/* ------------------------------------------------------------------ */
/* Page shell                                                          */
/* ------------------------------------------------------------------ */

let ASSET_V = '';
let OG = new Set();          // names of the share images that exist (see build/og.mjs)

const CC0 = '<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener">CC0</a>';
const CC0_FULL = '<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener">CC0 1.0 Universal</a>';

/** The pages that exist in every interface language (English path → localized path). */
const LOCALIZED = ['/', '/lessons/', '/sermons/', '/subscribe/', '/about/', '/good-news/', '/licenses/'];
const altsFor = (path) => (LOCALIZED.includes(path)
  ? Object.fromEntries(LANGS.map((l) => [l.code, prefix(l.code) + path]))
  : TR_PAGES.has(path) ? { en: path, ...TR_PAGES.get(path) } : null);

/* Translated outlines on the lesson pages (Dick, Dec 9, 2026: "put my Hindi outlines on the Hindi lesson pages").
   The AI translations made for the Study Tools' commentary panel (/study/data/outlines/<lang>/, see
   claude/readinghisword-setup.md) also become /<lang>/lessons/<slug>/ and /<lang>/series/<slug>/ pages.
   TR_LANGS lists the languages that get them; TR_PAGES maps an English path to its translated copies. */
/** Right-to-left languages: <html dir="rtl">, mirrored arrows, number ranges kept in reading order. */
const RTL = new Set(['ar', 'ug']);
const TR_LANGS = ['es', 'fr', 'de', 'zh', 'zh-TW', 'pt', 'pt-PT', 'it', 'nl', 'pl', 'uk', 'ru', 'yo', 'ug', 'vi', 'sw', 'ht', 'tl', 'ha', 'ln', 'bn', 'my', 'uz', 'tk', 'tg', 'ky', 'kk', 'hi', 'ta', 'te', 'ko', 'ar', 'am'];
const TR_SRC = { 'pt-PT': 'pt' };
const TR_PAGES = new Map();
const TR = {
  es: { share: 'Compartir', note: 'Traducido del inglés con IA; el bosquejo en inglés es el original.', english: 'Leer en inglés', inSeries: 'En esta serie', prev: '← Anterior', next: 'Siguiente →', use: 'Usar esta lección', study: 'Estudiar {ref}', print: 'Imprimir bosquejo', series: 'Serie {n}', enOnly: 'solo en inglés', seriesNote: 'Las lecciones traducidas se abren en español; las demás, en inglés.', plan: 'Plan de lectura', planP: 'Reciba el resto de esta serie por correo, a partir de aquí.', planBtn: 'Empezar desde esta lección' },
  fr: { share: 'Partager', note: 'Traduit de l’anglais par IA ; le plan anglais est l’original.', english: 'Lire en anglais', inSeries: 'Dans cette série', prev: '← Précédent', next: 'Suivant →', use: 'Utiliser cette leçon', study: 'Étudier {ref}', print: 'Imprimer le plan', series: 'Série {n}', enOnly: 'en anglais seulement', seriesNote: 'Les leçons traduites s’ouvrent en français ; les autres en anglais.', plan: 'Plan de lecture', planP: 'Recevez la suite de cette série par e-mail, à partir d’ici.', planBtn: 'Commencer à cette leçon' },
  de: { share: 'Teilen', note: 'Mit KI aus dem Englischen übersetzt; die englische Gliederung ist das Original.', english: 'Auf Englisch lesen', inSeries: 'In dieser Reihe', prev: '← Zurück', next: 'Weiter →', use: 'Diese Lektion verwenden', study: '{ref} studieren', print: 'Gliederung drucken', series: 'Reihe {n}', enOnly: 'nur auf Englisch', seriesNote: 'Übersetzte Lektionen öffnen sich auf Deutsch, die übrigen auf Englisch.', plan: 'Leseplan', planP: 'Den Rest dieser Reihe per E-Mail erhalten, ab hier.', planBtn: 'Ab dieser Lektion beginnen' },
  zh: { share: '分享', note: '由人工智能从英文翻译；英文大纲为原文。', english: '阅读英文版', inSeries: '本系列', prev: '← 上一课', next: '下一课 →', use: '使用本课', study: '研读{ref}', print: '打印大纲', series: '第{n}系列', enOnly: '仅有英文', seriesNote: '已翻译的课程以中文打开，其余以英文打开。', plan: '读经计划', planP: '从这里开始，通过电子邮件接收本系列其余课程。', planBtn: '从本课开始' },
  'zh-TW': { share: '分享', note: '由人工智慧從英文翻譯；英文大綱為原文。', english: '閱讀英文版', inSeries: '本系列', prev: '← 上一課', next: '下一課 →', use: '使用本課', study: '研讀{ref}', print: '列印大綱', series: '第{n}系列', enOnly: '僅有英文', seriesNote: '已翻譯的課程以中文開啟，其餘以英文開啟。', plan: '讀經計畫', planP: '從這裡開始，透過電子郵件接收本系列其餘課程。', planBtn: '從本課開始',
    bible: '聖經引文：<cite>和合本</cite>（1919）。' },
  pt: { share: 'Compartilhar', note: 'Traduzido do inglês com IA; o esboço em inglês é o original.', english: 'Ler em inglês', inSeries: 'Nesta série', prev: '← Anterior', next: 'Próxima →', use: 'Usar esta lição', study: 'Estudar {ref}', print: 'Imprimir esboço', series: 'Série {n}', enOnly: 'só em inglês', seriesNote: 'As lições traduzidas abrem em português; as demais, em inglês.', plan: 'Plano de leitura', planP: 'Receba o restante desta série por e-mail, a partir daqui.', planBtn: 'Começar por esta lição' },
  'pt-PT': { share: 'Partilhar', note: 'Traduzido do inglês com IA; o esboço em inglês é o original.', english: 'Ler em inglês', inSeries: 'Nesta série', prev: '← Anterior', next: 'Seguinte →', use: 'Usar esta lição', study: 'Estudar {ref}', print: 'Imprimir esboço', series: 'Série {n}', enOnly: 'só em inglês', seriesNote: 'As lições traduzidas abrem em português; as restantes, em inglês.', plan: 'Plano de leitura', planP: 'Receba o resto desta série por e-mail, a partir daqui.', planBtn: 'Começar nesta lição' },
  it: { share: 'Condividi', note: 'Tradotto dall’inglese con l’IA; lo schema inglese è l’originale.', english: 'Leggi in inglese', inSeries: 'In questa serie', prev: '← Precedente', next: 'Successiva →', use: 'Usa questa lezione', study: 'Studia {ref}', print: 'Stampa lo schema', series: 'Serie {n}', enOnly: 'solo in inglese', seriesNote: 'Le lezioni tradotte si aprono in italiano, le altre in inglese.', plan: 'Piano di lettura', planP: 'Ricevi il resto di questa serie per e-mail, a partire da qui.', planBtn: 'Inizia da questa lezione' },
  nl: { share: 'Delen', note: 'Met AI uit het Engels vertaald; de Engelse schets is het origineel.', english: 'Lees in het Engels', inSeries: 'In deze reeks', prev: '← Vorige', next: 'Volgende →', use: 'Deze les gebruiken', study: '{ref} bestuderen', print: 'Schets afdrukken', series: 'Reeks {n}', enOnly: 'alleen in het Engels', seriesNote: 'Vertaalde lessen openen in het Nederlands, de overige in het Engels.', plan: 'Leesplan', planP: 'Ontvang de rest van deze reeks per e-mail, vanaf hier.', planBtn: 'Beginnen bij deze les' },
  pl: { share: 'Udostępnij', note: 'Przetłumaczono z angielskiego przy pomocy AI; oryginałem jest konspekt angielski.', english: 'Czytaj po angielsku', inSeries: 'W tej serii', prev: '← Poprzednia', next: 'Następna →', use: 'Użyj tej lekcji', study: 'Studiuj {ref}', print: 'Drukuj konspekt', series: 'Seria {n}', enOnly: 'tylko po angielsku', seriesNote: 'Przetłumaczone lekcje otwierają się po polsku, pozostałe po angielsku.', plan: 'Plan czytania', planP: 'Otrzymuj resztę tej serii e-mailem, zaczynając od tego miejsca.', planBtn: 'Zacznij od tej lekcji' },
  uk: { share: 'Поділитися', note: 'Перекладено з англійської за допомогою ШІ; оригінал — англійський конспект.', english: 'Читати англійською', inSeries: 'У цій серії', prev: '← Попередній', next: 'Наступний →', use: 'Використати цей урок', study: 'Вивчати {ref}', print: 'Надрукувати конспект', series: 'Серія {n}', enOnly: 'лише англійською', seriesNote: 'Перекладені уроки відкриваються українською, інші — англійською.', plan: 'План читання', planP: 'Отримуйте решту цієї серії електронною поштою, починаючи звідси.', planBtn: 'Почати з цього уроку' },
  ru: { share: 'Поделиться', note: 'Переведено с английского с помощью ИИ; оригинал — английский конспект.', english: 'Читать на английском', inSeries: 'В этой серии', prev: '← Предыдущий', next: 'Следующий →', use: 'Использовать этот урок', study: 'Изучать {ref}', print: 'Распечатать конспект', series: 'Серия {n}', enOnly: 'только на английском', seriesNote: 'Переведённые уроки открываются на русском, остальные — на английском.', plan: 'План чтения', planP: 'Получайте остальные уроки этой серии по электронной почте, начиная отсюда.', planBtn: 'Начать с этого урока',
    bible: 'Цитаты из Библии: <cite>Синодальный перевод</cite> (1876).' },
  yo: { share: 'Pín in', note: 'A fi AI túmọ̀ èyí láti èdè Gẹ̀ẹ́sì; ìlapa ẹ̀kọ́ ní èdè Gẹ̀ẹ́sì ni ojúlówó.', english: 'Ka á ní èdè Gẹ̀ẹ́sì', inSeries: 'Nínú ọ̀wọ́ yìí', prev: '← Èyí tí ó ṣáájú', next: 'Èyí tí ó tẹ̀lé e →', use: 'Lo ẹ̀kọ́ yìí', study: 'Kẹ́kọ̀ọ́ {ref}', print: 'Tẹ ìlapa ẹ̀kọ́ jáde', series: 'Ọ̀wọ́ {n}', enOnly: 'ní èdè Gẹ̀ẹ́sì nìkan', seriesNote: 'Àwọn ẹ̀kọ́ tí a ti túmọ̀ yóò ṣí ní èdè Yorùbá; àwọn yòókù ní èdè Gẹ̀ẹ́sì.', plan: 'Ètò kíkà', planP: 'Gba ìyókù ọ̀wọ́ yìí nípasẹ̀ ímeèlì, bẹ̀rẹ̀ láti ibí.', planBtn: 'Bẹ̀rẹ̀ láti ẹ̀kọ́ yìí',
    bible: 'Àwọn ẹsẹ Bíbélì: <cite>Bíbélì Mímọ́ ní Èdè Yorùbá Òde-Òní</cite> © Biblica, Inc., <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  ug: { share: 'ھەمبەھىرلەش', note: 'ئىنگلىزچىدىن سۈنئىي ئەقىل (AI) ئارقىلىق تەرجىمە قىلىندى؛ ئەسلى نۇسخىسى ئىنگلىزچە تېزىستۇر.', english: 'ئىنگلىزچە ئوقۇش', inSeries: 'بۇ يۈرۈشلۈكتە', prev: '→ ئالدىنقى', next: 'كېيىنكى ←', use: 'بۇ دەرسنى ئىشلىتىش', study: 'ئۆگىنىش: {ref}', print: 'تېزىسنى بېسىپ چىقىرىش', series: '{n}-يۈرۈشلۈك', enOnly: 'پەقەت ئىنگلىزچە', seriesNote: 'تەرجىمە قىلىنغان دەرسلەر ئۇيغۇرچە ئېچىلىدۇ، قالغانلىرى ئىنگلىزچە.', plan: 'ئوقۇش پىلانى', planP: 'بۇ يۈرۈشلۈكنىڭ قالغان دەرسلىرىنى مۇشۇ يەردىن باشلاپ ئېلخەت ئارقىلىق تاپشۇرۇۋېلىڭ.', planBtn: 'مۇشۇ دەرستىن باشلاش',
    bible: 'مۇقەددەس كالام نەقىللىرى: <cite>مۇقەددەس كالام</cite> © 2010 Mukeddes Kalam – Uyghur Bible Translation Committee، <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  vi: { share: 'Chia sẻ', note: 'Được dịch từ tiếng Anh bằng AI; dàn ý tiếng Anh là bản gốc.', english: 'Đọc bằng tiếng Anh', inSeries: 'Trong loạt bài này', prev: '← Bài trước', next: 'Bài sau →', use: 'Dùng bài học này', study: 'Nghiên cứu {ref}', print: 'In dàn ý', series: 'Loạt bài {n}', enOnly: 'chỉ có tiếng Anh', seriesNote: 'Các bài đã dịch mở bằng tiếng Việt; các bài khác bằng tiếng Anh.', plan: 'Kế hoạch đọc', planP: 'Nhận phần còn lại của loạt bài này qua email, bắt đầu từ đây.', planBtn: 'Bắt đầu từ bài này' },
  sw: { share: 'Shiriki', note: 'Imetafsiriwa kutoka Kiingereza kwa AI; muhtasari wa Kiingereza ndio asili.', english: 'Soma kwa Kiingereza', inSeries: 'Katika mfululizo huu', prev: '← Lililotangulia', next: 'Linalofuata →', use: 'Tumia somo hili', study: 'Jifunze {ref}', print: 'Chapisha muhtasari', series: 'Mfululizo {n}', enOnly: 'kwa Kiingereza tu', seriesNote: 'Masomo yaliyotafsiriwa yanafunguka kwa Kiswahili; mengine kwa Kiingereza.', plan: 'Mpango wa kusoma', planP: 'Pokea masomo yaliyobaki ya mfululizo huu kwa barua pepe, kuanzia hapa.', planBtn: 'Anza kwa somo hili',
    bible: 'Nukuu za Biblia: <cite>Neno: Biblia Takatifu</cite> © Biblica, Inc., <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  ht: { share: 'Pataje', note: 'Tradui soti nan angle avèk IA; plan an angle a se orijinal la.', english: 'Li l an angle', inSeries: 'Nan seri sa a', prev: '← Anvan', next: 'Apre →', use: 'Sèvi ak leson sa a', study: 'Etidye {ref}', print: 'Enprime plan an', series: 'Seri {n}', enOnly: 'an angle sèlman', seriesNote: 'Leson ki tradui yo louvri an kreyòl; lòt yo an angle.', plan: 'Plan lekti', planP: 'Resevwa rès seri sa a pa imèl, kòmanse isit la.', planBtn: 'Kòmanse ak leson sa a' },
  tl: { share: 'Ibahagi', note: 'Isinalin mula sa Ingles gamit ang AI; ang balangkas sa Ingles ang orihinal.', english: 'Basahin sa Ingles', inSeries: 'Sa seryeng ito', prev: '← Nakaraan', next: 'Susunod →', use: 'Gamitin ang araling ito', study: 'Pag-aralan ang {ref}', print: 'I-print ang balangkas', series: 'Serye {n}', enOnly: 'sa Ingles lamang', seriesNote: 'Bumubukas sa Tagalog ang mga araling naisalin na; ang iba ay sa Ingles.', plan: 'Plano sa pagbabasa', planP: 'Tanggapin sa email ang mga natitirang aralin ng seryeng ito, simula rito.', planBtn: 'Magsimula sa araling ito',
    bible: 'Mga sipi ng Bibliya: <cite>Ang Salita ng Diyos</cite> © Biblica, Inc., <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  ha: { share: 'Ku raba', note: 'An fassara daga Turanci da taimakon AI; tsarin darasin na Turanci shi ne na ainihi.', english: 'Ku karanta a Turanci', inSeries: 'A cikin wannan jeri', prev: '← Na baya', next: 'Na gaba →', use: 'Ku yi amfani da wannan darasi', study: 'Ku yi nazarin {ref}', print: 'Ku buga tsarin darasin', series: 'Jeri na {n}', enOnly: 'a Turanci kaɗai', seriesNote: 'Darussan da aka fassara suna buɗewa a Hausa; sauran suna buɗewa a Turanci.', plan: 'Tsarin karatu', planP: 'Ku karɓi sauran darussan wannan jeri ta imel, farawa daga nan.', planBtn: 'Ku fara da wannan darasi', bible: 'Ambato daga Littafi Mai Tsarki: <cite>Littafi Mai Tsarki, Sabon Rai Don Kowa</cite> © Biblica, Inc., <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  ln: { share: 'Kabola', note: 'Ebongolami wuta na Lingelesi na lisungi ya AI; makomi ya Lingelesi nde ya ebandeli.', english: 'Tanga na Lingelesi', inSeries: 'Na molongo oyo ya mateya', prev: '← Oyo eleki', next: 'Oyo elandi →', use: 'Salela liteya oyo', study: 'Yekola {ref}', print: 'Bimisa liteya na papye', series: 'Molongo {n}', enOnly: 'kaka na Lingelesi', seriesNote: 'Mateya oyo ebongolami efungwamaka na Lingala; oyo mosusu efungwamaka na Lingelesi.', plan: 'Mwango ya botangi', planP: 'Zwa mateya mosusu ya molongo oyo na email, kobanda awa.', planBtn: 'Banda na liteya oyo', bible: 'Maloba ya Biblia: <cite>Mokanda na Bomoi</cite> © Biblica, Inc., <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  bn: { share: 'শেয়ার করুন', note: 'AI-এর সাহায্যে ইংরেজি থেকে অনূদিত; ইংরেজি রূপরেখাটিই মূল।', english: 'ইংরেজিতে পড়ুন', inSeries: 'এই ধারাবাহিকে', prev: '← আগের', next: 'পরের →', use: 'এই পাঠটি ব্যবহার করুন', study: '{ref} অধ্যয়ন করুন', print: 'রূপরেখাটি প্রিন্ট করুন', series: 'ধারাবাহিক {n}', enOnly: 'কেবল ইংরেজিতে', seriesNote: 'অনূদিত পাঠগুলি বাংলায় খোলে; অন্যগুলি ইংরেজিতে খোলে।', plan: 'পাঠ-পরিকল্পনা', planP: 'এখান থেকে শুরু করে এই ধারাবাহিকের বাকি পাঠগুলি ইমেলে পান।', planBtn: 'এই পাঠ দিয়ে শুরু করুন', bible: 'বাইবেলের উদ্ধৃতি: <cite>ইন্ডিয়ান রিভাইজড ভার্সন (IRV) বাংলা</cite>, 2019 © Bridge Connectivity Solutions, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>।' },
  my: { share: 'မျှဝေရန်', note: 'AI အကူအညီဖြင့် အင်္ဂလိပ်ဘာသာမှ ပြန်ဆိုထားသည်; အင်္ဂလိပ်သင်ခန်းစာ အကျဉ်းချုပ်သည် မူရင်း ဖြစ်သည်။', english: 'အင်္ဂလိပ်ဘာသာဖြင့် ဖတ်ရန်', inSeries: 'ဤသင်ခန်းစာတွဲ၌', prev: '← ယခင်', next: 'နောက် →', use: 'ဤသင်ခန်းစာကို အသုံးပြုရန်', study: '{ref} ကို လေ့လာရန်', print: 'သင်ခန်းစာ အကျဉ်းချုပ်ကို ပုံနှိပ်ရန်', series: 'သင်ခန်းစာတွဲ {n}', enOnly: 'အင်္ဂလိပ်ဘာသာဖြင့်သာ', seriesNote: 'ဘာသာပြန်ပြီးသော သင်ခန်းစာများသည် မြန်မာဘာသာဖြင့် ပွင့်မည်; အခြားသင်ခန်းစာများသည် အင်္ဂလိပ်ဘာသာဖြင့် ပွင့်မည်။', plan: 'ဖတ်ရှုမှု အစီအစဉ်', planP: 'ဤနေရာမှစ၍ ဤသင်ခန်းစာတွဲ၏ ကျန်သော သင်ခန်းစာများကို အီးမေးလ်ဖြင့် ရယူပါ။', planBtn: 'ဤသင်ခန်းစာဖြင့် စတင်ရန်', bible: 'ကျမ်းစာကိုးကားချက်များ: <cite>ယုဒသန် မြန်မာကျမ်းစာ</cite> (1835)၊ အများပိုင် (public domain)။' },
  kk: { share: "Бөлісу", note: "Ағылшын тілінен жасанды интеллекттің (AI) көмегімен аударылған; түпнұсқасы — ағылшынша конспект.", english: "Ағылшынша оқу", inSeries: "Осы топтамада", prev: "← Алдыңғы", next: "Келесі →", use: "Осы сабақты пайдалану", study: "Зерттеу: {ref}", print: "Конспектіні басып шығару", series: "{n}-топтама", enOnly: "тек ағылшын тілінде", seriesNote: "Аударылған сабақтар қазақ тілінде, қалғандары ағылшын тілінде ашылады.", plan: "Оқу жоспары", planP: "Осы сабақтан бастап топтаманың қалған сабақтарын электрондық пошта арқылы алыңыз.", planBtn: "Осы сабақтан бастау", bible: "Киелі кітаптан алынған дәйексөздер: <cite>RHW Kazakh Liberty Version</cite> (2026), қоғамдық игілік." },
  ky: { share: "Бөлүшүү", note: "Англис тилинен жасалма интеллекттин (AI) жардамы менен которулган; түпнускасы — англисче конспект.", english: "Англисче окуу", inSeries: "Бул топтомдо", prev: "← Мурунку", next: "Кийинки →", use: "Бул сабакты пайдалануу", study: "Изилдөө: {ref}", print: "Конспектти басып чыгаруу", series: "{n}-топтом", enOnly: "англис тилинде гана", seriesNote: "Которулган сабактар кыргыз тилинде, калгандары англис тилинде ачылат.", plan: "Окуу планы", planP: "Ушул сабактан баштап топтомдун калган сабактарын электрондук почта аркылуу алыңыз.", planBtn: "Ушул сабактан баштоо", bible: "Ыйык Китептен алынган цитаталар: <cite>RHW Kyrgyz Liberty Version</cite> (2026), коомдук менчик." },
  tg: { share: "Мубодила", note: "Аз забони англисӣ бо ёрии зеҳни сунъӣ (AI) тарҷума шудааст; нусхаи аслӣ конспекти англисӣ аст.", english: "Хондан ба забони англисӣ", inSeries: "Дар ин силсила", prev: "← Қаблӣ", next: "Баъдӣ →", use: "Истифодаи ин дарс", study: "Омӯзиши {ref}", print: "Чоп кардани конспект", series: "Силсилаи {n}", enOnly: "танҳо ба забони англисӣ", seriesNote: "Дарсҳои тарҷумашуда ба забони тоҷикӣ ва дарсҳои дигар ба забони англисӣ кушода мешаванд.", plan: "Нақшаи хониш", planP: "Дарсҳои боқимондаи ин силсиларо, аз ҳамин дарс сар карда, тавассути почтаи электронӣ гиред.", planBtn: "Аз ҳамин дарс сар кардан", bible: "Иқтибосҳо аз Китоби Муқаддас: <cite>RHW Tajik Liberty Version</cite> (2026), моликияти ҷамъиятӣ." },
  tk: { share: "Paýlaşmak", note: "Iňlis dilinden emeli aňyň (AI) kömegi bilen terjime edildi; asyl nusgasy iňlisçe konspektdir.", english: "Iňlisçe okamak", inSeries: "Şu tapgyrda", prev: "← Öňki", next: "Indiki →", use: "Bu sapakdan peýdalanmak", study: "Öwreniş: {ref}", print: "Konspekti çap etmek", series: "Tapgyr {n}", enOnly: "diňe iňlis dilinde", seriesNote: "Terjime edilen sapaklar türkmen dilinde, galanlary iňlis dilinde açylýar.", plan: "Okaýyş meýilnamasy", planP: "Şu sapakdan başlap, tapgyryň galan sapaklaryny e-poçta arkaly alyň.", planBtn: "Şu sapakdan başlamak", bible: "Mukaddes Kitapdan sitatalar: <cite>RHW Turkmen Liberty Version</cite> (2026), jemgyýetçilik eýeçiligi." },
  uz: { share: "Ulashish", note: "Ingliz tilidan sunʼiy intellekt (AI) yordamida tarjima qilingan; asl nusxa — inglizcha konspekt.", english: "Ingliz tilida oʻqish", inSeries: "Shu turkumda", prev: "← Oldingi", next: "Keyingi →", use: "Bu darsdan foydalanish", study: "{ref} ni oʻrganish", print: "Konspektni chop etish", series: "{n}-turkum", enOnly: "Faqat ingliz tilida", seriesNote: "Tarjima qilingan darslar oʻzbek tilida, qolganlari ingliz tilida ochiladi.", plan: "Oʻqish rejasi", planP: "Shu darsdan boshlab turkumning qolgan darslarini elektron pochta orqali oling.", planBtn: "Shu darsdan boshlash", bible: "Muqaddas Kitob iqtiboslari: <cite>RHW Uzbek Liberty Version</cite> (2026), jamoat mulki." },
  hi: { share: 'साझा करें', note: 'यह रूपरेखा अंग्रेज़ी से AI द्वारा अनूदित है; अंग्रेज़ी रूपरेखा मूल है।', english: 'अंग्रेज़ी में पढ़ें', inSeries: 'इस शृंखला में', prev: '← पिछला', next: 'अगला →', use: 'इस पाठ का उपयोग करें', study: '{ref} का अध्ययन करें', print: 'रूपरेखा छापें', series: 'शृंखला {n}', enOnly: 'केवल अंग्रेज़ी में', seriesNote: 'जिन पाठों का हिन्दी अनुवाद है वे हिन्दी में खुलते हैं; बाकी अंग्रेज़ी में।', plan: 'पठन योजना', planP: 'इस शृंखला के बाकी पाठ ईमेल से, यहाँ से आरम्भ करके।', planBtn: 'इस पाठ से आरम्भ करें',
    bible: 'बाइबल के उद्धरण: <cite>पवित्र बाइबल, इंडियन रिवाइज्ड वर्ज़न (IRV) हिन्दी</cite>, 2019, Bridge Connectivity Solutions, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>।' },
  ta: { share: 'பகிர்', note: 'இந்தக் குறிப்புரை AI மூலம் ஆங்கிலத்திலிருந்து மொழிபெயர்க்கப்பட்டது; ஆங்கிலக் குறிப்புரையே மூலம்.', english: 'ஆங்கிலத்தில் வாசியுங்கள்', inSeries: 'இந்தத் தொடரில்', prev: '← முந்தையது', next: 'அடுத்தது →', use: 'இந்தப் பாடத்தைப் பயன்படுத்துங்கள்', study: 'ஆய்வு செய்யுங்கள்: {ref}', print: 'குறிப்புரையை அச்சிடுங்கள்', series: 'தொடர் {n}', enOnly: 'ஆங்கிலத்தில் மட்டும்', seriesNote: 'மொழிபெயர்க்கப்பட்ட பாடங்கள் தமிழில் திறக்கும்; மற்றவை ஆங்கிலத்தில்.', plan: 'வாசிப்புத் திட்டம்', planP: 'இந்தத் தொடரின் மீதமுள்ள பாடங்களை இங்கிருந்து தொடங்கி மின்னஞ்சலில் பெறுங்கள்.', planBtn: 'இந்தப் பாடத்திலிருந்து தொடங்குங்கள்',
    bible: 'வேதாகம மேற்கோள்கள்: <cite>இண்டியன் ரிவைஸ்டு வெர்ஸன் (IRV) தமிழ்</cite>, 2019, Bridge Connectivity Solutions, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  te: { share: 'షేర్ చేయండి', note: 'ఈ రూపురేఖ AI సహాయంతో ఇంగ్లీషు నుండి అనువదించబడింది; ఇంగ్లీషు రూపురేఖే మూలం.', english: 'ఇంగ్లీషులో చదవండి', inSeries: 'ఈ శ్రేణిలో', prev: '← మునుపటిది', next: 'తరువాతిది →', use: 'ఈ పాఠాన్ని ఉపయోగించండి', study: '{ref} అధ్యయనం చేయండి', print: 'రూపురేఖను ముద్రించండి', series: 'శ్రేణి {n}', enOnly: 'ఇంగ్లీషులో మాత్రమే', seriesNote: 'అనువదించిన పాఠాలు తెలుగులో తెరుచుకుంటాయి; మిగతావి ఇంగ్లీషులో.', plan: 'పఠన ప్రణాళిక', planP: 'ఈ శ్రేణిలోని మిగతా పాఠాలను ఇక్కడి నుండి మొదలుపెట్టి ఈమెయిల్‌లో పొందండి.', planBtn: 'ఈ పాఠం నుండి ప్రారంభించండి',
    bible: 'లేఖన ఉల్లేఖనాలు: <cite>ఇండియన్ రివైజ్డ్ వెర్షన్ (IRV) తెలుగు</cite>, 2019, Bridge Connectivity Solutions, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.' },
  ko: { share: '공유하기', note: '영어 원문을 AI로 번역했습니다. 원본은 영어 개요입니다.', english: '영어로 읽기', inSeries: '이 시리즈의 공과', prev: '← 이전 공과', next: '다음 공과 →', use: '이 공과 활용하기', study: '{ref} 공부하기', print: '개요 인쇄', series: '시리즈 {n}', enOnly: '영어로만 제공', seriesNote: '번역된 공과는 한국어로, 나머지는 영어로 열립니다.', plan: '읽기 계획', planP: '이 시리즈의 나머지 공과를 여기서부터 이메일로 받으십시오.', planBtn: '이 공과부터 시작하기',
    bible: '성경 인용: <cite>개역한글판</cite>(1961).' },
  am: { share: 'አጋራ', note: 'ከእንግሊዝኛው በሰው ሠራሽ አስተውሎት (AI) የተተረጎመ ነው፤ ዋናው የእንግሊዝኛው አስተዋጽኦ ነው።', english: 'በእንግሊዝኛ ያንብቡ', inSeries: 'በዚህ ተከታታይ ውስጥ', prev: '← ያለፈው ትምህርት', next: 'የሚቀጥለው ትምህርት →', use: 'ይህን ትምህርት ይጠቀሙ', study: 'ያጥኑ፦ {ref}', print: 'አስተዋጽኦውን ያትሙ', series: 'ተከታታይ {n}', enOnly: 'በእንግሊዝኛ ብቻ', seriesNote: 'የተተረጎሙት ትምህርቶች በአማርኛ፣ የቀሩት በእንግሊዝኛ ይከፈታሉ።', plan: 'የንባብ ዕቅድ', planP: 'የዚህን ተከታታይ ቀሪ ትምህርቶች ከዚህ ጀምሮ በኢሜይል ይቀበሉ።', planBtn: 'ከዚህ ትምህርት ይጀምሩ',
    bible: 'የመጽሐፍ ቅዱስ ጥቅሶች፦ <cite>የአማርኛ ULB (የተሻሻለ)</cite>፣ <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>።' },
  ar: { share: 'مشاركة', note: 'تُرجم من الإنجليزية بالذكاء الاصطناعي؛ المخطط الإنجليزي هو الأصل.', english: 'اقرأ بالإنجليزية', inSeries: 'في هذه السلسلة', prev: '→ السابق', next: 'التالي ←', use: 'استخدم هذا الدرس', study: 'ادرس {ref}', print: 'اطبع المخطط', series: 'السلسلة {n}', enOnly: 'بالإنجليزية فقط', seriesNote: 'الدروس المترجمة تُفتح بالعربية، والباقي بالإنجليزية.', plan: 'خطة القراءة', planP: 'استلم بقية هذه السلسلة بالبريد الإلكتروني بدءًا من هنا.', planBtn: 'ابدأ من هذا الدرس' },
};
// Book names in each language, from the Study Tools' language packs (study/i18n.js), for headings like "रोमियों 1".
const TR_BOOKS = {}, POP_BIBLE = {};
{
  const I = await readFile(join(ROOT, 'study', 'i18n.js'), 'utf8');
  const i = I.indexOf('/*PACKS*/') + 9;
  let d = 0, j = i;
  for (; j < I.length; j++) { if (I[j] === '{') d++; else if (I[j] === '}' && --d === 0) break; }
  const PK = JSON.parse(I.slice(i, j + 1));
  for (const code of TR_LANGS) if (PK[code] && PK[code].books) TR_BOOKS[code] = PK[code].books;
  // The reader's own Bibles for the reference pop-ups (their folders under /study/, in the order the Study Tools try them)
  const A = await readFile(join(ROOT, 'study', 'app.js'), 'utf8');
  const DIR = {}; for (const x of A.slice(A.indexOf('var LOCALDIR'), A.indexOf('var BUILTINDIR')).matchAll(/"([A-Za-z0-9]+)": "([a-z0-9]+)"/g)) DIR[x[1]] = x[2];
  const SHORT = {}; for (const x of (A.match(/var TR_SHORT = \{[^\n]*/) || [''])[0].matchAll(/"([A-Za-z0-9]+)": "([^"]+)"/g)) SHORT[x[1]] = x[2];
  for (const code of TR_LANGS) {
    const ids = (code === 'es' ? ['RVR1909'] : (PK[code] || {}).defaultTr || []).filter((id) => DIR[id]);
    if (ids.length) POP_BIBLE[code] = ids.slice(0, 5).map((id) => ({ dir: DIR[id], label: SHORT[id] || id }));
  }
  const es = I.slice(I.indexOf('var BOOKS = {'), I.indexOf('var PACKS'));
  const m = es.match(/es:\s*\{([\s\S]*?)\}/);
  if (m) TR_BOOKS.es = Object.fromEntries([...m[1].matchAll(/"?([0-9A-Za-z]{3})"?:\s*"([^"]+)"/g)].map((x) => [x[1], x[2]]));
}
/** A translated outline's own title (its first bold line), e.g. "प्रिय रोमियों", or '' if none. */
function trHeading(l, lang) {
  const h = l.tr && l.tr[lang];
  const m = h && h.match(/<strong>([^<]{2,120})<\/strong>/);
  const t = m ? m[1].trim() : '';
  return t && t !== trMain(l, lang) ? t : '';
}
/** Main title of a translated lesson: the passage with translated book names, or, for a topical
 *  lesson whose "passage" has no book name to translate, the outline's own translated title. */
function trMain(l, lang) {
  const p = trPassage(lang, l.passage);
  if (p !== l.passage || /\d/.test(l.passage)) return p;
  const h = l.tr && l.tr[lang];
  const m = h && h.match(/<strong>([^<]{2,120})<\/strong>/);
  return m ? m[1].trim() : p;
}
/** The site's remaining small wording in every language (build/islands/<code>.json: confirmation pages, privacy, the Android
    page, the Rulers chart, and what the Study Tools' pages and the emails take from it). A missing string shows the English. */
const ISL_EN = JSON.parse(await readFile(join(ROOT, 'build', 'islands', 'en.json'), 'utf8'));
const ISL = { en: ISL_EN };
for (const { code } of LANGS) {
  const f = join(ROOT, 'build', 'islands', code + '.json');
  if (code !== 'en' && existsSync(f)) ISL[code] = JSON.parse(await readFile(f, 'utf8'));
}
const isl = (lang, group) => ({ ...ISL_EN[group], ...((ISL[lang] || {})[group] || {}) });
const islAlts = (path) => Object.fromEntries(LANGS.filter((l) => l.code === 'en' || ISL[l.code]).map((l) => [l.code, prefix(l.code) + path]));
/** A page's address in the reader's language, for pages every language has once build/islands/<code>.json is there. */
const islUrl = (lang, path) => (ISL[lang] ? prefix(lang) : '') + path;
/** Series names in the reader's language (build/series-i18n.json); the English name, marked as English, until a language has them. */
const SERIES_TR = JSON.parse(await readFile(join(ROOT, 'build', 'series-i18n.json'), 'utf8'));
const serName = (lang, slug, title) => (SERIES_TR[lang] || {})[slug] || title;
const serLang = (lang, slug) => (lang === 'en' || (SERIES_TR[lang] || {})[slug] ? '' : ' lang="en"');
function trPassage(lang, passage) {
  const B = TR_BOOKS[lang];
  if (!B) return passage;
  const names = Object.entries(RHWPop.en).concat([['Psa', 'Psalm'], ['Sng', 'Song of Solomon']]).sort((a, b) => b[1].length - a[1].length);
  let out = passage;
  for (const [id, name] of names) if (B[id]) out = out.replace(new RegExp('\\b' + name.replace(/ /g, '\\s+') + '\\b', 'g'), B[id]);
  return out.replace(/ etc\.$/, ' …');
}

/** First visit: follow the reader's saved language (shared with the Study Tools as rhw.lang), or on an
    English page the browser's language, and go to that language's copy of this page. Same rules as
    /study/i18n.js. Search engines and readers without JavaScript stay on the page they asked for. */
function langScript(lang, alts) {
  return `<script>(function(){try{var A=${JSON.stringify(alts)},cur=${JSON.stringify(lang)},c=null;` +
    `try{c=JSON.parse(localStorage.getItem('rhw.lang'))}catch(e){}` +
    `if(!c&&cur==='en'){var P=navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||'en'],K=Object.keys(A);` +
    `for(var i=0;i<P.length&&!c;i++){var f=String(P[i]).toLowerCase().replace(/^fil(?=-|$)/,'tl'),b=f.split('-')[0];` +
    `var x=K.filter(function(k){return k.toLowerCase()===f})[0];if(x){c=x;break}` +
    `if(b==='pt'&&/^pt-(pt|ao|mz|cv|gw|st|tl)/.test(f)&&A['pt-PT']){c='pt-PT';break}if(A[b])c=b}}` +
    `if(c&&c!==cur&&A[c])location.replace(A[c]+location.search+location.hash)}catch(e){}})();</script>`;
}

function langMenu(lang, alts, section) {
  const cur = LANGS.find((l) => l.code === lang) || LANGS[0];
  const target = (code) => (alts && alts[code]) || prefix(code) + (section === 'lessons' ? '/lessons/' : '/');
  return `<details class="lang-menu"><summary aria-label="Language / Idioma: ${esc(cur.name)}" title="Language / Idioma">${cur.flag}<span class="car" aria-hidden="true">▾</span></summary>` +
    '<div class="lang-pop">' + LANGS.map((l) =>
      `<a href="${target(l.code)}" lang="${htmlLang(l.code)}" hreflang="${htmlLang(l.code)}" data-setlang="${l.code}"${l.code === lang ? ' aria-current="true"' : ''}>${l.flag}<span>${esc(l.name)}</span></a>`).join('') +
    '</div></details>';
}

function layout({ path, title, description, nav = '', body, type = 'website', noindex = false, head = '', lang = 'en', og = 'site', ogAlt = '' }) {
  const S = strings(lang);
  const P = prefix(lang);
  const alts = altsFor(path.replace(/^\/[a-z-]+(?=\/)/, (m) => (LANGS.some((l) => prefix(l.code) === m) ? '' : m)));
  const fullTitle = title ? `${title} — ${S.brand}` : `${S.brand} — ${S.homeTitle}`;
  const desc = description || S.lessonsDesc;
  const url = SITE + path;
  const ogImg = OG.has(og) ? `${SITE}/og/${og}.png` : `${SITE}/icon-512.png`;
  const big = OG.has(og);
  const navLink = (href, label, key) => `<a href="${href}"${nav === key ? ' class="active" aria-current="page"' : ''}>${esc(label)}</a>`;
  const hreflang = alts ? LANGS.filter((l) => alts[l.code]).map((l) => `<link rel="alternate" hreflang="${htmlLang(l.code)}" href="${SITE}${alts[l.code]}">`).join('\n  ') +
    `\n  <link rel="alternate" hreflang="x-default" href="${SITE}${alts.en}">` : '';
  const tr = lang === 'en' ? '' : `<script>window.RHW_T=${JSON.stringify({
    invalid: S.msgInvalid, sending: S.msgSending, net: S.msgNet, btn: S.subBtn, from: S.fromLesson, noMatch: S.noMatch, searchDown: S.searchDown,
    copied: isl(lang, 'web').copied, copyFail: isl(lang, 'web').copyFail,
  }).replace(/</g, '\\u003c')}</script>\n  `;
  return `<!DOCTYPE html>
<html lang="${htmlLang(lang)}"${RTL.has(lang) ? ' dir="rtl"' : ''}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${esc(fullTitle)}</title>
  <meta name="description" content="${esc(desc)}">
  ${noindex ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${esc(url)}">`}
  ${hreflang}
  ${alts ? langScript(lang, alts) : ''}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/manifest.json">
  <meta name="theme-color" content="#1f3a5f">
  <meta property="og:site_name" content="${esc(S.brand)}">
  <meta property="og:type" content="${type}">
  <meta property="og:locale" content="${htmlLang(lang).replace('-', '_').replace('zh_Hans', 'zh_CN')}">
  <meta property="og:title" content="${esc(title || S.brand)}">
  <meta property="og:description" content="${esc(desc)}">
  <meta property="og:url" content="${esc(url)}">
  <meta property="og:image" content="${ogImg}">
  ${big ? `<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="${esc(ogAlt || title || S.brand)}">` : ''}
  <meta name="twitter:card" content="${big ? 'summary_large_image' : 'summary'}">
  <link rel="stylesheet" href="/study/fonts/fonts.css">  <!-- self-hosted (Dec 5, 2026): Google Fonts is blocked in China -->
  <link rel="stylesheet" href="/style.css?v=${ASSET_V}">
  ${head}
</head>
<body>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="${P}/" aria-label="${esc(S.brand)} — ${esc(S.home)}">
        <img class="brand-mark" src="/favicon.svg" alt="" width="38" height="38">
        <span class="brand-text"><span class="wordmark">${esc(S.brand)}</span><span class="tagline">${esc(S.tagline)}</span></span>
      </a>
      <nav class="nav">
        ${navLink(P + '/', S.home, 'home')}
        ${navLink('/study/', S.studyTools, 'study')}
        ${navLink(P + '/lessons/', S.lessons, 'lessons')}
        ${navLink(P + '/sermons/', S.sermons, 'sermons')}
        ${navLink(P + '/about/', S.about, 'about')}
        ${langMenu(lang, alts, nav)}
      </nav>
    </div>
  </header>

  <main id="app" class="wrap">
${body}
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p>${esc(S.psalm)} — ${esc(S.psalmCite)}</p>
      <p class="muted">${licText(fmt(S.cc0Footer.replace('{cc0}', CC0)), P)}</p>
      <p class="muted">${fmt(S.appFooter, esc(S.brand))} · <a href="${P}/subscribe/">${esc(S.byEmail)}</a> · <a href="${islUrl(lang, '/privacy/')}"${ISL[lang] ? '' : ' hreflang="en"'}>${esc(ISL[lang] ? isl(lang, 'privacy').x00 : PRIVACY_LABEL[lang] || 'Privacy')}</a> · ${TRANS_NOTE[lang] ? `<a href="${P}/translations/">${esc(TRANS_NOTE[lang].label)}</a> · ` : ''}<a href="${islUrl(lang, '/app/')}"${ISL[lang] ? '' : ' hreflang="en"'}>${esc(isl(lang, 'web').androidLink)}</a></p>
    </div>
  </footer>

  ${tr}<script src="/config.js?v=${ASSET_V}"></script>
  <script src="/site.js?v=${ASSET_V}" defer></script>
</body>
</html>
`;
}

/* ------------------------------------------------------------------ */
/* Components                                                          */
/* ------------------------------------------------------------------ */

/** Where a lesson or series link goes for a reader of `lang`: its translated page if there is one. */
const trHref = (path, lang) => (lang !== 'en' && TR_PAGES.get(path) && TR_PAGES.get(path)[lang]) || path;

function lessonRow(l, showSeries, lang = 'en') {
  const href = trHref(l.url, lang);
  return `<li><a class="lesson-row" href="${href}"${lang !== 'en' && href === l.url ? ' hreflang="en"' : ''}>` +
    `<span class="date">${esc(dateIn(lang, l.date, true))}</span>` +
    `<span class="title"${lang !== 'en' ? ' lang="en"' : ''}>${showSeries ? `<span class="series-name"${lang !== 'en' && !serLang(lang, l.seriesSlug) ? ` lang="${htmlLang(lang)}"` : ''}>${esc(serName(lang, l.seriesSlug, l.series))}</span>` : ''}` +
    (href !== l.url ? `<strong lang="${htmlLang(lang)}">${esc(trMain(l, lang))}</strong>${trHeading(l, lang) ? ` <span lang="${htmlLang(lang)}">— ${esc(trHeading(l, lang))}</span>` : ''}` :
      `<strong>${esc(l.passage)}</strong>${l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? ` <span>— ${esc(l.heading)}</span>` : ''}`) + '</span>' +
    '<span class="arrow" aria-hidden="true">→</span></a></li>';
}

function subscribeBlock(lib, selectedSlug, lang = 'en') {
  const S = strings(lang);
  const opts = lib.series.filter((s) => s.order < 1000).map((s, i) => {
    const sel = selectedSlug ? s.slug === selectedSlug : i === 0;
    return `<option value="${esc(s.slug)}"${sel ? ' selected' : ''}>${s.order < 900 ? esc(s.order) + '. ' : ''}${esc(serName(lang, s.slug, s.title))} (${esc(countLessons(lang, s.lessons.length))})</option>`;
  }).join('');
  return '<section class="card subscribe" id="subscribe">' +
    `<div><span class="eyebrow">${esc(S.subEyebrow)}</span><h2>${esc(S.subH)}</h2>` +
    `<p>${esc(S.subP)}</p>${S.subEn ? `<p class="muted small">${esc(S.subEn)}</p>` : ''}</div>` +
    '<form class="sub-form" novalidate>' +
    `<input type="email" name="email" placeholder="you@example.com" autocomplete="email" required aria-label="${esc(S.emailLabel)}">` +
    `<label class="field"><span>${esc(S.readingPlan)}</span><select name="start">${opts}</select></label>` +
    '<div class="freq">' +
    `<label><input type="radio" name="frequency" value="weekly" checked>${esc(S.weekly)}<small>${esc(S.weeklySmall)}</small></label>` +
    `<label><input type="radio" name="frequency" value="daily">${esc(S.daily)}<small>${esc(S.dailySmall)}</small></label>` +
    '</div>' +
    '<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">' +
    `<button class="btn" type="submit">${esc(S.subBtn)}</button>` +
    '<div class="form-msg" role="status"></div>' +
    `<noscript><p class="form-msg err">${esc(S.subNoJs)}</p></noscript>` +
    '</form></section>';
}

function resourceLinks(seriesSlug, heading, lang = 'en') {
  const rs = resourcesFor(seriesSlug);
  if (!rs.length) return '';
  return `<div class="card resources-card"><h4>${esc(heading)}</h4>` + rs.map((r) =>
    `<a class="resource-link" href="${islUrl(lang, '/resources/' + r.id + '/')}"><strong>${esc(isl(lang, r.group).title)}</strong><span>${esc(isl(lang, r.group).blurb)}</span></a>`).join('') + '</div>';
}

const yearRange = (s) => {
  const d = s.lessons.filter((l) => l.date);
  return d.length ? d[0].date.slice(0, 4) + (d[d.length - 1].date.slice(0, 4) !== d[0].date.slice(0, 4) ? '–' + d[d.length - 1].date.slice(0, 4) : '') : '';
};

/* ------------------------------------------------------------------ */
/* Pages                                                               */
/* ------------------------------------------------------------------ */

/** The Lessons page's link to Dick Clark's commentator biography in the Study Tools (one per language). */
const AUTHOR_LINK = {
  en: 'About the author, Dick Clark →', es: 'Sobre el autor, Dick Clark →', fr: 'À propos de l’auteur, Dick Clark →',
  de: 'Über den Autor, Dick Clark →', zh: '关于作者迪克·克拉克 →', 'zh-TW': '關於作者迪克·克拉克 →', pt: 'Sobre o autor, Dick Clark →',
  'pt-PT': 'Sobre o autor, Dick Clark →', it: 'L’autore, Dick Clark →', nl: 'Over de auteur, Dick Clark →',
  pl: 'O autorze, Dick Clark →', uk: 'Про автора, Дік Кларк →', vi: 'Về tác giả, Dick Clark →',
  sw: 'Kuhusu mwandishi, Dick Clark →', ht: 'Konsènan otè a, Dick Clark →', hi: 'लेखक के बारे में, डिक क्लार्क →',
  ta: 'ஆசிரியரைப் பற்றி, டிக் கிளார்க் →',
  te: 'రచయిత గురించి, డిక్ క్లార్క్ →',
  ko: '저자 딕 클라크 소개 →',
  am: 'ስለ ጸሐፊው፣ ዲክ ክላርክ →',
  yo: 'Nípa òǹkọ̀wé, Dick Clark →',
  tl: 'Tungkol sa may-akda, si Dick Clark →',
  ru: 'Об авторе: Дик Кларк →',
  ar: 'عن الكاتب، ديك كلارك ←',
  ug: 'ئاپتور ھەققىدە: دىك كلارك ←',
  bn: 'লেখক সম্পর্কে: ডিক ক্লার্ক →',
  ha: 'Game da marubucin, Dick Clark →',
  ln: 'Mpo na mokomi, Dick Clark →',
  my: 'စာရေးသူအကြောင်း: ဒစ် ကလာ့ခ် →',
  tk: "Awtor hakda: Dick Clark →",
  tg: "Дар бораи муаллиф: Дик Кларк →",
  ky: "Автор жөнүндө: Дик Кларк →",
  kk: "Автор туралы: Дик Кларк →",
  uz: "Muallif haqida: Dick Clark →",
};
function lessonsPage(lib, all, lang = 'en') {
  const S = strings(lang);
  const P = prefix(lang);
  const en = lang !== 'en' ? ' lang="en"' : '';
  const dated = all.filter((l) => l.date).sort((a, b) => (a.date < b.date ? 1 : -1));
  const latest = dated[0];
  const current = lib.series[0];
  let body = '<section class="hero">' +
    `<div class="hero-text"><span class="eyebrow">${esc(S.eyebrow)}</span>` +
    `<h1>${S.lessonsH1}</h1>` +
    `<p>${esc(S.lessonsLede)}</p>` +
    `<p class="author-link"><a href="/study/commentators/${lang === 'en' ? '' : lang.toLowerCase() + '/'}dick-clark.html">${esc(AUTHOR_LINK[lang] || AUTHOR_LINK.en)}</a></p>` +
    (S.enNote && !allTranslated(all, lang) ? `<p class="muted small">${esc(S.enNote)}</p>` : '') +
    `<a class="btn" href="${P}/subscribe/">${esc(S.emailCta)}</a></div>`;
  if (latest) {
    body += `<a class="card feature" href="${trHref(latest.url, lang)}">` +
      `<div><span class="badge">${esc(S.latest)}</span>${latest.tr && latest.tr[lang]
        ? `<h2>${esc(trHeading(latest, lang) || trMain(latest, lang))}</h2>` + `<div class="passage">${esc(trMain(latest, lang))}</div>`
        : `<h2${en}>${esc(latest.heading || latest.passage)}</h2>` + `<div class="passage"${en}>${esc(latest.passage)}</div>`}` +
      `<div class="muted" style="margin-top:6px;font-size:14px"><span${serLang(lang, latest.seriesSlug)}>${esc(serName(lang, latest.seriesSlug, latest.series))}</span> · ${esc(dateIn(lang, latest.date))}</div></div>` +
      `<div class="go">${esc(S.readOutline)}</div></a>`;
  }
  body += '</section>';
  body += `<div class="toolbar"><h2>${esc(S.allSeries)}</h2>` +
    '<label class="search" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>' +
    `<input type="search" id="q" placeholder="${esc(S.searchPh)}" aria-label="${esc(S.searchLabel)}"></label></div>` +
    '<div id="results" aria-live="polite"></div>';
  const numbered = lib.series.filter((s) => s.order < 900);
  const extras = lib.series.filter((s) => s.order >= 900);
  body += '<div id="series-grid"><div class="grid">' + numbered.map((s) => {
    const range = yearRange(s);
    return `<a class="card series-card" href="${trHref(`/series/${esc(s.slug)}/`, lang)}">` +
      (s === current ? `<span class="badge">${esc(S.current)}</span>` : '') +
      `<div class="num">${esc(s.order)}</div>` +
      `<h3${serLang(lang, s.slug)}>${esc(serName(lang, s.slug, s.title))}</h3>` +
      `<div class="meta">${esc(countLessons(lang, s.lessons.length))}${range ? ' · ' + range : ''}</div></a>`;
  }).join('') + '</div>' +
    // Unnumbered groups (e.g. "Other Lessons") sit below the series as a slim strip.
    extras.map((s) => `<a class="card series-strip" href="${trHref(`/series/${esc(s.slug)}/`, lang)}">` +
      `<span><strong${serLang(lang, s.slug)}>${esc(serName(lang, s.slug, s.title))}</strong><span class="meta">${esc(S.standalone)}</span></span>` +
      `<span class="meta">${esc(countLessons(lang, s.lessons.length))}${yearRange(s) ? ' · ' + yearRange(s) : ''} <span aria-hidden="true">→</span></span></a>`).join('') +
    '</div>';
  body += subscribeBlock(lib, null, lang);
  return layout({ path: P + '/lessons/', title: S.lessonsTitle, nav: 'lessons', body, lang, og: 'lessons', description: S.lessonsDesc });
}

/** The site's front door: what Reading His Word is, a passage box for the Study Tools, recent lessons,
    reading plans and the app. Plain HTML; the passage box works without JavaScript (GET /study/?ref=…). */
/* Dick, Dec 9, 2026: the home page shows a familiar short verse in another language, a different one each visit,
   with the language and the reference. Texts come straight from the Study Tools' public-domain Bibles
   (scripts/verse_widget.py writes build/verse-widget.json). Without JavaScript the build's pick shows. */
const VW = JSON.parse(await readFile(join(ROOT, 'build', 'verse-widget.json'), 'utf8'));
function verseWidget(lang, S) {
  const pl = lang === 'pt-pt' || lang === 'pt-PT' ? 'pt' : lang;
  const books = VW.books[pl] || VW.books.en;
  const key = (v) => v.r.join('.');
  const mine = {}; VW.verses.filter((v) => v.l === pl).forEach((v) => { mine[key(v)] = v; });
  let names;
  try { names = new Intl.DisplayNames([htmlLang(lang)], { type: 'language' }); } catch { names = null; }
  // Simplified and Traditional Chinese are one language in two scripts, so neither is "another language" for the other.
  const zhPair = (l) => l === 'zh' || l === 'zh-TW';
  // The Amharic Bible is a draft (Dec 17, 2026): it quotes on the Amharic home page only, not in other languages' cards.
  const items = VW.verses.filter((v) => v.l !== pl && !(zhPair(v.l) && zhPair(pl)) && (v.l !== 'am' || pl === 'am') && mine[key(v)]).map((v) => {
    let ln = v.l === 'grc' ? (pl === 'en' ? 'Koine Greek' : '') : (names ? names.of(v.l) : '');
    if (!ln || ln === v.l) ln = v.l === 'grc' ? 'Ἑλληνική' : v.l;
    ln = ln.charAt(0).toLocaleUpperCase(htmlLang(lang)) + ln.slice(1);
    return { l: v.l, t: v.t, b: v.b, n: ln, m: mine[key(v)].t, r: `${books[v.r[0]] || v.r[0]} ${v.r[1]}:${v.r[2]}`,
      h: '/study/?ref=' + encodeURIComponent(`${VW.books.en[v.r[0]]} ${v.r[1]}:${v.r[2]}`) };
  });
  const pick = items[(lang.charCodeAt(0) * 7 + lang.length * 13) % items.length];
  const one = (x) => `<span class="hv-lang">${esc(x.n)}</span>` +
    `<q class="hv-text" lang="${x.l}" dir="auto" title="${esc(x.b)}">${esc(x.t)}</q>` +
    `<span class="hv-mine">${esc(x.m)} <a href="${esc(x.h)}">${esc(x.r)}</a></span>`;
  return `<aside class="home-verse" id="homeVerse" aria-label="${esc(S.vwH || 'The Bible in many languages')}">` +
    `<div class="hv-body">${one(pick)}</div>` +
    `<button type="button" class="hv-more js-only" aria-label="${esc(S.vwMore || 'Another language')}" title="${esc(S.vwMore || 'Another language')}">` +
    '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.34-5.66M20 4v5h-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>' +
    `<script type="application/json" id="hvData">${JSON.stringify(items).replace(/</g, '\\u003c')}</script></aside>`;
}

/* Dick, Dec 18, 2026: a short notice on each language's home page saying what is in that language and what is still
   English only. The facts come from the data, so the notice stays true as content grows: Bibles from the Study Tools'
   version list (study/app.js), commentaries in a language from the Study Tools' meta.json (cached in .cache), lesson
   outlines from the translations loaded for this build, lesson emails from backend/Code.gs, sermons from build/sermons.mjs.
   The wording is in build/home-notice-i18n.json. */
let HOME_FACTS = null;
async function loadHomeFacts() {
  const words = JSON.parse(await readFile(join(ROOT, 'build', 'home-notice-i18n.json'), 'utf8'));
  // Bibles: the Study Tools' LIVE list ({ id: "LSG", name: "…", …, lang: "fr" }, one per line)
  const app = await readFile(join(ROOT, 'study', 'app.js'), 'utf8');
  const live = app.slice(app.indexOf('var LIVE = ['), app.indexOf('\n  ];', app.indexOf('var LIVE = [')));
  const bibles = {};
  for (const m of live.matchAll(/\{ id: "[^"]+",[^\n]*?lang: "([^"]+)"/g)) bibles[m[1]] = (bibles[m[1]] || 0) + 1;
  // Lesson emails in the reader's language: the languages backend/Code.gs has email wording for
  const gs = await readFile(join(ROOT, 'backend', 'Code.gs'), 'utf8');
  const at = gs.indexOf('const EMAIL_STR_ = ');
  const emails = new Set(at < 0 ? [] : Object.keys(JSON.parse(gs.slice(at + 'const EMAIL_STR_ = '.length, gs.indexOf('\n};', at) + 2))));
  // Commentaries with a language of their own (Rieger, the Kanttekeningen …); the last good copy if the site can't be reached
  const metaFile = join(ROOT, '.cache', 'study-meta.json');
  let comms = [];
  try {
    const meta = await getJson(SITE + '/study/data/meta.json', 2);
    comms = (meta.commentaries || []).filter((c) => c.lang && c.lang !== 'en').map((c) => ({ lang: c.lang, name: c.name.replace(/\s*\([^)]*\)\s*$/, '') }));
    await mkdir(dirname(metaFile), { recursive: true });
    await writeFile(metaFile, JSON.stringify(comms));
  } catch (e) {
    if (existsSync(metaFile)) comms = JSON.parse(await readFile(metaFile, 'utf8'));
    else console.log('Home notice: commentary list unavailable (' + e.message + ')');
  }
  // Matthew Henry in translation: the finished books (study/data/mh/index.json); commentaries first written in a language (NATC in app.js)
  const henryFile = join(ROOT, '.cache', 'study-henry.json');
  let henry = {};
  try { henry = await getJson(SITE + '/study/data/mh/index.json', 2); await writeFile(henryFile, JSON.stringify(henry)); }
  catch (e) { if (existsSync(henryFile)) henry = JSON.parse(await readFile(henryFile, 'utf8')); else console.log('Home notice: translated Henry unavailable (' + e.message + ')'); }
  const natc = app.slice(app.indexOf('var NATC = ['), app.indexOf('\n  ];', app.indexOf('var NATC = [')));
  for (const m of natc.matchAll(/name: "([^"]+)"[^\n]*?lang: "([^"]+)"/g)) comms.push({ lang: m[2], name: m[1] });
  // Open-licensed notes (OPEN_NC in app.js) and Bible dictionaries (DICTL in search.js) in the site's languages
  const literal = (src, start) => { const i = src.indexOf(start); return i < 0 ? {} : new Function('return ' + src.slice(i + start.length, src.indexOf('};', i) + 1))(); };
  for (const o of Object.values(literal(app, 'var OPEN_NC = '))) for (const [l, name] of Object.entries(o.n)) comms.push({ lang: l, name, exact: true });
  const dicts = literal(await readFile(join(ROOT, 'study', 'search.js'), 'utf8'), 'var DICTL = ');
  HOME_FACTS = { words, bibles, emails, comms, henry, dicts };
}

const allTranslated = (all, lang) => all.length > 0 && all.every((l) => l.tr && l.tr[lang]);
function homeNotice(lang, all) {
  if (lang === 'en' || !HOME_FACTS) return '';
  const N = HOME_FACTS.words[lang];
  if (!N) throw new Error(`build/home-notice-i18n.json has no wording for ${lang}`);
  const num = (n) => new Intl.NumberFormat(locale(lang)).format(n);
  const base = lang.split('-')[0];   // pt-PT reads the Portuguese Bibles, zh-TW the Chinese ones
  const here = [N.site], en = [];
  if (HOME_FACTS.bibles[base]) here.push(fmt(N.bibles, num(HOME_FACTS.bibles[base])));
  const nTr = all.filter((l) => l.tr && l.tr[lang]).length;
  if (nTr && nTr >= all.length) here.push(fmt(N.lessonsAll, num(all.length)));
  else if (nTr) { here.push(fmt(N.lessonsSome, num(nTr), num(all.length))); en.push(N.lessonsNotYetEn); }
  else en.push(N.lessonsEn);
  (nTr && HOME_FACTS.emails.has(lang) ? here : en).push(N.emails);
  const native = NATIVE.filter((n) => n.in[lang]).reduce((a, n) => a + n.count, 0);
  const translated = Object.values(TRANSLATED[lang] || {}).reduce((a, n) => a + n, 0);
  if (native) here.push(fmt(N.sermonsHere, num(native)));
  if (translated) here.push(fmt(N.sermonsTr, num(translated)));
  const own = HOME_FACTS.comms.filter((c) => c.lang === base ? !(c.exact && lang === 'zh-TW') : c.lang === lang);
  const HB = { genesis: ['Genesis', 50], matthew: ['Matthew', 28], romans: ['Romans', 16], john: ['John', 21] }, mh = HOME_FACTS.henry[lang] || HOME_FACTS.henry[base] || {};
  const books = Object.keys(HB).filter((b) => (mh[b] || []).length >= HB[b][1]).map((b) => trPassage(lang, HB[b][0]));
  const names = own.map((c) => c.name).concat(books.length ? [`Matthew Henry (${books.join(', ')})`] : []);
  if (names.length) here.push(fmt(N.comm, names.join('; ')));
  const dict = HOME_FACTS.dicts[lang === 'pt-PT' ? 'pt' : lang];
  if (dict) here.push(dict);
  // glosses under the interlinear and the Strong's dictionary, both in the language (Dec 25, 2026)
  const wordHelps = /^(am|ar|bn|de|es|fr|ha|hi|ht|it|ko|ln|my|nl|pl|pt|ru|sw|ta|te|tl|ug|uk|vi|yo|zh)$/.test(base);
  if (wordHelps) here.push(N.wordsEn);
  en.push(names.length ? N.commOtherEn : N.commEn, ...(wordHelps ? [] : [N.wordsEn]), native || translated ? N.sermonsMostEn : N.sermonsEn);
  const card = (h, items) => `<div class="card other-lang"><h3>${esc(h)}</h3><ul>${items.map((x) => `<li>${esc(x)}</li>`).join('')}</ul></div>`;
  return `<section class="other-langs home-langs">${card(N.inH, here)}${card(N.enH, en)}</section>`;
}

function homePage(lib, all, lang = 'en') {
  const S = strings(lang);
  const P = prefix(lang);
  const dated = all.filter((l) => l.date).sort((a, b) => (a.date < b.date ? 1 : -1));
  const current = lib.series[0];
  const ex = exampleRefs(lang).map((r) => `<a href="/study/?ref=${encodeURIComponent(r)}">${esc(r)}</a>`);
  let body = '<section class="home-hero">' +
    `<span class="eyebrow">${esc(S.eyebrow)}</span>` +
    `<h1>${esc(S.brand)}</h1>` +
    `<p class="home-lede">${esc(S.lede)}</p>` +
    '<form class="passage-form" action="/study/" method="get" role="search">' +
    `<div class="pf-brand" aria-hidden="true"><img src="/favicon.svg" alt="" width="40" height="40"><span class="pf-wordmark">${esc(S.brand)}</span><span class="pf-badge">${esc(S.badge)}</span></div>` +
    `<label for="home-ref">${esc(S.openPassage)}</label>` +
    `<div class="passage-row"><input id="home-ref" name="ref" type="text" placeholder="${esc(S.refPh)}" autocomplete="off" enterkeyhint="go" required>` +
    `<button class="btn" type="submit">${esc(S.studyBtn)}</button></div>` +
    `<p class="muted small">${fmt(esc(S.refHint), ...ex)}</p>` +
    '</form>' + verseWidget(lang, S) + '</section>';
  body += `<a class="card home-gospel" href="${P}/good-news/">` +
    `<svg class="hg-cross" viewBox="0 0 40 56" aria-hidden="true"><rect x="16" y="0" width="8" height="56" rx="2"/><rect x="2" y="14" width="36" height="8" rx="2"/></svg>` +
    `<div><span class="eyebrow">${esc(S.gnEyebrow)}</span><h2>${esc(S.gnH)}</h2>` +
    `<p>${esc(S.gnP)}</p></div><span class="go">${esc(S.gnGo)}</span></a>`;
  body += '<div class="home-cards">' +
    `<a class="card home-card" href="/study/"><span class="eyebrow">${esc(S.studyTools)}</span><h2>${esc(S.cStudyH)}</h2>` +
    `<p>${S.cStudyP}</p><span class="go">${esc(S.cStudyGo)}</span></a>` +
    `<a class="card home-card" href="${P}/lessons/"><span class="eyebrow">${esc(S.lessons)}</span><h2>${esc(S.cLessonsH)}</h2>` +
    `<p>${esc(fmt(S.cLessonsP, new Intl.NumberFormat(locale(lang)).format(all.length), String(lib.series.length)))}` +
    (current ? ` ${fmt(esc(S.nowTeaching), `<strong${serLang(lang, current.slug)}>${esc(serName(lang, current.slug, current.title))}</strong>`)}` : '') +
    (S.enNote && !allTranslated(all, lang) ? ` ${esc(S.enNote)}` : '') + `</p><span class="go">${esc(S.cLessonsGo)}</span></a>` +
    `<a class="card home-card" href="${P}/subscribe/"><span class="eyebrow">${esc(S.readingPlan)}</span><h2>${esc(S.cPlansH)}</h2>` +
    `<p>${esc(S.cPlansP)}</p><span class="go">${esc(S.cPlansGo)}</span></a>` +
    '</div>';
  body += homeNotice(lang, all);
  if (dated.length) {
    body += `<section class="home-recent"><div class="home-h"><h2>${esc(S.recent)}</h2><a href="${P}/lessons/">${esc(S.allLessons)}</a></div>` +
      '<ul class="card lesson-list">' + dated.slice(0, 5).map((l) => lessonRow(l, true, lang)).join('') + '</ul></section>';
  }
  body += `<section class="card home-app"><div><span class="eyebrow">${esc(S.appEyebrow)}</span><h2>${esc(fmt(S.appH, S.brand))}</h2>` +
    `<p>${esc(S.appP)}</p>` +
    `<p class="muted small">${S.appHow}</p></div>` +
    `<a class="btn" href="/study/#/app/install">${esc(S.getApp)}</a></section>`;
  // Tells search engines the site's name (shown above results) and who publishes it.
  const head = `<script type="application/ld+json">${JSON.stringify({
    '@context': 'https://schema.org', '@type': 'WebSite', name: S.brand, alternateName: lang === 'en' ? undefined : SITE_NAME,
    url: SITE + P + '/', inLanguage: htmlLang(lang), description: S.homeDesc,
    publisher: { '@type': 'Organization', name: SITE_NAME, url: SITE + '/', logo: SITE + '/icon-512.png' },
  }).replace(/</g, '\\u003c')}</script>`;
  return layout({ path: P + '/', title: '', nav: 'home', body, head, lang, og: 'site', description: S.homeDesc });
}

function seriesPage(s) {
  const body = `<div class="page-head"><div class="crumbs"><a href="/lessons/">Lessons</a>${s.order < 900 ? ' › Series ' + esc(s.order) : ''}</div>` +
    `<h1>${esc(s.title)}</h1><p>${s.lessons.length} lesson${s.lessons.length === 1 ? '' : 's'}</p></div>` +
    resourceLinks(s.slug, 'Study resources') +
    (s.lessons.length ? '<ul class="card lesson-list">' + s.lessons.map((l) => lessonRow(l, false)).join('') + '</ul>' : '<div class="card empty">No lessons yet.</div>');
  return layout({
    path: `/series/${s.slug}/`, title: s.title, body, nav: 'lessons', og: 'series-' + s.slug,
    description: `${s.title}: ${s.lessons.length} verse-by-verse Sunday School lesson outline${s.lessons.length === 1 ? '' : 's'}, free and in the public domain.`,
  });
}

/** A one-line summary for search results and link previews, written from the lesson's facts rather
    than the outline's first words (which run the title, passage and "This week:" together). */
function lessonDescription(l) {
  const heading = l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? l.heading : '';
  const when = l.date ? ` (${prettyDate(l.date)})` : '';
  let d = `${heading ? heading + ': a' : 'A'} verse-by-verse Sunday School lesson outline on ${l.passage} from the ${l.series} series${when}. Free and in the public domain.`;
  if (d.length > 200) d = `${heading ? heading + ': a' : 'A'} Sunday School lesson outline on ${l.passage}${when}. Free and in the public domain.`;
  return d;
}

const textName = (l) => `${(l.date || '').replace(/-/g, '')} ${l.passage}${l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? ' - ' + l.heading : ''}`
  .replace(/[–—]/g, '-').replace(/[^\p{L}\p{N} ._-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 120) + '.txt';

/* Dick, Dec 9, 2026: references to other passages in an outline ("See 1 John 3:20") link to the Study Tools, and site.js
   shows the verses in a pop-up (refpop.js). Only references that name the book; never "(v. 5)" or the lesson's own passage. */
const scanAll = RHWPop.scanner();
/** Whether a lesson's "passage" is one (not the title of a topical note): the Study button needs a place to go. */
const isPassage = (t) => scanAll(t || '').length > 0 || RHWPop.books.some((b) => b.name === t);
const LANG_POP = {};   // per language: its book names for the scanner, and what site.js needs to show the verses
function langPop(lang) {
  if (LANG_POP[lang] !== undefined) return LANG_POP[lang];
  const B = TR_BOOKS[lang], bible = POP_BIBLE[lang];
  if (!B || !bible) return (LANG_POP[lang] = null);
  const S = strings(lang), sep = lang === 'de' ? ',' : ':';
  const base = { names: RHWPop.names(lang, B, S.psalmWord || ''), lang, sep, cjk: /^zh/.test(lang) };
  return (LANG_POP[lang] = { base, client: { names: { ...B, ...(S.psalmWord ? { Psa: S.psalmWord } : {}) }, sep, bible, open: isl(lang, 'comm').open, err: isl(lang, 'web').verseErr } });
}
function linkRefs(html, l, lang = 'en') {
  const L = lang === 'en' ? null : langPop(lang);
  if (lang !== 'en' && !L) return html;
  const own = scanAll(l.passage || '').map((h) => RHWPop.parse(h.r)).filter(Boolean)
    .map((g) => ({ id: g.id, c1: g.c1, v1: g.v1, c2: g.c2, v2: g.v2 === g.v1 && !g.v1 ? 0 : g.v2 }));
  for (const b of RHWPop.books) if (b.ch === 1 && new RegExp(`^${b.name}\\b`).test(l.passage || '')) own.push({ id: b.id, c1: 1, v1: 0, c2: 1, v2: 0 });
  const scan = RHWPop.scanner(L ? { ...L.base, exclude: own } : { exclude: own });
  let inA = 0;
  return html.split(/(<[^>]+>)/).map((part) => {
    if (part.startsWith('<')) { if (/^<a[\s>]/i.test(part)) inA++; else if (/^<\/a>/i.test(part)) inA = Math.max(0, inA - 1); return part; }
    if (inA || !/\d/.test(part)) return part;
    let out = '', at = 0;
    for (const h of scan(part)) {
      const g = RHWPop.parse(h.r);
      const label = RHWPop.en[g.id] + ' ' + g.c1 + (g.v1 ? ':' + g.v1 : '') +
        (g.c2 === g.c1 && g.v2 === g.v1 ? '' : '-' + (g.c2 !== g.c1 ? g.c2 + (g.v2 ? ':' + g.v2 : '') : g.v2));
      out += part.slice(at, h.start) + `<a class="xref" href="/study/?ref=${encodeURIComponent(label)}" data-r="${h.r}">${h.text}</a>`;
      at = h.end;
    }
    return out + part.slice(at);
  }).join('');
}

/** Share buttons on lesson pages (Dick, Dec 18, 2026): WhatsApp works everywhere without JavaScript; the phone's
    own share sheet (site.js, data-share) reaches KakaoTalk, LINE, Telegram and the rest where the browser offers it. */
const shareLinks = (title, url, label, lang) =>
  `<a class="btn ghost block" href="https://wa.me/?text=${encodeURIComponent(title + ' ' + SITE + url)}" target="_blank" rel="noopener">WhatsApp</a>` +
  // KakaoTalk on Korean pages (Dick, Dec 19, 2026): Kakao's script loads only when the button is tapped (site.js)
  (lang === 'ko' ? '<button class="btn ghost block js-only" type="button" data-kakao hidden>카카오톡</button>' : '') +
  `<button class="btn ghost block js-only" type="button" data-share hidden>${esc(label)}</button>`;

function lessonPage(l, prev, next, chapters = []) {
  let pn = '';
  if (prev) pn += `<a href="${prev.url}"><small>← Previous</small>${esc(prev.passage)}</a>`;
  if (next) pn += `<a href="${next.url}"><small>Next →</small>${esc(next.passage)}</a>`;
  const title = l.passage + (l.heading && l.heading !== l.passageRaw ? ' — ' + l.heading : '');
  const ref = l.passage.split(/\s*[,&;]\s*/)[0];
  const body = `<div class="page-head"><div class="crumbs"><a href="/lessons/">Lessons</a> › <a href="/series/${esc(l.seriesSlug)}/">${esc(l.series)}</a></div>` +
    `<h1>${esc(l.passage)}</h1><p><time datetime="${esc(l.date)}">${esc(prettyDate(l.date))}</time></p></div>` +
    `<div class="reader"><article class="card outline" id="outline">${linkRefs(withFigures(l.html, l.url), l)}</article>` +
    '<aside class="side">' +
    (pn ? `<div class="card pn"><h4>In this series</h4>${pn}</div>` : '') +
    resourceLinks(l.seriesSlug, 'Study resource') +
    '<div class="card use"><h4>Use this lesson</h4>' +
    (isPassage(ref) ? `<a class="btn ghost block" href="/study/?ref=${encodeURIComponent(ref)}&amp;comm=dick">Study ${esc(ref)}</a>` : '') +
    chapters.slice(0, 4).map((x) => `<a class="btn ghost block" href="${x.url}">Read ${esc(x.name)}</a>`).join('') +
    '<button class="btn ghost block js-only" type="button" data-print>Print outline</button>' +
    '<button class="btn ghost block js-only" type="button" data-copy="#outline">Copy outline</button>' +
    shareLinks(title, l.url, 'Share') +
    `<a class="btn ghost block" href="${l.url}outline.txt" download="${esc(textName(l))}">Download as text</a>` +
    `<p class="muted small use-note"><a href="/licenses/">Public domain</a>: copy, adapt and hand out freely. Bible verses keep the terms of the translation quoted.${/\bESV\b/.test(l.html) ? ' ' + ESV_SHORT : ''} Copied outlines paste with their formatting into Word or Google Docs.</p></div>` +
    '<div class="card"><h4>Reading plan</h4><p style="margin:0 0 12px;font-size:14px" class="muted">Read the rest of this series by email, starting here, one a day or one a week.</p>' +
    `<a class="btn block" href="/subscribe/?start=${esc(l.id)}">Start from this lesson</a></div>` +
    '</aside></div>';
  const head = `<script src="/refpop.js?v=${ASSET_V}" defer></script><script type="application/ld+json">${JSON.stringify({
    '@context': 'https://schema.org', '@type': 'LearningResource', name: title, datePublished: l.date || undefined,
    description: lessonDescription(l), learningResourceType: 'Lesson outline', educationalUse: 'Sunday School',
    isPartOf: { '@type': 'CreativeWorkSeries', name: l.series, url: `${SITE}/series/${l.seriesSlug}/` },
    author: { '@type': 'Person', name: 'Dick Clark', url: `${SITE}/about/` }, license: 'https://creativecommons.org/publicdomain/zero/1.0/',
    isAccessibleForFree: true, inLanguage: 'en', url: SITE + l.url,
    image: OG.has('lesson-' + l.slug) ? `${SITE}/og/lesson-${l.slug}.png` : undefined,
  }).replace(/</g, '\\u003c')}</script>`;
  return layout({ path: l.url, title, type: 'article', body, head, nav: 'lessons', description: lessonDescription(l),
    og: 'lesson-' + l.slug, ogAlt: `${l.passage}${l.heading && l.heading !== l.passageRaw ? ': ' + l.heading : ''}, a Sunday School lesson from Reading His Word` });
}

/** A translated lesson page (/hi/lessons/<slug>/): the outline in the reader's language, with a note that the
    English is the original, the Bible credit, and links to the English page and the Study Tools. */
function trLessonPage(l, lang, prev, next) {
  const T = TR[lang], S = strings(lang), P = prefix(lang);
  const url = (x) => (x.tr && x.tr[lang] ? P + x.url : x.url);
  let pn = '';
  if (prev) pn += `<a href="${url(prev)}"><small>${esc(T.prev)}</small>${esc(trMain(prev, lang))}</a>`;
  if (next) pn += `<a href="${url(next)}"><small>${esc(T.next)}</small>${esc(trMain(next, lang))}</a>`;
  const ref = l.passage.split(/\s*[,&;]\s*/)[0];
  const title = trMain(l, lang);
  const body = `<div class="page-head"><div class="crumbs"><a href="${P}/lessons/">${esc(S.lessons)}</a> › <a href="${P}/series/${esc(l.seriesSlug)}/"${serLang(lang, l.seriesSlug)}>${esc(serName(lang, l.seriesSlug, l.series))}</a></div>` +
    `<h1>${esc(title)}</h1><p><time datetime="${esc(l.date)}">${esc(dateIn(lang, l.date))}</time></p>` +
    `<p class="muted small tr-note"><a href="${TRANS_NOTE[lang] ? P : ''}/translations/">${esc(T.note)}</a> <a href="${l.url}" hreflang="en">${esc(T.english)} ${RTL.has(lang) ? '←' : '→'}</a></p></div>` +
    `<div class="reader">${linkRefs(l.tr[lang], l, lang).replace('<article ', '<article id="outline" ')}` +
    '<aside class="side">' +
    (pn ? `<div class="card pn"><h4>${esc(T.inSeries)}</h4>${pn}</div>` : '') +
    (ISL[lang] ? resourceLinks(l.seriesSlug, isl(lang, 'web').studyResource, lang) : '') +
    `<div class="card use"><h4>${esc(T.use)}</h4>` +
    (isPassage(ref) ? `<a class="btn ghost block" href="/study/?ref=${encodeURIComponent(ref)}&amp;comm=dick">${esc(T.study.replace('{ref}', trPassage(lang, ref)))}</a>` : '') +
    `<a class="btn ghost block" href="${l.url}" hreflang="en">${esc(T.english)}</a>` +
    `<button class="btn ghost block js-only" type="button" data-print>${esc(T.print)}</button>` +
    (ISL[lang] ? `<button class="btn ghost block js-only" type="button" data-copy="#outline">${esc(isl(lang, 'web').copyOutline)}</button>` : '') +
    shareLinks(title, P + l.url, T.share || 'Share', lang) +
    (T.bible ? `<p class="muted small use-note">${T.bible}</p>` : '') + '</div>' +
    `<div class="card"><h4>${esc(T.plan)}</h4><p style="margin:0 0 12px;font-size:14px" class="muted">${esc(T.planP)}</p>` +
    `<a class="btn block" href="${P}/subscribe/?start=${esc(l.id)}">${esc(T.planBtn)}</a></div>` +
    '</aside></div>';
  const pop = langPop(lang);
  const head = pop ? `<script src="/refpop.js?v=${ASSET_V}" defer></script><script>window.RHW_POP=${JSON.stringify(pop.client).replace(/</g, '\\u003c')}</script>` : '';
  return layout({ path: P + l.url, title, type: 'article', body, head, nav: 'lessons', lang,
    description: `${title}: ${T.note}`, og: 'lesson-' + l.slug, ogAlt: title });
}

/** A translated series page: the series' lessons, opening in the reader's language where translated. */
function trSeriesPage(s, lang) {
  const T = TR[lang], S = strings(lang), P = prefix(lang);
  const row = (l) => {
    const tr = l.tr && l.tr[lang];
    return `<li><a class="lesson-row" href="${tr ? P + l.url : l.url}"${tr ? '' : ' hreflang="en"'}>` +
      `<span class="date">${esc(dateIn(lang, l.date, true))}</span>` +
      `<span class="title"><strong>${esc(trMain(l, lang))}</strong>` +
      (tr ? (trHeading(l, lang) ? ` <span>— ${esc(trHeading(l, lang))}</span>` : '') :
        ` <span class="muted small">(${esc(T.enOnly)})</span>${l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? ` <span lang="en">— ${esc(l.heading)}</span>` : ''}`) + '</span>' +
      '<span class="arrow" aria-hidden="true">→</span></a></li>';
  };
  const body = `<div class="page-head"><div class="crumbs"><a href="${P}/lessons/">${esc(S.lessons)}</a>${s.order < 900 ? ' › ' + esc(T.series.replace('{n}', s.order)) : ''}</div>` +
    `<h1${serLang(lang, s.slug)}>${esc(serName(lang, s.slug, s.title))}</h1><p>${esc(countLessons(lang, s.lessons.length))}</p>${allTranslated(s.lessons, lang) ? '' : `<p class="muted small">${esc(T.seriesNote)}</p>`}</div>` +
    (ISL[lang] ? resourceLinks(s.slug, isl(lang, 'web').resourcesH, lang) : '') +
    '<ul class="card lesson-list">' + s.lessons.map(row).join('') + '</ul>';
  return layout({ path: `${P}/series/${s.slug}/`, title: serName(lang, s.slug, s.title), body, nav: 'lessons', lang, og: 'series-' + s.slug, description: `${serName(lang, s.slug, s.title)}: ${countLessons(lang, s.lessons.length)}` });
}

/** The outline as plain text, with a short header and footer. */
function lessonTextFile(l) {
  const head = [l.passage + (l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? ' — ' + l.heading : ''),
    [l.series, prettyDate(l.date)].filter(Boolean).join(' · '), SITE + l.url].join('\n');
  return head + '\n\n' + outlineText(l.html) +
    '\n—\nFrom Reading His Word (readinghisword.com), Sunday School lessons by Dick Clark.\n' +
    'Public domain (CC0): copy, adapt and share freely, no permission or credit needed.\n' +
    'Bible verses keep the terms of the translation quoted.' + (/\bESV\b/.test(l.html) ? ' ' + ESV_SHORT : '') + '\n';
}

function subscribePage(lib, lang = 'en') {
  const S = strings(lang);
  const P = prefix(lang);
  const body = `<div class="page-head"><div class="crumbs"><a href="${P}/lessons/">${esc(S.lessons)}</a> › ${esc(S.subTitle)}</div><h1>${esc(S.subH1)}</h1>` +
    `<p>${esc(S.subLede)}</p></div>` +
    subscribeBlock(lib, null, lang).replace('class="card subscribe"', 'class="card subscribe" style="margin-top:0"');
  return layout({ path: P + '/subscribe/', title: S.subTitle, nav: 'lessons', body, lang, og: 'site', description: S.subDesc });
}

function tokenPage(action, lang = 'en') {
  const W = isl(lang, 'web');
  const title = action === 'confirm' ? W.confirmTitle : W.unsubTitle;
  const words = { ok: action === 'confirm' ? W.okConfirm : W.okUnsub, fail: W.fail, incomplete: W.linkIncomplete, net: W.tokenNet };
  const body = `<div class="card notice" data-token-action="${action}" data-words="${esc(JSON.stringify(words))}"><h1>${esc(title)}</h1>` +
    `<p class="token-msg">${esc(action === 'confirm' ? W.confirming : W.processing)}</p>` +
    `<noscript><p>${esc(W.needJs)}</p></noscript>` +
    `<p style="margin-top:22px"><a class="btn" href="${prefix(lang)}/lessons/">${esc(W.browse)}</a></p></div>`;
  return layout({ path: `${prefix(lang)}/${action}/`, title, body, noindex: true, lang });
}

/** Which translated preacher bios exist. They are built and uploaded with the Study Tools (not in this repo), so the
    hubs ask the live site before linking them: only a bio that answers 404 is linked in English instead; if the site
    can't be reached, the language's link is kept. */
const BIO_404 = new Set();
/** The localized Bible-passage indexes of the English-language preachers (scripts/localize_sermon_index.py), checked the same way. */
const LOCIDX_404 = new Set(), LOCIDX_OK = new Set();
const locIdxPath = (code, id) => `/study/sermons/${code.toLowerCase()}/${id}-en.html`;
const bioPath = (code, id) => `/study/preachers/${code.toLowerCase()}/${id}.html`;
const nativeBioPath = (n, code) => `/study/preachers/${(n.bioIn && n.bioIn[code]) || n.bio}/${n.id}.html`;
async function checkBios() {
  const paths = new Set();
  for (const { code } of LANGS) if (code !== 'en') {
    for (const p of PREACHERS) paths.add(bioPath(code, p.id));
    for (const n of NATIVE) if (n.in[code]) paths.add(nativeBioPath(n, code));
  }
  const idx = new Set();
  for (const { code } of LANGS) if (code !== 'en') for (const p of PREACHERS) { idx.add(locIdxPath(code, p.idx || p.id)); if (p.more) idx.add(locIdxPath(code, p.more.idx)); }
  await mapLimit([...paths, ...idx], 8, async (u) => {
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        const r = await fetch(SITE + u, { method: 'HEAD', signal: AbortSignal.timeout(20000) });
        if (r.status === 404) (idx.has(u) ? LOCIDX_404 : BIO_404).add(u); else if (r.ok && idx.has(u)) LOCIDX_OK.add(u);
        if (r.status === 404 || r.ok) return;
      } catch { /* try again; if the site still can't be reached, keep the link */ }
      await new Promise((res) => setTimeout(res, 1000 * (attempt + 1)));
    }
  });
  if (LOCIDX_404.size) console.log(`Sermons: ${LOCIDX_404.size} localized sermon indexes not on the site yet, linked in English instead`);
  if (BIO_404.size) console.log(`Sermons: ${BIO_404.size} translated preacher bios not on the site yet, linked in English instead`);
}

/** /sermons/ in each language, wholly in that language (Dick, Dec 17, 2026): first the preachers who preached in it,
    then the English-language preachers, whose names, dates and blurbs are translated; in Hindi, Tamil, Telugu and Korean
    their cards lead to the translated sermons. Bio links go to the bio in the page's language. */
function sermonsPage(lang = 'en') {
  const S = strings(lang);
  const P = prefix(lang);
  const num = (n) => new Intl.NumberFormat(locale(lang)).format(n);
  const enHl = lang !== 'en' ? ' hreflang="en"' : '';
  // the singular only where the language has its own (strings() falls back to English)
  const one = lang === 'en' || S.sermonsCountOne !== strings('en').sermonsCountOne ? S.sermonsCountOne : '';
  const plural = new Intl.PluralRules(locale(lang));
  const count = (n) => fmt(plural.select(n) === 'one' && one ? one : S.sermonsCount, num(n));
  // the early-church letters and writings: their own counts, heading and "About the author" (WRITINGS_UI, English as fallback)
  const W = { ...WRITINGS_UI.en, ...(WRITINGS_UI[lang] || {}) };
  const kindCount = (kind, n) => fmt(plural.select(n) === 'one' ? W[kind + 'CountOne'] : W[kind + 'Count'], num(n));
  const bioLink = (path, enPath, label = S.aboutPreacher || 'About the preacher') => (lang === 'en' ? `<a class="bio" href="${enPath}">` : BIO_404.has(path) ? `<a class="bio" href="${enPath}" hreflang="en">` : `<a class="bio" href="${path}">`) +
    esc(label) + '</a>';
  const card = (c) => `<div class="card preacher"><img class="preacher-img" src="${c.img}" alt="" width="84" height="104" loading="lazy" onerror="this.style.visibility='hidden'">` +
    `<div class="preacher-main"><span class="eyebrow">${esc(c.eyebrow)}</span>` +
    `<h2${c.nl}><a href="${c.href}"${c.hl}>${esc(c.name)}</a> <span class="muted">${esc(c.years)}</span></h2>` +
    `<p${c.nl}>${c.blurb}</p><p class="preacher-links">${c.links}</p></div></div>`;
  const natives = NATIVE.filter((n) => n.in[lang]).map((n) => {
    const href = `/study/sermons/${n.id}.html`;
    return card({ img: `/study/preachers/${n.id}-portrait.jpg`, eyebrow: count(n.count), name: n.in[lang].name, years: n.years, href, hl: '', nl: '', blurb: n.in[lang].blurb,
      links: `<a class="go" href="${href}">${esc(S.sermonsGo)}</a>` + bioLink(nativeBioPath(n, lang), `/study/preachers/${n.id}.html`) });
  });
  const T = TRANSLATED[lang], I = PREACHERS_I18N[lang] || {};
  // an English index in this language (falls back to the English index until it's on the site)
  const locOf = (idx, href) => (lang === 'en' || LOCIDX_404.has(locIdxPath(lang, idx)) ? href : locIdxPath(lang, idx));
  const englishCard = (x) => {
    const t = lang !== 'en' && I[x.id], nl = lang !== 'en' && !t ? ' lang="en"' : '';   // untranslated: marked English
    const tr = T && T[x.id], trHref = `/study/sermons/${lang === 'pt-PT' ? 'pt' : lang.toLowerCase()}/${x.id}.html`;
    const loc = locOf(x.idx || x.id, x.href), locHl = loc === x.href ? enHl : '';
    // Augustine: his letters too (Dick, Dec 18, 2026)
    const more = x.more ? (() => { const m = locOf(x.more.idx, x.more.href); return `<a class="go" href="${m}"${m === x.more.href ? enHl : ''}>${esc(W.lettersGo)}</a>`; })() : '';
    const links = (tr ? `<a class="go" href="${trHref}">${esc(S.sermonsTrGo)}</a><a class="go" href="${loc}"${locHl}>${esc(S.sermonsEnGo)}</a>`
      : `<a class="go" href="${loc}"${locHl}>${esc(S.sermonsGo)}</a>`) + more + bioLink(bioPath(lang, x.id), `/study/preachers/${x.id}.html`, x.kind ? W.aboutAuthor : undefined);
    const eyebrow = (x.kind ? kindCount(x.kind, x.count) : tr ? fmt(S.sermonsTrCount, num(tr)) + ' · ' + fmt(S.sermonsEnCount, num(x.count)) : count(x.count)) +
      (x.more ? ' · ' + kindCount(x.more.kind, x.more.count) : '');
    return card({ img: `/study/preachers/${x.id}-portrait.jpg`, href: tr ? trHref : loc, hl: tr ? '' : locHl, nl, links, eyebrow,
      name: t ? t.name : x.name, years: t ? t.years : x.years, blurb: t ? t.blurb : x.blurb });
  };
  const english = PREACHERS.filter((x) => !x.kind).map(englishCard);
  const fathers = PREACHERS.filter((x) => x.kind).map(englishCard);
  // Arabic and Uyghur: keep number ranges (354–430, 1888–1890) in reading order inside right-to-left text (a mark before
  // the first number too: after Arabic letters a bare number would otherwise read right to left and the range would flip).
  if (RTL.has(lang)) { const fix = (s) => s.replace(/(\d+)–(\d)/g, '\u200e$1\u200e–\u200e$2');  for (const k of [natives, english, fathers]) k.forEach((c, i) => { k[i] = fix(c); }); }
  const list = (cards, cls = '') => `<div class="preacher-list${cls}">` + cards.join('') + '</div>';   // compact: many preachers (nl)
  // English hub: the preachers who preached in the site's other languages, by language, after the English ones
  const OTHER = { es: ['Spanish', 'Español', 'es'], pt: ['Portuguese', 'Português', 'pt'], fr: ['French', 'Français', 'fr'], de: ['German', 'Deutsch', 'de'],
    nl: ['Dutch', 'Nederlands', 'nl'], it: ['Italian', 'Italiano', 'it'], pl: ['Polish', 'Polski', 'pl'], uk: ['Ukrainian', 'Українська', 'uk'], ta: ['Tamil', 'தமிழ்', 'ta'], bn: ['Bengali', 'বাংলা', 'bn'], ar: ['Arabic', 'العربية', 'ar'], ru: ['Russian', 'Русский', 'ru'], 'zh-tw': ['Chinese', '中文', 'zh-TW'] };
  const others = lang !== 'en' ? '' : `<h2 class="sermons-sec">${esc(S.sermonsOtherH)}</h2><p class="sermons-sec-p">${esc(S.sermonsOtherP)}</p><div class="other-langs">` +
    Object.entries(OTHER).map(([dir, [enName, own, code]]) => {
      const ps = NATIVE.filter((n) => n.bio === dir);
      if (!ps.length) return '';
      const hl = htmlLang(code);
      return `<section class="card other-lang"><h3>${esc(enName)} · <span lang="${hl}">${esc(own)}</span></h3><ul>` + ps.map((n) => {
        const x = n.in[code] || Object.values(n.in)[0];
        return `<li><a href="/study/sermons/${n.id}.html" hreflang="${hl}" lang="${hl}">${esc(x.name)}</a> <span class="muted">${esc(n.yearsEn || n.years)} · ${esc(count(n.count))}</span></li>`;
      }).join('') + '</ul></section>';
    }).join('') + '</div>';
  const body = `<div class="page-head"><h1>${esc(S.sermonsTitle)}</h1><p class="lede">${esc(S.sermonsLede)}</p></div>` +
    (natives.length ? `<h2 class="sermons-sec">${esc(S.sermonsHereH)}</h2>` + (natives.length > 8 ? list(natives, ' compact') : list(natives)) : '') +
    (T ? `<h2 class="sermons-sec">${esc(S.sermonsTrH)}</h2><p class="sermons-sec-p">${esc(S.sermonsTrP)}</p>`
      : lang !== 'en' ? `<h2 class="sermons-sec">${esc(S.sermonsEnH)}</h2>` : '') + list(english) +
    (fathers.length ? `<h2 class="sermons-sec">${esc(W.fathersH)}</h2><p class="sermons-sec-p">${W.fathersP}</p>` + list(fathers) : '') + others +
    `<section class="card prose sermons-study"><h2>${esc(S.sermonsPassH)}</h2>` +
    `<p>${esc(S.sermonsPassP).replace('{study}', `<a href="/study/">${esc(S.studyTools)} →</a>`)}</p></section>`;
  return layout({ path: P + '/sermons/', title: S.sermonsTitle, nav: 'sermons', body, lang, og: 'site', description: S.sermonsDesc });
}
function goodNewsPage(lang = 'en') {
  const g = goodNewsBody(lang);
  return layout({ path: prefix(lang) + '/good-news/', title: g.title, nav: '', body: g.body, lang, og: 'site', description: g.desc });
}

/** What is public domain here and what isn't (Dick, Dec 30, 2026: "update license information to be 100 percent accurate ...
    I want to promote PD material/content over licensed / by permission stuff"). Text: build/licenses-i18n.json. The lists of
    Bibles come from the Study Tools' own list (study/app.js), so a new Bible shows up here by itself. */
const LICENSES = JSON.parse(await readFile(new URL('./licenses-i18n.json', import.meta.url), 'utf8'));
const LIC_BIBLES = bibleLicenses(await readFile(new URL('../study/app.js', import.meta.url), 'utf8'));
const ESV_SHORT = 'Verses marked ESV: ESV® Bible, © 2001 by Crossway. Used by permission. All rights reserved.';
const ESV_NOTICE = 'Scripture quotations marked ESV are from the ESV® Bible (The Holy Bible, English Standard Version®), © 2001 by Crossway, a publishing ministry of Good News Publishers. Used by permission. All rights reserved. The ESV text may not be quoted in any publication made available to the public by a Creative Commons license. The ESV may not be translated in whole or in part into any other language.';
function licText(t, P) { return t.replace('{a}', `<a href="${P}/licenses/">`).replace('{/a}', '</a>'); }
function licensesPage(lang = 'en') {
  const X = LICENSES[lang], base = lang.split('-')[0], cc0 = (t) => esc(t).replace('{cc0}', CC0);
  const list = (cls, tag) => {
    const bs = LIC_BIBLES.filter((b) => b.cls === cls), mine = (b) => (b.lang.split('-')[0] === base ? 0 : b.lang === 'en' ? 1 : 2);
    bs.sort((a, b) => mine(a) - mine(b) || (mine(a) === 2 ? a.lang.localeCompare(b.lang) : 0));
    return '<ul>' + bs.map((b) => `<li lang="${esc(b.lang)}" dir="auto">${esc(b.name)}${tag ? ` <span class="muted" lang="en">(${esc(b.lic)})</span>` : ''}</li>`).join('') + '</ul>';
  };
  const n = (cls) => LIC_BIBLES.filter((b) => b.cls === cls).length;
  const bibles = (cls, tag) => `<details class="lic-list"><summary>${esc(X.bib)} (${n(cls)})</summary>${list(cls, tag)}</details>`;
  const by = 'https://creativecommons.org/licenses/', L = (k) => `<a href="${by}${k}/4.0/">CC ${k.toUpperCase()} 4.0</a>`;
  const body = `<article class="card prose"><h1>${esc(X.title)}</h1><p>${esc(X.lead)}</p>` +
    `<h2 class="about-h">${esc(X.h1)}</h2><p>${esc(X.p1)}</p><ul><li>${cc0(X.a1)}</li><li>${cc0(X.a2)}</li><li>${esc(X.a3)}</li></ul>${bibles('pd')}` +
    `<p>${esc(X.q)}</p><p>${esc(X.us)}</p><p>${esc(X.chk)}</p>${list('chk')}` +
    `<h2 class="about-h">${esc(X.h2)}</h2><p>${esc(X.p2)}</p><ul><li>${esc(X.b1)} (${L('by-sa')})</li>` +
    `<li>${esc(X.b2)} (<span lang="en" dir="ltr">STEPBible, Open Scriptures, SBLGNT, OpenBible.info</span>: ${L('by')})</li>` +
    `<li>${esc(X.b3)} (<a href="https://openfontlicense.org/" lang="en">SIL Open Font License</a>)</li></ul>${bibles('cc', true)}` +
    `<h2 class="about-h">${esc(X.h3)}</h2><p>${esc(X.p3)}</p>${bibles('perm')}<p>${esc(X.c1)}</p>` +
    `<p class="muted small" lang="en" dir="ltr">${ESV_NOTICE}</p>` +
    `<p>${esc(X.end).replace('{mail}', '<a href="mailto:info@readinghisword.com" dir="ltr">info@readinghisword.com</a>')}</p></article>`;
  return layout({ path: prefix(lang) + '/licenses/', title: X.title, body, lang, description: X.lead.slice(0, 200), og: 'site' });
}

/** Dick's name as the reader's language writes it (Dick, Dec 31, 2026: "whatever is the most phonetic and would be most conventional"). */
const WHO_NAMES = JSON.parse(await readFile(new URL('./commentators-i18n.json', import.meta.url), 'utf8'));
const MY_NAME = (lang) => (WHO_NAMES[lang] || {})['dick-clark'] || 'Dick Clark';
function aboutPage(lang = 'en') {
  const S = strings(lang);
  const P = prefix(lang);
  const body = `<article class="card prose"><h1>${esc(S.aboutTitle)}</h1>` +
    S.aboutP.map((p) => `<p>${p.replace('{sub}', P + '/subscribe/')}</p>`).join('') +
    `<h2 class="about-h">${esc(S.aboutAuthor)}</h2>` +
    `<div class="author"><img src="/dick-clark.jpg" alt="${esc(MY_NAME(lang))}" width="220" height="220">` +
    `<div><p><strong>${esc(MY_NAME(lang))}</strong></p>` +
    `<p><a href="/study/commentators/${lang === 'en' ? '' : lang.toLowerCase() + '/'}dick-clark.html">${esc(S.readBio)}</a></p></div></div>` +
    `<h2 class="about-h">${esc(S.pdH)}</h2>` +
    `<p>${licText(S.pdP.replace('{cc0}', CC0_FULL), P)}</p>` +
    '</article>';
  return layout({ path: P + '/about/', title: S.aboutTitle, nav: 'about', body, lang, og: 'site', description: S.aboutDesc });
}

function resourcePage(id, r, lib, lang = 'en') {
  const s = lib.series.find((x) => r.series.includes(x.slug)), S = strings(lang), P = prefix(lang), W = isl(lang, 'web'), X = r.words(isl(lang, r.group));
  const crumbs = `<a href="${P}/lessons/">${esc(lang === 'en' ? 'Lessons' : S.lessons)}</a>` + (s ? ` › <a href="${P}/series/${esc(s.slug)}/">${esc(serName(lang, s.slug, s.title))}</a>` : '') + ` › ${esc(W.studyResource)}`;
  const body = `<div class="page-head"><div class="crumbs">${crumbs}</div><h1>${esc(X.title)}</h1><p>${esc(X.blurb)}</p></div>` +
    `<article class="card resource">${r.render(X)}` +
    `<p class="no-print js-only" style="margin-top:28px"><button class="btn ghost" type="button" data-print>${esc(W.printChart)}</button></p></article>`;
  return layout({ path: `${P}/resources/${id}/`, title: X.title, body, lang, alts: islAlts(`/resources/${id}/`), description: X.blurb, og: 'resource-' + id });
}

/** Privacy (Dec 19, 2026): required for the Google Play listing; covers the website, the email plans and the Android app. English only. */
const PRIVACY_LABEL = { tk: "Gizlinlik", tg: "Махфият", ky: "Купуялуулук", kk: "Құпиялық", uz: "Maxfiylik", en: 'Privacy', es: 'Privacidad', 'pt-PT': 'Privacidade', pt: 'Privacidade', fr: 'Confidentialité', it: 'Privacy', de: 'Datenschutz', nl: 'Privacy', pl: 'Prywatność', uk: 'Конфіденційність', ru: 'Конфиденциальность', ht: 'Konfidansyalite', sw: 'Faragha', am: 'ግላዊነት', yo: 'Àṣírí', ar: 'الخصوصية', ug: 'شەخسىيەت', hi: 'गोपनीयता', ta: 'தனியுரிமை', te: 'గోప్యత', zh: '隐私', 'zh-TW': '隱私', ko: '개인정보', vi: 'Quyền riêng tư', tl: 'Privacy', bn: 'গোপনীয়তা', ha: 'Sirri', my: 'ကိုယ်ရေးအချက်အလက်' };
function privacyPage(lang = 'en') {
  const X = isl(lang, 'privacy'), x = (n) => X['x' + String(n).padStart(2, '0')];
  const sec = (h, ...ps) => `<h2 class="about-h">${x(h)}</h2>` + ps.map((n) => `<p>${x(n)}</p>`).join('');
  const body = `<article class="card prose"><h1>${x(0)}</h1><p class="muted">${x(1)}</p><p>${x(2)}</p>` +
    sec(3, 4, 5) + sec(6, 7, 8) + sec(9, 10, 11) + sec(12, 13, 14) + sec(15, 16) + sec(17, 18) + sec(19, 20) + '</article>';
  return layout({ path: prefix(lang) + '/privacy/', title: x(0), body, lang, alts: islAlts('/privacy/'), description: String(x(2)).replace(/<[^>]+>/g, '').slice(0, 200) });
}

/** How the AI translations were made, and that they are public domain (Dick, Dec 22, 2026). Text: build/translations-note.json, one entry per language. */
const TRANS_NOTE = JSON.parse(await readFile(new URL('./translations-note.json', import.meta.url), 'utf8'));
function translationsPage(lang = 'en') {
  const N = TRANS_NOTE[lang];
  const body = `<article class="card prose"><h1>${N.title}</h1><p>${N.intro}</p>` + N.sections.map((x) => `<h2 class="about-h">${x.h}</h2>` +
    (x.p || []).map((p) => `<p>${p}</p>`).join('') + (x.ul ? `<ul>${x.ul.map((li) => `<li>${li}</li>`).join('')}</ul>` : '')).join('') + '</article>';
  return layout({ lang, path: prefix(lang) + '/translations/', title: N.title, body, description: N.desc });
}

function notFoundPage() {
  const W = isl('en', 'web');
  const all = Object.fromEntries(Object.keys(ISL).filter((c) => c !== 'en').map((c) => [c, [isl(c, 'web').nfTitle, isl(c, 'web').nfText, isl(c, 'web').browse, prefix(c), htmlLang(c), RTL.has(c) ? 1 : 0]]));
  const body = `<div class="card notice" id="nf"><h1>${esc(W.nfTitle)}</h1><p>${esc(W.nfText)}</p>` +
    `<p style="margin-top:22px"><a class="btn" href="/lessons/">${esc(W.browse)}</a></p></div>` +
    `<script>(function(){try{var A=${JSON.stringify(all).replace(/</g, '\\u003c')},m=/^\\/([a-z]{2}(?:-[a-z]{2})?)\\//.exec(location.pathname),c=m?m[1]:JSON.parse(localStorage.getItem('rhw.lang')||'""');` +
    `var k=Object.keys(A).filter(function(x){return x.toLowerCase()===String(c).toLowerCase()})[0],x=A[k];if(!x)return;var d=document.getElementById('nf');d.lang=x[4];if(x[5])d.dir='rtl';` +
    `d.querySelector('h1').textContent=x[0];d.querySelector('p').textContent=x[1];var a=d.querySelector('a');a.textContent=x[2];a.href=x[3]+'/lessons/'}catch(e){}})();</script>`;
  return layout({ path: '/404.html', title: W.nfTitle, body, noindex: true });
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
  await loadTranslations(all);
  for (const l of all) for (const lang of Object.keys(l.tr || {})) {
    const P = prefix(lang);
    TR_PAGES.set(l.url, { ...(TR_PAGES.get(l.url) || {}), [lang]: P + l.url });
    const sp = `/series/${l.seriesSlug}/`;
    TR_PAGES.set(sp, { ...(TR_PAGES.get(sp) || {}), [lang]: P + sp });
  }
  await loadFigures();

  const missing = all.filter((l) => !l.html);
  if (missing.length) throw new Error(`${missing.length} outlines came back empty; refusing to build.`);

  // Cache-busting version for CSS/JS from their contents.
  const h = createHash('sha256');
  for (const f of ['style.css', 'site.js', 'config.js', 'study/refpop.js']) h.update(await readFile(join(ROOT, f)));
  ASSET_V = h.digest('hex').slice(0, 10);

  await rm(OUT, { recursive: true, force: true });
  await mkdir(OUT, { recursive: true });
  for (const f of STATIC_FILES) { await mkdir(dirname(join(OUT, f)), { recursive: true }); await copyFile(join(ROOT, f), join(OUT, f)); }
  await copyFile(join(ROOT, 'study', 'refpop.js'), join(OUT, 'refpop.js'));   // the reference pop-ups on lesson pages
  await writeFile(join(OUT, '.htaccess'), await readFile(join(ROOT, 'server', 'htaccess')));

  // Link-preview images: one per lesson, series and study resource, plus the site and the Lessons page.
  const heading = (l) => (l.heading && l.heading !== l.passageRaw && l.heading !== l.passage ? l.heading : '');
  const cards = [
    { name: 'site', kicker: 'Bible study tools · Sunday School lessons', title: 'Read the Bible closely', sub: 'Translations side by side, Hebrew and Greek, commentaries, and verse-by-verse lessons', foot: 'Free · lessons in the public domain · <b>readinghisword.com</b>' },
    { name: 'lessons', kicker: 'Sunday School lessons', title: 'Verse by verse', sub: `${all.length} lesson outlines in ${lib.series.length} series, from Genesis to the Epistles`, foot: 'Free and in the public domain · <b>readinghisword.com</b>' },
  ].concat(lib.series.map((s) => ({ name: 'series-' + s.slug, kicker: s.order < 900 ? `Series ${s.order} · Sunday School lessons` : 'Sunday School lessons', title: s.title,
    sub: `${s.lessons.length} verse-by-verse lesson outline${s.lessons.length === 1 ? '' : 's'}${yearRange(s) ? ', ' + yearRange(s) : ''}`, foot: 'Free and in the public domain · <b>readinghisword.com</b>' })))
    .concat(all.map((l) => ({ name: 'lesson-' + l.slug, kicker: `${l.series} · Sunday School lesson`, title: l.passage, sub: heading(l),
      foot: (l.date ? `<b>${esc(prettyDate(l.date, true))}</b> · ` : '') + 'Free and in the public domain · readinghisword.com' })))
    .concat(Object.entries(RESOURCES).map(([id, r]) => ({ name: 'resource-' + id, kicker: 'Study resource', title: r.title, sub: r.blurb, foot: 'Free and in the public domain · <b>readinghisword.com</b>' })));
  if (process.env.SKIP_OG !== '1') OG = await buildOgImages(cards, OG_CACHE, join(OUT, 'og'));

  await checkBios();
  await loadHomeFacts();
  // Home, Lessons, Reading plan and About in every interface language (/, /es/, /fr/ … /pt-pt/).
  for (const { code } of LANGS) {
    const P = prefix(code);
    await write(P + '/', homePage(lib, all, code));
    await write(P + '/lessons/', lessonsPage(lib, all, code));
    await write(P + '/about/', aboutPage(code));
    await write(P + '/licenses/', licensesPage(code));
    await write(P + '/sermons/', sermonsPage(code));
    await write(P + '/subscribe/', subscribePage(lib, code));
  }
  for (const { code } of LANGS) await write(prefix(code) + '/good-news/', goodNewsPage(code));
  // What the backend's confirmation and "series finished" emails say (backend/Code.gs, mail_)
  for (const l of Object.keys(ISL)) if (l !== 'en') await write(`/email/words/${l}.json`, JSON.stringify({ w: ISL[l].mail, series: SERIES_TR[l] || {} }));
  for (const l of Object.keys(ISL)) {
    await write(prefix(l) + '/confirm/', tokenPage('confirm', l));
    await write(prefix(l) + '/unsubscribe/', tokenPage('unsubscribe', l));
    if (l !== 'en') await write(prefix(l) + '/privacy/', privacyPage(l));
  }
  await write('/404.html', notFoundPage());
  await write('/privacy/', privacyPage('en'));
  for (const l of Object.keys(TRANS_NOTE)) await write(prefix(l) + '/translations/', translationsPage(l));
  // The Android beta download: /app/ and /app/beta/ (build/app-beta.mjs).
  await writeAppBeta({ out: OUT, cacheDir: join(ROOT, '.cache'), layout, esc,
    langs: Object.keys(ISL).map((l) => ({ lang: l, prefix: prefix(l), words: isl(l, 'app'), date: (iso) => dateIn(l, new Date(iso).toLocaleDateString('en-CA', { timeZone: 'America/Chicago' })), alts: islAlts('/app/') })) });

  // Bible chapter data (see build/bible.mjs), loaded before the lesson pages so they can link to their chapters.
  const bible = process.env.SKIP_BIBLE === '1' ? null : await loadBible(join(ROOT, '.cache'));
  const chaptersOf = {};
  if (bible) {
    for (const [key, urls] of Object.entries(bible.lessonIndex)) {
      const [slug, c] = key.split('/');
      const b = bible.meta.books.find((x) => x.slug === slug);
      if (!b || !bible.chapters[key]) continue;
      for (const u of urls) (chaptersOf[u] = chaptersOf[u] || []).push({ url: `/bible/${slug}/${c}/`, name: `${slug === 'psalms' ? 'Psalm' : b.name} ${c}` });
    }
  }

  for (const s of lib.series) {
    await write(`/series/${s.slug}/`, seriesPage(s));
    for (let i = 0; i < s.lessons.length; i++) {
      const l = s.lessons[i];
      await write(l.url, lessonPage(l, s.lessons[i - 1], s.lessons[i + 1], chaptersOf[l.url] || []));
      await write(l.url + 'outline.txt', lessonTextFile(l));
      await write(`/l/${l.id}/`, redirectPage(l.url));
    }
  }
  for (const lang of TR_LANGS) for (const s of lib.series) {
    if (!s.lessons.some((l) => l.tr && l.tr[lang])) continue;
    await write(`${prefix(lang)}/series/${s.slug}/`, trSeriesPage(s, lang));
    for (let i = 0; i < s.lessons.length; i++) {
      const l = s.lessons[i];
      if (l.tr && l.tr[lang]) await write(prefix(lang) + l.url, trLessonPage(l, lang, s.lessons[i - 1], s.lessons[i + 1]));
    }
  }
  for (const [id, r] of Object.entries(RESOURCES)) for (const l of Object.keys(ISL)) await write(`${prefix(l)}/resources/${id}/`, resourcePage(id, r, lib, l));

  // Bible chapter pages (/bible/…), plain HTML for readers without JavaScript and for search engines.
  const bibleUrls = [];
  if (bible) {
    const byUrl = Object.fromEntries(all.map((l) => [l.url, l]));
    const page = (path, p) => write(path, layout({ path, nav: 'study', ...p }));
    await page('/bible/', bibleIndexPage(bible));
    bibleUrls.push('/bible/');
    for (const b of bible.meta.books) {
      await page(`/bible/${b.slug}/`, bibleBookPage(bible, b));
      bibleUrls.push(`/bible/${b.slug}/`);
      for (let c = 1; c <= b.chapters; c++) {
        if (!bible.chapters[`${b.slug}/${c}`]) continue;
        await page(`/bible/${b.slug}/${c}/`, { type: 'article', ...bibleChapterPage(bible, b, c, byUrl) });
        bibleUrls.push(`/bible/${b.slug}/${c}/`);
      }
    }
  }

  // Search index and old-link lookup (used by site.js).
  // Series list for the Study Tools app (/study/): order, title, size, and which
  // series is still being written (the first one, as on the home page).
  await write('/series.json', JSON.stringify(lib.series.map((s, i) => ({
    slug: s.slug, title: s.title, order: s.order, n: s.lessons.length, current: i === 0,
  }))));

  await write('/search.json', JSON.stringify(all.map((l) => ({
    id: l.id, u: l.url, p: l.passage, h: l.heading !== l.passageRaw ? l.heading : '', s: l.series, ss: l.seriesSlug, d: l.date,
  }))));
  // The same two lists in every other language (Dick, Dec 30, 2026): passage, heading and series as that reader sees them,
  // with the English passage (pe) and heading (he) kept for working out verse ranges and for searches typed in English.
  for (const { code } of LANGS) {
    if (code === 'en') continue;
    const P = prefix(code);
    await write(P + '/series.json', JSON.stringify(lib.series.map((s, i) => ({
      slug: s.slug, title: serName(code, s.slug, s.title), order: s.order, n: s.lessons.length, current: i === 0,
    }))));
    await write(P + '/search.json', JSON.stringify(all.map((l) => {
      const has = l.tr && l.tr[code], he = l.heading !== l.passageRaw ? l.heading : '';
      return { id: l.id, u: l.url, p: has ? trMain(l, code) : trPassage(code, l.passage), h: has ? trHeading(l, code) : he,
        s: serName(code, l.seriesSlug, l.series), ss: l.seriesSlug, d: l.date, pe: l.passage, he };
    })));
  }

  // The Android app's content feed (/app/v1/, see build/app-feed.mjs and docs/app-feed.md).
  await writeAppFeed({ out: OUT, root: ROOT, lib, all, linkRefs, trMain, trHeading, enBooks: RHWPop.en });

  // Sitemap and robots.
  const lastmod = (l) => (l.modified ? new Date(Number(l.modified)).toISOString().slice(0, 10) : l.date);
  const newest = all.map(lastmod).filter(Boolean).sort().pop();
  const urls = LANGS.flatMap(({ code }) => [[prefix(code) + '/', newest], [prefix(code) + '/lessons/', newest], [prefix(code) + '/about/'], [prefix(code) + '/licenses/'], [prefix(code) + '/sermons/'], [prefix(code) + '/subscribe/'], [prefix(code) + '/good-news/']])
    .concat([['/study/'], ...Object.keys(ISL).map((l) => [prefix(l) + '/privacy/']), ...Object.keys(TRANS_NOTE).map((l) => [prefix(l) + '/translations/']), ...Object.keys(ISL).map((l) => [prefix(l) + '/app/'])])
    .concat(lib.series.map((s) => [`/series/${s.slug}/`, s.lessons.map(lastmod).filter(Boolean).sort().pop()]))
    .concat(all.map((l) => [l.url, lastmod(l)]))
    .concat([...TR_PAGES.values()].flatMap((m) => Object.values(m)).map((u) => [u]))
    .concat(Object.keys(RESOURCES).flatMap((id) => Object.keys(ISL).map((l) => [`${prefix(l)}/resources/${id}/`])))
    .concat(bibleUrls.map((u) => [u]))
    .concat((await sermonUrls()).map((u) => [u]))
    .concat((await studyUrls()).map((u) => [u]))
    .concat([...LOCIDX_OK].sort().map((u) => [u]))
    .filter(function ([u]) { return !this.has(u) && this.add(u); }, new Set());
  await write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    urls.map(([u, d]) => `  <url><loc>${SITE}${u}</loc>${d ? `<lastmod>${d}</lastmod>` : ''}</url>`).join('\n') + '\n</urlset>\n');
  // api.php fetches the licensed translations (NIV, ESV, NASB, CSB …) for readers. Crawlers that run the
  // Study Tools' JavaScript must not call it: every call counts against the API.Bible and ESV quotas.
  await write('/robots.txt', 'User-agent: *\nAllow: /\nDisallow: /l/\nDisallow: /confirm/\nDisallow: /unsubscribe/\n' +
    'Disallow: /app/v1/\nDisallow: /app/beta/\nDisallow: /study/api.php\nDisallow: /study/gscan/make.php\n\n' + `Sitemap: ${SITE}/sitemap.xml\n`);

  // The one service worker for the whole site, stamped with this build's assets (see sw.js).
  const shell = ['/', '/lessons/', '/about/', '/404.html', `/style.css?v=${ASSET_V}`, `/config.js?v=${ASSET_V}`, `/site.js?v=${ASSET_V}`,
    '/favicon.svg', '/manifest.json', '/icons/icon-192.png'];
  const swSrc = await readFile(join(ROOT, 'sw.js'), 'utf8');
  const swVer = createHash('sha256').update(swSrc).update(ASSET_V).update(await readFile(join(ROOT, 'manifest.json')))
    .update(await readFile(join(ROOT, 'server', 'htaccess'))).digest('hex').slice(0, 12);
  await writeFile(join(OUT, 'sw.js'), swSrc.replace("'__VERSION__'", JSON.stringify(swVer)).replace('__OUTLINE_SHELL__', JSON.stringify(shell))
    .replace('__OFFLINE_WORDS__', () => JSON.stringify(Object.fromEntries(LANGS.map(({ code }) => [code.toLowerCase(), [strings(code).brand, isl(code, 'web').tokenNet, strings(code).home].map(esc)])))));

  console.log(`Built ${all.length} lessons in ${lib.series.length} series → _site/`);
}

main().catch((e) => { console.error(e); process.exit(1); });
