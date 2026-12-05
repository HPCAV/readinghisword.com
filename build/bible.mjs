// Plain, pre-rendered Bible chapter pages: /bible/, /bible/<book>/, /bible/<book>/<chapter>/.
//
// The Study Tools (/study/) draw each chapter with JavaScript, so search engines mostly see only /study/.
// These pages give every chapter a real URL that reads fine without JavaScript: the KJV and the BSB side by
// side, the Hebrew or Greek word by word (transliteration, gloss, Strong's number), Matthew Henry's chapter
// introduction, and links to Dick's lessons on the chapter. Readers who want more open the chapter in the
// Study Tools.
//
// The data comes from the Study Tools' own chapter files on the live server (/study/data/<book>/<c>.json).
// Only the parts these pages use are kept, in .cache/bible/, and each chapter is refetched about once a
// month (a few per run), so the hourly build makes a handful of requests, not 1,189.

import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { esc, prettyDate } from './util.mjs';

const DATA = 'https://readinghisword.com/study/data/';
const MAX_AGE_DAYS = 30;
const REFRESH_PER_RUN = 60;

async function fetchJson(url, tries = 4) {
  for (let i = 1; ; i++) {
    try {
      const r = await fetch(url, { headers: { 'User-Agent': 'ReadingHisWord.com build' } });
      if (!r.ok) throw new Error(`${r.status} ${url}`);
      return await r.json();
    } catch (e) {
      if (i >= tries) throw e;
      await new Promise((res) => setTimeout(res, 1500 * i));
    }
  }
}

async function mapLimit(items, limit, fn) {
  let i = 0;
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (i < items.length) { const k = i++; await fn(items[k], k); }
  }));
}

/** The parts of a Study Tools chapter file these pages use. */
function compact(ch) {
  return {
    lang: ch.lang === 'he' ? 'he' : 'grc',
    henry: (ch.intro && ch.intro.henry) || '',
    verses: (ch.verses || []).map((v) => ({
      v: v.v,
      kjv: (v.texts && v.texts.KJV) || '',
      bsb: (v.texts && v.texts.BSB) || '',
      w: (v.words || []).map((w) => [w.g || '', w.tr || '', w.gl || '', w.s || '']),
    })),
  };
}

/** Loads meta.json, the lesson index and every chapter (from cache where fresh). */
export async function loadBible(cacheRoot) {
  const dir = join(cacheRoot, 'bible');
  await mkdir(dir, { recursive: true });
  const meta = await fetchJson(DATA + 'meta.json');
  const lessonIndex = await fetchJson(DATA + 'dick-index.json').catch(() => ({}));

  const stamps = existsSync(join(dir, 'stamps.json')) ? JSON.parse(await readFile(join(dir, 'stamps.json'), 'utf8')) : {};
  const all = meta.books.flatMap((b) => Array.from({ length: b.chapters }, (_, i) => ({ b, c: i + 1, key: `${b.slug}/${i + 1}` })));
  const now = Date.now();
  const file = (k) => join(dir, k.replace('/', '_') + '.json');
  const missing = all.filter((x) => !stamps[x.key] || !existsSync(file(x.key)));
  const stale = all.filter((x) => !missing.includes(x) && now - stamps[x.key] > MAX_AGE_DAYS * 864e5)
    .sort((a, b) => stamps[a.key] - stamps[b.key]).slice(0, REFRESH_PER_RUN);
  const todo = missing.concat(stale);
  if (todo.length) console.log(`Bible pages: fetching ${todo.length} chapter files (${missing.length} new).`);
  let failed = 0;
  await mapLimit(todo, 6, async (x) => {
    try {
      const ch = await fetchJson(DATA + x.key + '.json');
      await writeFile(file(x.key), JSON.stringify(compact(ch)));
      stamps[x.key] = now;
    } catch (e) {
      failed++;
      console.warn(`Bible pages: couldn't fetch ${x.key}: ${e.message}`);
    }
  });
  await writeFile(join(dir, 'stamps.json'), JSON.stringify(stamps));

  const chapters = {};
  for (const x of all) {
    if (existsSync(file(x.key))) chapters[x.key] = JSON.parse(await readFile(file(x.key), 'utf8'));
  }
  const have = Object.keys(chapters).length;
  // Refuse to build a site that would silently drop most of the Bible (e.g. the server was down on a first run).
  if (have < all.length * 0.95) throw new Error(`Bible pages: only ${have} of ${all.length} chapters available (${failed} failed).`);
  return { meta, lessonIndex, chapters };
}

/* ------------------------------------------------------------------ */

const TESTAMENT = { ot: 'Old Testament', nt: 'New Testament' };

/** Keeps commentary HTML to plain paragraphs and emphasis; drops the app's internal links. */
function cleanHtml(html) {
  return String(html || '')
    .replace(/<(script|style|iframe|object|embed|form)[\s\S]*?<\/\1>/gi, '')
    .replace(/<a\b[^>]*>([\s\S]*?)<\/a>/gi, '$1')
    .replace(/<(\/?)(p|em|i|strong|b|br|ul|ol|li|blockquote|sup|sub)(\s[^>]*)?>/gi, '<$1$2>')
    .replace(/<(?!\/?(p|em|i|strong|b|br|ul|ol|li|blockquote|sup|sub)>)[^>]*>/gi, '');
}

function wordsTable(words, lang) {
  if (!words.length) return '';
  const label = lang === 'he' ? 'Hebrew' : 'Greek';
  const rows = words.map(([g, tr, gl, s]) => {
    const n = (/^([GH])0*(\d+)/i.exec(s) || []);
    const strongs = n[1] ? n[1].toUpperCase() + n[2] : '';
    return `<tr><td class="orig" lang="${lang}"${lang === 'he' ? ' dir="rtl"' : ''}>${esc(g)}</td><td>${esc(tr)}</td><td>${esc(gl)}</td><td class="muted">${esc(strongs)}</td></tr>`;
  }).join('');
  return `<details class="bw"><summary>${label}, word by word</summary><div class="bw-scroll"><table>` +
    `<thead><tr><th>${label}</th><th>Sounds like</th><th>Meaning</th><th>Strong's</th></tr></thead><tbody>${rows}</tbody></table></div></details>`;
}

function chapterNav(meta, b, c) {
  const bi = meta.books.indexOf(b);
  const prev = c > 1 ? [b, c - 1] : bi > 0 ? [meta.books[bi - 1], meta.books[bi - 1].chapters] : null;
  const next = c < b.chapters ? [b, c + 1] : bi < meta.books.length - 1 ? [meta.books[bi + 1], 1] : null;
  const link = ([bk, n], dir) => `<a href="/bible/${bk.slug}/${n}/"><small>${dir}</small>${esc(bk.name)} ${n}</a>`;
  return (prev ? link(prev, '← Previous') : '') + (next ? link(next, 'Next →') : '');
}

export function bibleChapterPage({ meta, lessonIndex, chapters }, b, c, lessonsByUrl) {
  const ch = chapters[`${b.slug}/${c}`];
  const name = `${b.slug === 'psalms' ? 'Psalm' : b.name} ${c}`;
  const lang = ch.lang;
  const lessons = (lessonIndex[`${b.slug}/${c}`] || []).map((u) => lessonsByUrl[u]).filter(Boolean).sort((a, b) => (a.date < b.date ? -1 : 1));
  const verses = ch.verses.map((v) =>
    `<section class="bv" id="v${v.v}"><h2 class="bv-num"><a href="#v${v.v}" aria-label="${esc(name)}:${v.v}">${v.v}</a></h2>` +
    '<div class="bv-texts">' +
    (v.kjv ? `<p><span class="tr-tag">KJV</span>${esc(v.kjv)}</p>` : '') +
    (v.bsb ? `<p><span class="tr-tag">BSB</span>${esc(v.bsb)}</p>` : '') +
    '</div>' + wordsTable(v.w, lang) + '</section>').join('');
  const desc = `Read ${name} in the King James Version and the Berean Standard Bible, with the ${lang === 'he' ? 'Hebrew' : 'Greek'} word by word and Matthew Henry's introduction. Free.`;
  const studyHref = `/study/#/${b.slug}/${c}/1`;
  const body = `<div class="page-head"><div class="crumbs"><a href="/bible/">Bible</a> › <a href="/bible/${b.slug}/">${esc(b.name)}</a></div>` +
    `<h1>${esc(name)}</h1><p>King James Version and Berean Standard Bible, with the ${lang === 'he' ? 'Hebrew' : 'Greek'} word by word · <a href="${studyHref}">Open in the Study Tools</a></p></div>` +
    '<div class="reader"><article class="card bible">' + verses +
    (ch.henry ? `<section class="bh"><h2>Matthew Henry on ${esc(name)}</h2>${cleanHtml(ch.henry)}</section>` : '') +
    '</article><aside class="side">' +
    `<div class="card use"><h4>Study this chapter</h4><a class="btn block" href="${studyHref}">Open ${esc(name)} in the Study Tools</a>` +
    '<p class="muted small use-note">More translations side by side, the full commentaries, cross references and the lexicons.</p></div>' +
    (lessons.length ? '<div class="card pn"><h4>Lessons on this chapter</h4>' +
      lessons.map((l) => `<a href="${l.url}"><small>${esc(l.series)}${l.date ? ' · ' + esc(prettyDate(l.date, true)) : ''}</small>${esc(l.passage)}</a>`).join('') + '</div>' : '') +
    `<div class="card pn"><h4>Chapters</h4>${chapterNav(meta, b, c)}</div>` +
    '</aside></div>' +
    `<details class="card bible-credits"><summary>Sources</summary><ul>${meta.credits.map((x) => `<li>${x}</li>`).join('')}</ul></details>`;
  const head = `<script type="application/ld+json">${JSON.stringify({
    '@context': 'https://schema.org', '@type': 'WebPage', name: `${name} (KJV and BSB)`, description: desc, inLanguage: 'en',
    isPartOf: { '@type': 'WebSite', name: 'Reading His Word', url: 'https://readinghisword.com/' },
    about: { '@type': 'Book', name: 'The Bible' }, isAccessibleForFree: true,
    breadcrumb: { '@type': 'BreadcrumbList', itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Bible', item: 'https://readinghisword.com/bible/' },
      { '@type': 'ListItem', position: 2, name: b.name, item: `https://readinghisword.com/bible/${b.slug}/` },
      { '@type': 'ListItem', position: 3, name: name } ] },
  }).replace(/</g, '\\u003c')}</script>`;
  return { title: `${name} (KJV, BSB, ${lang === 'he' ? 'Hebrew' : 'Greek'})`, description: desc, body, head };
}

export function bibleBookPage({ meta, lessonIndex }, b) {
  const chs = Array.from({ length: b.chapters }, (_, i) => i + 1);
  const body = `<div class="page-head"><div class="crumbs"><a href="/bible/">Bible</a> › ${TESTAMENT[b.t] || ''}</div>` +
    `<h1>${esc(b.name)}</h1><p>${b.chapters} chapter${b.chapters === 1 ? '' : 's'}. Choose one to read it in the KJV and the BSB, with the ${b.t === 'ot' ? 'Hebrew' : 'Greek'} word by word.</p></div>` +
    '<div class="card bible-index"><ol class="ch-grid">' +
    chs.map((c) => `<li><a href="/bible/${b.slug}/${c}/"${lessonIndex[`${b.slug}/${c}`] ? ' class="has-lesson" title="A lesson covers this chapter"' : ''}>${c}</a></li>`).join('') +
    '</ol></div>' +
    `<p class="muted small">Chapters with a gold mark have a Sunday School lesson. <a href="/study/#/${b.slug}/1/1">Open ${esc(b.name)} in the Study Tools</a>.</p>`;
  return { title: `${b.name} — Bible chapters`, description: `Read ${b.name} chapter by chapter in the King James Version and the Berean Standard Bible, with the ${b.t === 'ot' ? 'Hebrew' : 'Greek'} word by word. Free.`, body };
}

export function bibleIndexPage({ meta }) {
  const group = (t) => `<section class="card bible-index"><h2>${TESTAMENT[t]}</h2><ul class="book-list">` +
    meta.books.filter((b) => b.t === t).map((b) => `<li><a href="/bible/${b.slug}/">${esc(b.name)}</a></li>`).join('') + '</ul></section>';
  const body = '<div class="page-head"><h1>The Bible</h1>' +
    '<p>Every chapter in the King James Version and the Berean Standard Bible, side by side, with the Hebrew or Greek word by word. ' +
    'For more translations, commentaries and lexicons, use the <a href="/study/">Study Tools</a>.</p></div>' + group('ot') + group('nt');
  return { title: 'The Bible, chapter by chapter', description: 'Read every chapter of the Bible in the King James Version and the Berean Standard Bible, with the Hebrew and Greek word by word. Free.', body };
}
