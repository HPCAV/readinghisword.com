// Tests the app feed end to end without the live site: run `node scripts/test-app-feed.mjs` (needs PHP 7.4+ with zip).
//
// 1. build/app-feed.mjs reads the languages and Bibles from study/i18n.js and study/app.js.
// 2. A small docroot is made in a temp folder: the catalogs, three fake lessons, a fake Bible and the bios in study/.
// 3. server/app/make-manifest.php runs on it twice: the second run must change nothing.
// 4. PHP's built-in web server serves it and scripts/check-app-feed.mjs checks every file and bundle.
// 5. A changed file must give its pack a new version and bundle, and a removed pack must stay listed as retired.
// Public domain (CC0).

import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, statSync, rmSync, cpSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { execFileSync, spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { loadI18n, bibleCatalog, lessonFragment, lessonIndex, absolutize } from '../build/app-feed.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const RHWPop = createRequire(import.meta.url)('../study/refpop.js');
let failures = 0;
const ok = (cond, msg) => { console.log(`${cond ? '✓' : '✗'} ${msg}`); if (!cond) failures++; };

// 1. Catalogs from the Study Tools' own source.
const langs = loadI18n(readFileSync(join(ROOT, 'study', 'i18n.js'), 'utf8'), RHWPop.en);
const bibles = bibleCatalog(readFileSync(join(ROOT, 'study', 'app.js'), 'utf8'), langs);
const byId = Object.fromEntries(bibles.map((b) => [b.id, b]));
ok(langs.length >= 25 && langs[0].code === 'en', `${langs.length} interface languages, English first`);
ok(langs.every((l) => Object.keys(l.books).length === 66), 'every language has 66 book names');
ok(langs.find((l) => l.code === 'ar').dir === 'rtl' && langs.find((l) => l.code === 'ug').dir === 'rtl', 'Arabic and Uyghur are right to left');
ok(byId.KJV.bundled && byId.BSB.bundled && !byId.WEB.bundled, 'KJV and BSB are the bundled English Bibles');
ok(!bibles.some((b) => ['NIV', 'ESV', 'NASB', 'CSB', 'NKJV', 'NLT', 'RVR1995', 'LBLA', 'ARA'].includes(b.id)), 'no licensed (API-only) version is in the catalog');
for (const l of langs) {
  const d = bibles.filter((b) => b.defaultFor.includes(l.code));
  ok(d.length === 1 && !d[0].scope, `${l.code}: one full default Bible (${d.map((b) => b.id).join(', ') || 'none'})`);
}
ok(byId.OCCB.license === 'CC-BY-SA-4.0' && byId.UBG.license === 'CC-BY-ND-4.0' && byId.PDDPT.license === 'CC-BY-4.0' && byId.LSG.license === 'public-domain', 'licences read from the notices');
ok(absolutize('<a href="/study/?ref=x"><img src="/study/figures/a.svg"></a><a href="//x.org/">') ===
  '<a href="https://readinghisword.com/study/?ref=x"><img src="https://readinghisword.com/study/figures/a.svg"></a><a href="//x.org/">', 'root-relative links become absolute');

// 2. A small docroot.
const tmp = mkdtempSync(join(tmpdir(), 'rhw-feed-'));
const doc = join(tmp, 'public_html'), state = join(tmp, 'state'), app = join(doc, 'app', 'v1');
const put = (p, s) => { mkdirSync(dirname(join(doc, p)), { recursive: true }); writeFileSync(join(doc, p), s); };
const lib = { series: [{ title: 'Test Series', slug: 'test-series', order: 1, lessons: ['a', 'b', 'c'].map((x, i) => ({
  id: `doc${x}`, date: `2026-01-0${i + 1}`, passageRaw: `Ruth ${i + 1}`, passage: `Ruth ${i + 1}`, heading: `Heading ${x}`, modified: String(1767225600000 + i),
  url: `/lessons/2026-01-0${i + 1}-ruth-${i + 1}/`, html: `<p>Outline ${x}. See <a href="/study/?ref=Ruth%201">Ruth 1</a>.</p>`, tr: i ? { es: true } : undefined })) }] };
const all = lib.series[0].lessons;
for (const l of all) put(`app/v1/lessons/en/${l.id}.html`, lessonFragment(l, (h) => h));
const idx = lessonIndex(lib, { trMain: (l, lang) => `${lang}:${l.passage}`, trHeading: () => '' });
ok(idx.length === 3 && idx[1].translated.es.passage === 'es:Ruth 2' && !idx[0].translated && idx[2].order === 3, 'lesson index with translations and order');
put('app/v1/lessons/index.json', JSON.stringify(idx));
put('series.json', '[]');
put('search.json', '[]');
put('app/v1/bibles.json', JSON.stringify({ format: 1, bibles }));
put('app/v1/ui/index.json', JSON.stringify({ format: 1, langs: langs.map((l) => ({ code: l.code, name: l.name })) }));
put('app/v1/ui/strings-en.json', JSON.stringify(langs[0]));
for (const b of ['Gen', 'Exo', 'Rut']) put(`study/kjv/${b}.json`, JSON.stringify({ 1: { 1: `${b} 1:1` } }));
put('study/kjv/README.txt', 'not content');
put('study/kjv/.htaccess', 'not content');
put('study/data/meta.json', JSON.stringify({ books: [{ id: 'Rut', slug: 'ruth', name: 'Ruth', chapters: 4, t: 'ot' }] }));
put('study/data/ruth/1.json', '{"chapter":1}');
put('study/data/outlines/es/index.json', '["/lessons/2026-01-02-ruth-2/"]');
put('study/data/outlines/es/lessons~2026-01-02-ruth-2.html', '<article class="card outline">Esquema</article>');
put('study/data/sermons/ruth.json', JSON.stringify({ 1: [{ id: 'mcheyne-0001', by: "Robert Murray M'Cheyne" }] }));
put('study/sermons/mcheyne-0001.html', '<h1>Sermon</h1>');
put('study/sermons/other-1.html', '<h1>Other</h1>');
put('study/audio/H0001.mp3', Buffer.alloc(2000, 7));
put('study/data/audio.json', '["H0001.mp3"]');
cpSync(join(ROOT, 'study', 'commentators'), join(doc, 'study', 'commentators'), { recursive: true });
cpSync(join(ROOT, 'server', 'app', 'make-manifest.php'), join(app, 'make-manifest.php'));

// 3. The server job, twice.
const run = () => execFileSync('php', [join(app, 'make-manifest.php'), `--state=${state}`], { encoding: 'utf8' }).trim();
console.log('  ' + run());
const man = () => JSON.parse(readFileSync(join(app, 'manifest.json'), 'utf8'));
const m1 = man(), t1 = statSync(join(app, 'manifest.json')).mtimeMs;
const ids = m1.packs.map((p) => p.id);
for (const id of ['lessons-index', 'outlines-en', 'ui', 'outlines-es', 'bible-kjv', 'study-core', 'study-ruth', 'audio', 'sermons-index', 'sermons-by-robert-murray-m-cheyne', 'sermons-by-more', 'bios'])
  ok(ids.includes(id), `pack ${id}`);
ok(JSON.parse(readFileSync(join(app, 'packs', 'bible-kjv.json'), 'utf8')).files.map((f) => f.p).join() === 'Exo.json,Gen.json,Rut.json', 'pack lists leave out READMEs and dotfiles');
ok(m1.packs.find((p) => p.id === 'bible-kjv').default === 'bundled' && m1.packs.find((p) => p.id === 'outlines-es').default === 'auto', 'defaults: bundled and auto');
await new Promise((r) => setTimeout(r, 1100));
console.log('  ' + run());
ok(statSync(join(app, 'manifest.json')).mtimeMs === t1 && JSON.stringify(man()) === JSON.stringify(m1), 'a second run with no changes changes nothing');

// 4. Serve it and check every file and bundle.
const port = 18000 + Math.floor(Math.random() * 1000);
const srv = spawn('php', ['-S', `127.0.0.1:${port}`, '-t', doc], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 800));
const check = (...a) => { try { execFileSync(process.execPath, [join(ROOT, 'scripts', 'check-app-feed.mjs'), `--site=http://127.0.0.1:${port}`, ...a], { stdio: 'pipe' }); return true; } catch (e) { console.log(String(e.stdout)); return false; } };
try {
  ok(check('--all', '--bundles'), 'check-app-feed: every file and bundle verifies');

  // 5. Changes.
  const v0 = m1.packs.find((p) => p.id === 'bible-kjv');
  put('study/kjv/Gen.json', JSON.stringify({ 1: { 1: 'In the beginning' } }));
  rmSync(join(doc, 'study', 'audio'), { recursive: true });
  rmSync(join(doc, 'study', 'data', 'audio.json'));
  console.log('  ' + run());
  const m2 = man();
  const v1 = m2.packs.find((p) => p.id === 'bible-kjv');
  ok(v1.version !== v0.version && v1.bundle !== v0.bundle && existsSync(join(app, v1.bundle)) && existsSync(join(app, v0.bundle)), 'a changed file gives a new version and bundle; the old bundle stays for now');
  ok(m2.packs.find((p) => p.id === 'audio').retired === true, 'a pack whose files are gone stays listed, retired');
  ok(check('--all', '--bundles'), 'check-app-feed after the changes');
  writeFileSync(join(doc, 'study', 'kjv', 'Exo.json'), 'tampered');
  ok(!check('--packs=bible-kjv', '--all'), 'check-app-feed catches a file that no longer matches its hash');
} finally {
  srv.kill();
  rmSync(tmp, { recursive: true, force: true });
}
console.log(failures ? `\n${failures} failure(s)` : '\nAll app feed tests passed.');
process.exit(failures ? 1 : 0);
