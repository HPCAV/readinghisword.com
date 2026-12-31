// Writes data/pages/<code>.json for study/pages.js: node scripts/pages_data.mjs <study data folder>
// From build/islands/<code>.json (wording), build/i18n.mjs (site name, menus, verse) and study/i18n.js (book names, Bibles).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { LANGS, strings, htmlLang } from '../build/i18n.mjs';
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(process.argv[2], 'pages'); fs.mkdirSync(OUT, { recursive: true });
const I = fs.readFileSync(ROOT + '/study/i18n.js', 'utf8'), A = fs.readFileSync(ROOT + '/study/app.js', 'utf8');
const k = I.indexOf('/*PACKS*/') + 9; let d = 0, e = k; for (; e < I.length; e++) { if (I[e] === '{') d++; else if (I[e] === '}' && !--d) break; }
const PK = JSON.parse(I.slice(k, e + 1));
const es = I.slice(I.indexOf('var BOOKS = {'), I.indexOf('var PACKS')).match(/es:\s*\{([\s\S]*?)\}/);
const ES = Object.fromEntries([...es[1].matchAll(/"?([0-9A-Za-z]{3})"?:\s*"([^"]+)"/g)].map((x) => [x[1], x[2]]));
const DIR = {}; for (const x of A.slice(A.indexOf('var LOCALDIR'), A.indexOf('var BUILTINDIR')).matchAll(/"([A-Za-z0-9]+)": "([a-z0-9]+)"/g)) DIR[x[1]] = x[2];
const SHORT = {}; for (const x of A.match(/var TR_SHORT = \{[^\n]*/)[0].matchAll(/"([A-Za-z0-9]+)": "([^"]+)"/g)) SHORT[x[1]] = x[2];
const site = fs.readFileSync(ROOT + '/site.js', 'utf8'), CA = JSON.parse(site.match(/var CA_DATES = (\{.*\});/)[1]);
const CC0 = '<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>';
const WHO = JSON.parse(fs.readFileSync(ROOT + '/build/commentators-i18n.json', 'utf8')); fs.mkdirSync(OUT + '/who', { recursive: true });
let n = 0;
for (const { code } of LANGS) {
  const f = `${ROOT}/build/islands/${code}.json`; if (code === 'en' || !fs.existsSync(f)) continue;
  const W = JSON.parse(fs.readFileSync(f, 'utf8')), S = strings(code), P = PK[code] || {};
  const ids = (code === 'es' ? ['RVR1909'] : P.defaultTr || []).filter((id) => DIR[id]);
  fs.writeFileSync(`${OUT}/${code}.json`, JSON.stringify({
    lang: code, tag: htmlLang(code), rtl: code === 'ar' || code === 'ug' ? 1 : 0,
    nav: { brand: S.brand, badge: S.badge, tagline: S.tagline, home: S.home, studyTools: S.studyTools, lessons: S.lessons, sermons: S.sermons, about: S.about, psalm: S.psalm, psalmCite: S.psalmCite, cc0: S.cc0Footer.replace('{cc0}', CC0).replace('{a}', `<a href="${code === 'en' ? '' : '/' + code.toLowerCase()}/licenses/">`).replace('{/a}', '</a>') },
    books: code === 'es' ? ES : P.books, psalm: S.psalmWord || '', sep: code === 'de' ? ',' : ':', months: CA[code] ? CA[code][1] : undefined,
    bible: ids.slice(0, 5).map((id) => ({ dir: DIR[id], label: SHORT[id] || id })),
    who: WHO[code],
    search: W.search, comm: W.comm, har: W.har, mch: W.mch,
  }));
  fs.writeFileSync(`${OUT}/who/${code}.json`, JSON.stringify({ ...WHO[code], _pd: W.comm.pd })); n++;
}
console.log(n + ' language files in ' + OUT);
