// Checks the Study Tools (study/) before they're deployed. Run: node scripts/check-study.mjs
// Also runs in GitHub Actions on every push that touches study/ or scripts/.
//
// It catches the mistakes that have broken the live study page before (a stray comma in app.js on
// Dec 4, 2026) and the ones that would leak something: every script must parse, every file the pages
// load must exist, the ?v= stamps must match between pages, and no API key may be in the repo.
// Public domain (CC0).

import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const STUDY = join(ROOT, 'study');
const problems = [];
const note = (m) => problems.push(m);

function walk(dir, out = []) {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) walk(p, out); else out.push(p);
  }
  return out;
}
const files = walk(STUDY);
const rel = (p) => p.slice(ROOT.length + 1);

// 1. Every script parses.
for (const f of files.filter((p) => extname(p) === '.js')) {
  try { execFileSync(process.execPath, ['--check', f], { stdio: 'pipe' }); } catch (e) { note(`${rel(f)} doesn't parse:\n${String(e.stderr || e.message).trim()}`); }
}

// 2. PHP parses, where PHP is installed (it is on GitHub's runners).
let php = null;
try { execFileSync('php', ['-v'], { stdio: 'pipe' }); php = 'php'; } catch { /* not installed here */ }
for (const f of files.filter((p) => extname(p) === '.php')) {
  if (!php) { console.log(`(skipped PHP check of ${rel(f)}: php not installed)`); continue; }
  try { execFileSync(php, ['-l', f], { stdio: 'pipe' }); } catch (e) { note(`${rel(f)} doesn't parse:\n${String(e.stdout || e.message).trim()}`); }
}

// 3. JSON parses.
for (const f of files.filter((p) => extname(p) === '.json')) {
  try { JSON.parse(readFileSync(f, 'utf8')); } catch (e) { note(`${rel(f)} isn't valid JSON: ${e.message}`); }
}

// 4. Local files the pages load exist, and shared files carry the same ?v= stamp everywhere.
const stamps = {};
for (const page of files.filter((p) => extname(p) === '.html')) {
  const html = readFileSync(page, 'utf8');
  for (const m of html.matchAll(/\b(?:src|href)="([^"#]+)"/g)) {
    const url = m[1];
    if (/^(https?:|mailto:|data:|\/\/)/.test(url) || url.startsWith('/') && !url.startsWith('/study/')) continue;
    const [path, query] = url.split('?');
    if (!path || path.endsWith('/') || /\.php$/.test(path)) continue;
    const target = path.startsWith('/study/') ? join(STUDY, path.slice(7)) : join(dirname(page), path);
    if (!existsSync(target)) { note(`${rel(page)} loads ${url}, which isn't in study/`); continue; }
    const v = /(?:^|&)v=([^&]+)/.exec(query || '');
    if (v) (stamps[rel(target)] = stamps[rel(target)] || new Set()).add(v[1] + ' (' + rel(page) + ')');
  }
}
for (const [f, set] of Object.entries(stamps)) {
  const vs = new Set([...set].map((s) => s.split(' ')[0]));
  // A warning, not a failure: /study/.htaccess makes browsers revalidate CSS and JS anyway.
  if (vs.size > 1) console.warn(`Warning: ${f} is loaded with different ?v= stamps: ${[...new Set([...set].map((s) => s.split(' ')[0]))].join(', ')}`);
}

// 5. The interface languages: each pack has the strings, book names and default Bibles it needs.
try {
  const src = readFileSync(join(STUDY, 'i18n.js'), 'utf8');
  const i = src.indexOf('/*PACKS*/');
  if (i >= 0) {
    let d = 0, j = i + 9;
    for (; j < src.length; j++) { if (src[j] === '{') d++; else if (src[j] === '}' && !--d) break; }
    const packs = JSON.parse(src.slice(i + 9, j + 1));
    for (const [code, p] of Object.entries(packs)) {
      for (const k of ['name', 'strings', 'books', 'defaultTr', 'flag']) if (!p[k]) note(`i18n.js: language ${code} has no ${k}`);
      if (p.books && Object.keys(p.books).length !== 66) note(`i18n.js: language ${code} names ${Object.keys(p.books).length} books, not 66`);
    }
  }
  // Dick, Dec 5, 2026: no communist flags (and no Russian flag) anywhere on the site.
  if (/fill=\\?"#da251d\\?"\/><path d=\\?"M15 4l1\.76/.test(src)) note('i18n.js: the Vietnamese flag is the communist one; use the heritage flag (yellow, three red stripes)');
} catch (e) { note('i18n.js: ' + e.message); }

// 6. No secrets: the API keys live only in /home/readqrbm/rhw-keys.php on the server.
const KEYISH = [/api-key\s*[:=]\s*['"][0-9a-f]{20,}/i, /Authorization:\s*Token\s+[0-9a-f]{20,}/i, /\b[0-9a-f]{40}\b(?=['"])/];
for (const f of walk(ROOT).filter((p) => !p.includes('/.git/') && !p.includes('/_site/') && !p.includes('/.cache/') && /\.(js|php|json|html|md|txt|yml|mjs|env)$/.test(p))) {
  const t = readFileSync(f, 'utf8');
  if (KEYISH.some((re) => re.test(t))) note(`${rel(f)} looks like it contains an API key`);
}
if (files.some((p) => /rhw-keys|keys\.env|secrets?\//i.test(p))) note('A keys file is inside study/. Keys belong only on the server, outside public_html.');

if (problems.length) {
  console.error('Study Tools check FAILED:\n- ' + problems.join('\n- '));
  process.exit(1);
}
console.log(`Study Tools check passed (${files.length} files).`);
