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
    if (!b || !info) { $("caBody").innerHTML = '<p class="note">That commentary or chapter was not found.</p>'; return; }
    var name = b.name + " " + r.c;
    document.title = info.name + " on " + name + " — Reading His Word";
    $("caTitle").textContent = info.name + " on " + name;
    $("caCrumbs").innerHTML = '<a href="./">Bible study</a> › <a href="' + esc(info.bio || "commentators/") + '">About ' + esc(info.author || info.name) + "</a>";
    $("caSub").textContent = info.license || "";
    $("caText").href = "./?comm=" + encodeURIComponent(r.cid) + "#/" + b.slug + "/" + r.c;
    $("caText").textContent = "Read " + name + " with the text";
    [["caPrev", -1], ["caPrev2", -1], ["caNext", 1], ["caNext2", 1]].forEach(function (p) {
      var s = step(r, p[1]), a = $(p[0]);
      if (s) { a.href = "#" + r.cid + "/" + s.slug + "/" + s.c; a.hidden = false; a.textContent = (p[1] < 0 ? "‹ " : "") + bookBySlug(s.slug).name + " " + s.c + (p[1] > 0 ? " ›" : ""); }
      else a.hidden = true;
    });
    $("caBody").innerHTML = '<p class="loading">Loading…</p>';
    getJSON("data/" + b.slug + "/" + r.c + ".json").then(function (ch) {
      var parts = [];
      var pro = ch.prologue && ch.prologue[r.cid];
      if (pro) parts.push('<section class="ca-sec"><h2>Introduction to ' + esc(b.name) + "</h2>" + clean(pro) + "</section>");
      var it = ch.intro && ch.intro[r.cid];
      if (it) parts.push('<section class="ca-sec"><h2>Introduction to ' + esc(name) + "</h2>" + clean(it) + "</section>");
      (ch.verses || []).forEach(function (x) {
        if (!x.comm || !x.comm[r.cid]) return;
        var rg = ((x.commRange && x.commRange[r.cid]) || (r.c + ":" + x.v)).replace("-", "–");
        parts.push('<section class="ca-sec" id="v' + x.v + '"><h2><a href="./?comm=' + encodeURIComponent(r.cid) + "#/" + b.slug + "/" + r.c + "/" + x.v + '">' + esc(b.name + " " + rg) + "</a></h2>" + clean(x.comm[r.cid]) + "</section>");
      });
      $("caBody").innerHTML = parts.length ? parts.join("") : '<p class="note">' + esc(info.name) + " has no commentary on " + esc(name) + ".</p>";
      linkRefs(r.cid);
      window.scrollTo(0, 0);
    }, function () { $("caBody").innerHTML = '<p class="note">This chapter could not be loaded.</p>'; });
  }
  /* Scripture references in the commentary, linked, with the verses in a pop-up (refpop.js): every English commentary. */
  var NOLINK = { rieger: 1, kant: 1 }, scans = {};
  function linkRefs(cid) {
    if (NOLINK[cid] || !window.RHWPop) return;
    var bk = (bookBySlug(parse().slug) || {}).id, key = cid + " " + bk;   // "Jud" depends on the commentator and the book (refpop.js)
    var scan = scans[key] || (scans[key] = window.RHWPop.commScanner(cid, bk));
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
  if (window.RHWPop) window.RHWPop.init({
    sel: "a.ref[data-r], a.xref[data-r]", base: "", bible: function () { return { dir: "kjv", label: "KJV" }; },
    label: function (g) {
      var b = books().filter(function (x) { return x.id === g.id; })[0], n = b ? b.name : g.id, a = g.c1 + (g.v1 ? ":" + g.v1 : "");
      if (g.c2 === g.c1 && g.v2 === g.v1) return n + " " + a;
      return n + " " + a + "–" + (g.c2 !== g.c1 ? g.c2 + (g.v2 ? ":" + g.v2 : "") : g.v2);
    },
    text: { open: "Open in Study Tools", more: "…", err: "The verses couldn’t be loaded just now." }
  });
  $("caPrint").addEventListener("click", function () { window.print(); });
  getJSON("data/meta.json").then(function (m) { meta = m; window.addEventListener("hashchange", render); render(); });
})();
