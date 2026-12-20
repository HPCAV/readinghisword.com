// Checks the Android app's content feed (/app/v1/, see docs/app-feed.md) on the live site or any copy of it.
//
//   node scripts/check-app-feed.mjs                         every pack, a sample of files in each
//   node scripts/check-app-feed.mjs --all                   download and hash every file of every pack (~1.5 GB)
//   node scripts/check-app-feed.mjs --packs=bible-kjv,ui --all
//   node scripts/check-app-feed.mjs --bundles               also download each bundle and check its hash and contents list
//   node scripts/check-app-feed.mjs --site=http://localhost:8000
//   node scripts/check-app-feed.mjs --if-published         succeed quietly while there's no manifest yet (scheduled CI)
//
// It checks that manifest.json matches its JSON Schema (server/app/manifest.schema.json), that every pack list
// agrees with its manifest entry (version, file count, bytes), and that the files download with the listed size
// and SHA-256. Plain Node 20+, no dependencies. Public domain (CC0).

import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (k, d) => { const a = process.argv.find((x) => x === `--${k}` || x.startsWith(`--${k}=`)); return a ? (a.includes('=') ? a.split('=').slice(1).join('=') : true) : d; };
const SITE = String(arg('site', 'https://readinghisword.com')).replace(/\/$/, '');
const ALL = !!arg('all', false);
const SAMPLE = Number(arg('sample', 5));
const ONLY = arg('packs', '') ? String(arg('packs')).split(',') : null;
const BUNDLES = !!arg('bundles', false);
const IF_PUBLISHED = !!arg('if-published', false);
const problems = [];
const bad = (m) => { problems.push(m); console.log('  ✗ ' + m); };

/** A small JSON Schema validator: the keywords server/app/manifest.schema.json uses. */
export function validate(schema, value, root = schema, path = '$') {
  const errs = [];
  if (schema.$ref) return validate(schema.$ref.slice(2).split('/').reduce((o, k) => o[k], root), value, root, path);
  const type = Array.isArray(value) ? 'array' : value === null ? 'null' : Number.isInteger(value) ? 'integer' : typeof value;
  if (schema.type && !(schema.type === type || (schema.type === 'number' && type === 'integer'))) return [`${path}: expected ${schema.type}, got ${type}`];
  if ('const' in schema && JSON.stringify(value) !== JSON.stringify(schema.const)) errs.push(`${path}: must be ${JSON.stringify(schema.const)}`);
  if (schema.enum && !schema.enum.includes(value)) errs.push(`${path}: ${JSON.stringify(value)} is not one of ${schema.enum.join(', ')}`);
  if (schema.pattern && typeof value === 'string' && !new RegExp(schema.pattern, 'u').test(value)) errs.push(`${path}: "${value}" doesn't match ${schema.pattern}`);
  if (schema.minLength != null && typeof value === 'string' && value.length < schema.minLength) errs.push(`${path}: too short`);
  if (schema.minimum != null && typeof value === 'number' && value < schema.minimum) errs.push(`${path}: below ${schema.minimum}`);
  if (type === 'object') {
    for (const k of schema.required || []) if (!(k in value)) errs.push(`${path}: missing ${k}`);
    for (const [k, v] of Object.entries(value)) {
      if (schema.properties && schema.properties[k]) errs.push(...validate(schema.properties[k], v, root, `${path}.${k}`));
      else if (schema.additionalProperties === false) errs.push(`${path}: unexpected property ${k}`);
    }
  }
  if (type === 'array' && schema.items) value.forEach((v, i) => errs.push(...validate(schema.items, v, root, `${path}[${i}]`)));
  return errs;
}

async function get(url, tries = 3) {
  let last;
  for (let i = 0; i < tries; i++) {
    try {
      const r = await fetch(url, { signal: AbortSignal.timeout(120000) });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return Buffer.from(await r.arrayBuffer());
    } catch (e) { last = e; await new Promise((res) => setTimeout(res, 1000 * (i + 1))); }
  }
  throw new Error(`${url}: ${last.message}`);
}
const sha = (b) => createHash('sha256').update(b).digest('hex');

async function mapLimit(items, n, fn) {
  let i = 0;
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, async () => { while (i < items.length) await fn(items[i++]); }));
}

/** The file names inside a zip (its central directory), without unpacking it. */
function zipNames(buf) {
  let e = buf.length - 22;
  while (e >= 0 && buf.readUInt32LE(e) !== 0x06054b50) e--;
  if (e < 0) throw new Error('not a zip');
  let n = buf.readUInt16LE(e + 10), at = buf.readUInt32LE(e + 16);
  const names = [];
  while (n--) {
    if (buf.readUInt32LE(at) !== 0x02014b50) throw new Error('bad central directory');
    const fl = buf.readUInt16LE(at + 28), xl = buf.readUInt16LE(at + 30), cl = buf.readUInt16LE(at + 32);
    names.push(buf.toString('utf8', at + 46, at + 46 + fl));
    at += 46 + fl + xl + cl;
  }
  return names;
}

async function main() {
  const schema = JSON.parse(readFileSync(join(ROOT, 'server', 'app', 'manifest.schema.json'), 'utf8'));
  if (IF_PUBLISHED) {
    const r = await fetch(`${SITE}/app/v1/manifest.json`, { method: 'HEAD' });
    if (r.status === 404) { console.log('No /app/v1/manifest.json yet (the cron job hasn\'t run); nothing to check.'); return; }
  }
  const raw = await get(`${SITE}/app/v1/manifest.json`);
  const m = JSON.parse(raw);
  console.log(`${SITE}/app/v1/manifest.json: ${raw.length} bytes, generated ${m.generated}, ${m.packs.length} packs`);
  for (const e of validate(schema, m)) bad('schema: ' + e);
  const ids = new Set(m.packs.map((p) => p.id));
  if (ids.size !== m.packs.length) bad('duplicate pack ids');
  for (const p of m.packs) for (const r of p.requires) if (!ids.has(r)) bad(`${p.id} requires ${r}, which isn't in the manifest`);

  let files = 0, bytes = 0;
  for (const p of m.packs) {
    if (p.retired || (ONLY && !ONLY.includes(p.id))) continue;
    const list = JSON.parse(await get(`${SITE}/app/v1/${p.list}`));
    const n0 = problems.length;
    if (list.id !== p.id || list.version !== p.version || list.base !== p.base) bad(`${p.id}: list doesn't match the manifest (id/version/base)`);
    if (list.files.length !== p.files) bad(`${p.id}: ${list.files.length} files listed, manifest says ${p.files}`);
    const total = list.files.reduce((s, f) => s + f.b, 0);
    if (total !== p.bytes) bad(`${p.id}: files add up to ${total} bytes, manifest says ${p.bytes}`);
    const canon = list.files.map((f) => `${f.p}\t${f.b}\t${f.h}`).join('\n') + '\n' + list.base;
    if (sha(canon).slice(0, 16) !== p.version) bad(`${p.id}: version isn't the hash of its file list`);
    const pick = ALL ? list.files : list.files.filter((f, i) => i < SAMPLE || i === list.files.length - 1);
    await mapLimit(pick, 8, async (f) => {
      try {
        const b = await get(SITE + list.base + f.p.split('/').map(encodeURIComponent).join('/'));
        if (b.length !== f.b) bad(`${p.id}: ${f.p} is ${b.length} bytes, list says ${f.b}`);
        else if (sha(b) !== f.h) bad(`${p.id}: ${f.p} doesn't match its SHA-256`);
        files++; bytes += b.length;
      } catch (e) { bad(`${p.id}: ${e.message}`); }
    });
    if (BUNDLES && p.bundle) {
      try {
        const z = await get(`${SITE}/app/v1/${p.bundle}`);
        if (p.bundleBytes && z.length !== p.bundleBytes) bad(`${p.id}: bundle is ${z.length} bytes, manifest says ${p.bundleBytes}`);
        if (p.bundleHash && sha(z) !== p.bundleHash) bad(`${p.id}: bundle doesn't match bundleHash`);
        const names = new Set(zipNames(z));
        if (!names.has('rhwpack.json') || !names.has(`packs/${p.id}.json`)) bad(`${p.id}: bundle lacks rhwpack.json or its pack list`);
        const missing = list.files.filter((f) => !names.has(`${p.id}/${f.p}`));
        if (missing.length) bad(`${p.id}: bundle lacks ${missing.length} files, e.g. ${missing[0].p}`);
      } catch (e) { bad(`${p.id}: bundle: ${e.message}`); }
    }
    console.log(`${problems.length === n0 ? '✓' : '✗'} ${p.id.padEnd(28)} ${String(p.files).padStart(6)} files ${(p.bytes / 1048576).toFixed(1).padStart(8)} MB  (${pick.length} checked${BUNDLES && p.bundle ? ', bundle' : ''})`);
  }
  console.log(`\nDownloaded and verified ${files} files (${(bytes / 1048576).toFixed(1)} MB).`);
  if (problems.length) { console.log(`${problems.length} problem(s).`); process.exit(1); }
  console.log('The app feed is OK.');
}

if (process.argv[1] === fileURLToPath(import.meta.url)) main().catch((e) => { console.error(e.message); process.exit(1); });
