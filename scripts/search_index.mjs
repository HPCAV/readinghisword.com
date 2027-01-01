// Builds the static search index for /study/search.html into demo/data/search/.
// Usage: node scripts/search_index.mjs [section ...]   (sections: bible comm easton nave sermons lessons langs kjv; default all)
// Uses the normalizer in demo/search.js so the index and the browser split words identically. No dependencies.
// Lessons come from the built site (LESSONS dir: search.json + lessons/<slug>/outline.txt); only tokens are stored.
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const DEMO = process.env.DEMO || "/home/claude/rhw/demo";   // a folder holding the live study/ files
const DATA = DEMO + "/data";
const OUT = process.env.OUTDIR || DATA + "/search";
const LESSONS = process.env.LESSONS || "/home/claude/repochk/_site";
const SHARD = +(process.env.SHARD || 16000);     // target shard size, characters
const CHUNK = 32;                               // doc metadata entries per file

vm.runInThisContext(fs.readFileSync(process.env.SEARCHJS || DEMO + "/search.js", "utf8"));
const N = globalThis.RHWSearchNorm;
const { analyze, indexable, encVar } = N;

const meta = JSON.parse(fs.readFileSync(DATA + "/meta.json", "utf8"));
const BOOKS = meta.books;
const BI = {}; BOOKS.forEach((b, i) => { BI[b.id] = i; });
const COMMS = meta.commentaries.map(c => [c.id, c.name]);
const CI = {}; COMMS.forEach((c, i) => { CI[c[0]] = i; });
const EN = ["KJV", "BSB", "WEB", "ASV", "YLT", "Darby", "Geneva", "DRC"];
const ENDIR = { KJV: "kjv", BSB: "bsb", WEB: "web", ASV: "asv", YLT: "ylt", Darby: "darby", Geneva: "geneva", DRC: "drc" };
const verseKey = (b, c, v) => b * 65536 + c * 256 + v;
const want = new Set(process.argv.slice(2));
const on = s => !want.size || want.has(s);
const readJ = f => JSON.parse(fs.readFileSync(f, "utf8"));
const writeJ = (f, o) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(o)); };
function plain(html) {
  return String(html || "").replace(/<[^>]+>/g, " ")
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d))
    .replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'")
    .replace(/\s+/g, " ").trim();
}
const termSet = text => { const s = new Set(); for (const t of analyze(text).terms) if (indexable(t)) s.add(t); return s; };

// Posting lists kept as growable byte buffers of base-64 varint characters (delta-coded, ascending doc ids)
class Postings {
  constructor(kind) { this.kind = kind; this.map = new Map(); this.docs = 0; }
  add(term, doc, extra) {
    let p = this.map.get(term);
    if (!p) { p = { last: 0, n: 0, a: new Uint8Array(8), len: 0 }; this.map.set(term, p); }
    if (doc < p.last) throw new Error(`unsorted ${term} ${doc} < ${p.last}`);
    if (doc === p.last && p.n) return;        // already there
    let s = encVar(doc - p.last); if (extra != null) s += encVar(extra);
    if (p.len + s.length > p.a.length) { const b = new Uint8Array(Math.max(p.a.length * 2, p.len + s.length)); b.set(p.a.subarray(0, p.len)); p.a = b; }
    for (let i = 0; i < s.length; i++) p.a[p.len++] = s.charCodeAt(i);
    p.last = doc; p.n++;
  }
  // Writes shards. Drops terms in more than dropRatio of docs, words in `stopList`, and numbers in more than 8% of docs
  // (all listed in manifest.stop, which the browser skips). A posting list longer than BIG characters is split into
  // blocks in big/ files; its shard entry is then {n: doc count, f: [first doc of each block], k: file key}.
  write(name, extra = {}, dropRatio = 1, stopList = []) {
    const dir = OUT + "/" + name, BIG = 12000;
    fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir + "/big", { recursive: true });
    const stop = [], terms = [], sl = new Set(stopList);
    for (const [t, p] of this.map) {
      const r = this.docs ? p.n / this.docs : 0;
      if (sl.has(t) || r > dropRatio || (/^\d+$/.test(t) && r > 0.08)) stop.push(t); else terms.push(t);
    }
    terms.sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    const firsts = []; let cur = {}, size = 0, n = 0, total = 0, nbig = 0, bigBytes = 0, biggest = ["", 0];
    const flush = () => { if (!size) return; const s = JSON.stringify(cur); fs.writeFileSync(`${dir}/${n}.json`, s); total += s.length; n++; cur = {}; size = 0; };
    const width = this.kind === "bm" ? 2 : 1, kind = this.kind;
    const splitBig = (t, s, key) => {
      const v = N.decVars(s), f = []; let blk = "", b = 0, abs = 0, prev = 0;
      const out = () => { fs.writeFileSync(`${dir}/big/${key}-${b}.json`, JSON.stringify(blk)); bigBytes += blk.length + 2; b++; blk = ""; };
      for (let i = 0; i < v.length; i += width) {
        abs += v[i];
        if (!blk) { f.push(kind === "d" ? Math.floor(abs / 2) : abs); prev = 0; }
        blk += encVar(abs - prev) + (width === 2 ? encVar(v[i + 1]) : ""); prev = abs;
        if (blk.length >= BIG) out();
      }
      if (blk) out();
      nbig++;
      return f;
    };
    let k = 0;
    for (const t of terms) {
      const p = this.map.get(t), s = Buffer.from(p.a.subarray(0, p.len)).toString("latin1");
      if (s.length > biggest[1]) biggest = [t, s.length];
      const big = s.length > BIG, est = big ? 40 + Math.ceil(s.length / BIG) * 10 : s.length;
      if (size && size + est + t.length > SHARD) flush();
      if (!size) { firsts.push(t); k = 0; }
      let val = s;
      if (big) { const key = n + "-" + (k++); val = { n: p.n, f: splitBig(t, s, key), k: key }; }
      cur[t] = val; size += (big ? JSON.stringify(val).length : s.length) + t.length + 6;
    }
    flush();
    const man = Object.assign({ kind: this.kind, docs: this.docs, terms: terms.length, f: firsts, stop: stop.sort() }, extra);
    writeJ(dir + "/manifest.json", man);
    const ms = JSON.stringify(man).length;
    console.log(`${name}: ${terms.length} terms, ${n} shards ${(total / 1048576).toFixed(2)} MB, ${nbig} long lists in blocks ${(bigBytes / 1048576).toFixed(2)} MB, manifest ${(ms / 1024).toFixed(1)} KB, dropped ${stop.length} (${stop.slice(0, 30).join(" ")}), longest ${biggest[0]} ${(biggest[1] / 1024).toFixed(0)} KB`);
    return { name, terms: terms.length, shards: n, bytes: total + ms + bigBytes };
  }
}
function writeDocs(name, docs) {
  const dir = OUT + "/" + name + "/docs"; fs.mkdirSync(dir, { recursive: true });
  let total = 0;
  for (let i = 0; i * CHUNK < docs.length; i++) { const s = JSON.stringify(docs.slice(i * CHUNK, (i + 1) * CHUNK)); fs.writeFileSync(`${dir}/${i}.json`, s); total += s.length; }
  return total;
}
const sizes = {};
// Function words (English, plus the Dutch, German and French in some commentaries) left out of the commentary index
const COMMSTOP = ("about according after again against all also among another any away because been before being both came can cannot could " +
  "did do does done down each either even ever every first here how however if into itself just let like made make many may might more most " +
  "much must never no nor now one only other others ought out over own rather said same say says see should since some such than therefore these " +
  "thing things this those though through thus too under until up upon very way well what when where whether which while who whom whose why will " +
  "without would yet dat de der des die du een en het in la le les met niet op te und van zie zij").split(" ");

/* ---------- English Bibles (+ Strong's numbers), commentaries and the KJV chapter text, in one pass ---------- */
if (on("bible") || on("comm") || on("kjv")) {
  const bible = new Postings("bm"), comm = new Postings("c");
  let nv = 0, nc = 0, kjvBytes = 0;
  const STORE = ["KJV", "BSB"];   // per-chapter verse text for snippets (other versions use their per-book files)
  if (on("kjv")) STORE.forEach(t => fs.rmSync(OUT + "/" + ENDIR[t], { recursive: true, force: true }));
  BOOKS.forEach((b, bi) => {
    for (let c = 1; c <= b.chapters; c++) {
      const ch = readJ(`${DATA}/${b.slug}/${c}.json`);
      const verses = ch.verses.slice().sort((x, y) => +x.v - +y.v);
      const store = {}; STORE.forEach(t => { store[t] = {}; });
      if (on("comm") && ch.intro) {
        const k = verseKey(bi, c, 0);
        Object.keys(ch.intro).filter(id => CI[id] != null).sort((x, y) => CI[x] - CI[y]).forEach(id => {
          const doc = k * 64 + 32 + CI[id]; nc++;   // 64 slots per verse: 0-31 notes, 32-63 introductions
          for (const t of termSet(plain(ch.intro[id]))) comm.add(t, doc);
        });
      }
      for (const v of verses) {
        const vn = +v.v; if (!(vn >= 0 && vn < 256)) { console.warn("verse?", b.id, c, v.v); continue; }
        const k = verseKey(bi, c, vn);
        if (on("bible")) {
          const masks = new Map();
          EN.forEach((tr, i) => {
            const t = v.texts && v.texts[tr]; if (!t) return;
            for (const w of termSet(plain(t))) masks.set(w, (masks.get(w) || 0) | (1 << i));
          });
          for (const w of v.words || []) { const s = w.s && N.strongs(String(w.s).split(/[^A-Za-z0-9]/)[0]); if (s) masks.set(s, masks.get(s) || 0); }
          [...masks.keys()].forEach(w => bible.add(w, k, masks.get(w)));
          nv++;
        }
        STORE.forEach(t => { if (v.texts && v.texts[t]) store[t][vn] = plain(v.texts[t]); });
        if (on("comm") && v.comm) {
          Object.keys(v.comm).filter(id => CI[id] != null).sort((x, y) => CI[x] - CI[y]).forEach(id => {
            const doc = k * 64 + CI[id]; nc++;
            for (const t of termSet(plain(v.comm[id]))) comm.add(t, doc);
          });
        }
      }
      if (on("kjv")) STORE.forEach(t => { const f = `${OUT}/${ENDIR[t]}/${b.id}/${c}.json`; writeJ(f, store[t]); kjvBytes += fs.statSync(f).size; });
    }
    process.stdout.write(b.id + " ");
  });
  console.log();
  bible.docs = nv; comm.docs = nc;
  if (on("bible")) sizes.bible = bible.write("bible", { strongs: 1, trs: EN }, 0.5);
  if (on("comm")) sizes.comm = comm.write("comm", {}, +(process.env.COMMDROP || 0.35), COMMSTOP);
  if (on("kjv")) { sizes.kjv = { bytes: kjvBytes }; console.log(`KJV+BSB chapter text: ${(kjvBytes / 1048576).toFixed(2)} MB`); }
}

/* ---------- other-language Bibles: the first full default version of each language pack ---------- */
const i18n = fs.readFileSync(DEMO + "/i18n.js", "utf8");
const packs = (() => { const i = i18n.indexOf("/*PACKS*/") + 9; let depth = 0, j = i; for (; j < i18n.length; j++) { if (i18n[j] === "{") depth++; else if (i18n[j] === "}" && !--depth) break; } return JSON.parse(i18n.slice(i, j + 1)); })();
const app = fs.readFileSync(DEMO + "/app.js", "utf8");
const LOCALDIR = {}; for (const m of app.slice(app.indexOf("var LOCALDIR"), app.indexOf("var BUILTINDIR")).matchAll(/"([A-Za-z0-9]+)": "([a-z0-9]+)"/g)) LOCALDIR[m[1]] = m[2];
const SEC = {};      // lang → the other sections it has: lessons, sermons, henry, nave
const LANGS = {};   // lang → translation id (first default that covers both Testaments)
const fullBible = id => LOCALDIR[id] && fs.existsSync(`${DEMO}/${LOCALDIR[id]}/Gen.json`) && fs.existsSync(`${DEMO}/${LOCALDIR[id]}/Rev.json`);
for (const [code, p] of Object.entries(packs)) { if (code === "pt-PT") continue; const t = (p.defaultTr || []).find(fullBible); if (t) LANGS[code] = t; }
if (LOCALDIR.RVR1909 && fullBible("RVR1909")) LANGS.es = "RVR1909";   // Spanish has no pack in i18n.js yet
const TRNAMES = {};
for (const m of app.matchAll(/\{\s*id: "([A-Za-z0-9]+)", name: "([^"]+)"/g)) TRNAMES[m[1]] = m[2];
meta.translations.forEach(t => { TRNAMES[t.id] = TRNAMES[t.id] || t.name; });

const CJK = new Set(["zh", "zh-TW", "my"]);   // written without spaces: indexed by pairs (see search.js)
/* Lessons, sermons, Matthew Henry and Nave's topics in one language (Dec 30, 2026). LESSONS holds the built site, with
   <lang>/search.json; the outlines are data/outlines/<lang>/, the sermon lists data/sermons/t/<lang>.json. */
// "Charles Spurgeon · No. 1" in that language, as in the Study Tools' sermon box (app.js, serTr)
function sermonBy(j, id) {
  const k = id.split("-")[0], n = +(/-(\d+)$/.exec(id) || [])[1];
  return [(j.p || {})[k], (j.n || {})[id] || (k === "spurgeon" && n && j.no ? j.no.replace("{0}", n) : "")].filter(Boolean).join(" · ");
}
// Dick's lessons in one language. Alone: "lessonlangs" (after new or changed outline translations).
function lessonSection(code, low, finish, add) {
  const f = `${LESSONS}/${low}/search.json`;
  if (fs.existsSync(f)) {
    const p = new Postings("d"), docs = [];
    readJ(f).sort((a, b) => (a.d < b.d ? 1 : a.d > b.d ? -1 : 0)).forEach((l, i) => {
      const o = `${DATA}/outlines/${code === "pt-PT" ? "pt" : code}/${l.u.replace(/^\/|\/$/g, "").replace(/\//g, "~")}.html`;
      add(p, i, termSet([l.h, l.s, l.p].join(" ")), fs.existsSync(o) ? termSet(plain(fs.readFileSync(o, "utf8"))) : new Set());
      docs.push([l.h, l.p, l.s, l.d, l.u]);
    });
    finish("lessons-" + code, p, docs);
  }
}
function dictSection(code, low, finish, add) {
  // Bible dictionaries in that language: data/dict/d-<lang>/ and, in Russian, Nikifor's (nik). Title words count most.
  {
    const p = new Postings("d"), docs = [];
    for (const src of [...(code === "ru" ? ["nik"] : []), "d-" + low]) {
      const g = `${DATA}/dict/${src}/index.json`, files = {}; if (!fs.existsSync(g)) continue;
      for (const [id, title] of readJ(g)) {
        const n = Math.floor(id / 100); files[n] = files[n] || readJ(`${DATA}/dict/${src}/${n}.json`);
        const e = files[n][id]; if (!e) continue;
        const body = plain(e.html.replace(/<p class="lic">.*?<\/p>/gs, " ").replace(/<\/(p|li|h\d|td)>/g, " ")).replace(/\s+/g, " ").trim();
        add(p, docs.length, termSet(String(title)), termSet(body.slice(0, 1500)));
        docs.push([src + ":" + id, String(title), body.length > 160 ? body.slice(0, 160).replace(/\s+\S*$/, "") + " …" : body]);
      }
    }
    if (docs.length) finish("dict-" + code, p, docs);
  }
}
function langSections(code) {
  const low = code.toLowerCase(), sec = SEC[code] = [], opt = { chunk: CHUNK, cjk: CJK.has(code) ? 1 : 0 };
  const finish = (name, p, docs) => { p.docs = docs.length; sizes[name] = p.write(name, opt, 0.5); sizes[name].bytes += writeDocs(name, docs); sec.push(name.slice(0, name.indexOf("-"))); };
  const add = (p, i, tt, bt) => { for (const t of new Set([...tt, ...bt])) p.add(t, i * 2 + (tt.has(t) ? 1 : 0)); };
  lessonSection(code, low, finish, add);
  let f;
  f = `${DATA}/sermons/t/${low}.json`;
  if (fs.existsSync(f)) {
    const p = new Postings("d"), docs = [], j = readJ(f);
    Object.entries(j.t || {}).forEach(([id, t], i) => {
      const title = Array.isArray(t) ? t[0] : t, by = sermonBy(j, id);
      add(p, i, termSet(title), termSet(by)); docs.push([title, `sermons/${low}/${id}.html`, by]);
    });
    finish("sermons-" + code, p, docs);
  }
  f = DATA + "/mh/index.json";
  const mh = fs.existsSync(f) ? readJ(f)[code] : null;
  if (mh) {
    const p = new Postings("d"), docs = [];
    BOOKS.forEach((b, bi) => (mh[b.slug] || []).slice().sort((x, y) => x - y).forEach((c) => {
      Object.entries(readJ(`${DATA}/mh/${code}/${b.slug}/${c}.json`)).forEach(([k, ps]) => {
        add(p, docs.length, new Set(), termSet(plain([].concat(ps).join(" ")))); docs.push([bi, c, k]);
      });
    }));
    finish("henry-" + code, p, docs);
  }
  dictSection(code, low, finish, add);
  f = `${DATA}/topics/nave/${code}/index.json`;
  if (fs.existsSync(f)) {
    const p = new Postings("d"), docs = [], files = {}, idx = readJ(f);
    (Array.isArray(idx) ? idx : Object.entries(idx)).forEach(([slug, title], i) => {
      const L = slug[0]; if (!files[L]) files[L] = fs.existsSync(`${DATA}/topics/nave/${code}/${L}.json`) ? readJ(`${DATA}/topics/nave/${code}/${L}.json`) : {};
      const subs = Object.values((files[L][slug] || {}).l || []).filter(Boolean).join(" · ");
      add(p, i, termSet(String(title)), termSet(subs)); docs.push([slug, String(title), subs.length > 160 ? subs.slice(0, 160).replace(/\s+\S*$/, "") + " …" : subs]);
    });
    finish("nave-" + code, p, docs);
  }
}
if (on("langs")) {
  for (const [code, tr] of Object.entries(LANGS)) {
    const p = new Postings("b"), dir = `${DEMO}/${LOCALDIR[tr]}`; let nv = 0;
    BOOKS.forEach((b, bi) => {
      const f = `${dir}/${b.id}.json`; if (!fs.existsSync(f)) return;
      const book = readJ(f);
      Object.keys(book).map(Number).filter(c => c > 0 && c < 256).sort((x, y) => x - y).forEach(c => {
        Object.keys(book[c]).map(Number).filter(v => v >= 0 && v < 256).sort((x, y) => x - y).forEach(v => {
          nv++; for (const t of termSet(plain(book[c][v]))) p.add(t, verseKey(bi, c, v));
        });
      });
    });
    p.docs = nv;
    sizes["bible-" + code] = p.write("bible-" + code, { tr, cjk: CJK.has(code) ? 1 : 0 }, 0.4);
    langSections(code);
  }
}

/* ---------- Easton's Bible Dictionary ---------- */
if (on("easton")) {
  const idx = readJ(DATA + "/dict/easton/index.json"), files = {}, p = new Postings("d"), docs = [];
  idx.forEach(([slug, title], i) => {
    const L = slug[0]; files[L] = files[L] || readJ(`${DATA}/dict/easton/${L}.json`);
    const e = files[L][slug] || {}; const text = plain(e.html);
    const tt = termSet(title), bt = termSet(text);
    for (const t of new Set([...tt, ...bt])) p.add(t, i * 2 + (tt.has(t) ? 1 : 0));
    docs.push([slug, title, text.length > 140 ? text.slice(0, 140).replace(/\s+\S*$/, "") + " …" : text]);
  });
  p.docs = idx.length;
  sizes.easton = p.write("easton", { chunk: CHUNK }); sizes.easton.bytes += writeDocs("easton", docs);
}

/* ---------- Nave's Topical Bible ---------- */
if (on("nave")) {
  const idx = readJ(DATA + "/topics/nave/index.json"), files = {}, p = new Postings("d"), docs = [];
  idx.forEach(([slug, title], i) => {
    const L = slug[0]; files[L] = files[L] || readJ(`${DATA}/topics/nave/${L}.json`);
    const e = files[L][slug] || { items: [] };
    const subs = (e.items || []).map(it => it[0]).join(" · ");
    const tt = termSet(title), bt = termSet(subs);
    for (const t of new Set([...tt, ...bt])) p.add(t, i * 2 + (tt.has(t) ? 1 : 0));
    const nrefs = (e.items || []).reduce((n, it) => n + (it[1] || []).length, 0);
    docs.push([slug, title, nrefs, subs.length > 160 ? subs.slice(0, 160).replace(/\s+\S*$/, "") + " …" : subs]);
  });
  p.docs = idx.length;
  sizes.nave = p.write("nave", { chunk: CHUNK }); sizes.nave.bytes += writeDocs("nave", docs);
}

/* ---------- Sermons (titles) ---------- */
if (on("sermons")) {
  const p = new Postings("d"), docs = [];
  BOOKS.forEach(b => {
    const f = `${DATA}/sermons/${b.slug}.json`; if (!fs.existsSync(f)) return;
    const j = readJ(f);
    Object.keys(j).map(Number).sort((x, y) => x - y).forEach(c => (j[c] || []).forEach(s => {
      const i = docs.length;
      for (const t of termSet(s.title + " " + (s.by || ""))) p.add(t, i * 2 + (termSet(s.title).has(t) ? 1 : 0));
      // same link as the app: CCEL when there's a url, otherwise our own sermons/<id>.html
      const href = s.url || "sermons/" + encodeURIComponent(s.id) + ".html";
      const no = s.no ? " · " + (/^\d/.test(s.no) ? "No. " : "") + s.no : "";
      docs.push([s.title, s.ref, b.slug, c, s.v1 || 1, href, (s.by || "C. H. Spurgeon") + no]);
    }));
  });
  p.docs = docs.length;
  sizes.sermons = p.write("sermons", { chunk: CHUNK }); sizes.sermons.bytes += writeDocs("sermons", docs);
}

/* ---------- Dick's Sunday School lessons (title, series, passage; outline words as tokens only) ---------- */
if (on("lessons")) {
  const list = readJ(LESSONS + "/search.json").slice().sort((a, b) => (a.d < b.d ? 1 : a.d > b.d ? -1 : 0));
  const p = new Postings("d"), docs = []; let withText = 0;
  list.forEach((l, i) => {
    const tt = termSet([l.h, l.s, l.p].join(" "));
    let body = "";
    const f = LESSONS + l.u.replace(/\/$/, "") + "/outline.txt";
    if (fs.existsSync(f)) { body = fs.readFileSync(f, "utf8").split("\n").slice(4).join("\n"); withText++; }
    const bt = termSet(body);
    for (const t of new Set([...tt, ...bt])) p.add(t, i * 2 + (tt.has(t) ? 1 : 0));
    docs.push([l.h, l.p, l.s, l.d, l.u]);
  });
  p.docs = list.length;
  console.log(`lessons: ${list.length} listed, ${withText} with outline text`);
  sizes.lessons = p.write("lessons", { chunk: CHUNK }); sizes.lessons.bytes += writeDocs("lessons", docs);
}

// "lessonlangs": only the translated lessons, added to the manifest that is there (OUTDIR/manifest.json)
if (want.has("lessonlangs")) {
  const man = readJ(OUT + "/manifest.json");
  for (const code of Object.keys(man.langs)) {
    const opt = { chunk: CHUNK, cjk: CJK.has(code) ? 1 : 0 };
    lessonSection(code, code.toLowerCase(), (name, p, docs) => { p.docs = docs.length; p.write(name, opt, 0.5); writeDocs(name, docs); const L = man.langs[code]; L.sec = [...new Set(["lessons", ...(L.sec || [])])]; console.log(name, docs.length); },
      (p, i, tt, bt) => { for (const x of new Set([...tt, ...bt])) p.add(x, i * 2 + (tt.has(x) ? 1 : 0)); });
  }
  man.v = new Date().toISOString().slice(0, 10);
  writeJ(OUT + "/manifest.json", man);
  if (!want.has("lessons")) process.exit(0);
}

// "dicts": only the dictionaries, added to the manifest that is there (OUTDIR/manifest.json)
if (want.has("dicts")) {
  const man = readJ(OUT + "/manifest.json");
  for (const code of Object.keys(man.langs)) {
    const opt = { chunk: CHUNK, cjk: CJK.has(code) ? 1 : 0 };
    dictSection(code, code.toLowerCase(), (name, p, docs) => { p.docs = docs.length; p.write(name, opt, 0.5); writeDocs(name, docs); const L = man.langs[code]; L.sec = [...new Set([...(L.sec || []), "dict"])]; console.log(name, docs.length); },
      (p, i, tt, bt) => { for (const x of new Set([...tt, ...bt])) p.add(x, i * 2 + (tt.has(x) ? 1 : 0)); });
  }
  man.v = new Date().toISOString().slice(0, 10);
  writeJ(OUT + "/manifest.json", man);
  process.exit(0);
}

if (want.has("lessonlangs")) process.exit(0);
/* ---------- the top-level manifest ---------- */
const trs = {};
EN.forEach(t => { trs[t] = { name: TRNAMES[t] || t, dir: ENDIR[t] }; });
trs.KJV.chap = "kjv"; trs.BSB.chap = "bsb";
const langs = {};
for (const [code, tr] of Object.entries(LANGS)) { trs[tr] = { name: TRNAMES[tr] || tr, dir: LOCALDIR[tr] }; langs[code] = SEC[code] && SEC[code].length ? { tr, sec: SEC[code] } : { tr }; }
writeJ(OUT + "/manifest.json", {
  v: new Date().toISOString().slice(0, 10),
  books: BOOKS.map(b => [b.id, b.slug, b.name, b.chapters]),
  comms: COMMS, en: EN, trs, langs, stop: N.STOP
});
console.log(JSON.stringify(sizes));
