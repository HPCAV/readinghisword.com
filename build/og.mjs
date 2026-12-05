// Link-preview images (Open Graph, 1200×630) for lessons, series and the home page.
// Drawn from a small HTML card with headless Chrome (preinstalled on GitHub's Ubuntu runners), so the
// build still needs no npm packages. Images are cached in .cache/og by a hash of the card, so only new
// or changed lessons are drawn. If Chrome isn't available the pages fall back to the site icon.
// Public domain (CC0); the fonts in build/og-fonts are under the SIL Open Font License.

import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';
import { mkdir, writeFile, copyFile, rm, readdir } from 'node:fs/promises';
import { execFile } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { tmpdir } from 'node:os';

const HERE = dirname(fileURLToPath(import.meta.url));
const FONTS = join(HERE, 'og-fonts');
const VERSION = 'og3';

const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const MARK = '<svg viewBox="0 0 64 64" width="84" height="84"><rect width="64" height="64" rx="14" fill="#d4a94e" opacity=".14"/>' +
  '<path d="M32 9c4.6 5 6.6 8.6 6.6 11.8A6.6 6.6 0 0 1 32 27.4a6.6 6.6 0 0 1-6.6-6.6C25.4 17.6 27.4 14 32 9z" fill="#d4a94e"/>' +
  '<path d="M32 16.5c1.9 2.2 2.8 3.8 2.8 5.2a2.8 2.8 0 0 1-5.6 0c0-1.4.9-3 2.8-5.2z" fill="#f6e3b4"/>' +
  '<path d="M30.6 32.5C25 29 18 28.2 10 29.6v22.2c8-1.4 15 -.6 20.6 2.9z" fill="#f6f1e7"/>' +
  '<path d="M33.4 32.5C39 29 46 28.2 54 29.6v22.2c-8-1.4-15-.6-20.6 2.9z" fill="#f6f1e7"/></svg>';

/** The card's HTML. kicker: small gold caps line; title: big; sub: italic line; foot: small line at the bottom. */
export function cardHtml({ kicker = '', title = '', sub = '', foot = '' }) {
  const f = (n) => pathToFileURL(join(FONTS, n)).href;
  const len = title.length;
  const size = len > 44 ? 62 : len > 28 ? 74 : len > 18 ? 92 : 112;
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:CG;src:url("${f('CormorantGaramond.ttf')}");font-weight:300 700}
@font-face{font-family:SS4;src:url("${f('SourceSerif4-Italic.ttf')}");font-style:italic;font-weight:200 900}
@font-face{font-family:IN;src:url("${f('Inter.ttf')}");font-weight:100 900}
*{margin:0;box-sizing:border-box}
html,body{width:1200px;height:630px;overflow:hidden}
body{background:#1f3a5f;color:#f6f1e7;font-family:SS4,serif;position:relative}
.frame{position:absolute;inset:28px;border:2px solid rgba(212,169,78,.55);border-radius:22px}
.wrap{position:absolute;inset:0;padding:70px 86px;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:20px}
.word{font-family:CG;font-weight:600;font-size:46px;letter-spacing:.01em}
.kicker{margin-top:46px;font-family:IN;font-weight:600;font-size:22px;letter-spacing:.16em;text-transform:uppercase;color:#d4a94e}
h1{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;margin-top:14px;font-family:CG;font-weight:600;font-size:${size}px;line-height:1.02;color:#fff;max-width:1030px}
.sub{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-top:18px;font-style:italic;font-size:36px;line-height:1.25;color:#e9dfc8;max-width:1030px}
.foot{margin-top:auto;font-family:IN;font-size:22px;color:#c7d3e3;letter-spacing:.02em}
.foot b{color:#d4a94e;font-weight:600}
</style></head><body><div class="frame"></div><div class="wrap">
<div class="brand">${MARK}<span class="word">Reading His Word</span></div>
${kicker ? `<div class="kicker">${esc(kicker)}</div>` : ''}
<h1>${esc(title).replace(/(\d)–(\d)/g, '$1\u2060–\u2060$2')}</h1>
${sub ? `<div class="sub">${esc(sub)}</div>` : ''}
<div class="foot">${foot}</div>
</div></body></html>`;
}

function findChrome() {
  const c = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
  return c.find((p) => p && existsSync(p)) || null;
}

function shoot(chrome, htmlFile, pngFile) {
  return new Promise((resolve, reject) => {
    execFile(chrome, ['--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
      '--window-size=1200,630', '--virtual-time-budget=3000', '--allow-file-access-from-files', `--screenshot=${pngFile}`, pathToFileURL(htmlFile).href],
    { timeout: 60000 }, (err) => (err ? reject(err) : resolve()));
  });
}

/**
 * Draw (or reuse) every card and copy it to outDir/<name>.png.
 * cards: [{ name, kicker, title, sub, foot }]. Returns the set of names that have an image.
 */
export async function buildOgImages(cards, cacheDir, outDir) {
  const chrome = findChrome();
  await mkdir(cacheDir, { recursive: true });
  await mkdir(outDir, { recursive: true });
  const tmp = join(tmpdir(), 'rhw-og');
  await mkdir(tmp, { recursive: true });
  const ok = new Set();
  const keep = new Set();
  let drawn = 0, reused = 0, failed = 0;
  const jobs = cards.map((c) => {
    const html = cardHtml(c);
    const hash = createHash('sha256').update(VERSION).update(html.replace(/file:[^")]+/g, '')).digest('hex').slice(0, 16);
    keep.add(hash + '.png');
    return { c, html, hash };
  });
  let i = 0;
  const worker = async () => {
    while (i < jobs.length) {
      const { c, html, hash } = jobs[i++];
      const cached = join(cacheDir, hash + '.png');
      if (!existsSync(cached)) {
        if (!chrome) { failed++; continue; }
        const htmlFile = join(tmp, hash + '.html');
        await writeFile(htmlFile, html);
        try { await shoot(chrome, htmlFile, cached); drawn++; } catch (e) { failed++; await rm(cached, { force: true }); continue; }
        if (!existsSync(cached)) { failed++; continue; }
      } else reused++;
      await copyFile(cached, join(outDir, c.name + '.png'));
      ok.add(c.name);
    }
  };
  await Promise.all(Array.from({ length: 4 }, worker));
  for (const f of await readdir(cacheDir)) if (!keep.has(f)) await rm(join(cacheDir, f), { force: true });
  console.log(`Share images: ${drawn} drawn, ${reused} reused, ${failed} unavailable${chrome ? '' : ' (no Chrome found)'}`);
  return ok;
}
