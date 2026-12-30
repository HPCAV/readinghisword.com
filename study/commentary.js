/* Reading His Word — one commentator's notes on a chapter, on their own (no Bible text).
   URL: commentary.html#<commentator>/<book-slug>/<chapter>   e.g. commentary.html#henry/john/3
   Public domain (CC0). */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function clean(html) {
    var t = document.createElement("template");
    t.innerHTML = String(html || "");
    t.content.querySelectorAll("script,style,iframe,object,embed,form,link,meta").forEach(function (n) { n.remove(); });
    t.content.querySelectorAll("*").forEach(function (el) {
      Array.prototype.slice.call(el.attributes).forEach(function (a) {
        var n = a.name.toLowerCase();
        if (n.indexOf("on") === 0 || ((n === "href" || n === "src") && /^\s*javascript:/i.test(a.value))) el.removeAttribute(a.name);
      });
    });
    return t.innerHTML;
  }
  // The reader's language (pages.js): our own words, book names, and Matthew Henry where that chapter has been translated
  var PG = window.RHWPages || { lang: "en", d: null, prefix: "", ready: Promise.resolve(null), t: function (g, k, en) { var a = arguments; return en.replace(/\{(\d)\}/g, function (m, i) { return a[+i + 3]; }); }, book: function (id, n) { return n; } };
  PG.keepTitle = 1;
  function T(key, en, a, b) { return PG.t("comm", key, en, a, b); }
  function bname(b) { return PG.book(b.id, b.name); }
  var showEn = false; try { showEn = localStorage.getItem("rhw.mhEn") === "true"; } catch (e) { /* private mode */ }
  function mhLang() {   // the folder under data/mh/ for this reader, or ""
    if (PG.lang === "en") return Promise.resolve("");
    return getJSON("data/mh/index.json").then(function (ix) { return ix[PG.lang] ? PG.lang : PG.lang === "pt-PT" && ix.pt ? "pt" : ""; }).catch(function () { return ""; });
  }
  function henry(r) {   // this chapter's translated sections, or null
    if (r.cid !== "henry") return Promise.resolve(null);
    return mhLang().then(function (l) {
      if (!l) return null;
      return getJSON("data/mh/index.json").then(function (ix) { return ((ix[l] || {})[r.slug] || []).indexOf(r.c) >= 0 ? getJSON("data/mh/" + l + "/" + r.slug + "/" + r.c + ".json") : null; });
    }).catch(function () { return null; });
  }
  function put(en, ps) {   // the translated paragraphs in place of the English ones, in order (as in app.js, trcHtml)
    if (!ps || !ps.length) return null;
    var t = document.createElement("template"); t.innerHTML = en;
    var p = Array.prototype.filter.call(t.content.querySelectorAll("p"), function (e) { return e.innerHTML.replace(/\s+/g, " ").trim(); });
    if (!p.length) return ps.length === 1 ? ps[0] : null;
    if (p.length !== ps.length) return null;
    p.forEach(function (e, i) { e.innerHTML = ps[i]; });
    return t.innerHTML;
  }
  var meta = null, cache = {};
  function getJSON(u) { if (!cache[u]) cache[u] = fetch(u).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); return cache[u]; }
  function parse() {
    var m = /^#\/?([a-z]+)\/([a-z0-9-]+)\/(\d+)/.exec(location.hash) || [];
    return { cid: m[1] || "henry", slug: m[2] || "john", c: +(m[3] || 1) };
  }
  function books() { return (meta && meta.books) || []; }
  function bookBySlug(s) { return books().filter(function (b) { return b.slug === s; })[0]; }
  function step(r, d) {
    var bs = books(), i = bs.findIndex(function (b) { return b.slug === r.slug; }), b = bs[i];
    var info = meta.commentaries.filter(function (x) { return x.id === r.cid; })[0] || {};
    var ok = function (bk) { return !info.scope || info.scope === bk.t; };
    var c = r.c + d;
    if (b && c >= 1 && c <= b.chapters) return { slug: b.slug, c: c };
    for (var j = i + d; j >= 0 && j < bs.length; j += d) if (ok(bs[j])) return { slug: bs[j].slug, c: d > 0 ? 1 : bs[j].chapters };
    return null;
  }
  function render() {
    var r = parse(), b = bookBySlug(r.slug);
    var info = (meta.commentaries || []).filter(function (x) { return x.id === r.cid; })[0];
    if (!b || !info) { $("caBody").innerHTML = '<p class="note">' + esc(T("nf", "That commentary or chapter was not found.")) + "</p>"; return; }
    var wn = (PG.d && PG.d.who && PG.d.who[info.id]) || "";
    if (wn) info = { id: info.id, name: wn, author: wn, bio: info.bio, license: info.license };
    var name = bname(b) + " " + r.c, ttl = T("title", "{0} on {1}", info.name, name);
    document.title = ttl + " — " + ((PG.d && PG.d.nav.brand) || "Reading His Word");
    $("caTitle").textContent = ttl;
    $("caCrumbs").innerHTML = '<a href="./">' + esc(T("crumb", "Bible study")) + '</a> › <a href="' + esc(bio(info)) + '">' + esc(T("about", "About {0}", info.author || info.name)) + "</a>";
    $("caSub").textContent = /^public domain$/i.test(info.license || "") ? T("pd", "Public domain") : info.license || "";
    $("caText").href = "./?comm=" + encodeURIComponent(r.cid) + "#/" + b.slug + "/" + r.c;
    $("caText").textContent = T("read", "Read {0} with the text", name);
    [["caPrev", -1], ["caPrev2", -1], ["caNext", 1], ["caNext2", 1]].forEach(function (p) {
      var s = step(r, p[1]), a = $(p[0]);
      if (s) { a.href = "#" + r.cid + "/" + s.slug + "/" + s.c; a.hidden = false; a.textContent = (p[1] < 0 ? "‹ " : "") + bname(bookBySlug(s.slug)) + " " + s.c + (p[1] > 0 ? " ›" : ""); }
      else a.hidden = true;
    });
    $("caBody").innerHTML = '<p class="loading">' + esc(T("loading", "Loading…")) + "</p>";
    Promise.all([getJSON("data/" + b.slug + "/" + r.c + ".json"), henry(r)]).then(function (two) {
      var ch = two[0], mh = two[1], got = false, now = parse();
      if (now.cid !== r.cid || now.slug !== r.slug || now.c !== r.c) return;
      var pick = function (en, key) { var x = mh ? put(en, mh[key]) : null; if (x) got = true; return clean(x && !showEn ? x : en); };
      var parts = [];
      var pro = ch.prologue && ch.prologue[r.cid];
      if (pro) parts.push('<section class="ca-sec"><h2>' + esc(T("intro", "Introduction to {0}", bname(b))) + "</h2>" + pick(pro, "prologue") + "</section>");
      var it = ch.intro && ch.intro[r.cid];
      if (it) parts.push('<section class="ca-sec"><h2>' + esc(T("intro", "Introduction to {0}", name)) + "</h2>" + pick(it, "intro") + "</section>");
      (ch.verses || []).forEach(function (x) {
        if (!x.comm || !x.comm[r.cid]) return;
        var rg = ((x.commRange && x.commRange[r.cid]) || (r.c + ":" + x.v)).replace("-", "–");
        parts.push('<section class="ca-sec" id="v' + x.v + '"><h2><a href="./?comm=' + encodeURIComponent(r.cid) + "#/" + b.slug + "/" + r.c + "/" + x.v + '">' + esc(bname(b) + " " + rg) + "</a></h2>" + pick(x.comm[r.cid], (x.commRange && x.commRange[r.cid]) || (r.c + ":" + x.v)) + "</section>");
      });
      $("caBody").innerHTML = parts.length ? parts.join("") : '<p class="note">' + esc(T("none", "{0} has no commentary on {1}.", info.name, name)) + "</p>";
      var own = got && !showEn;
      $("caBody").lang = own ? (PG.d && PG.d.tag) || PG.lang : r.cid === "rieger" ? "de" : r.cid === "kant" ? "nl" : "en"; $("caBody").dir = own ? PG.dir : "ltr";
      if (got) {
        $("caBody").insertAdjacentHTML("afterbegin", '<p class="note no-print"><button type="button" class="linkish" id="caSwap">' + esc(showEn ? T("showTr", "Show the translation") : T("showEn", "Show the English")) + "</button></p>");
        $("caSwap").addEventListener("click", function () { showEn = !showEn; try { localStorage.setItem("rhw.mhEn", String(showEn)); } catch (e) { /* private mode */ } render(); });
      }
      ownRefs = own;
      linkRefs(r.cid);
      window.scrollTo(0, 0);
    }, function () { $("caBody").innerHTML = '<p class="note">' + esc(T("err", "This chapter could not be loaded.")) + "</p>"; });
  }
  /* Scripture references in the commentary, linked, with the verses in a pop-up (refpop.js): every English commentary. */
  var NOLINK = { rieger: 1, kant: 1 }, scans = {}, ownRefs = false;
  // the commentator's bio in the reader's language, where there is one
  function bio(info) {
    var u = info.bio || "commentators/";
    return PG.prefix && /^commentators\//.test(u) ? u.replace("commentators/", "commentators" + PG.prefix + "/") : u;
  }
  function linkRefs(cid) {
    if (NOLINK[cid] || !window.RHWPop) return;
    var bk = (bookBySlug(parse().slug) || {}).id, key = cid + " " + bk;   // "Jud" depends on the commentator and the book (refpop.js)
    if (ownRefs) key = "own";
    var L = PG.d, scan = scans[key] || (scans[key] = ownRefs ? window.RHWPop.scanner({ names: window.RHWPop.names(PG.lang, L.books, L.psalm), lang: PG.lang, sep: L.sep, cjk: /^zh/.test(PG.lang) }) : window.RHWPop.commScanner(cid, bk));
    var byId = {}; books().forEach(function (b) { byId[b.id] = b; });
    try {
      window.RHWPop.linkify($("caBody"), scan, function (h) {
        var a = document.createElement("a"), g = window.RHWPop.parse(h.r), b = g && byId[g.id];
        a.className = "ref xref"; a.setAttribute("data-r", h.r);
        if (b) a.href = "./#/" + b.slug + "/" + g.c1 + "/" + (g.v1 || 1);
        return a;
      });
      window.RHWPop.commFix($("caBody"));
    } catch (e) { /* the text stays plain */ }
  }
  $("caPrint").addEventListener("click", function () { window.print(); });
  Promise.all([getJSON("data/meta.json"), PG.ready]).then(function (r) {
    meta = r[0];
  if (window.RHWPop) window.RHWPop.init({
      sel: "a.ref[data-r], a.xref[data-r]", base: "", bible: function () { var b = PG.d && PG.d.bible; return b && b.length ? { dir: b[0].dir, label: b[0].label, next: b.slice(1) } : { dir: "kjv", label: "KJV" }; },
      label: function (g) {
        var b = books().filter(function (x) { return x.id === g.id; })[0], n = b ? bname(b) : g.id, a = g.c1 + (g.v1 ? ":" + g.v1 : "");
        if (g.c2 === g.c1 && g.v2 === g.v1) return n + " " + a;
        return n + " " + a + "–" + (g.c2 !== g.c1 ? g.c2 + (g.v2 ? ":" + g.v2 : "") : g.v2);
      },
      text: { open: T("open", "Open in Study Tools"), more: "…", err: T("err", "The verses couldn’t be loaded just now.") }
    });
    window.addEventListener("hashchange", render); render();
  });
})();
