// /good-news/ (and /es/good-news/, /fr/good-news/ …): the gospel and how to receive Christ, in four steps.
//
// The text of each language is in build/gospel/<code>.json, all with the same structure as en.json.
// Scripture is quoted word for word from a public-domain Bible in each language (Neno for Swahili and
// the IRV for Hindi, Tamil and Telugu are CC BY-SA 4.0, credited on the page). English quotes the Berean Standard Bible.
// Every Scripture reference links to that passage in the Study Tools (/study/?ref=…).
// The page is static and reads fine without JavaScript; the bridge drawing is inline SVG so it prints
// and works offline. Public domain (CC0).

import { readFileSync } from 'node:fs';
import { prefix } from './i18n.mjs';

const load = (f) => JSON.parse(readFileSync(new URL('./gospel/' + f, import.meta.url), 'utf8'));
const BOOKS = load('books.json');
const cache = {};
const content = (lang) => {
  if (!(lang in cache)) { try { cache[lang] = load(lang + '.json'); } catch { cache[lang] = null; } }
  return cache[lang];
};

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** "Jhn 3:16" / "1Co 15:3-4" / "Jhn 10:10b" → parts. */
function parseRef(key) {
  const m = /^(\S+) (\d+)(?::(\d+)([ab])?(?:-(\d+))?)?$/.exec(key);
  if (!m) throw new Error('gospel: bad reference ' + key);
  return { book: m[1], c: m[2], v1: m[3], part: m[4] || '', v2: m[5] };
}
/** The reference as readers of that language write it ("Juan 3:16", "Johannes 3,16", "约翰福音 3:16"). */
function refText(lang, key) {
  const r = parseRef(key);
  const name = (BOOKS[lang] || BOOKS.en)[r.book] || BOOKS.en[r.book];
  const sep = lang === 'de' ? ',' : ':';
  return name + ' ' + r.c + (r.v1 ? sep + r.v1 + r.part + (r.v2 ? '–' + r.v2 : '') : '');
}
/** The Study Tools link for a reference (English book names always parse there). */
function refHref(key) {
  const r = parseRef(key);
  return '/study/?ref=' + encodeURIComponent(BOOKS.en[r.book] + ' ' + r.c + (r.v1 ? ':' + r.v1 + (r.v2 ? '-' + r.v2 : '') : ''));
}
/** Quotes that start mid-sentence in their Bible ("for all have sinned…") get a capital first letter. */
const cap = (t) => t.replace(/^(\P{L}*)(\p{Ll})/u, (_, a, b) => a + b.toUpperCase());
const refLink = (lang, key) => `<a href="${esc(refHref(key))}">${esc(refText(lang, key))}</a>`;

/** Placeholders in the translated text: {{Act 3:19}} → linked reference, {P} → language prefix, {study:Jhn 1} → link. */
const fill = (lang, html) => html
  .replace(/\{\{([^}]+)\}\}/g, (_, k) => refLink(lang, k))
  .replace(/\{study:([^}]+)\}/g, (_, k) => esc(refHref(k)))
  .replace(/\{P\}/g, prefix(lang));

function bridge(b) {
  return `<figure class="gn-bridge">
<svg viewBox="0 0 640 230" role="img" aria-labelledby="gnBridgeT gnBridgeD">
<title id="gnBridgeT">${esc(b.title)}</title>
<desc id="gnBridgeD">${esc(b.desc)}</desc>
<path d="M0 90 H205 L190 230 H0 Z" fill="#1f3a5f"/>
<path d="M640 90 H435 L450 230 H640 Z" fill="#1f3a5f"/>
<path d="M205 90 L190 230 H450 L435 90" fill="#f6f1e7"/>
<text x="320" y="200" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="600" fill="#8a6d2b" letter-spacing="3">${esc(b.sin)}</text>
<text x="100" y="130" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="600" fill="#f6f1e7">${esc(b.us)}</text>
<text x="540" y="130" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="600" fill="#f6f1e7">${esc(b.god)}</text>
<rect x="150" y="74" width="340" height="16" rx="3" fill="#d4a94e"/>
<rect x="312" y="14" width="16" height="120" rx="3" fill="#d4a94e"/>
</svg>
<figcaption>${esc(b.caption)}</figcaption>
</figure>`;
}

function blocks(lang, C, list) {
  return list.map((b) => {
    if (b.p) return `<p>${fill(lang, b.p)}</p>`;
    if (b.turn) return `<p class="gn-turn">${fill(lang, b.turn)}</p>`;
    if (b.list) return '<ul class="gn-list">' + b.list.map((li) => `<li>${fill(lang, li)}</li>`).join('\n') + '</ul>';
    if (b.bridge) return bridge(C.bridge);
    if (b.prayer) return `<blockquote class="gn-prayer"><p>${esc(b.prayer)}</p></blockquote>`;
    if (b.v) {
      const shown = (C.verseRefs && C.verseRefs[b.v]) || b.v;
      return `<blockquote class="gn-verse"><p>${esc(cap(C.verses[b.v]))}</p><cite>${refLink(lang, shown)}</cite></blockquote>`;
    }
    throw new Error('gospel: unknown block ' + JSON.stringify(b));
  }).join('\n');
}

/** { title, desc, body } for the page in a language (English if that language has no text yet). */
export function goodNewsBody(lang = 'en') {
  const C = content(lang) || content('en');
  const L = content(lang) ? lang : 'en';
  const steps = C.steps.map((s, i) =>
    `<li><h2><span class="gn-n">${i + 1}</span>${esc(s.h)}</h2>\n${blocks(L, C, s.blocks)}</li>`).join('\n\n');
  const body = `<article class="card prose gospel"${L !== lang ? ' lang="en"' : ''}>
<span class="eyebrow">${esc(C.eyebrow)}</span>
<h1>${esc(C.h1)}</h1>
<p class="lede">${esc(C.lede)}</p>

<ol class="gn-steps">
${steps}
</ol>

<section class="gn-pray">
<h2>${esc(C.pray.h)}</h2>
${blocks(L, C, C.pray.blocks)}
</section>

<section class="gn-next" id="next">
<h2>${esc(C.next.h)}</h2>
${blocks(L, C, C.next.blocks)}
<h2>${esc(C.questions.h)}</h2>
${blocks(L, C, C.questions.blocks)}
</section>

<p class="muted small gn-src">${C.src}</p>
</article>`;
  return { title: C.title, desc: C.desc, body };
}
