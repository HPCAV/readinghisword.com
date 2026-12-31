/* Reading His Word — search across the Bible text, commentaries, Easton's Bible Dictionary, Nave's Topical Bible,
   sermons and the Sunday School lessons, all at once. Static and client-side: the index is a set of small JSON shards
   under data/search/, built by scripts/search_index.mjs, so a query downloads only the few shards its words fall in.
   The normalizer below is shared with that build script (it loads this file in Node), so both sides split and fold
   words the same way. Public domain (CC0). */
(function (root) {
  "use strict";

  /* ---------- UI strings (all in one place so they can be translated later) ---------- */
  var S = {
    title: "Search",
    lead: "Search the Bible, commentaries, Easton’s Bible Dictionary, Nave’s Topical Bible, sermons and the Sunday School lessons at once.",
    placeholder: "Word, “exact phrase”, name or Strong’s number (G26)",
    go: "Search",
    alsoBible: "Also search the Bible in",
    englishOnly: "English only",
    tips: "Tips: all words must appear (any order). Put a phrase in quotes for the exact wording. End a word with * to match its beginning (redeem*). Strong’s numbers: G26, H7225.",
    searching: "Searching…",
    none: "Nothing found for {0}.",
    allStop: "Those words are too common to search on their own. Add a less common word, or search for a phrase in quotes.",
    error: "Search couldn’t load part of its index ({0}). Check your connection and try again.",
    more: "Show more",
    of: "{0} of {1}",
    about: "about {0}",
    secBible: "Bible verses",
    secBibleL: "Bible verses — {0}",
    secDict: "Easton’s Bible Dictionary",
    secTopics: "Nave’s Topical Bible",
    secComm: "Commentaries",
    secSermons: "Sermons",
    secLessons: "Sunday School lessons",
    allComm: "All",
    inTr: "Also in {0}",
    strongsIn: "Original-language word {0}",
    phraseNote: "Exact phrase checked in the verses shown.",
    partial: "Very many matches: these are from the first part of the Bible. Add another word to narrow the search.",
    commPhrase: "Commentary results contain all the words of the phrase; the exact wording isn’t checked.",
    showExcerpt: "Show excerpt",
    hideExcerpt: "Hide excerpt",
    loadingExcerpt: "Loading…",
    noExcerpt: "The words are there, but not close together.",
    openStudy: "Open in Study Tools",
    readAlone: "Read this commentary alone",
    readSermon: "Read the sermon",
    sermonOn: "on {0}",
    lessonLink: "Read the lesson",
    refs: "{0} references",
    seeAlso: "See also:",
    backToSearch: "← Back to search",
    notFound: "That entry wasn’t found.",
    dictCredit: "From Easton’s Bible Dictionary (1897), public domain.",
    topicCredit: "From Nave’s Topical Bible (1896), public domain.",
    stats: "{0} found in {1} ms ({2} downloaded).",
    lang: { fr: "French", de: "German", zh: "Chinese", pt: "Portuguese", it: "Italian", nl: "Dutch", pl: "Polish", uk: "Ukrainian",
            vi: "Vietnamese", sw: "Swahili", ht: "Haitian Creole", hi: "Hindi", ar: "Arabic", es: "Spanish" }
  };

  /* ---------- normalizer (shared with scripts/search_index.mjs) ----------
     NFKD, lower case, then drop accents and points: Latin/Greek/Cyrillic diacritics, Hebrew points and accents,
     Arabic harakat and tatweel, the Devanagari nukta. A few letters are folded (ß→ss, final forms, Arabic alef maqsura
     and ta marbuta). Words are runs of letters, marks and digits; apostrophes and hyphens split words. Chinese and
     Japanese characters are indexed as overlapping pairs (bigrams); a lone character is indexed on its own. Burmese, also
     written without spaces between words, is treated the same way, syllable by syllable (Dec 30, 2026). */
  var MARKS = /[̀-ͯ҃-҉֑-ׇֽֿׁׂׅׄؐ-ؚـً-ٰٟۖ-ۜ۟-۪ۨ-़ۭ­​-‏⁠﻿]/g;
  var FOLD = { "ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "đ": "d", "ł": "l", "ı": "i", "ς": "σ", "ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ",
               "ى": "ي", "ة": "ه", "ی": "ي", "ک": "ك" };
  var FOLDRE = /[ßæœøđłıςךםןףץىةیک]/g;
  var WORD = /[\p{L}\p{M}\p{N}]+/gu;
  var CJK1 = /^(?:[々぀-ヿ㐀-䶿一-鿿豈-﫿]|[\ud840-\ud87e][\udc00-\udfff])$/;
  var CJKANY = /[々぀-ヿ㐀-䶿一-鿿豈-﫿]|[\ud840-\ud87e][\udc00-\udfff]/;
  var MYA = /[\u1000-\u109f]/;
  function mySyllables(w) {   // a new syllable starts at a consonant or independent vowel that isn't stacked or a final
    var out = [], cur = "";
    for (var i = 0; i < w.length; i++) {
      var c = w[i], base = /[\u1000-\u102a\u103f\u104e]/.test(c), nx = w[i + 1] || "", nn = w[i + 2] || "";
      var fin = nx === "\u103a" || nx === "\u1039" || (nx === "\u1037" && nn === "\u103a");
      if (cur && ((base && w[i - 1] !== "\u1039" && !fin) || !MYA.test(c) !== !MYA.test(w[i - 1]))) { out.push(cur); cur = ""; }
      cur += c;
    }
    if (cur) out.push(cur);
    return out;
  }
  // English words too common to index; a query word in this list is skipped (phrases still check them in the text)
  var STOP = ("a an and are as at be but by for from had has have he her him his i in is it its me my not of on or our s shall she so " +
              "that the thee their them then there they thou thy to unto upon us was we were which with ye you your").split(" ");
  var STOPSET = {}; STOP.forEach(function (w) { STOPSET[w] = 1; });

  function normWord(w) {
    return w.normalize("NFKD").toLowerCase().replace(MARKS, "").replace(FOLDRE, function (c) { return FOLD[c]; });
  }
  // Words with their offsets in the original text. k = 1 marks a Chinese/Japanese character (one per unit).
  function units(text) {
    var out = [], m;
    text = String(text || "");
    WORD.lastIndex = 0;
    while ((m = WORD.exec(text))) {
      var w = m[0], s = m.index;
      if (MYA.test(w)) {
        mySyllables(w).forEach(function (y) { var t = normWord(y); if (t) out.push(MYA.test(y) ? { s: s, e: s + y.length, t: t, k: 1 } : { s: s, e: s + y.length, t: t }); s += y.length; });
        continue;
      }
      if (!CJKANY.test(w)) { var t = normWord(w); if (t) out.push({ s: s, e: s + w.length, t: t }); continue; }
      var buf = "", bs = s, i = 0;
      for (var ch of w) {
        if (CJK1.test(ch)) {
          if (buf) { var tb = normWord(buf); if (tb) out.push({ s: bs, e: s + i, t: tb }); buf = ""; }
          out.push({ s: s + i, e: s + i + ch.length, t: ch, k: 1 });
          bs = s + i + ch.length;
        } else { if (!buf) bs = s + i; buf += ch; }
        i += ch.length;
      }
      if (buf) { var tl = normWord(buf); if (tl) out.push({ s: bs, e: s + w.length, t: tl }); }
    }
    return out;
  }
  // Index terms, plus a canonical string used to check exact phrases (CJK runs written without spaces).
  function analyze(text) {
    text = String(text || "");
    var u = units(text), terms = [], canon = [], run = null, prevEnd = -1;
    function flush() {
      if (!run) return;
      if (run.length === 1) terms.push(run[0]);
      else for (var i = 0; i < run.length - 1; i++) terms.push(run[i] + run[i + 1]);
      canon.push(run.join("")); run = null;
    }
    u.forEach(function (x) {
      if (x.k) {
        if (run && /^\s*$/.test(text.slice(prevEnd, x.s))) run.push(x.t);
        else { flush(); run = [x.t]; }
      } else { flush(); terms.push(x.t); canon.push(x.t); }
      prevEnd = x.e;
    });
    flush();
    return { units: u, terms: terms, canon: canon.join(" ") };
  }
  function indexable(t) { return !STOPSET[t] && !/^[a-z]$/.test(t); }
  function isCJK(t) { return CJKANY.test(t) || MYA.test(t); }
  function strongs(w) { var m = /^([GgHh])0*(\d{1,5})[a-zA-Z]?$/.exec(w); return m ? m[1].toLowerCase() + m[2] : null; }

  /* ---------- posting lists: base-64 varints (5 data bits a character, bit 6 = more) ---------- */
  var A64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
  var D64 = {}; for (var di = 0; di < 64; di++) D64[A64.charCodeAt(di)] = di;
  function encVar(n) { var o = ""; do { var d = n % 32; n = Math.floor(n / 32); o += A64[n > 0 ? d + 32 : d]; } while (n > 0); return o; }
  function decVars(s) {
    var out = [], v = 0, mul = 1;
    for (var i = 0; i < s.length; i++) {
      var d = D64[s.charCodeAt(i)];
      v += (d & 31) * mul;
      if (d & 32) mul *= 32; else { out.push(v); v = 0; mul = 1; }
    }
    return out;
  }

  var NORM = { normWord: normWord, units: units, analyze: analyze, indexable: indexable, isCJK: isCJK, strongs: strongs,
               STOP: STOP, encVar: encVar, decVars: decVars };
  root.RHWSearchNorm = NORM;
  if (typeof document === "undefined") return;

  /* ======================================================================================================== */
  /* ---------- the page ---------- */
  var $ = function (id) { return document.getElementById(id); };
  var BASE = "data/search/";
  var PG = root.RHWPages || { lang: "en", d: null, prefix: "", ready: Promise.resolve(null), book: function (id, n) { return n; } };
  PG.keepTitle = 1;
  var UI = PG.lang === "pt-PT" ? "pt" : PG.lang;   // Portugal reads the Brazilian lessons and sermons
  function who(id, n) { return (PG.d && PG.d.who && PG.d.who[id]) || n; }
  function bname(b) { return PG.book(b[0], b[2]); }
  function langName(l) {
    var a = document.querySelector('.lang-pop a[data-setlang="' + (l === "pt" && PG.lang === "pt-PT" ? "pt-PT" : l) + '"] span:last-child');   // its own name, from the menu
    return (a && a.textContent) || S.lang[l] || l;
  }
  // Languages that add endings to words: each word also matches longer forms of itself
  var ENDINGS = { ko: 1, ta: 1, te: 1, uz: 1, kk: 1, ky: 1, tk: 1, tg: 1, ug: 1, ar: 1, am: 1, uk: 1, ru: 1, pl: 1, hi: 1, bn: 1 };
  function forLang(groups, l) {
    if (!ENDINGS[l]) return groups;
    return groups.map(function (g) {
      if (g.phrase || g.strong || g.prefix || g.canon.length < (l === "ko" ? 2 : 3)) return g;
      return { prefix: true, terms: g.terms, canon: g.canon, raw: g.raw };
    });
  }
  var bytes = 0, cache = {};
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function fmt(s) { var a = arguments; return String(s).replace(/\{(\d)\}/g, function (_, i) { return a[+i + 1]; }); }
  function kb(n) { return n < 1024 ? n + " B" : (n / 1024).toFixed(n < 10240 ? 1 : 0) + " KB"; }
  function getJSON(u) {
    if (!cache[u]) cache[u] = fetch(u).then(function (r) {
      if (!r.ok) throw new Error(u + " " + r.status);
      return r.text();
    }).then(function (t) { bytes += t.length; return JSON.parse(t); });
    cache[u].catch(function () { delete cache[u]; });
    return cache[u];
  }
  function store(k) { try { return JSON.parse(localStorage.getItem("rhw." + k)); } catch (e) { return null; } }
  function sstore(k, v) { try { localStorage.setItem("rhw." + k, JSON.stringify(v)); } catch (e) { /* private mode */ } }
  function clean(html) {
    var t = document.createElement("template");
    t.innerHTML = String(html || "");
    t.content.querySelectorAll("script,style,iframe,object,embed,form,link,meta,img").forEach(function (n) { n.remove(); });
    t.content.querySelectorAll("*").forEach(function (el) {
      Array.prototype.slice.call(el.attributes).forEach(function (a) {
        var n = a.name.toLowerCase();
        if (n.indexOf("on") === 0 || ((n === "href" || n === "src") && /^\s*javascript:/i.test(a.value))) el.removeAttribute(a.name);
      });
    });
    return t;
  }
  function plain(html) { return String(html || "").replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, " ").trim(); }

  var M = null;          // data/search/manifest.json
  var SEC = {};          // section manifests, by name
  var BK = {};           // book id → [id, slug, name, chapters], plus by index
  function secMan(name) {
    if (!SEC[name]) SEC[name] = getJSON(BASE + name + "/manifest.json");
    return SEC[name];
  }
  function verseKey(b, c, v) { return b * 65536 + c * 256 + v; }
  function unKey(k) { return { b: Math.floor(k / 65536), c: Math.floor(k / 256) % 256, v: k % 256 }; }
  function refLabel(k) { var r = unKey(k), b = M.books[r.b]; return bname(b) + " " + r.c + (r.v ? ":" + r.v : ""); }
  function refHash(k) { var r = unKey(k), b = M.books[r.b]; return "./#/" + b[1] + "/" + r.c + (r.v ? "/" + r.v : ""); }
  function parseRef(r) {   // "Gen.14.18-20" → hash
    var m = /^([1-3]?[A-Za-z]{2,3})\.(\d+)(?:\.(\d+))?/.exec(r || ""); var b = m && BK[m[1]];
    return b ? "./#/" + b[1] + "/" + m[2] + (m[3] ? "/" + m[3] : "") : null;
  }
  function refText(r) {
    var m = /^([1-3]?[A-Za-z]{2,3})\.(\d+)(?:\.(\d+))?(?:-(\d+)(?:\.(\d+))?)?/.exec(r || ""); var b = m && BK[m[1]];
    if (!b) return r;
    return bname(b) + " " + m[2] + (m[3] ? ":" + m[3] : "") + (m[4] ? (m[5] ? "–" + m[4] + ":" + m[5] : "–" + m[4]) : "");
  }

  /* ---------- query parsing ---------- */
  // A query is a list of groups, all of which must match: a word, a prefix (word*), a phrase ("…" or a run of
  // Chinese characters), or a Strong's number.
  function parseQuery(q) {
    var groups = [], re = /["“”„«»]([^"“”„«»]*)["“”„«»]?|(\S+)/g, m;
    q = String(q || "").trim();
    while ((m = re.exec(q))) {
      if (m[1] != null) { var a = analyze(m[1]); if (a.terms.length) groups.push({ phrase: a.terms.length > 1, terms: a.terms, canon: a.canon, raw: m[1] }); continue; }
      var w = m[2], st = strongs(w.replace(/[.,;:!?]+$/, ""));
      if (st) { groups.push({ strong: st, terms: [st], raw: w }); continue; }
      var pre = /\*$/.test(w); if (pre) w = w.replace(/\*+$/, "");
      var b = analyze(w);
      if (!b.terms.length) continue;
      if (b.units.length === 1 && b.units[0].k) groups.push({ prefix: true, terms: b.terms, canon: b.canon, raw: w, cjk1: true });
      else if (b.terms.length === 1) groups.push({ prefix: pre, terms: b.terms, canon: b.canon, raw: w });
      else groups.push({ phrase: true, terms: b.terms, canon: b.canon, raw: w });
    }
    return groups;
  }
  // Highlight matcher for snippets
  function matcher(groups) {
    var exact = {}, pres = [], cjk = [];
    groups.forEach(function (g) {
      if (g.strong) return;
      if (g.canon && isCJK(g.canon)) { g.canon.split(" ").forEach(function (p) { if (isCJK(p)) cjk.push(p); else exact[p] = 1; }); return; }
      g.terms.forEach(function (t) { if (g.prefix) pres.push(t); else exact[t] = 1; });
    });
    return { exact: exact, pres: pres, cjk: cjk };
  }
  function highlight(text, mt) {
    var a = analyze(text), on = [];
    a.units.forEach(function (u, i) {
      if (u.k) return;
      if (mt.exact[u.t] || mt.pres.some(function (p) { return u.t.indexOf(p) === 0; })) on[i] = 1;
    });
    if (mt.cjk.length) {   // runs of CJK units
      var cj = []; a.units.forEach(function (u, i) { if (u.k) cj.push(i); });
      var str = "", own = [];   // own[n]: the unit that character n of str belongs to
      cj.forEach(function (i) { for (var j = 0; j < a.units[i].t.length; j++) own.push(i); str += a.units[i].t; });
      mt.cjk.forEach(function (p) { var at = 0, f; while ((f = str.indexOf(p, at)) >= 0) { for (var j = 0; j < p.length; j++) on[own[f + j]] = 1; at = f + 1; } });
    }
    var out = "", pos = 0;
    a.units.forEach(function (u, i) {
      if (!on[i]) return;
      out += esc(text.slice(pos, u.s)) + "<mark>" + esc(text.slice(u.s, u.e)) + "</mark>"; pos = u.e;
    });
    return { html: out + esc(text.slice(pos)), hits: on.filter(Boolean).length };
  }
  function phraseOK(text, groups) {
    var phr = groups.filter(function (g) { return g.phrase; });
    if (!phr.length) return true;
    var c = " " + analyze(text).canon + " ";
    return phr.every(function (g) {
      var parts = g.canon.split(" "), s = (isCJK(parts[0]) ? "" : " ") + g.canon + (isCJK(parts[parts.length - 1]) ? "" : " ");
      return c.indexOf(s) >= 0;
    });
  }
  // Cut a long text down to the part around the first match
  function excerpt(text, mt, len) {
    len = len || 320;
    if (text.length <= len) return highlight(text, mt).html;
    var a = analyze(text), at = -1;
    for (var i = 0; i < a.units.length && at < 0; i++) {
      var u = a.units[i];
      if (mt.exact[u.t] || mt.pres.some(function (p) { return u.t.indexOf(p) === 0; }) || (u.k && mt.cjk.some(function (p) { return p[0] === u.t; }))) at = u.s;
    }
    if (at < 0) at = 0;
    var s = Math.max(0, at - Math.floor(len / 3)), e = Math.min(text.length, s + len);
    while (s > 0 && /\S/.test(text[s - 1]) && at - s > 0 && s > at - len / 2) s--;
    var t = text.slice(s, e);
    return (s > 0 ? "… " : "") + highlight(t, mt).html + (e < text.length ? " …" : "");
  }

  /* ---------- index lookup ---------- */
  function shardFor(man, t) {   // last shard whose first token ≤ t
    var f = man.f, lo = 0, hi = f.length - 1;
    while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (f[mid] <= t) lo = mid; else hi = mid - 1; }
    return lo;
  }
  function shard(name, i) { return getJSON(BASE + name + "/" + i + ".json"); }
  // Shard entries for one term (or every term with that prefix): a posting string, or {n, f, k} for a long list in blocks
  function entries(name, man, term, prefix) {
    if (!prefix) return shard(name, shardFor(man, term)).then(function (sh) { return sh[term] != null ? [sh[term]] : []; });
    var a = shardFor(man, term), b = shardFor(man, term + "\uffff"), ps = [];
    for (var i = a; i <= b && i < a + 12; i++) ps.push(shard(name, i));
    return Promise.all(ps).then(function (shs) {
      var vals = [];
      shs.forEach(function (sh) { Object.keys(sh).forEach(function (k) { if (k.indexOf(term) === 0 && vals.length < 400) vals.push(sh[k]); }); });
      return vals;
    });
  }
  // Decode entries to one list. Blocks are fetched only where they overlap [lo, hi] (or just the first block).
  function load(name, man, vals, lo, hi) {
    var partial = false, total = 0;
    return Promise.all(vals.map(function (v) {
      if (typeof v === "string") return decode(man.kind, v);
      var want = [];
      v.f.forEach(function (f, i) { var end = i + 1 < v.f.length ? v.f[i + 1] : Infinity; if (lo == null ? i === 0 : (f <= hi && end > lo)) want.push(i); });
      if (lo == null && v.f.length > 1) { partial = true; total += v.n; }
      return Promise.all(want.map(function (i) { return getJSON(BASE + name + "/big/" + v.k + "-" + i + ".json"); })).then(function (ss) {
        var r = { d: [], m: man.kind === "c" || man.kind === "b" ? null : [] };
        ss.forEach(function (x) { var y = decode(man.kind, x); r.d = r.d.concat(y.d); if (r.m) r.m = r.m.concat(y.m); });
        return r;
      });
    })).then(function (lists) { var r = lists.length === 1 ? lists[0] : union(lists, man.kind === "bm"); r.partial = partial; r.total = total; return r; });
  }
  function decode(kind, s) {
    var v = decVars(s), d = [], m = null, x = 0, i;
    if (kind === "bm") { m = []; for (i = 0; i < v.length; i += 2) { x += v[i]; d.push(x); m.push(v[i + 1]); } }
    else for (i = 0; i < v.length; i++) { x += v[i]; d.push(x); }
    if (kind === "d") { m = d.map(function (y) { return y % 2; }); d = d.map(function (y) { return Math.floor(y / 2); }); }
    return { d: d, m: m };
  }
  function union(lists, masks) {
    var map = new Map();
    lists.forEach(function (l) { l.d.forEach(function (doc, i) { var o = map.get(doc) || 0; map.set(doc, masks || l.m ? (o | (l.m ? l.m[i] : 0)) : 0); }); });
    var d = Array.from(map.keys()).sort(function (a, b) { return a - b; });
    return { d: d, m: lists.some(function (l) { return l.m; }) ? d.map(function (k) { return map.get(k); }) : null };
  }
  // AND of two lists. Bible masks: bit per translation, 0 = any (Strong's numbers). Doc lists: m = in-title flag.
  function intersect(a, b, kind) {
    var d = [], m = [], i = 0, j = 0;
    while (i < a.d.length && j < b.d.length) {
      if (a.d[i] < b.d[j]) i++;
      else if (a.d[i] > b.d[j]) j++;
      else {
        if (kind === "bm") {
          var x = a.m[i], y = b.m[j], z = !x ? y : !y ? x : x & y;
          if (!x || !y || z) { d.push(a.d[i]); m.push(z); }
        } else { d.push(a.d[i]); m.push(a.m && b.m ? a.m[i] & b.m[j] : 0); }
        i++; j++;
      }
    }
    return { d: d, m: m };
  }
  // Run the query against one section: the AND of every group's posting list. Short lists are decoded first; long
  // (blocked) lists then load only the blocks that overlap them.
  function runSection(name, groups) {
    return secMan(name).then(function (man) {
      var stop = {}; (man.stop || []).forEach(function (w) { stop[w] = 1; });
      var jobs = [], none = false;
      groups.forEach(function (g) {
        if (g.strong) { if (man.strongs) jobs.push(entries(name, man, g.strong, false)); else none = true; return; }
        g.terms.forEach(function (t) {
          if (!indexable(t) || stop[t]) return;
          if (!man.cjk && isCJK(t)) { none = true; return; }
          if (g.cjk1) { jobs.push(Promise.all([entries(name, man, t, false), entries(name, man, t, true)]).then(function (r) { return r[0].concat(r[1]); })); return; }
          jobs.push(entries(name, man, t, g.prefix));
        });
      });
      if (none) return { man: man, d: [], m: [] };
      if (!jobs.length) return { man: man, d: [], m: [], allStop: true };
      return Promise.all(jobs).then(function (es) {
        if (es.some(function (e) { return !e.length; })) return { man: man, d: [], m: [] };
        var isBig = function (e) { return e.some(function (v) { return typeof v !== "string"; }); };
        var size = function (e) { return e.reduce(function (n, v) { return n + (typeof v === "string" ? v.length : v.n * 3); }, 0); };
        es.sort(function (a, b) { return size(a) - size(b); });
        var small = es.filter(function (e) { return !isBig(e); }), big = es.filter(isBig);
        var first = small.length ? Promise.all(small.map(function (e) { return load(name, man, e); })).then(function (ls) {
          var r = ls[0]; for (var i = 1; i < ls.length && r.d.length; i++) r = intersect(r, ls[i], man.kind); return r;
        }) : load(name, man, big.shift());
        return first.then(function (r) {
          if (!big.length || !r.d.length) return r;
          var lo = r.d[0], hi = r.d[r.d.length - 1], partial = r.partial, total = r.total;
          return Promise.all(big.map(function (e) { return load(name, man, e, lo, hi); })).then(function (ls) {
            ls.forEach(function (l) { if (r.d.length) r = intersect(r, l, man.kind); });
            r.partial = partial; r.total = total; return r;
          });
        }).then(function (r) {
          if (!r.m || r.m.length !== r.d.length) r.m = r.d.map(function () { return 0; });
          r.man = man; return r;
        });
      });
    });
  }

  /* ---------- text sources for verses ---------- */
  function verseText(tr, k) {   // tr = translation id; resolves to the verse text or ""
    var r = unKey(k), b = M.books[r.b], t = M.trs[tr];
    var u = t.chap ? BASE + t.chap + "/" + b[0] + "/" + r.c + ".json" : t.dir + "/" + b[0] + ".json";
    return getJSON(u).then(function (j) {
      var x = t.chap ? j : (j[String(r.c)] || {});
      return plain(x[String(r.v)] || "");
    }).catch(function () { return ""; });
  }

  /* ---------- rendering ---------- */
  var out, statEl, cur = null;
  function section(id, title) {
    var s = document.createElement("section");
    s.className = "sr-sec card"; s.id = "sr-" + id;
    s.innerHTML = "<h2 class=\"sr-h\">" + esc(title) + " <span class=\"sr-n\"></span></h2><div class=\"sr-note note\"></div><ol class=\"sr-list\"></ol><p class=\"sr-more-p\"></p>";
    out.appendChild(s);
    return s;
  }
  function setCount(s, n, approx) { s.querySelector(".sr-n").textContent = n ? (approx ? fmt(S.about, n.toLocaleString()) : n.toLocaleString()) : ""; }
  function moreButton(s, fn) {
    var p = s.querySelector(".sr-more-p"); p.innerHTML = "";
    if (!fn) return;
    var b = document.createElement("button"); b.type = "button"; b.className = "btn small"; b.textContent = S.more;
    b.addEventListener("click", function () { b.disabled = true; fn(); });
    p.appendChild(b);
  }

  // Bible: verses in canonical order; text from KJV (or the first matching translation); phrases checked here
  function renderBible(s, res, groups, trList, mt, token) {
    var list = s.querySelector(".sr-list"), pos = 0, shown = 0, hasPhrase = groups.some(function (g) { return g.phrase; });
    setCount(s, res.partial ? res.total : res.d.length, hasPhrase || res.partial);
    s.querySelector(".sr-note").textContent = [hasPhrase ? S.phraseNote : "", res.partial ? S.partial : ""].join(" ").trim();
    function trsOf(mask) {
      if (!mask) return [trList[0]];
      return trList.filter(function (t, i) { return mask & (1 << i); });
    }
    function page(n) {
      var batch = [];
      // fetch in small parallel waves to keep latency low
      var wave = function () {
        if (token !== cur || pos >= res.d.length || batch.length >= n) return Promise.resolve();
        var w = [], start = pos;
        for (var i = 0; i < Math.min(n - batch.length, 12) && pos < res.d.length; i++, pos++) w.push(pos);
        return Promise.all(w.map(function (p) {
          var k = res.d[p], trs = trsOf(res.m ? res.m[p] : 0);
          var tryTr = function (i) {
            if (i >= trs.length || i >= 3) return Promise.resolve(null);
            return verseText(trs[i], k).then(function (t) { return t && phraseOK(t, groups) ? { tr: trs[i], text: t } : tryTr(i + 1); });
          };
          return tryTr(0).then(function (hit) { return hit ? { k: k, hit: hit, trs: trs, p: p } : null; });
        })).then(function (rs) { rs.forEach(function (r) { if (r) batch.push(r); }); return start === pos ? null : wave(); });
      };
      return wave().then(function () {
        if (token !== cur) return;
        batch.forEach(function (r) {
          var li = document.createElement("li"), name = M.trs[r.hit.tr].name;
          var others = r.trs.filter(function (t) { return t !== r.hit.tr; });
          li.innerHTML = "<a class=\"sr-ref\" href=\"" + refHash(r.k) + "\">" + esc(refLabel(r.k)) + "</a> <span class=\"sr-tr\" title=\"" + esc(name) + "\">" + esc(r.hit.tr) + "</span>" +
            "<div class=\"sr-text\" dir=\"auto\">" + highlight(r.hit.text, mt).html + "</div>" +
            (others.length ? "<div class=\"sr-meta\">" + esc(fmt(S.inTr, others.join(", "))) + "</div>" : "");
          list.appendChild(li);
        });
        shown += batch.length;
        if (hasPhrase && pos >= res.d.length && !res.partial) setCount(s, shown, false);
        moreButton(s, pos < res.d.length ? function () { page(25); } : null);
        if (!shown && pos >= res.d.length) s.hidden = true;
      });
    }
    // Several loose words and not too many verses: put the verses with the words side by side, in order, first
    var loose = !hasPhrase && groups.length > 1 && groups.every(function (g) { return !g.strong && !g.prefix; });
    if (!loose || res.d.length > 80) return page(20);
    var whole = [{ phrase: true, canon: groups.map(function (g) { return g.canon; }).join(" ") }];
    return Promise.all(res.d.map(function (k, i) { return verseText(trsOf(res.m ? res.m[i] : 0)[0], k).then(function (t) { return phraseOK(t, whole) ? 0 : 1; }); }))
      .then(function (rank) {
        var idx = res.d.map(function (_, i) { return i; }).sort(function (a, b) { return rank[a] - rank[b] || a - b; });
        res.d = idx.map(function (i) { return res.d[i]; }); if (res.m) res.m = idx.map(function (i) { return res.m[i]; });
        return page(20);
      });
  }

  function renderComm(s, res, groups, mt, token, firstKeys) {
    var list = s.querySelector(".sr-list"), comms = M.comms, filt = -1, items, pos;
    var counts = {}; res.d.forEach(function (x) { var c = x % 64 % 32; counts[c] = (counts[c] || 0) + 1; });
    s.querySelector(".sr-note").textContent = [groups.some(function (g) { return g.phrase; }) ? S.commPhrase : "", res.partial ? S.partial : ""].join(" ").trim();
    var chips = document.createElement("ul"); chips.className = "chips sr-chips";
    function chip(i, label, n) {
      var li = document.createElement("li"), b = document.createElement("button");
      b.type = "button"; b.textContent = label + " (" + n.toLocaleString() + ")"; b.setAttribute("aria-pressed", String(i === filt));
      b.addEventListener("click", function () { filt = i; chips.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); }); b.setAttribute("aria-pressed", "true"); reset(); });
      li.appendChild(b); chips.appendChild(li);
    }
    chip(-1, S.allComm, res.d.length);
    Object.keys(counts).map(Number).sort(function (a, b) { return counts[b] - counts[a]; }).forEach(function (i) { chip(i, who(comms[i][0], comms[i][1]), counts[i]); });
    if (Object.keys(counts).length > 1) s.insertBefore(chips, list);
    // commentary on the verses that matched in the Bible comes first, then the rest in Bible order
    if (firstKeys && firstKeys.size) {
      var a = [], b = []; res.d.forEach(function (x) { (firstKeys.has(Math.floor(x / 64)) ? a : b).push(x); }); res.d = a.concat(b);
    }
    function reset() {
      items = filt < 0 ? res.d : res.d.filter(function (x) { return x % 64 % 32 === filt; });
      pos = 0; list.innerHTML = ""; setCount(s, filt < 0 && res.partial ? res.total : items.length, filt < 0 && res.partial); page(20);
    }
    function page(n) {
      items.slice(pos, pos + n).forEach(function (x) {
        var slot = x % 64, ci = slot % 32, intro = slot >= 32, k = Math.floor(x / 64), r = unKey(k), b = M.books[r.b], c = comms[ci];
        var li = document.createElement("li");
        li.innerHTML = "<a class=\"sr-ref\" href=\"" + refHash(k) + "\" data-comm=\"" + esc(c[0]) + "\">" + esc(who(c[0], c[1]) + " · " + refLabel(k) + (intro ? " (intro)" : "")) + "</a>" +
          " <span class=\"sr-links\"><a href=\"commentary.html#" + esc(c[0]) + "/" + b[1] + "/" + r.c + "\">" + esc(S.readAlone) + "</a> · " +
          "<button type=\"button\" class=\"linkish sr-ex\">" + esc(S.showExcerpt) + "</button></span><div class=\"sr-text\" hidden></div>";
        li.querySelector(".sr-ex").addEventListener("click", function () {
          var box = li.querySelector(".sr-text"), btn = this;
          if (!box.hidden) { box.hidden = true; btn.textContent = S.showExcerpt; return; }
          box.hidden = false; btn.textContent = S.hideExcerpt; box.textContent = S.loadingExcerpt;
          getJSON("data/" + b[1] + "/" + r.c + ".json").then(function (ch) {
            var html = intro ? (ch.intro || {})[c[0]] : ((ch.verses || []).filter(function (v) { return +v.v === r.v; })[0] || { comm: {} }).comm[c[0]];
            var t = plain(html); box.setAttribute("dir", "auto");
            box.innerHTML = t ? excerpt(t, mt, 420) : esc(S.noExcerpt);
          }).catch(function (e) { box.textContent = fmt(S.error, e.message); });
        });
        list.appendChild(li);
      });
      pos += n;
      moreButton(s, pos < items.length ? function () { page(25); } : null);
    }
    reset();
    return Promise.resolve();
  }

  // Doc sections (dictionary, topics, sermons, lessons): title matches first, then the rest in index order
  function docOrder(res) {
    var a = [], b = [];
    res.d.forEach(function (d, i) { (res.m[i] ? a : b).push(d); });
    return a.concat(b);
  }
  function docMeta(name, man, d) { var c = man.chunk; return getJSON(BASE + name + "/docs/" + Math.floor(d / c) + ".json").then(function (j) { return j[d % c]; }); }
  function renderDocs(name, s, res, mt, token, row, n0, after) {
    var list = s.querySelector(".sr-list"), order = docOrder(res), pos = 0;
    setCount(s, order.length);
    function page(n) {
      var part = order.slice(pos, pos + n); pos += n;
      return Promise.all(part.map(function (d) { return docMeta(name, res.man, d); })).then(function (metas) {
        if (token !== cur) return;
        metas.forEach(function (x) { var li = document.createElement("li"); li.innerHTML = row(x); list.appendChild(li); if (after) after(li, x); });
        moreButton(s, pos < order.length ? function () { page(20); } : null);
      });
    }
    return page(n0 || 8);
  }

  function day(d) {   // a lesson's date as that language writes it
    if (PG.lang === "en" || !/^\d{4}-\d\d-\d\d$/.test(d || "") || (PG.d && PG.d.months)) return d;
    try { return new Intl.DateTimeFormat(/^(ar|bn|my)$/.test(PG.lang) ? PG.lang + "-u-nu-latn" : PG.lang, { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" }).format(new Date(d)); } catch (e) { return d; }
  }
  // Translated lessons: the words around the match, from the outline the Study Tools show
  function trExcerpt(li, x, mt, lang) {
    var box = li.querySelector(".sr-text");
    fetch("data/outlines/" + lang + "/" + x[4].replace(/^\/|\/$/g, "").replace(/\//g, "~") + ".html").then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) {
      bytes += t.length;
      box.setAttribute("dir", "auto"); box.innerHTML = excerpt(plain(t.replace(/<\/(p|li|h\d)>/g, " ")), mt, 300); box.hidden = false;
    }).catch(function () {});
  }
  // Matthew Henry in the reader's language: one entry for each section of his notes
  function renderHenry(s, res, groups, mt, token, lang) {
    var list = s.querySelector(".sr-list"), pos = 0;
    setCount(s, res.d.length);
    s.querySelector(".sr-note").textContent = groups.some(function (g) { return g.phrase; }) ? S.commPhrase : "";
    function page(n) {
      var part = res.d.slice(pos, pos + n); pos += n;
      return Promise.all(part.map(function (d) { return docMeta("henry-" + lang, res.man, d); })).then(function (metas) {
        if (token !== cur) return;
        metas.forEach(function (x) {   // [book index, chapter, section key]
          var b = M.books[x[0]], li = document.createElement("li"), k = x[2], v = /^\d+:(\d+)/.exec(k);
          li.innerHTML = "<a class=\"sr-ref\" data-comm=\"henry\" href=\"./#/" + b[1] + "/" + x[1] + (v ? "/" + v[1] : "") + "\">" + esc(bname(b) + " " + (v ? k.replace("-", "–") : x[1])) + "</a>" +
            " <span class=\"sr-links\"><a href=\"commentary.html#henry/" + b[1] + "/" + x[1] + "\">" + esc(S.readAlone) + "</a></span><div class=\"sr-text\" dir=\"auto\"></div>";
          list.appendChild(li);
          getJSON("data/mh/" + lang + "/" + b[1] + "/" + x[1] + ".json").then(function (ch) { li.querySelector(".sr-text").innerHTML = excerpt(plain((ch[k] || []).join(" ")), mt, 320); }).catch(function () {});
        });
        moreButton(s, pos < res.d.length ? function () { page(20); } : null);
      });
    }
    return page(8);
  }

  function lessonExcerpt(li, x, mt) {
    var box = li.querySelector(".sr-text");
    fetch(x[4] + "outline.txt").then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) {
      bytes += t.length;
      var body = t.split("\n").slice(4).join(" ").replace(/\s+/g, " ");
      box.innerHTML = excerpt(body, mt, 300); box.hidden = false;
    }).catch(function () {});
  }

  /* ---------- run a search ---------- */
  // Bible dictionaries in the reader's language (data/dict/d-<lang>/ and, in Russian, nik), Dec 30, 2026
  var DICTL = { uz: "Muqaddas Kitob lugʻati", de: "Bibellexikon", ha: "Ƙamus na Littafi Mai Tsarki", am: "የመጽሐፍ ቅዱስ መዝገበ ቃላት", my: "ကျမ်းစာအဘိဓာန်", tg: "Луғати Китоби Муқаддас", ar: "قاموس الكتاب المقدس", fr: "Dictionnaire biblique", es: "Diccionario bíblico", pt: "Dicionário bíblico", hi: "बाइबल शब्दकोश", sw: "Kamusi ya Biblia", ru: "Библейский словарь", "zh-TW": "聖經詞典", zh: "圣经词典", nl: "Bijbels woordenboek", vi: "Từ điển Kinh Thánh", tl: "Diksiyonaryo ng Biblia", bn: "বাইবেল অভিধান", uk: "Біблійний словник" };
  function langSection() {
    var sel = $("sr-lang"); return sel && sel.value ? sel.value : "";
  }
  var SCRIPT = { "zh-TW": "zh", ug: "ar", uk: "ru", kk: "ru", ky: "ru", tg: "ru" };   // the script's other languages keep the reader's choice
  function autoLang(q) {
    if (/[㐀-鿿豈-﫿]/.test(q)) return "zh";
    if (/[؀-ۿ]/.test(q)) return "ar";
    if (/[ऀ-ॿ]/.test(q)) return "hi";
    if (/[\u1000-\u109f]/.test(q)) return "my";
    if (/[\uac00-\ud7af]/.test(q)) return "ko";
    if (/[\u0b80-\u0bff]/.test(q)) return "ta";
    if (/[\u0c00-\u0c7f]/.test(q)) return "te";
    if (/[\u0980-\u09ff]/.test(q)) return "bn";
    if (/[\u1200-\u137f]/.test(q)) return "am";
    if (/[Ѐ-ӿ]/.test(q)) return "ru";
    return null;
  }
  function search(q) {
    var t0 = performance.now(), b0 = bytes, token = {};
    cur = token;
    out.innerHTML = ""; statEl.textContent = S.searching;
    var groups = parseQuery(q);
    if (!groups.length) { statEl.textContent = ""; return Promise.resolve(); }
    var al = autoLang(q);
    if (al && (SCRIPT[langSection()] || langSection()) === al) al = langSection();
    if (al && M.langs[al]) $("sr-lang").value = al;
    var lang = langSection(), mt0 = matcher(groups);
    var L = lang && M.langs[lang], has = (L && L.sec) || [], own = [];
    if (L) {   // everything in the chosen language first, then the English
      var nm = langName(lang), t2 = function (t) { return t + " · " + nm; };
      own.push({ id: "l-" + lang, title: fmt(S.secBibleL, nm), run: "bible-" + lang, l: 1 });
      if (has.indexOf("lessons") >= 0) own.push({ id: "ls-" + lang, title: t2(S.secLessons), run: "lessons-" + lang, l: 1 });
      if (has.indexOf("henry") >= 0) own.push({ id: "mh-" + lang, title: t2(who("henry", "Matthew Henry")), run: "henry-" + lang, l: 1 });
      if (has.indexOf("sermons") >= 0) own.push({ id: "sm-" + lang, title: t2(S.secSermons), run: "sermons-" + lang, l: 1 });
      if (has.indexOf("dict") >= 0) own.push({ id: "dc-" + lang, title: DICTL[lang] || langName(lang), run: "dict-" + lang, l: 1 });
      if (has.indexOf("nave") >= 0) own.push({ id: "nv-" + lang, title: t2(S.secTopics), run: "nave-" + lang, l: 1 });
    }
    var eng = L && UI !== "en" ? function (t) { return t + " · " + langName("en"); } : function (t) { return t; };
    var secs = own.concat([
      { id: "en", title: eng(S.secBible), run: "bible" },
      { id: "easton", title: eng(S.secDict), run: "easton" },
      { id: "nave", title: eng(S.secTopics), run: "nave" },
      { id: "lessons", title: eng(S.secLessons), run: "lessons" },
      { id: "sermons", title: eng(S.secSermons), run: "sermons" },
      { id: "comm", title: eng(S.secComm), run: "comm" }
    ]);
    // a query only in Chinese or Burmese can't match the English sections, so don't download their indexes
    var cjkOnly = groups.every(function (g) { return !g.strong && g.terms.every(isCJK); });
    if (cjkOnly) secs = own;
    var gl = forLang(groups, lang), ml = matcher(gl);
    var els = {}; secs.forEach(function (x) { els[x.id] = section(x.id, x.title); els[x.id].hidden = true; });
    var found = 0, allStop = true, errs = [], bibleRun = null;
    return Promise.all(secs.map(function (x) {
      var s = els[x.id];
      var gs = x.l ? gl : groups, mt = x.l ? ml : mt0;
      var run = runSection(x.run, gs);
      if (x.run === "bible") bibleRun = run;
      if (x.run === "comm") run = Promise.all([run, (bibleRun || Promise.resolve(null)).catch(function () { return null; })]).then(function (r) {
        r[0].firstKeys = r[1] && r[1].d.length < 2000 ? new Set(r[1].d) : null; return r[0];
      });
      return run.then(function (res) {
        if (token !== cur) return;
        if (!res.allStop) allStop = false;
        if (!res.d.length) return;
        s.hidden = false; found += res.d.length;
        if (x.run === "bible") return renderBible(s, res, groups, M.en, mt, token);
        if (x.run.indexOf("bible-") === 0) return renderBible(s, res, gs, [L.tr], mt, token);
        if (x.run.indexOf("henry-") === 0) return renderHenry(s, res, gs, mt, token, lang);
        if (x.run.indexOf("lessons-") === 0) return renderDocs(x.run, s, res, mt, token, function (e) {
          var u = "/" + (PG.lang === "pt-PT" && lang === "pt" ? "pt-pt" : lang.toLowerCase()) + e[4];
          return "<a class=\"sr-ref\" href=\"" + esc(u) + "\">" + highlight(e[0] || e[1], mt).html + "</a>" +
            "<div class=\"sr-meta\">" + esc([e[1], e[2], day(e[3])].filter(Boolean).join(" · ")) + "</div><div class=\"sr-text\" hidden></div>";
        }, 6, function (li, e) { trExcerpt(li, e, mt, lang); });
        if (x.run.indexOf("sermons-") === 0) return renderDocs(x.run, s, res, mt, token, function (e) {
          return "<a class=\"sr-ref\" href=\"" + esc(e[1]) + "\">" + highlight(e[0], mt).html + "</a><div class=\"sr-meta\">" + esc(e[2]) + "</div>";
        });
        if (x.run.indexOf("dict-") === 0) return renderDocs(x.run, s, res, mt, token, function (e) {
          return "<a class=\"sr-ref\" href=\"?d=" + esc(e[0]) + "\">" + highlight(e[1], mt).html + "</a>" + (e[2] ? "<div class=\"sr-text\" dir=\"auto\">" + excerpt(e[2], mt, 200) + "</div>" : "");
        });
        if (x.run.indexOf("nave-") === 0) return renderDocs(x.run, s, res, mt, token, function (e) {
          return "<a class=\"sr-ref\" href=\"?t=nave:" + esc(e[0]) + "\">" + highlight(e[1], mt).html + "</a>" + (e[2] ? "<div class=\"sr-text\">" + excerpt(e[2], mt, 200) + "</div>" : "");
        });
        if (x.run === "comm") return renderComm(s, res, groups, mt, token, res.firstKeys);
        if (x.run === "easton") return renderDocs("easton", s, res, mt, token, function (e) {
          return "<a class=\"sr-ref\" href=\"?d=easton:" + esc(e[0]) + "\">" + highlight(e[1], mt).html + "</a><div class=\"sr-text\">" + excerpt(e[2], mt, 200) + "</div>";
        });
        if (x.run === "nave") return renderDocs("nave", s, res, mt, token, function (e) {
          return "<a class=\"sr-ref\" href=\"?t=nave:" + esc(e[0]) + "\">" + highlight(e[1], mt).html + "</a> <span class=\"sr-meta\">" + esc(fmt(S.refs, e[2])) + "</span>" +
            (e[3] ? "<div class=\"sr-text\">" + excerpt(e[3], mt, 200) + "</div>" : "");
        });
        if (x.run === "sermons") return renderDocs("sermons", s, res, mt, token, function (e) {
          return "<a class=\"sr-ref\" href=\"" + esc(e[5]) + "\"" + (/^https?:/.test(e[5]) ? " target=\"_blank\" rel=\"noopener\"" : "") + ">" + highlight(e[0], mt).html + "</a>" +
            "<div class=\"sr-meta\">" + esc(e[6]) + " · <a href=\"./#/" + esc(e[2]) + "/" + e[3] + "/" + e[4] + "\">" + esc(e[1]) + "</a></div>";
        });
        if (x.run === "lessons") return renderDocs("lessons", s, res, mt, token, function (e) {
          return "<a class=\"sr-ref\" href=\"" + esc(e[4]) + "\">" + highlight(e[0], mt).html + "</a>" +
            "<div class=\"sr-meta\">" + esc([e[1], e[2], day(e[3])].filter(Boolean).join(" · ")) + "</div><div class=\"sr-text\" hidden></div>";
        }, 6, function (li, e) { lessonExcerpt(li, e, mt); });
      }).catch(function (e) { errs.push(e.message); });
    })).then(function () {
      if (token !== cur) return;
      var ms = Math.round(performance.now() - t0);
      root.RHWSearchLast = { ms: ms, bytes: bytes - b0, found: found };
      if (!found) out.innerHTML = "<p class=\"sr-empty\">" + esc(allStop ? S.allStop : fmt(S.none, "“" + q + "”")) + "</p>";
      if (errs.length) out.insertAdjacentHTML("afterbegin", "<p class=\"sr-empty\">" + esc(fmt(S.error, errs[0])) + "</p>");
      statEl.textContent = fmt(S.stats, found.toLocaleString(), ms, kb(bytes - b0));
    });
  }

  /* ---------- the dictionary and topic viewers (?d=easton:<slug>, ?t=nave:<slug>) ---------- */
  function linkRefs(frag, src) {
    frag.content.querySelectorAll("a.ref[data-r]").forEach(function (a) { var h = parseRef(a.getAttribute("data-r")); if (h) a.setAttribute("href", h); });
    frag.content.querySelectorAll("a.dict[data-d], a[data-d]").forEach(function (a) { a.setAttribute("href", "?d=" + (a.getAttribute("data-src") || src || "easton") + ":" + encodeURIComponent(a.getAttribute("data-d"))); });
  }
  function viewer(kind, slug, src) {
    var main = $("sr-view"), back = "<p class=\"crumbs\"><a href=\"search.html\" onclick=\"if(history.length>1&&document.referrer.indexOf('search.html')>=0){history.back();return false}\">" + esc(S.backToSearch) + "</a></p>";
    $("sr-search").hidden = true; main.hidden = false; main.innerHTML = back + "<p class=\"loading\">…</p>";
    var letter = slug.charAt(0).toLowerCase();
    var file = src ? "data/dict/" + src + "/" + Math.floor(+slug / 100) + ".json" : kind === "d" ? "data/dict/easton/" + letter + ".json" : "data/topics/nave/" + letter + ".json";
    var trFile = kind === "t" && M.langs[UI] && (M.langs[UI].sec || []).indexOf("nave") >= 0 ? getJSON("data/topics/nave/" + UI + "/" + letter + ".json").catch(function () { return null; }) : Promise.resolve(null);
    Promise.all([getJSON(file), trFile]).then(function (two) {
      var all = two[0], tr = two[1], e = all[slug];
      if (!e) { main.innerHTML = back + "<p>" + esc(S.notFound) + "</p>"; return; }
      document.title = e.h + " — " + ((PG.d && PG.d.nav.brand) || "Reading His Word");
      var html = back + "<h1>" + esc(e.h) + "</h1>";
      if (kind === "d") {
        var t = clean(e.html); linkRefs(t, src);
        var d = document.createElement("div"); d.appendChild(t.content);
        html += "<div class=\"dict-body\">" + d.innerHTML + "</div>" + (/^d-/.test(src || "") ? "" : "<p class=\"note\">" + esc(src === "nik" ? "Библейская энциклопедия архим. Никифора (1891–1892) · Общественное достояние" : S.dictCredit) + "</p>");
      } else {
        var tl = tr && tr[slug];
        if (tl) { html = back + "<h1>" + esc(tl.h || e.h) + "</h1><p class=\"note\" lang=\"en\">" + esc(e.h) + "</p>"; document.title = (tl.h || e.h) + " — " + ((PG.d && PG.d.nav.brand) || "Reading His Word"); }
        html += "<div class=\"sr-topic\">" + (e.items || []).map(function (it, i) {
          if (tl && tl.l && tl.l[i]) it = [tl.l[i], it[1], it[2]];
          var refs = (it[1] || []).map(function (r) { var h = parseRef(r); return h ? "<a href=\"" + h + "\">" + esc(refText(r)) + "</a>" : esc(r); }).join("; ");
          return "<div class=\"topic-item" + (it[2] ? " sub" : "") + "\">" + esc(it[0]) + (refs ? " " + refs : "") + "</div>";
        }).join("") + "</div>";
        if (e.see && e.see.length) html += "<p class=\"sr-see\">" + esc(S.seeAlso) + " " + e.see.map(function (x) { return "<a href=\"?t=nave:" + esc(x) + "\">" + esc(x.replace(/-/g, " ")) + "</a>"; }).join(", ") + "</p>";
        html += "<p class=\"note\">" + esc(S.topicCredit) + "</p>";
      }
      main.innerHTML = html;
    }).catch(function (e) { main.innerHTML = back + "<p>" + esc(fmt(S.error, e.message)) + "</p>"; });
  }

  /* ---------- start ---------- */
  function start() {
    out = $("sr-results"); statEl = $("sr-stat");
    var qs = new URLSearchParams(location.search);
    Promise.all([getJSON(BASE + "manifest.json"), PG.ready]).then(function (r) {
      var m = r[0]; if (PG.d && PG.d.search) Object.keys(PG.d.search).forEach(function (k) { if (typeof S[k] === "string") S[k] = PG.d.search[k]; });
      if (PG.d) document.title = S.title + " — " + PG.d.nav.brand;
      M = m; M.books.forEach(function (b) { BK[b[0]] = b; });
      var dv = qs.get("d"), tv = qs.get("t");
      var nd = /^(nik|d-[a-z-]+):(\d+)$/.exec(dv || "");
      if (nd) return viewer("d", nd[2], nd[1]);
      if (dv && /^easton:/.test(dv)) return viewer("d", dv.slice(7));
      if (tv && /^nave:/.test(tv)) return viewer("t", tv.slice(5));
      // the form
      $("sr-js").hidden = false; $("sr-nojs").hidden = true;
      $("sr-lead").textContent = S.lead; $("sr-tips").textContent = S.tips;
      var inp = $("sr-q"); inp.placeholder = S.placeholder; $("sr-go").textContent = S.go; $("sr-lang-l").textContent = S.alsoBible;
      var sel = $("sr-lang"); sel.innerHTML = "<option value=\"\">" + esc(S.englishOnly) + "</option>" +
        Object.keys(M.langs).map(function (l) { return "<option value=\"" + l + "\">" + esc(langName(l) + " (" + M.trs[M.langs[l].tr].name + ")") + "</option>"; }).join("");
      var saved = qs.get("lang") || UI; if (saved === "pt-PT") saved = "pt";
      if (saved && M.langs[saved]) sel.value = saved;
      var q = qs.get("q") || "";
      inp.value = q;
      $("sr-form").addEventListener("submit", function (ev) {
        ev.preventDefault();
        var v = inp.value.trim(), p = new URLSearchParams();
        if (v) p.set("q", v); if (sel.value) p.set("lang", sel.value);
        history.pushState(null, "", "?" + p.toString());
        search(v);
      });
      window.addEventListener("popstate", function () { var p = new URLSearchParams(location.search); inp.value = p.get("q") || ""; if (inp.value) search(inp.value); else out.innerHTML = ""; });
      out.addEventListener("click", function (ev) {
        var a = ev.target.closest && ev.target.closest("a[data-comm]");
        if (a) { sstore("comm", a.getAttribute("data-comm")); sstore("commOn", true); }
      });
      if (q) search(q); else inp.focus();
    }).catch(function (e) { statEl.textContent = fmt(S.error, e.message); });
  }
  root.RHWSearch = { search: search, parseQuery: parseQuery, S: S };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})(typeof window !== "undefined" ? window : globalThis);
