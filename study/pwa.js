/* Reading His Word: the installable app layer. Public domain (CC0). No frameworks.
 *
 * The Bible study tool (app.js) owns the #/<book>/<chapter>/<verse> routes. This file adds:
 *   #/app/library, #/app/series/<slug>, #/app/lesson/<id>   Dick Clark's outlines, read in the app
 *   #/app/today      reading plan (local), today's lesson, progress
 *   #/app/notes      bookmarks, highlights and notes (device only), export and import
 *   #/app/saved      offline: save books, series and word studies; storage use
 *   #/app/search     lessons and verse references
 *   #/app/install    install help, reminders; #/app/more (phone menu), #/app/study, #/app/continue
 * plus the service worker registration, update prompt, install button, share and verse actions.
 *
 * Everything the reader creates is stored in this browser's localStorage under "rhw.app.*".
 * Licensed translations (NIV, NASB, ESV, CSB, NKJV, NLT, CEV, GNT) are never saved, not even in a note's verse snippet.
 */
(function () {
  "use strict";

  // The lessons are on the same site now (readinghisword.com/lessons/ next to /study/). Only an old
  // study.readinghisword.com page or a preview elsewhere reaches them across sites.
  var OUTLINE = /(^|\.)study\.readinghisword\.com$|claude/.test(location.hostname) || location.protocol === "file:" ? "https://readinghisword.com" : location.origin;
  // Where readers' notes lived before the move (see migrate.html on that subdomain).
  var OLD_ORIGIN = "https://study.readinghisword.com";
  var DATA_CACHE = "rhw-data-v1", LESSON_CACHE = "rhw-lessons-v1";
  var APP_BASE = location.origin + location.pathname;
  var COLORS = [["yellow", "Yellow"], ["green", "Green"], ["blue", "Blue"], ["rose", "Rose"]];
  var $ = function (id) { return document.getElementById(id); };

  /* ---------- storage ---------- */
  var db = {
    get: function (k, d) { try { var v = localStorage.getItem("rhw.app." + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) {
      try { localStorage.setItem("rhw.app." + k, JSON.stringify(v)); return true; }
      catch (e) { toast("Couldn’t save on this device (storage is full or blocked)."); return false; }
    }
  };
  function marks() { return db.get("marks", {}); }
  function readMap() { return db.get("read", {}); }
  function savedMap() { return db.get("saved", { books: {}, series: {}, words: null }); }

  /* ---------- helpers ---------- */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function today() { var d = new Date(); return ymd(d); }
  function ymd(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function parseYmd(s) { var p = String(s).split("-"); return new Date(+p[0], +p[1] - 1, +p[2], 12); }
  function addDays(s, n) { var d = parseYmd(s); d.setDate(d.getDate() + n); return ymd(d); }
  function daysBetween(a, b) { return Math.round((parseYmd(b) - parseYmd(a)) / 864e5); }
  function fmtDate(s, short) {
    if (!s) return "";
    return parseYmd(s).toLocaleDateString("en-US", short ? { month: "short", day: "numeric", year: "numeric" } : { year: "numeric", month: "long", day: "numeric" });
  }
  function mb(bytes) { return bytes >= 1e9 ? (bytes / 1e9).toFixed(1) + " GB" : bytes >= 1e6 ? (bytes / 1e6).toFixed(bytes < 1e7 ? 1 : 0) + " MB" : Math.max(1, Math.round(bytes / 1e3)) + " KB"; }
  function plural(n, w) { return n + " " + w + (n === 1 ? "" : "s"); }
  function study() { return window.RHW_STUDY || null; }
  function clean(html) {
    var s = study(); if (s) return s.clean(html);
    var t = document.createElement("template"); t.innerHTML = html; t.content.querySelectorAll("script,style,iframe,object,embed,form").forEach(function (n) { n.remove(); });
    return t.innerHTML;
  }
  function fetchJSON(u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function isStandalone() { return (window.matchMedia && matchMedia("(display-mode: standalone)").matches) || navigator.standalone === true; }
  function isIOS() { return /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1); }

  /* ---------- toast ---------- */
  var toastTimer = null;
  function toast(msg, action, fn, ms) {
    var t = $("toast"); if (!t) return;
    t.innerHTML = '<span>' + esc(msg) + "</span>" + (action ? '<button type="button" class="btn small primary">' + esc(action) + "</button>" : "") +
      '<button type="button" class="toast-x" aria-label="Dismiss">✕</button>';
    t.hidden = false;
    var b = t.querySelector(".btn"); if (b) b.addEventListener("click", function () { t.hidden = true; fn(); });
    t.querySelector(".toast-x").addEventListener("click", function () { t.hidden = true; });
    clearTimeout(toastTimer);
    if (ms !== 0) toastTimer = setTimeout(function () { t.hidden = true; }, ms || 4500);
  }

  /* ---------- share ---------- */
  function share(title, text, url) {
    if (navigator.share) {
      navigator.share({ title: title, text: text, url: url }).catch(function (e) { if (e && e.name !== "AbortError") copy(url); });
    } else copy(url);
  }
  function copy(text) {
    var done = function () { toast("Link copied"); };
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(done, function () { manualCopy(text); }); }
    else manualCopy(text);
  }
  function manualCopy(text) {
    var ta = document.createElement("textarea"); ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    var ok = false; try { ok = document.execCommand("copy"); } catch (e) { /* ignore */ }
    ta.remove();
    if (ok) toast("Link copied"); else window.prompt("Copy this link:", text);
  }

  /* ---------- the lesson library (readinghisword.com/search.json, series.json) ---------- */
  var libP = null;
  function library() {
    if (!libP) {
      libP = Promise.all([fetchJSON(OUTLINE + "/search.json"), fetchJSON(OUTLINE + "/series.json").catch(function () { return null; })])
        .then(function (r) { return buildLibrary(r[0] || [], r[1]); });
      libP.catch(function () { libP = null; });
    }
    return libP;
  }
  function buildLibrary(list, seriesInfo) {
    var bySlug = {}, order = [], byId = {}, byUrl = {};
    list.forEach(function (l) {
      if (!bySlug[l.ss]) { bySlug[l.ss] = { slug: l.ss, title: l.s, lessons: [] }; order.push(bySlug[l.ss]); }
      bySlug[l.ss].lessons.push(l); byId[l.id] = l; byUrl[l.u] = l;
    });
    order.forEach(function (s) {
      s.lessons.sort(function (a, b) { return (a.d || "9") < (b.d || "9") ? -1 : (a.d || "9") > (b.d || "9") ? 1 : 0; });
      s.lessons.forEach(function (l, i) { l.series = s; l.i = i; });
    });
    var series = order;
    if (seriesInfo && seriesInfo.length) {
      series = [];
      seriesInfo.forEach(function (x) {
        var s = bySlug[x.slug]; if (!s) return;
        s.order = x.order; s.current = !!x.current; s.title = x.title || s.title; series.push(s);
      });
      order.forEach(function (s) { if (series.indexOf(s) < 0) series.push(s); });
    } else {
      var newest = list.filter(function (l) { return l.d && l.ss !== "other-lessons"; }).sort(function (a, b) { return a.d < b.d ? 1 : -1; })[0];
      series.forEach(function (s, i) { s.order = s.slug === "other-lessons" ? 999 : i + 1; s.current = !!newest && newest.ss === s.slug; });
    }
    return { lessons: list, series: series, bySlug: bySlug, byId: byId, byUrl: byUrl };
  }
  function lessonTitle(l) { return l.p + (l.h ? " — " + l.h : ""); }
  function rangesOf(l) {
    if (!l.ranges) { var s = study(); l.ranges = s && s.meta() ? s.parsePassage(l.p) : []; }
    return l.ranges;
  }
  function studyHashFor(l) {
    var r = rangesOf(l)[0]; if (!r) return "";
    return "#/" + r.b + "/" + r.c1 + "/" + (r.v1 || 1);
  }

  /* ---------- routing ---------- */
  function appRoute() {
    var m = /^#\/?app(?:\/([a-z-]+))?(?:\/([^?]*))?(?:\?(.*))?$/.exec(location.hash || "");
    if (!m) return null;
    var q = {};
    (m[3] || "").split("&").forEach(function (kv) { if (!kv) return; var p = kv.split("="); q[decodeURIComponent(p[0])] = decodeURIComponent((p[1] || "").replace(/\+/g, " ")); });
    return { view: m[1] || "library", arg: m[2] ? decodeURIComponent(m[2]) : "", q: q };
  }
  var studyScroll = 0, lastStudyHash = "", wasApp = false;
  function lastStudy() {
    var ls = db.get("lastStudy", null);
    if (!ls) {   // the live site's interim key, so readers don't lose their place when this version arrives
      try { var h = localStorage.getItem("rhw.lastHash"); if (h && /^#\/[a-z0-9-]+/.test(h)) ls = { hash: h, label: "", ts: 0 }; } catch (e) { /* ignore */ }
    }
    return ls;
  }
  function saveStudy(hash, label, scroll) {
    var ls = db.get("lastStudy", null) || {};
    var same = ls.hash === hash;
    db.set("lastStudy", { hash: hash, label: label || ls.label || "", ts: Date.now(), scroll: scroll != null ? scroll : (same ? ls.scroll || 0 : 0) });
    try { localStorage.setItem("rhw.lastHash", hash); } catch (e) { /* ignore */ }
  }
  function setTab(tab) {
    document.querySelectorAll(".appnav a[data-tab], .tabbar a[data-tab]").forEach(function (a) {
      var on = a.dataset.tab === tab || (tab === "more" && a.dataset.tab === "more");
      a.classList.toggle("active", on);
      if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
  }
  var TAB_OF = { library: "library", series: "library", lesson: "library", today: "today", plan: "today", notes: "notes",
    saved: "saved", search: "search", install: "install", more: "more" };
  function route() {
    var r = appRoute();
    if (!r) {
      // Study view (app.js renders it).
      document.body.classList.remove("app-mode");
      $("appView").hidden = true;
      setTab("study");
      if (wasApp && location.hash === lastStudyHash) { var y = studyScroll; requestAnimationFrame(function () { window.scrollTo(0, y); }); }
      wasApp = false;
      return;
    }
    if (r.view === "study") { var ls = lastStudy(); location.replace(ls && ls.hash ? ls.hash : "#/john/1"); return; }
    if (r.view === "continue") { location.replace(continueHash()); return; }
    if (!wasApp && document.body.classList.contains("app-mode") === false) { studyScroll = window.scrollY; lastStudyHash = (lastStudy() || {}).hash || ""; }
    wasApp = true;
    document.body.classList.add("app-mode");
    document.body.classList.remove("sheet-open");
    $("appView").hidden = false;
    setTab(TAB_OF[r.view] || "");
    var fn = VIEWS[r.view] || VIEWS.library;
    var box = $("appView");
    window.scrollTo(0, 0);
    fn(box, r);
  }
  function continueHash() {
    var ls = lastStudy(), ll = db.get("lastLesson", null);
    if (ll && (!ls || ll.ts > ls.ts)) return "#/app/lesson/" + encodeURIComponent(ll.id);
    return ls && ls.hash ? ls.hash : "#/john/1";
  }
  function focusHead(box) {
    var h = box.querySelector("h1"); if (!h) return;
    h.setAttribute("tabindex", "-1");
    if (routeCount++ > 0) { try { h.focus({ preventScroll: true }); } catch (e) { /* ignore */ } }
  }
  var routeCount = 0;
  function setTitle(t) { document.title = (t ? t + " — " : "") + "Reading His Word"; }
  function head(title, sub, crumbs) {
    return (crumbs ? '<p class="crumbs">' + crumbs + "</p>" : "") + '<h1 class="app-h1">' + esc(title) + "</h1>" + (sub ? '<p class="app-sub">' + sub + "</p>" : "");
  }
  function loading(box, what) { box.innerHTML = '<p class="loading">Loading ' + esc(what) + "…</p>"; }
  function libError(box) {
    box.innerHTML = head("Library") + '<div class="card"><p>The lesson library couldn’t be loaded' + (navigator.onLine ? "" : " because you’re offline") +
      '. Lessons you’ve saved for offline will show here once the list has been loaded once.</p><p><button type="button" class="btn" id="retry">Try again</button></p></div>';
    $("retry").addEventListener("click", route);
  }

  /* ---------- views ---------- */
  var VIEWS = {};

  /* Library: the Sunday School lessons are real pages on this site now (/lessons/), so the tab goes there.
     (The old in-app list below is kept but no longer routed.) */
  VIEWS.library = function () { location.href = OUTLINE + "/lessons/"; };
  VIEWS.libraryInApp = function (box) {
    setTitle("Library"); loading(box, "the library");
    library().then(function (lib) {
      var rd = readMap(), sv = savedMap().series || {};
      var html = head("Sunday School outlines", "Dick Clark’s verse-by-verse lesson outlines from Southview Baptist Church. Free and in the public domain.");
      html += '<form class="app-search" role="search" action="#/app/search"><label class="sr-only" for="libQ">Search lessons</label>' +
        '<input type="search" id="libQ" placeholder="Search lessons or go to a verse (e.g. John 3:16)" autocomplete="off"><button class="btn primary" type="submit">Search</button></form>';
      html += '<div class="app-cards">' + continueCard(lib) + planCard(lib) + "</div>";
      var numbered = lib.series.filter(function (s) { return s.order < 900; }), extras = lib.series.filter(function (s) { return !(s.order < 900); });
      html += '<h2 class="app-h2">Series</h2><div class="series-grid">' + numbered.map(function (s) {
        var n = s.lessons.length, r = s.lessons.filter(function (l) { return rd[l.id]; }).length;
        return '<a class="card series-tile" href="#/app/series/' + esc(s.slug) + '">' +
          '<span class="num">' + esc(s.order) + "</span>" + (s.current ? '<span class="badge">Current</span>' : "") +
          "<h3>" + esc(s.title) + '</h3><span class="meta">' + plural(n, "lesson") + (sv[s.slug] ? ' · <span class="saved-dot">Saved offline</span>' : "") + "</span>" +
          (r ? '<span class="progress" aria-label="' + r + " of " + n + ' read"><i style="width:' + Math.round(r / n * 100) + '%"></i></span>' : "") + "</a>";
      }).join("") + "</div>";
      html += extras.map(function (s) {
        return '<a class="card series-strip" href="#/app/series/' + esc(s.slug) + '"><strong>' + esc(s.title) + '</strong><span class="meta">' + plural(s.lessons.length, "lesson") + " →</span></a>";
      }).join("");
      html += '<p class="app-foot"><a href="' + OUTLINE + '/">Open the library on ReadingHisWord.com</a> · <a href="' + OUTLINE + '/subscribe/">Get the outlines by email</a></p>';
      box.innerHTML = html;
      box.querySelector(".app-search").addEventListener("submit", function (e) {
        e.preventDefault(); location.hash = "#/app/search?q=" + encodeURIComponent($("libQ").value.trim());
      });
      focusHead(box);
    }, function () { libError(box); });
  };
  function continueCard(lib) {
    var ls = lastStudy(), ll = db.get("lastLesson", null), out = "";
    var l = ll && lib.byId[ll.id];
    if (l) out += '<a class="card mini-card" href="#/app/lesson/' + esc(l.id) + '"><span class="eyebrow">Continue the outline</span><strong>' + esc(l.p) + "</strong><span>" + esc(l.h || l.s) + "</span></a>";
    if (ls && ls.hash) out += '<a class="card mini-card" href="' + esc(ls.hash) + '"><span class="eyebrow">Continue studying</span><strong>' + esc(ls.label) + "</strong><span>Parallel text, interlinear and commentary</span></a>";
    return out;
  }
  function planCard(lib) {
    var plan = db.get("plan", null);
    if (!plan || !lib.bySlug[plan.series]) {
      return '<a class="card mini-card plan-cta" href="#/app/today"><span class="eyebrow">Reading plan</span><strong>Start a reading plan</strong><span>Pick a series and a pace; track what you’ve read.</span></a>';
    }
    var st = planStatus(lib, plan);
    var t = st.todayLesson;
    return '<a class="card mini-card" href="#/app/today"><span class="eyebrow">Today’s lesson</span><strong>' +
      esc(t ? t.p : st.complete ? "Plan complete" : "You’re caught up") + "</strong><span>" + esc(lib.bySlug[plan.series].title) + " · " + st.read + " of " + st.total + " read</span></a>";
  }

  /* Series */
  VIEWS.series = function (box, r) {
    loading(box, "the series");
    library().then(function (lib) {
      var s = lib.bySlug[r.arg];
      if (!s) { box.innerHTML = head("Series not found", "", '<a href="' + OUTLINE + '/lessons/">Lessons</a>'); return; }
      setTitle(s.title);
      var rd = readMap(), mk = marks(), sv = savedMap().series || {};
      var n = s.lessons.length, done = s.lessons.filter(function (l) { return rd[l.id]; }).length;
      var html = head(s.title, plural(n, "lesson") + (done ? " · " + done + " read" : "") + (s.current ? " · still being written" : ""),
        '<a href="' + OUTLINE + '/lessons/">Lessons</a>' + (s.order < 900 ? " › Series " + esc(s.order) : ""));
      html += '<div class="action-row">' +
        '<a class="btn primary" href="#/app/today?series=' + esc(s.slug) + '">Start a reading plan</a>' +
        '<button type="button" class="btn" id="saveSeries" aria-pressed="' + (sv[s.slug] ? "true" : "false") + '">' + (sv[s.slug] ? "✓ Saved for offline" : "Save series for offline") + "</button>" +
        '<button type="button" class="btn" id="shareSeries">Share</button>' +
        '<a class="btn" href="' + OUTLINE + "/subscribe/?start=" + esc(s.lessons[0] && s.lessons[0].id) + '">By email</a></div>';
      html += '<p class="save-progress" id="saveProg" hidden></p>';
      html += '<ul class="card lesson-rows">' + s.lessons.map(function (l) {
        var nm = Object.keys(mk).filter(function (k) { return k.indexOf("o:" + l.id + ":") === 0 || k === "l:" + l.id; }).length;
        return '<li class="' + (rd[l.id] ? "is-read" : "") + '"><label class="readbox" title="Mark as read"><input type="checkbox" data-read="' + esc(l.id) + '"' + (rd[l.id] ? " checked" : "") +
          '><span class="sr-only">Read: ' + esc(l.p) + "</span></label>" +
          '<a href="#/app/lesson/' + esc(l.id) + '"><span class="date">' + esc(fmtDate(l.d, true)) + "</span><strong>" + esc(l.p) + "</strong>" +
          (l.h ? " <span>— " + esc(l.h) + "</span>" : "") + (nm ? ' <span class="has-notes" title="Your notes">✎ ' + nm + "</span>" : "") + "</a></li>";
      }).join("") + "</ul>";
      box.innerHTML = html;
      box.querySelectorAll("[data-read]").forEach(function (cb) {
        cb.addEventListener("change", function () { setRead(cb.dataset.read, cb.checked); cb.closest("li").classList.toggle("is-read", cb.checked); });
      });
      $("saveSeries").addEventListener("click", function () {
        if (savedMap().series[s.slug]) { removeSeries(s).then(function () { route(); }); return; }
        saveSeries(s, $("saveProg")).then(function () { route(); });
      });
      $("shareSeries").addEventListener("click", function () { share(s.title, s.title + ": Sunday School outlines by Dick Clark", OUTLINE + "/series/" + s.slug + "/"); });
      focusHead(box);
    }, function () { libError(box); });
  };

  /* Lesson reader */
  VIEWS.lesson = function (box, r) {
    loading(box, "the lesson");
    library().then(function (lib) {
      var l = lib.byId[r.arg];
      if (!l) { box.innerHTML = head("Lesson not found", "", '<a href="' + OUTLINE + '/lessons/">Lessons</a>'); return; }
      setTitle(l.p);
      db.set("lastLesson", { id: l.id, ts: Date.now() });
      var s = l.series, prev = s.lessons[l.i - 1], next = s.lessons[l.i + 1];
      var isRead = !!readMap()[l.id], bm = !!(marks()["l:" + l.id] || {}).bm;
      var sh = studyHashFor(l);
      var html = '<div class="lesson-head">' + head(l.p, esc(l.h ? l.h + " · " : "") + esc(fmtDate(l.d)),
        '<a href="' + OUTLINE + '/lessons/">Lessons</a> › <a href="' + OUTLINE + '/series/' + esc(s.slug) + '/">' + esc(s.title) + "</a>") + "</div>";
      html += '<div class="action-row no-print">' +
        '<button type="button" class="btn" id="lBm" aria-pressed="' + bm + '">' + (bm ? "★ Bookmarked" : "☆ Bookmark") + "</button>" +
        (sh ? '<a class="btn" href="' + esc(sh) + '">Study ' + esc(l.p) + "</a>" : "") +
        '<button type="button" class="btn" id="lShare">Share</button>' +
        '<button type="button" class="btn" id="lPrint">Print</button></div>';
      html += '<article class="card outline app-outline" id="lessonBody"><p class="loading">Loading the outline…</p></article>';
      html += '<div class="lesson-end no-print">' +
        '<button type="button" class="btn ' + (isRead ? "" : "primary") + '" id="lRead" aria-pressed="' + isRead + '">' + (isRead ? "✓ Read" : "Mark as read") + "</button>" +
        '<nav class="pn" aria-label="In this series">' +
        (prev ? '<a href="#/app/lesson/' + esc(prev.id) + '"><small>← Previous</small>' + esc(prev.p) + "</a>" : "<span></span>") +
        (next ? '<a href="#/app/lesson/' + esc(next.id) + '"><small>Next →</small>' + esc(next.p) + "</a>" : "<span></span>") + "</nav>" +
        '<p class="app-foot"><a href="' + OUTLINE + esc(l.u) + '">Open the lesson page</a> · <a href="' + OUTLINE + "/subscribe/?start=" + esc(l.id) + '">Read the rest by email</a> · Public domain (CC0)</p></div>';
      box.innerHTML = html;
      $("lBm").addEventListener("click", function () {
        var on = toggleMark("l:" + l.id, { t: "lesson", lesson: l.id, label: lessonTitle(l), href: "#/app/lesson/" + l.id });
        this.setAttribute("aria-pressed", on); this.textContent = on ? "★ Bookmarked" : "☆ Bookmark";
      });
      $("lShare").addEventListener("click", function () { share(lessonTitle(l), lessonTitle(l) + " — a Sunday School outline by Dick Clark", OUTLINE + l.u); });
      $("lPrint").addEventListener("click", function () { window.print(); });
      $("lRead").addEventListener("click", function () {
        var on = !readMap()[l.id]; setRead(l.id, on);
        this.setAttribute("aria-pressed", on); this.textContent = on ? "✓ Read" : "Mark as read"; this.classList.toggle("primary", !on);
        if (on && next) toast("Marked as read.", "Next: " + next.p, function () { location.hash = "#/app/lesson/" + next.id; });
      });
      focusHead(box);
      fetch(OUTLINE + l.u).then(function (res) { if (!res.ok) throw new Error(res.status); return res.text(); }).then(function (txt) {
        if (appRoute() == null || appRoute().arg !== l.id) return;
        renderOutline($("lessonBody"), txt, l, lib);
      }).catch(function () {
        var b = $("lessonBody"); if (!b) return;
        b.innerHTML = '<p class="note">' + (navigator.onLine ? "This outline couldn’t be loaded right now." : "You’re offline, and this outline hasn’t been saved on this device. Save its series for offline next time you’re connected.") +
          ' <a href="' + OUTLINE + esc(l.u) + '">Open the lesson page</a></p>';
      });
    }, function () { libError(box); });
  };
  function ownText(li) {
    var t = "";
    li.childNodes.forEach(function (n) { if (!(n.nodeType === 1 && /^(OL|UL)$/.test(n.tagName))) t += n.textContent; });
    return t.replace(/\s+/g, " ").trim();
  }
  function renderOutline(box, html, l, lib) {
    var doc = new DOMParser().parseFromString(html, "text/html");
    var art = doc.querySelector("article.outline");
    if (!art) { box.innerHTML = '<p class="note">This outline couldn’t be read.</p>'; return; }
    art.querySelectorAll("a[href]").forEach(function (a) {
      var h = a.getAttribute("href");
      if (/^\/lessons\//.test(h) && lib.byUrl[h.replace(/[?#].*$/, "")]) a.setAttribute("href", "#/app/lesson/" + lib.byUrl[h.replace(/[?#].*$/, "")].id);
      else if (/^\//.test(h)) a.setAttribute("href", OUTLINE + h);
    });
    art.querySelectorAll("img[src]").forEach(function (im) { var s = im.getAttribute("src"); if (/^\//.test(s)) im.setAttribute("src", OUTLINE + s); im.setAttribute("loading", "lazy"); });
    var n = 0;
    var tag = function (el, snippet) { el.classList.add("sec"); el.setAttribute("data-sec", n); el.setAttribute("data-snip", snippet.slice(0, 90)); n++; };
    Array.prototype.forEach.call(art.children, function (el) {
      if (el.tagName === "P") { if (!el.classList.contains("center") && el.textContent.trim()) tag(el, el.textContent.replace(/\s+/g, " ").trim()); }
      else if (/^(OL|UL)$/.test(el.tagName)) Array.prototype.forEach.call(el.children, function (li) { if (li.tagName === "LI") tag(li, ownText(li)); });
    });
    box.innerHTML = clean(art.innerHTML);
    decorateOutline(box, l);
    box.addEventListener("click", function (e) {
      var b = e.target.closest(".sec-btn"); if (!b) return;
      var sec = b.closest(".sec"); openSectionDialog(sec, l, box);
    });
  }
  function secKey(l, sec) { return "o:" + l.id + ":" + sec.dataset.sec; }
  function decorateOutline(box, l) {
    var mk = marks();
    box.querySelectorAll(".sec").forEach(function (sec) {
      var k = secKey(l, sec), m = mk[k];
      // If the outline was edited and sections moved, find the note by its opening words.
      if (m && m.snip && m.snip.slice(0, 40) !== String(sec.dataset.snip).slice(0, 40)) m = null;
      if (!m) {
        Object.keys(mk).forEach(function (kk) { var x = mk[kk]; if (!m && x.t === "outline" && x.lesson === l.id && x.snip && x.snip.slice(0, 40) === String(sec.dataset.snip).slice(0, 40)) m = x; });
      }
      COLORS.forEach(function (c) { sec.classList.remove("mk-" + c[0]); });
      var old = sec.querySelector(":scope > .sec-note"); if (old) old.remove();
      var btn = sec.querySelector(":scope > .sec-btn");
      if (!btn) {
        btn = document.createElement("button"); btn.type = "button"; btn.className = "sec-btn no-print";
        sec.insertBefore(btn, sec.firstChild);
      }
      btn.setAttribute("aria-label", (m ? "Edit your note or highlight on: " : "Add a note or highlight to: ") + String(sec.dataset.snip).slice(0, 60));
      btn.textContent = m && (m.note || m.hl) ? "✎" : "+";
      btn.classList.toggle("has", !!m);
      if (m && m.hl) sec.classList.add("mk-" + m.hl);
      if (m && m.note) {
        var d = document.createElement("div"); d.className = "sec-note"; d.textContent = m.note;
        var sub = sec.querySelector(":scope > ol, :scope > ul"); sec.insertBefore(d, sub || null);
      }
    });
  }
  function openSectionDialog(sec, l, box) {
    var k = secKey(l, sec);
    openNote({
      key: k, title: "Note on " + l.p,
      quote: String(sec.dataset.snip),
      base: { t: "outline", lesson: l.id, sec: +sec.dataset.sec, snip: String(sec.dataset.snip), label: l.p + (l.h ? " — " + l.h : ""), href: "#/app/lesson/" + l.id },
      done: function () { decorateOutline(box, l); }
    });
  }
  function setRead(id, on) {
    var rd = readMap();
    if (on) rd[id] = today(); else delete rd[id];
    db.set("read", rd);
  }

  /* Reading plan */
  function planStatus(lib, plan) {
    var s = lib.bySlug[plan.series];
    var startI = 0; s.lessons.forEach(function (l, i) { if (l.id === plan.start) startI = i; });
    var list = s.lessons.slice(startI), rd = readMap();
    var step = plan.cadence === "weekly" ? 7 : 1;
    var elapsed = Math.max(0, daysBetween(plan.startDate, today()));
    var due = plan.cadence === "self" ? list.length : Math.min(list.length, Math.floor(elapsed / step) + 1);
    var read = list.filter(function (l) { return rd[l.id]; }).length;
    var firstUnread = null, firstUnreadI = -1;
    list.forEach(function (l, i) { if (!firstUnread && !rd[l.id]) { firstUnread = l; firstUnreadI = i; } });
    var todayLesson = firstUnread && firstUnreadI < due ? firstUnread : null;
    var behind = 0; for (var i = 0; i < due; i++) if (!rd[list[i].id]) behind++;
    behind = Math.max(0, behind - 1);
    var nextDate = firstUnread && !todayLesson ? addDays(plan.startDate, firstUnreadI * step) : "";
    return { series: s, list: list, total: list.length, read: read, due: due, todayLesson: todayLesson, behind: behind, step: step,
      complete: read === list.length && !s.current, caughtUp: read === list.length && s.current, nextLesson: firstUnread, nextDate: nextDate,
      dateFor: function (i) { return plan.cadence === "self" ? "" : addDays(plan.startDate, i * step); } };
  }
  // Bible reading plans as static pages (Dick, Dec 5, 2026)
  function biblePlansLink() {
    var t = window.RHWI18N && RHWI18N.t ? function (k, d) { var x = RHWI18N.t(k); return x && x !== k ? x : d; } : function (k, d) { return d; };
    return '<p class="app-foot"><a href="/study/plans/mcheyne.html">' + esc(t("planMcheyne", "M\u2019Cheyne\u2019s one-year Bible reading plan")) + "</a> \u00b7 " +
      '<a href="/study/harmony.html">' + esc(t("harmonyLabel", "Harmony of the Gospels").replace(/[:\uff1a]\s*$/, "")) + "</a></p>";
  }
  VIEWS.today = function (box, r) {
    setTitle("Reading plan"); loading(box, "your reading plan");
    library().then(function (lib) {
      var plan = db.get("plan", null);
      if (!plan || !lib.bySlug[plan.series] || r.q.series || r.q.change) { planSetup(box, lib, plan, r.q.series); return; }
      var st = planStatus(lib, plan), s = st.series;
      var cad = { daily: "One lesson a day", weekly: "One lesson a week", self: "At your own pace" }[plan.cadence];
      var html = head("Reading plan", esc(s.title) + " · " + esc(cad) + " · started " + esc(fmtDate(plan.startDate, true)));
      html += '<div class="card plan-progress"><div class="pp-top"><strong>' + st.read + " of " + st.total + " read</strong><span>" + Math.round(st.read / Math.max(1, st.total) * 100) + "%</span></div>" +
        '<span class="progress big" role="progressbar" aria-valuemin="0" aria-valuemax="' + st.total + '" aria-valuenow="' + st.read + '" aria-label="Plan progress"><i style="width:' + (st.read / Math.max(1, st.total) * 100) + '%"></i></span></div>';
      if (st.todayLesson) {
        var t = st.todayLesson;
        html += '<div class="card today-card"><span class="eyebrow">Today’s lesson</span><h2>' + esc(t.p) + "</h2>" + (t.h ? "<p>" + esc(t.h) + "</p>" : "") +
          (st.behind ? '<p class="note">You’re ' + plural(st.behind, "lesson") + " behind the schedule. No rush; pick up where you left off.</p>" : "") +
          '<div class="action-row"><a class="btn primary" href="#/app/lesson/' + esc(t.id) + '">Read the outline</a>' +
          (studyHashFor(t) ? '<a class="btn" href="' + esc(studyHashFor(t)) + '">Study the passage</a>' : "") +
          '<button type="button" class="btn" data-mark="' + esc(t.id) + '">Mark as read</button></div></div>';
      } else if (st.complete) {
        html += '<div class="card today-card done"><span class="eyebrow">Plan complete</span><h2>You finished ' + esc(s.title) + '!</h2><p>Choose your next series to keep reading.</p>' +
          '<div class="action-row"><a class="btn primary" href="#/app/today?change=1">Choose a new plan</a></div></div>';
      } else if (st.caughtUp) {
        html += '<div class="card today-card done"><span class="eyebrow">All caught up</span><h2>You’ve read every lesson so far.</h2><p>' + esc(s.title) +
          " is still being written. New outlines will appear here as they’re added.</p></div>";
      } else if (st.nextLesson) {
        html += '<div class="card today-card done"><span class="eyebrow">You’re on schedule</span><h2>Next: ' + esc(st.nextLesson.p) + "</h2><p>Due " + esc(fmtDate(st.nextDate)) +
          '.</p><div class="action-row"><a class="btn" href="#/app/lesson/' + esc(st.nextLesson.id) + '">Read ahead</a></div></div>';
      }
      html += '<details class="card plan-list"' + (st.total <= 20 ? " open" : "") + "><summary>All lessons in this plan</summary><ol>" + st.list.map(function (l, i) {
        var rd = readMap()[l.id];
        return '<li class="' + (rd ? "is-read" : "") + (st.todayLesson === l ? " is-today" : "") + '"><label class="readbox"><input type="checkbox" data-read="' + esc(l.id) + '"' + (rd ? " checked" : "") +
          '><span class="sr-only">Read</span></label><a href="#/app/lesson/' + esc(l.id) + '"><strong>' + esc(l.p) + "</strong>" + (l.h ? " — " + esc(l.h) : "") + "</a>" +
          (st.dateFor(i) ? '<span class="due">' + esc(fmtDate(st.dateFor(i), true)) + "</span>" : "") + "</li>";
      }).join("") + "</ol></details>";
      html += '<div class="card"><h2 class="app-h2">Reminders</h2>' + reminderHtml(plan) + "</div>";
      html += '<div class="action-row"><a class="btn" href="#/app/today?change=1">Change plan</a><button type="button" class="btn" id="endPlan">End plan</button>' +
        '<a class="btn" href="' + OUTLINE + "/subscribe/?start=" + esc((st.nextLesson || st.list[0] || {}).id || "") + '">Get it by email instead</a></div>';
      html += biblePlansLink();
      html += '<p class="app-foot">Your plan and progress are kept only on this device. To move them, use Export on the <a href="#/app/notes">My notes</a> page.</p>';
      box.innerHTML = html;
      box.querySelectorAll("[data-read]").forEach(function (cb) { cb.addEventListener("change", function () { setRead(cb.dataset.read, cb.checked); route(); }); });
      box.querySelectorAll("[data-mark]").forEach(function (b) { b.addEventListener("click", function () { setRead(b.dataset.mark, true); route(); }); });
      $("endPlan").addEventListener("click", function () {
        if (confirm("End this reading plan? Lessons you’ve marked as read stay marked.")) { db.set("plan", null); route(); }
      });
      wireReminder(box, plan, st);
      focusHead(box);
    }, function () { libError(box); });
  };
  function planSetup(box, lib, plan, preSeries) {
    var series = lib.series.filter(function (s) { return s.lessons.length; });
    var sel = preSeries && lib.bySlug[preSeries] ? preSeries : (plan && lib.bySlug[plan.series] ? plan.series : (series[0] || {}).slug);
    var html = head(plan ? "Change your reading plan" : "Start a reading plan", "Read a series from any lesson to its end, at your own pace or on a schedule. Your progress stays on this device.");
    html += '<form class="card plan-form" id="planForm">' +
      '<label class="field"><span>Series</span><select class="sel" name="series">' + series.map(function (s) {
        return '<option value="' + esc(s.slug) + '"' + (s.slug === sel ? " selected" : "") + ">" + (s.order < 900 ? esc(s.order) + ". " : "") + esc(s.title) + " (" + s.lessons.length + ")</option>";
      }).join("") + "</select></label>" +
      '<label class="field"><span>Start with</span><select class="sel" name="start"></select></label>' +
      '<fieldset class="field"><legend>Pace</legend>' +
      '<label class="radio"><input type="radio" name="cadence" value="daily"> <span><b>Daily</b> One lesson a day</span></label>' +
      '<label class="radio"><input type="radio" name="cadence" value="weekly" checked> <span><b>Weekly</b> One lesson a week</span></label>' +
      '<label class="radio"><input type="radio" name="cadence" value="self"> <span><b>My own pace</b> No schedule; just the next unread lesson</span></label></fieldset>' +
      '<div class="action-row"><button class="btn primary" type="submit">' + (plan ? "Save plan" : "Start my plan") + "</button>" +
      (plan ? '<a class="btn" href="#/app/today">Cancel</a>' : "") + "</div></form>" +
      '<div class="card"><h2 class="app-h2">Prefer email?</h2><p>The same plans come by email from ReadingHisWord.com: one outline a day or a week at 6 a.m. Central, with a one-click unsubscribe.</p>' +
      '<p><a class="btn" id="emailLink" href="' + OUTLINE + '/subscribe/">Sign up on ReadingHisWord.com</a></p></div>' + biblePlansLink();
    box.innerHTML = html;
    var f = $("planForm");
    var fill = function () {
      var s = lib.bySlug[f.series.value];
      f.start.innerHTML = s.lessons.map(function (l) { return '<option value="' + esc(l.id) + '">' + esc(fmtDate(l.d, true)) + " · " + esc(l.p) + (l.h ? " — " + esc(l.h) : "") + "</option>"; }).join("");
      var firstUnread = s.lessons.filter(function (l) { return !readMap()[l.id]; })[0];
      if (plan && plan.series === s.slug) f.start.value = plan.start; else if (firstUnread) f.start.value = firstUnread.id;
      $("emailLink").href = OUTLINE + "/subscribe/?start=" + encodeURIComponent(f.start.value);
    };
    if (plan) { var rb = f.querySelector('input[value="' + plan.cadence + '"]'); if (rb) rb.checked = true; }
    f.series.addEventListener("change", fill);
    f.start.addEventListener("change", function () { $("emailLink").href = OUTLINE + "/subscribe/?start=" + encodeURIComponent(f.start.value); });
    fill();
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      db.set("plan", { series: f.series.value, start: f.start.value, cadence: f.cadence.value, startDate: today(), remind: (plan && plan.remind) || "06:00", created: Date.now() });
      location.hash = "#/app/today";
      if (appRoute() && !appRoute().q.series && !appRoute().q.change) route();
    });
    focusHead(box);
  }

  /* Reminders: a recurring calendar event (.ics) — free, local, works on every phone. */
  function reminderHtml(plan) {
    var note = "";
    if (plan.cadence === "self") note = "<p class=\"note\">Your plan has no schedule. A reminder will repeat weekly.</p>";
    return "<p>Add a repeating reminder to your phone’s calendar. It opens today’s lesson in the app. Nothing is sent from a server, and you can delete it from your calendar any time.</p>" + note +
      '<div class="action-row"><label class="inline-field">Time <input type="time" id="remTime" value="' + esc(plan.remind || "06:00") + '" class="sel"></label>' +
      '<button type="button" class="btn" id="remIcs">Add to calendar</button></div>';
  }
  function wireReminder(box, plan, st) {
    var b = $("remIcs"); if (!b) return;
    b.addEventListener("click", function () {
      var t = ($("remTime").value || "06:00").split(":");
      plan.remind = $("remTime").value || "06:00"; db.set("plan", plan);
      var left = Math.max(1, st.total - st.read);
      var start = st.todayLesson || !st.nextDate ? today() : st.nextDate;
      var dt = start.replace(/-/g, "") + "T" + pad(+t[0]) + pad(+t[1] || 0) + "00";
      var stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d+/, "");
      var url = APP_BASE + "#/app/today";
      var freq = plan.cadence === "daily" ? "DAILY" : "WEEKLY";
      var ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Reading His Word//Reading plan//EN", "CALSCALE:GREGORIAN", "BEGIN:VEVENT",
        "UID:plan-" + (plan.created || Date.now()) + "@readinghisword.com", "DTSTAMP:" + stamp, "DTSTART:" + dt, "DURATION:PT15M",
        "RRULE:FREQ=" + freq + (st.series.current ? "" : ";COUNT=" + left),
        "SUMMARY:Reading His Word: today’s lesson", "DESCRIPTION:" + icsEsc(st.series.title + ". Open your reading plan: " + url), "URL:" + url,
        "BEGIN:VALARM", "TRIGGER:PT0M", "ACTION:DISPLAY", "DESCRIPTION:Time for today’s lesson", "END:VALARM", "END:VEVENT", "END:VCALENDAR"].join("\r\n");
      download("reading-plan-reminder.ics", ics, "text/calendar");
    });
  }
  function icsEsc(s) { return String(s).replace(/[\\;,]/g, function (c) { return "\\" + c; }); }
  function download(name, text, type) {
    var blob = new Blob([text], { type: type + ";charset=utf-8" });
    var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }

  /* ---------- marks: bookmarks, highlights, notes ---------- */
  function toggleMark(key, base) {
    var mk = marks(), m = mk[key];
    var on = !(m && m.bm);
    m = Object.assign({}, base, m || {}, { bm: on, ts: Date.now() });
    if (!m.bm && !m.hl && !m.note) delete mk[key]; else mk[key] = m;
    db.set("marks", mk); askPersist();
    toast(on ? "Bookmarked" : "Bookmark removed");
    return on;
  }
  function openNote(o) {
    var dlg = $("noteDlg"), mk = marks(), m = mk[o.key] || {};
    dlg.innerHTML = '<form method="dialog" class="note-form"><h2 id="noteDlgTitle">' + esc(o.title) + "</h2>" +
      (o.quote ? '<blockquote class="note-quote">' + esc(o.quote) + "</blockquote>" : "") +
      '<fieldset class="hl-pick"><legend>Highlight</legend>' +
      '<label><input type="radio" name="hl" value=""' + (!m.hl ? " checked" : "") + '><span class="sw none">None</span></label>' +
      COLORS.map(function (c) { return '<label><input type="radio" name="hl" value="' + c[0] + '"' + (m.hl === c[0] ? " checked" : "") + '><span class="sw mk-' + c[0] + '">' + c[1] + "</span></label>"; }).join("") +
      "</fieldset>" +
      '<label class="field"><span>Note</span><textarea name="note" rows="5" placeholder="Your note (kept on this device)">' + esc(m.note || "") + "</textarea></label>" +
      '<label class="check"><input type="checkbox" name="bm"' + (m.bm ? " checked" : "") + "> Bookmark</label>" +
      '<div class="action-row"><button class="btn primary" value="save">Save</button>' + (mk[o.key] ? '<button class="btn" value="delete">Delete</button>' : "") +
      '<button class="btn" value="cancel" formnovalidate>Cancel</button></div></form>';
    var f = dlg.querySelector("form");
    var submitter = "save";
    f.querySelectorAll("button").forEach(function (b) { b.addEventListener("click", function () { submitter = b.value; }); });
    f.addEventListener("submit", function () {
      var all = marks();
      if (submitter === "delete") delete all[o.key];
      else if (submitter === "save") {
        var x = Object.assign({}, o.base, all[o.key] || {}, { hl: f.hl.value || "", note: f.note.value.trim(), bm: f.bm.checked, ts: Date.now() });
        if (!x.hl && !x.note && !x.bm) delete all[o.key]; else all[o.key] = x;
        askPersist();
      } else return;
      db.set("marks", all);
      if (o.done) o.done();
    });
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
    var ta = f.note; setTimeout(function () { try { ta.focus(); } catch (e) { /* ignore */ } }, 30);
  }

  /* Notes view */
  VIEWS.notes = function (box, r) {
    setTitle("My notes");
    var filter = r.q.f || "all", q = (r.q.q || "").toLowerCase();
    var mk = marks();
    var items = Object.keys(mk).map(function (k) { var m = mk[k]; m.key = k; return m; }).filter(function (m) {
      if (filter === "bm" && !m.bm) return false;
      if (filter === "hl" && !m.hl) return false;
      if (filter === "note" && !m.note) return false;
      return !q || (m.label + " " + (m.note || "") + " " + (m.snip || m.text || "")).toLowerCase().indexOf(q) >= 0;
    }).sort(function (a, b) { return b.ts - a.ts; });
    var count = Object.keys(mk).length;
    var tabs = [["all", "All"], ["bm", "Bookmarks"], ["hl", "Highlights"], ["note", "Notes"]];
    var html = head("My notes", count ? plural(count, "item") + " on this device" : "Bookmarks, highlights and notes you add appear here.");
    html += '<div class="filter-row"><div class="seg" role="group" aria-label="Show">' + tabs.map(function (t) {
      return '<a href="#/app/notes?f=' + t[0] + (q ? "&q=" + encodeURIComponent(q) : "") + '"' + (t[0] === filter ? ' aria-current="true" class="on"' : "") + ">" + t[1] + "</a>";
    }).join("") + '</div><label class="sr-only" for="noteQ">Filter notes</label><input type="search" id="noteQ" class="sel" placeholder="Filter…" value="' + esc(r.q.q || "") + '"></div>';
    if (!count) {
      html += '<div class="card empty-state"><p><b>How to add one:</b> in Study, choose a verse and use the <b>Bookmark</b>, <b>Highlight</b> or <b>Note</b> buttons under it. In an outline, tap <b>+</b> beside any section.</p></div>';
    } else if (!items.length) html += '<p class="note">Nothing matches.</p>';
    html += '<ul class="note-list">' + items.map(function (m) {
      var kind = m.t === "verse" ? "Verse" : m.t === "outline" ? "Outline" : "Lesson";
      return '<li class="card' + (m.hl ? " mk-edge-" + esc(m.hl) : "") + '"><div class="nl-head"><a href="' + esc(m.href || "#") + '"><span class="kind">' + kind + "</span> " + esc(m.label || m.key) + "</a>" +
        '<span class="nl-flags">' + (m.bm ? '<span title="Bookmarked">★</span>' : "") + (m.hl ? '<span class="sw mk-' + esc(m.hl) + '" title="Highlighted"></span>' : "") + "</span></div>" +
        (m.text || m.snip ? '<p class="nl-quote">' + esc(m.text || m.snip) + (m.textId ? ' <small>(' + esc(m.textId) + ")</small>" : "") + "</p>" : "") +
        (m.note ? '<p class="nl-note">' + esc(m.note) + "</p>" : "") +
        '<div class="nl-foot"><span>' + esc(new Date(m.ts).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })) + "</span>" +
        '<button type="button" class="linkish" data-edit="' + esc(m.key) + '">Edit</button> <button type="button" class="linkish" data-del="' + esc(m.key) + '">Delete</button></div></li>';
    }).join("") + "</ul>";
    html += '<div class="card"><h2 class="app-h2">Back up or move your notes</h2><p>Your notes, bookmarks, highlights and reading plan are stored only in this browser on this device. Export them to a file to keep a copy or to move them to another phone or computer, then use Import there.</p>' +
      '<div class="action-row"><button type="button" class="btn primary" id="exp">Export (JSON file)</button>' +
      '<label class="btn file-btn">Import…<input type="file" id="imp" accept="application/json,.json" class="sr-only"></label></div></div>';
    box.innerHTML = html;
    $("noteQ").addEventListener("change", function () { location.hash = "#/app/notes?f=" + filter + "&q=" + encodeURIComponent(this.value); });
    box.querySelectorAll("[data-del]").forEach(function (b) {
      b.addEventListener("click", function () {
        if (!confirm("Delete this item?")) return;
        var all = marks(); delete all[b.dataset.del]; db.set("marks", all); route();
      });
    });
    box.querySelectorAll("[data-edit]").forEach(function (b) {
      b.addEventListener("click", function () {
        var m = marks()[b.dataset.edit]; if (!m) return;
        var base = Object.assign({}, m); delete base.key;
        openNote({ key: b.dataset.edit, title: m.label, quote: m.text || m.snip, base: base, done: route });
      });
    });
    $("exp").addEventListener("click", exportData);
    $("imp").addEventListener("change", function () { if (this.files[0]) importData(this.files[0]); });
    focusHead(box);
  };
  function exportData() {
    var out = { app: "readinghisword", format: 1, exported: new Date().toISOString(), license: "Your own notes. The app is public domain (CC0).",
      marks: marks(), read: readMap(), plan: db.get("plan", null) };
    download("reading-his-word-notes-" + today() + ".json", JSON.stringify(out, null, 1), "application/json");
  }
  function importData(file) {
    var rd = new FileReader();
    rd.onload = function () {
      var d; try { d = JSON.parse(rd.result); } catch (e) { toast("That file isn’t a Reading His Word export."); return; }
      if (!d || d.app !== "readinghisword" || typeof d.marks !== "object") { toast("That file isn’t a Reading His Word export."); return; }
      var mk = marks(), added = 0, updated = 0;
      Object.keys(d.marks || {}).forEach(function (k) {
        var x = d.marks[k]; if (!x || typeof x !== "object") return;
        var safe = {};
        ["t", "lesson", "sec", "snip", "label", "href", "hl", "note", "bm", "ts", "ref", "text", "textId"].forEach(function (f) { if (x[f] != null) safe[f] = x[f]; });
        if (safe.href && !/^#\//.test(safe.href)) delete safe.href;          // only in-app links
        if (safe.hl && !COLORS.some(function (c) { return c[0] === safe.hl; })) safe.hl = "yellow";
        if (!mk[k]) { mk[k] = safe; added++; } else if ((safe.ts || 0) > (mk[k].ts || 0)) { mk[k] = safe; updated++; }
      });
      var r = readMap(); Object.keys(d.read || {}).forEach(function (k) { if (!r[k]) r[k] = String(d.read[k]).slice(0, 10); });
      db.set("marks", mk); db.set("read", r);
      if (d.plan && d.plan.series && !db.get("plan", null)) db.set("plan", d.plan);
      toast("Imported: " + added + " new, " + updated + " updated.");
      route();
    };
    rd.readAsText(file);
  }

  /* ---------- verse decorations and actions in the study view ---------- */
  var view = null;
  document.addEventListener("rhw:view", function (e) {
    view = e.detail;
    if (!view || appRoute()) return;
    saveStudy(view.hash || ("#/" + view.slug + "/" + view.c), view.label || (view.book + " " + view.c));
    if (restoreScroll != null && view.hash === restoreHash) {   // back where the reader left off, scroll included
      var y = restoreScroll; restoreScroll = null;
      setTimeout(function () { window.scrollTo(0, y); }, 80);
    }
    decorateVerses();
    if (view.missing && !navigator.onLine) {
      var p = $("parallel");
      if (p) p.innerHTML = '<div class="card offline-msg"><p><b>You’re offline.</b> ' + esc(view.label || view.book + " " + view.c) +
        ' isn’t saved on this device yet.</p><p><a href="#/app/saved">See what’s saved for offline</a></p></div>';
    }
  });
  function verseKey(slug, c, v) { return "v:" + slug + "/" + c + "/" + v; }
  function decorateVerses() {
    if (!view) return;
    var mk = marks();
    document.querySelectorAll(".va-bar").forEach(function (n) { n.remove(); });
    document.querySelectorAll("#parallel .prow[data-v]").forEach(function (row) {
      var m = mk[verseKey(view.slug, row.dataset.c || view.c, row.dataset.v)];
      COLORS.forEach(function (c) { row.classList.remove("mk-" + c[0]); });
      row.classList.toggle("mk-bm", !!(m && m.bm));
      row.classList.toggle("mk-note", !!(m && m.note));
      if (m && m.hl) row.classList.add("mk-" + m.hl);
      var vn = row.querySelector(":scope > .v-note"); if (vn) vn.remove();
      if (m && m.note) {
        var d = document.createElement("div"); d.className = "v-note"; d.textContent = m.note;
        row.appendChild(d);
      }
    });
    // The action bar goes on the chosen verse: its row in chapter and range modes, the verse card in verse mode.
    var host = null, before = null;
    if (view.mode === "verse") { host = $("current"); before = $("interlinear"); }
    else if (view.hl) {
      host = document.querySelector('#parallel .prow[data-c="' + view.c + '"][data-v="' + view.v + '"]');
      before = host && host.querySelector(":scope > .il-row");
    }
    var cv = $("current"), m0 = mk[verseKey(view.slug, view.c, view.v)] || {};
    if (cv) {
      COLORS.forEach(function (c) { cv.classList.remove("mk-" + c[0]); });
      var cn = cv.querySelector(":scope > .v-note"); if (cn) cn.remove();
      if (view.mode === "verse") {
        if (m0.hl) cv.classList.add("mk-" + m0.hl);
        if (m0.note) { var dn = document.createElement("div"); dn.className = "v-note"; dn.textContent = m0.note; cv.insertBefore(dn, $("interlinear")); }
      }
    }
    if (!host) return;
    var bar = document.createElement("div");
    bar.className = "va-bar no-print";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "Actions for " + view.book + " " + view.c + ":" + view.v);
    bar.innerHTML = '<button type="button" data-va="bm" aria-pressed="' + !!m0.bm + '">' + (m0.bm ? "★ Bookmarked" : "☆ Bookmark") + "</button>" +
      '<button type="button" data-va="note">' + (m0.hl || m0.note ? "✎ Edit note" : "✎ Highlight or note") + "</button>" +
      '<button type="button" data-va="share">Share</button>';
    host.insertBefore(bar, before && before.parentNode === host ? before : null);
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".va-bar [data-va]"); if (!b || !view) return;
    var key = verseKey(view.slug, view.c, view.v), label = view.book + " " + view.c + ":" + view.v;
    var href = "#/" + view.slug + "/" + view.c + "/" + view.v;   // verse mode link
    var vt = study() && study().verseText(view.v);
    var base = { t: "verse", ref: view.slug + "/" + view.c + "/" + view.v, label: label, href: href, text: vt ? vt.text : "", textId: vt ? vt.id : "" };
    if (b.dataset.va === "bm") { toggleMark(key, base); decorateVerses(); }
    else if (b.dataset.va === "note") openNote({ key: key, title: label, quote: vt ? vt.text + " (" + vt.id + ")" : "", base: base, done: decorateVerses });
    else if (b.dataset.va === "share") share(label + " — Reading His Word", label + (vt ? ": “" + vt.text + "” (" + vt.id + ")" : ""), APP_BASE + href);
  });

  /* ---------- search ---------- */
  VIEWS.search = function (box, r) {
    setTitle("Search");
    var q = r.q.q || "";
    box.innerHTML = head("Search") + '<form class="app-search" role="search"><label class="sr-only" for="sQ">Search</label>' +
      '<input type="search" id="sQ" placeholder="A passage (Gen 6, John 3:16), a book, or a word from a title" value="' + esc(q) + '" autocomplete="off">' +
      '<button class="btn primary" type="submit">Search</button></form><div id="sRes" aria-live="polite"></div>';
    var f = box.querySelector("form"), input = $("sQ");
    f.addEventListener("submit", function (e) { e.preventDefault(); history.replaceState(null, "", "#/app/search?q=" + encodeURIComponent(input.value.trim())); run(); });
    var t = null; input.addEventListener("input", function () { clearTimeout(t); t = setTimeout(run, 200); });
    function run() {
      var term = input.value.trim(), out = $("sRes");
      if (!term) { out.innerHTML = '<p class="note">Try “Genesis 6”, “John 3:16”, “Romans”, “covenant” or “Elijah”.</p>'; return; }
      Promise.all([library().catch(function () { return null; }), study() ? study().ready : Promise.resolve()]).then(function (res) {
        var lib = res[0], html = "", s = study();
        var pr = s && s.meta() ? s.refHash(term) : { ok: false };
        var refs = [];
        if (pr.ok) {
          refs = [{ b: pr.slug, c1: pr.c1, v1: pr.v1, c2: pr.c2, v2: pr.mode === "chapter" ? 999 : pr.v2 }];
          html += '<a class="card mini-card ref-hit" href="' + esc(pr.hash) + '"><span class="eyebrow">Open in Study</span><strong>' +
            esc(pr.label) + "</strong><span>Parallel translations, interlinear, commentaries</span></a>";
        } else if (s && s.meta()) refs = s.parsePassage(term);
        if (!lib) { out.innerHTML = html + '<p class="note">The lesson list couldn’t be loaded' + (navigator.onLine ? "." : " while offline.") + "</p>"; return; }
        var lw = term.toLowerCase();
        var hits = lib.lessons.filter(function (l) {
          if ((l.p + " " + l.h + " " + l.s).toLowerCase().indexOf(lw) >= 0) return true;
          if (!refs.length) return false;
          return rangesOf(l).some(function (a) {
            return refs.some(function (b) {
              if (a.b !== b.b) return false;
              var bs = b.c1 * 1000 + (b.v1 || 0), be = b.c2 * 1000 + (b.v2 || 999), as = a.c1 * 1000 + (a.v1 || 0), ae = a.c2 * 1000 + (a.v2 || 999);
              return as <= be && bs <= ae;
            });
          });
        });
        html += "<h2 class=\"app-h2\">" + (hits.length ? plural(hits.length, "lesson") : "No lessons found") + "</h2>";
        html += '<ul class="card lesson-rows">' + hits.slice(0, 100).map(function (l) {
          return '<li><a href="#/app/lesson/' + esc(l.id) + '"><span class="date">' + esc(fmtDate(l.d, true)) + "</span><strong>" + esc(l.p) + "</strong>" +
            (l.h ? " <span>— " + esc(l.h) + "</span>" : "") + ' <span class="series-name">' + esc(l.s) + "</span></a></li>";
        }).join("") + "</ul>";
        out.innerHTML = html;
      });
    }
    run();
    if (!q) setTimeout(function () { input.focus(); }, 50); else focusHead(box);
  };

  /* ---------- offline: save books, series, word studies ---------- */
  var sizesP = null;
  function sizes() { if (!sizesP) { sizesP = fetchJSON("data/sizes.json").catch(function () { sizesP = null; return { books: {}, words: { bytes: 0, files: [] } }; }); } return sizesP; }
  function hasCaches() { return "caches" in window && !!navigator.serviceWorker; }
  function storageLine() {
    if (!(navigator.storage && navigator.storage.estimate)) return Promise.resolve("");
    return Promise.all([navigator.storage.estimate(), navigator.storage.persisted ? navigator.storage.persisted() : Promise.resolve(false)]).then(function (r) {
      var e = r[0];
      return '<p class="storage-line">Using <b>' + mb(e.usage || 0) + "</b> of about " + mb(e.quota || 0) + " this browser allows." +
        (r[1] ? " Saved content is protected from automatic clean-up." : ' <button type="button" class="linkish" id="persistBtn">Protect saved content from clean-up</button>') + "</p>";
    });
  }
  function askPersist() {
    if (navigator.storage && navigator.storage.persist) navigator.storage.persisted().then(function (p) { if (!p) navigator.storage.persist(); }).catch(function () {});
  }
  function pool(items, n, fn, onEach) {
    var i = 0, done = 0, failed = 0;
    return new Promise(function (resolve) {
      if (!items.length) { resolve({ failed: 0 }); return; }
      var next = function () {
        if (i >= items.length) return;
        var it = items[i++];
        fn(it).catch(function () { failed++; }).then(function () {
          done++; onEach && onEach(done, items.length);
          if (done === items.length) resolve({ failed: failed }); else next();
        });
      };
      for (var k = 0; k < Math.min(n, items.length); k++) next();
    });
  }
  function addIfMissing(cache, url, cors) {
    return cache.match(url, { ignoreSearch: true }).then(function (hit) {
      if (hit) return;
      return fetch(new Request(url, cors ? { mode: "cors" } : {})).then(function (res) {
        if (!res.ok) throw new Error(res.status);
        return cache.put(url, res);
      });
    });
  }
  function checkRoom(bytes) {
    if (!(navigator.storage && navigator.storage.estimate)) return Promise.resolve(true);
    return navigator.storage.estimate().then(function (e) {
      var free = (e.quota || 0) - (e.usage || 0);
      if (e.quota && free < bytes * 1.3) return confirm("This needs about " + mb(bytes) + ", but the browser reports only " + mb(Math.max(0, free)) + " free for this app. Try anyway?");
      return true;
    }, function () { return true; });
  }
  function saveBook(slug, prog, quiet) {
    var s = study(), bk = s && s.bookBySlug(slug); if (!bk || !hasCaches()) return Promise.resolve();
    return (quiet ? Promise.resolve(true) : sizes().then(function (sz) { return checkRoom(((sz.books[slug] || {}).bytes || 0) + localBytes(sz, bk)); })).then(function (ok) {
      if (!ok) return;
      askPersist();
      var urls = []; for (var c = 1; c <= bk.chapters; c++) urls.push(new URL("data/" + slug + "/" + c + ".json", APP_BASE).href);
      // the reader's own-language public-domain Bibles (Chinese Union Version, Segond, Statenvertaling …) for this book
      localUrls(bk).forEach(function (u) { urls.push(u); });
      prog.hidden = false; prog.textContent = "Saving " + bk.name + "…";
      return caches.open(DATA_CACHE).then(function (cache) {
        return pool(urls, 4, function (u) { return addIfMissing(cache, u); }, function (d, n) { prog.textContent = "Saving " + bk.name + ": " + d + " of " + n + " chapters"; });
      }).then(function (r) {
        var sv = savedMap();
        if (!r.failed) { sv.books[slug] = { ts: Date.now() }; db.set("saved", sv); if (!quiet) toast(bk.name + " is saved for offline."); }
        else toast(r.failed + " chapters of " + bk.name + " couldn’t be saved. Try again when you have a better connection.");
      });
    });
  }
  function localUrls(bk) {
    var s = study(), list = (s && s.localBibles) ? s.localBibles() : [];
    return list.map(function (t) { return new URL(t.dir + "/" + bk.id + ".json", APP_BASE).href; });
  }
  function localBytes(sz, bk) {
    var s = study(), list = (s && s.localBibles) ? s.localBibles() : [];
    return list.reduce(function (n, t) { return n + (((sz.local || {})[t.dir] || {})[bk.id] || 0); }, 0);
  }
  // Everything for reading without a connection, in one go: every book (with the reader's public-domain Bibles),
  // then the word studies. Books already saved are skipped, so it can be resumed after an interruption.
  function saveAll(prog) {
    var s = study(), meta = s && s.meta(), books = (meta && meta.books) || [];
    if (!hasCaches() || !books.length) return Promise.resolve();
    return sizes().then(function (sz) {
      var sv = savedMap(), todo = books.filter(function (b) { return !sv.books[b.slug]; });
      var bytes = todo.reduce(function (n, b) { return n + ((sz.books[b.slug] || {}).bytes || 0) + localBytes(sz, b); }, 0) + (sv.words ? 0 : sz.words.bytes);
      return checkRoom(bytes).then(function (ok) {
        if (!ok) return;
        askPersist();
        var i = 0;
        var next = function () {
          if (i >= todo.length) return sv.words ? null : saveWords(prog);
          var b = todo[i++];
          prog.hidden = false; prog.textContent = "Saving the Bible: " + b.name + " (" + i + " of " + todo.length + " books)…";
          return saveBook(b.slug, prog, true).then(next);
        };
        return Promise.resolve(next()).then(function () { toast("The whole Bible is saved for offline."); });
      });
    });
  }
  // Pronunciation recordings for every Hebrew and Greek word (optional; about 40 MB)
  function saveAudio(prog) {
    return sizes().then(function (sz) {
      var a = sz.audio || { bytes: 0, count: 0 };
      return checkRoom(a.bytes).then(function (ok) {
        if (!ok) return;
        askPersist(); prog.hidden = false; prog.textContent = "Getting the list of recordings…";
        return fetchJSON("data/audio.json").then(function (files) {
          return caches.open(DATA_CACHE).then(function (cache) {
            return pool(files.map(function (f) { return new URL("audio/" + f, APP_BASE).href; }), 6, function (u) { return addIfMissing(cache, u); },
              function (d, n) { if (d % 50 === 0 || d === n) prog.textContent = "Saving pronunciations: " + d + " of " + n; });
          }).then(function (r) {
            var sv = savedMap();
            if (r.failed < 20) { sv.audio = { ts: Date.now() }; db.set("saved", sv); toast("Pronunciations are saved for offline."); }
            else toast(r.failed + " recordings couldn’t be saved. Try again later; the ones already saved are kept.");
          });
        });
      });
    });
  }
  function removeAudio() {
    var sv = savedMap(); sv.audio = null; db.set("saved", sv);
    return caches.open(DATA_CACHE).then(function (cache) {
      return cache.keys().then(function (keys) { return Promise.all(keys.filter(function (k) { return /\/study\/audio\//.test(k.url); }).map(function (k) { return cache.delete(k); })); });
    });
  }
  function removeBook(slug) {
    var sv = savedMap(); delete sv.books[slug]; db.set("saved", sv);
    if (!hasCaches()) return Promise.resolve();
    return caches.open(DATA_CACHE).then(function (cache) {
      return cache.keys().then(function (keys) {
        var s = study(), bk = s && s.bookBySlug(slug), re = bk ? new RegExp("^/study/([a-z0-9]+)/" + bk.id + "\\.json$") : null;
        var keepDirs = {}; Object.keys(sv.versions || {}).forEach(function (id) { keepDirs[sv.versions[id].dir] = 1; });
        return Promise.all(keys.filter(function (k) {
          var p = new URL(k.url).pathname, m = re && re.exec(p);
          return p.indexOf("/data/" + slug + "/") >= 0 || (m && !keepDirs[m[1]]);
        }).map(function (k) { return cache.delete(k); }));
      });
    });
  }
  // A whole Bible version on its own (Dick, Dec 5, 2026): every book of one free translation, a few MB, readable
  // offline as text even where the chapters (interlinear, commentaries) aren't saved. Licensed versions are never offered.
  function versionBytes(sz, dir) { var m = (sz.local || {})[dir] || {}; return Object.keys(m).reduce(function (n, k) { return n + m[k]; }, 0); }
  function saveVersion(v, prog) {
    if (!hasCaches()) return Promise.resolve();
    return sizes().then(function (sz) {
      var books = Object.keys((sz.local || {})[v.dir] || {});
      if (!books.length) { toast("That version isn’t available for download yet."); return; }
      return checkRoom(versionBytes(sz, v.dir)).then(function (ok) {
        if (!ok) return;
        askPersist(); prog.hidden = false;
        return caches.open(DATA_CACHE).then(function (cache) {
          return pool(books.map(function (b) { return new URL(v.dir + "/" + b + ".json", APP_BASE).href; }), 4, function (u) { return addIfMissing(cache, u); },
            function (d, n) { prog.textContent = "Saving " + v.name + ": " + d + " of " + n + " books"; });
        }).then(function (r) {
          if (!r.failed) { var sv = savedMap(); sv.versions = sv.versions || {}; sv.versions[v.id] = { ts: Date.now(), dir: v.dir }; db.set("saved", sv); toast(v.name + " is saved for offline."); }
          else toast(r.failed + " books of " + v.name + " couldn’t be saved. Try again when you have a better connection.");
        });
      });
    });
  }
  function removeVersion(id) {
    var sv = savedMap(), v = (sv.versions || {})[id]; if (!v) return Promise.resolve();
    delete sv.versions[id]; db.set("saved", sv);
    if (!hasCaches()) return Promise.resolve();
    return caches.open(DATA_CACHE).then(function (cache) {
      return cache.keys().then(function (keys) {
        var sb = sv.books, s = study(), meta = s && s.meta(), keepIds = {};
        ((meta && meta.books) || []).forEach(function (b) { if (sb[b.slug]) keepIds[b.id] = 1; });   // still needed by a saved book
        var keepLocal = ((s && s.localBibles) ? s.localBibles() : []).some(function (t) { return t.dir === v.dir; });
        return Promise.all(keys.filter(function (k) {
          var m = new RegExp("^/study/" + v.dir + "/([1-3]?[A-Z][a-z]{1,2})\\.json$").exec(new URL(k.url).pathname);
          return m && !(keepLocal && keepIds[m[1]]);
        }).map(function (k) { return cache.delete(k); }));
      });
    });
  }
  function saveSeries(s, prog) {
    if (!hasCaches()) { toast("This browser can’t save pages for offline."); return Promise.resolve(); }
    askPersist();
    var urls = s.lessons.map(function (l) { return OUTLINE + l.u; }).concat([OUTLINE + "/search.json", OUTLINE + "/series.json"]);
    prog.hidden = false;
    return caches.open(LESSON_CACHE).then(function (cache) {
      return pool(urls, 4, function (u) { return addIfMissing(cache, u, true); }, function (d, n) { prog.textContent = "Saving " + s.title + ": " + d + " of " + n; });
    }).then(function (r) {
      var sv = savedMap();
      if (r.failed <= 1) { sv.series[s.slug] = { ts: Date.now() }; db.set("saved", sv); toast(s.title + " is saved for offline."); }
      else toast(r.failed + " lessons couldn’t be saved. Try again later.");
    });
  }
  function removeSeries(s) {
    var sv = savedMap(); delete sv.series[s.slug]; db.set("saved", sv);
    if (!hasCaches()) return Promise.resolve();
    return caches.open(LESSON_CACHE).then(function (cache) { return Promise.all(s.lessons.map(function (l) { return cache.delete(OUTLINE + l.u); })); });
  }
  function saveWords(prog) {
    return sizes().then(function (sz) {
      return checkRoom(sz.words.bytes).then(function (ok) {
        if (!ok) return;
        askPersist(); prog.hidden = false;
        return caches.open(DATA_CACHE).then(function (cache) {
          return pool(sz.words.files.map(function (f) { return new URL("data/words/" + f, APP_BASE).href; }), 3, function (u) { return addIfMissing(cache, u); },
            function (d, n) { prog.textContent = "Saving word studies: " + d + " of " + n + " files"; });
        }).then(function (r) {
          if (!r.failed) { var sv = savedMap(); sv.words = { ts: Date.now() }; db.set("saved", sv); toast("Word studies are saved for offline."); }
          else toast(r.failed + " word-study files couldn’t be saved. Try again later.");
        });
      });
    });
  }
  function removeWords() {
    var sv = savedMap(); sv.words = null; db.set("saved", sv);
    return caches.open(DATA_CACHE).then(function (cache) {
      return cache.keys().then(function (keys) { return Promise.all(keys.filter(function (k) { return /\/data\/words\//.test(k.url); }).map(function (k) { return cache.delete(k); })); });
    });
  }
  function cacheInventory() {
    if (!hasCaches()) return Promise.resolve({ books: {}, words: 0, lessons: 0 });
    return Promise.all([caches.open(DATA_CACHE).then(function (c) { return c.keys(); }), caches.open(LESSON_CACHE).then(function (c) { return c.keys(); })]).then(function (r) {
      var books = {}, words = 0, lessons = 0;
      r[0].forEach(function (k) {
        var m = /\/data\/([a-z0-9-]+)\/(\d+)\.json$/.exec(new URL(k.url).pathname);
        if (m) books[m[1]] = (books[m[1]] || 0) + 1; else if (/\/data\/words\//.test(k.url)) words++;
      });
      r[1].forEach(function (k) { if (/\/lessons\//.test(k.url)) lessons++; });
      return { books: books, words: words, lessons: lessons };
    });
  }
  function clearAuto() {
    var sv = savedMap();
    return Promise.all([library().catch(function () { return null; }), caches.open(DATA_CACHE), caches.open(LESSON_CACHE)]).then(function (r) {
      var lib = r[0], keepLessons = {};
      if (lib) Object.keys(sv.series).forEach(function (slug) { var s = lib.bySlug[slug]; if (s) s.lessons.forEach(function (l) { keepLessons[OUTLINE + l.u] = 1; }); });
      return Promise.all([r[1].keys().then(function (keys) {
        return Promise.all(keys.filter(function (k) {
          var p = new URL(k.url).pathname, m = /\/data\/([a-z0-9-]+)\/\d+\.json$/.exec(p);
          if (m) return !sv.books[m[1]];
          return /\/data\/words\//.test(p) && !sv.words;
        }).map(function (k) { return r[1].delete(k); }));
      }), r[2].keys().then(function (keys) {
        return Promise.all(keys.filter(function (k) { return /\/lessons\//.test(k.url) && !keepLessons[k.url]; }).map(function (k) { return r[2].delete(k); }));
      })]);
    });
  }
  VIEWS.saved = function (box) {
    setTitle("Offline");
    if (!hasCaches()) {
      box.innerHTML = head("Offline") + '<div class="card"><p>This browser can’t save the Bible or lessons for offline reading. Try a current version of Chrome, Edge, Safari or Firefox.</p></div>';
      focusHead(box); return;
    }
    loading(box, "what’s saved");
    var s = study();
    Promise.all([sizes(), cacheInventory(), storageLine(), library().catch(function () { return null; }), s ? s.ready : Promise.resolve()]).then(function (r) {
      var sz = r[0], inv = r[1], lib = r[3], sv = savedMap(), meta = s && s.meta();
      var books = (meta && meta.books) || [];
      var html = head("Saved for offline", "Read without a connection. Chapters and lessons you open are kept automatically; save whole books or series here.");
      html += r[2];
      var lb = (s && s.localBibles) ? s.localBibles() : [];
      var allBytes = books.reduce(function (n, b) { return n + ((sz.books[b.slug] || {}).bytes || 0) + localBytes(sz, b); }, 0) + sz.words.bytes;
      var allSaved = books.length && books.every(function (b) { return sv.books[b.slug]; }) && sv.words;
      html += '<div class="card"><h2 class="app-h2">The whole Bible</h2><p>Every book with its interlinear, commentaries and cross references, ' +
        (lb.length ? "your " + lb.map(function (t) { return esc(t.name); }).join(", ") + ", " : "") +
        'and all the word studies: about ' + mb(allBytes) + '. Use Wi‑Fi if you can; if the download is interrupted, tap again to continue where it stopped.</p>' +
        (allSaved ? '<p><span class="saved-dot">Saved</span></p>' : '<p><button type="button" class="btn primary" id="allGo">Save the whole Bible</button></p>') +
        '<p class="save-progress" id="allProg" hidden></p></div>';
      html += '<p class="note">Licensed translations (NIV, NASB, ESV, CSB, NKJV, NLT, CEV, GNT and other publishers’ texts) are never stored on your device; their publishers don’t allow it. Offline, the free translations are shown' +
        (lb.length ? ", including " + lb.map(function (t) { return esc(t.name); }).join(", ") : " (KJV, BSB, WEB and others)") +
        '. Any other free Bible can be downloaded on its own below.</p>';
      // Bible versions, one at a time
      var fv = (s && s.freeVersions) ? s.freeVersions() : [], svv = sv.versions || {};
      if (fv.length && sz.local) {
        var ui = String((window.RHWI18N && RHWI18N.lang) || "en").split("-")[0], groups = {}, order = [];
        var LANGN = { en: "English", es: "Español", fr: "Français", de: "Deutsch", zh: "中文", pt: "Português", it: "Italiano", nl: "Nederlands", pl: "Polski", uk: "Українська", vi: "Tiếng Việt", sw: "Kiswahili", ht: "Kreyòl ayisyen", hi: "हिन्दी", ar: "العربية" };
        fv.forEach(function (v) { var l = v.lang || "en"; if (!groups[l]) { groups[l] = []; order.push(l); } groups[l].push(v); });
        order.sort(function (a, b) { return (a === ui ? -1 : 0) - (b === ui ? -1 : 0) || (a === "en" ? -1 : 0) - (b === "en" ? -1 : 0); });
        html += '<div class="card"><h2 class="app-h2">Bible versions</h2><p>Download one free Bible, every book, to read as plain text without a connection. Each is only a few megabytes. Books you save above add the interlinear and commentaries.</p>' +
          '<div class="action-row"><label class="sr-only" for="vSave">Bible version</label><select class="sel" id="vSave">' + order.map(function (l) {
            return '<optgroup label="' + esc(LANGN[l] || l) + '">' + groups[l].map(function (v) {
              var b = versionBytes(sz, v.dir), nb = Object.keys(sz.local[v.dir] || {}).length;
              return b ? '<option value="' + esc(v.id) + '"' + "" + ">" + esc(v.name) + " (" + mb(b) + (nb < 66 ? ", " + nb + " books" : "") + ")" + (svv[v.id] ? " ✓" : "") + "</option>" : "";
            }).join("") + "</optgroup>";
          }).join("") + '</select><button type="button" class="btn primary" id="vGo">Save version</button></div><p class="save-progress" id="vProg" hidden></p>';
        var sl = fv.filter(function (v) { return svv[v.id]; });
        html += sl.length ? '<ul class="saved-list">' + sl.map(function (v) {
          return '<li><span><b>' + esc(v.name) + '</b> <span class="saved-dot">Saved</span></span><button type="button" class="linkish" data-rmver="' + esc(v.id) + '">Remove</button></li>';
        }).join("") + "</ul>" : '<p class="note">No versions saved yet.</p>';
        html += "</div>";
      }
      // Books
      html += '<div class="card"><h2 class="app-h2">Bible books</h2><p>Each book includes its translations, Hebrew or Greek interlinear and commentaries.</p>' +
        '<div class="action-row"><label class="sr-only" for="bkSave">Book</label><select class="sel" id="bkSave">' + books.map(function (b) {
          var info = sz.books[b.slug] || {};
          return '<option value="' + esc(b.slug) + '">' + esc(b.name) + (info.bytes ? " (" + mb(info.bytes) + ")" : "") + (sv.books[b.slug] ? " ✓" : "") + "</option>";
        }).join("") + '</select><button type="button" class="btn primary" id="bkGo">Save book</button></div><p class="save-progress" id="bkProg" hidden></p>';
      var savedBooks = books.filter(function (b) { return sv.books[b.slug] || inv.books[b.slug]; });
      html += savedBooks.length ? '<ul class="saved-list">' + savedBooks.map(function (b) {
        var n = inv.books[b.slug] || 0, full = n >= b.chapters;
        return "<li><span><b>" + esc(b.name) + "</b> " + (full ? "all " + b.chapters + " chapters" : n + " of " + b.chapters + " chapters") +
          (sv.books[b.slug] ? ' <span class="saved-dot">Saved</span>' : ' <span class="muted">(opened)</span>') + "</span>" +
          (!full ? '<button type="button" class="linkish" data-savebook="' + esc(b.slug) + '">Save the rest</button>' : "") +
          '<button type="button" class="linkish" data-rmbook="' + esc(b.slug) + '">Remove</button></li>';
      }).join("") + "</ul>" : '<p class="note">No books saved yet.</p>';
      html += "</div>";
      // Series
      html += '<div class="card"><h2 class="app-h2">Lesson series</h2>';
      if (lib) {
        html += '<div class="action-row"><label class="sr-only" for="srSave">Series</label><select class="sel" id="srSave">' + lib.series.map(function (x) {
          return '<option value="' + esc(x.slug) + '">' + esc(x.title) + " (" + x.lessons.length + ")" + (sv.series[x.slug] ? " ✓" : "") + "</option>";
        }).join("") + '</select><button type="button" class="btn primary" id="srGo">Save series</button></div><p class="save-progress" id="srProg" hidden></p>';
        var ss = lib.series.filter(function (x) { return sv.series[x.slug]; });
        html += ss.length ? '<ul class="saved-list">' + ss.map(function (x) {
          return '<li><span><a href="#/app/series/' + esc(x.slug) + '"><b>' + esc(x.title) + "</b></a> " + plural(x.lessons.length, "lesson") + '</span><button type="button" class="linkish" data-rmseries="' + esc(x.slug) + '">Remove</button></li>';
        }).join("") + "</ul>" : "";
        html += '<p class="note">' + plural(inv.lessons, "lesson") + " stored on this device in all (including lessons you opened).</p>";
      } else html += '<p class="note">The lesson list isn’t available offline yet.</p>';
      html += "</div>";
      // Words
      html += '<div class="card"><h2 class="app-h2">Word studies</h2><p>Lexicons, concordance and usage for every Hebrew and Greek word (' + mb(sz.words.bytes) + ").</p>" +
        (sv.words ? '<p><span class="saved-dot">Saved</span> <button type="button" class="linkish" id="wRm">Remove</button></p>'
          : '<p>' + (inv.words ? inv.words + " of " + sz.words.files.length + " files kept from words you looked up. " : "") + '<button type="button" class="btn" id="wGo">Save all word studies</button></p>') +
        '<p class="save-progress" id="wProg" hidden></p></div>';
      var au = sz.audio || { bytes: 0, count: 0 };
      if (au.count) html += '<div class="card"><h2 class="app-h2">Pronunciations</h2><p>Recordings of every Hebrew and Greek word in the word studies (' + au.count.toLocaleString() + " words, " + mb(au.bytes) + ").</p>" +
        (sv.audio ? '<p><span class="saved-dot">Saved</span> <button type="button" class="linkish" id="aRm">Remove</button></p>' : '<p><button type="button" class="btn" id="aGo">Save pronunciations</button></p>') +
        '<p class="save-progress" id="aProg" hidden></p></div>';
      html += '<div class="card"><h2 class="app-h2">Clean up</h2><p>Remove chapters, word studies and lessons that were kept only because you opened them. Saved books and series stay.</p><button type="button" class="btn" id="clrAuto">Remove automatically kept items</button></div>';
      box.innerHTML = html;
      var pb = $("persistBtn"); if (pb) pb.addEventListener("click", function () { navigator.storage.persist().then(function (ok) { toast(ok ? "Saved content is now protected." : "The browser didn’t allow it. Installing the app usually does."); route(); }); });
      $("bkGo").addEventListener("click", function () { var b = this; b.disabled = true; saveBook($("bkSave").value, $("bkProg")).then(route, route); });
      box.querySelectorAll("[data-savebook]").forEach(function (b) { b.addEventListener("click", function () { b.disabled = true; saveBook(b.dataset.savebook, $("bkProg")).then(route, route); }); });
      box.querySelectorAll("[data-rmbook]").forEach(function (b) { b.addEventListener("click", function () { removeBook(b.dataset.rmbook).then(route); }); });
      if (lib) {
        $("srGo").addEventListener("click", function () { this.disabled = true; saveSeries(lib.bySlug[$("srSave").value], $("srProg")).then(route, route); });
        box.querySelectorAll("[data-rmseries]").forEach(function (b) { b.addEventListener("click", function () { removeSeries(lib.bySlug[b.dataset.rmseries]).then(route); }); });
      }
      if ($("wGo")) $("wGo").addEventListener("click", function () { this.disabled = true; saveWords($("wProg")).then(route, route); });
      if ($("wRm")) $("wRm").addEventListener("click", function () { removeWords().then(route); });
      if ($("vGo")) $("vGo").addEventListener("click", function () {
        var id = $("vSave").value, v = fv.filter(function (x) { return x.id === id; })[0]; if (!v) return;
        this.disabled = true; saveVersion(v, $("vProg")).then(route, route);
      });
      box.querySelectorAll("[data-rmver]").forEach(function (b) { b.addEventListener("click", function () { removeVersion(b.dataset.rmver).then(route); }); });
      if ($("allGo")) $("allGo").addEventListener("click", function () { this.disabled = true; saveAll($("allProg")).then(route, route); });
      if ($("aGo")) $("aGo").addEventListener("click", function () { this.disabled = true; saveAudio($("aProg")).then(route, route); });
      if ($("aRm")) $("aRm").addEventListener("click", function () { removeAudio().then(route); });
      $("clrAuto").addEventListener("click", function () { clearAuto().then(function () { toast("Cleaned up."); route(); }); });
      focusHead(box);
    });
  };

  /* ---------- install ---------- */
  var deferredPrompt = null;
  window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferredPrompt = e; showGetApp(); });
  window.addEventListener("appinstalled", function () { deferredPrompt = null; showGetApp(); toast("Reading His Word is installed."); });
  function showGetApp() {
    var show = !isStandalone() && (!!deferredPrompt || isIOS());
    document.querySelectorAll(".get-app").forEach(function (a) { a.hidden = !show; });
  }
  function promptInstall() {
    if (!deferredPrompt) return;
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then(function () { deferredPrompt = null; showGetApp(); route(); });
  }
  VIEWS.install = function (box) {
    setTitle("Get the app");
    var html = head("Get the app", "Reading His Word installs like an app on your phone, tablet or computer: free, no account, no app store.");
    if (isStandalone()) html += '<div class="card"><p><b>You’re using the installed app.</b> Thank you for reading!</p></div>';
    else if (deferredPrompt) html += '<div class="card install-card"><p>Install it to open from your home screen or Start menu, read offline, and use shortcuts for today’s lesson and search.</p><button type="button" class="btn primary" id="instBtn">Install Reading His Word</button></div>';
    else if (isIOS()) html += '<div class="card install-card"><h2 class="app-h2">On iPhone or iPad</h2><ol class="steps">' +
      '<li>Open this page in <b>Safari</b>.</li><li>Tap the <b>Share</b> button <span class="ios-share" aria-hidden="true"></span> (the square with an arrow pointing up).</li>' +
      '<li>Scroll down and tap <b>Add to Home Screen</b>.</li><li>Tap <b>Add</b>. The lamp-and-book icon appears on your home screen.</li></ol></div>';
    else html += '<div class="card install-card"><h2 class="app-h2">How to install</h2><ul class="steps">' +
      '<li><b>Android (Chrome):</b> tap the ⋮ menu, then <b>Install app</b> or <b>Add to Home screen</b>.</li>' +
      '<li><b>iPhone or iPad (Safari):</b> tap <b>Share</b>, then <b>Add to Home Screen</b>.</li>' +
      '<li><b>Windows, Mac, Chromebook (Chrome or Edge):</b> click the install icon at the right end of the address bar, or the menu, then <b>Install Reading His Word</b>.</li>' +
      '<li><b>Firefox and others:</b> bookmark this page; everything works in the browser too.</li></ul></div>';
    html += '<div class="card"><h2 class="app-h2">What’s in it</h2><ul class="feature-list">' +
      "<li><b>Study:</b> parallel translations, Hebrew and Greek interlinear, commentaries and word studies.</li>" +
      "<li><b>Library:</b> every Sunday School outline, with your notes and highlights on any section.</li>" +
      "<li><b>Reading plans:</b> pick a series and a pace; see today’s lesson and track your progress.</li>" +
      "<li><b>Offline:</b> save whole books and series to read without a connection.</li>" +
      "<li><b>Private:</b> no account and no tracking. Your notes stay on your device; export them any time.</li></ul></div>";
    html += '<div class="card"><h2 class="app-h2">Reminders</h2><p>The app can add a repeating reminder to your phone’s calendar from the <a href="#/app/today">Reading plan</a> page. If you’d rather get each lesson in your inbox, <a href="' + OUTLINE + '/subscribe/">sign up for the email plan</a>.</p></div>';
    html += '<p class="app-foot">Free and in the public domain (CC0). <span id="swVer"></span></p>';
    box.innerHTML = html;
    var ib = $("instBtn"); if (ib) ib.addEventListener("click", promptInstall);
    swVersion(function (v) { var s = $("swVer"); if (s && v) s.textContent = "App version " + v + "."; });
    focusHead(box);
  };
  VIEWS.more = function (box) {
    setTitle("More");
    box.innerHTML = head("More") + '<ul class="card more-list">' +
      '<li><a href="#/app/search">Search lessons and verses</a></li>' +
      '<li><a href="#/app/saved">Saved for offline</a></li>' +
      '<li><a href="#/app/install">' + (isStandalone() ? "About the app" : "Install the app") + "</a></li>" +
      '<li><a href="' + OUTLINE + '/subscribe/">Get the outlines by email</a></li>' +
      '<li><a href="commentators/">About the commentators</a></li>' +
      '<li><a href="' + OUTLINE + '/about/">About Reading His Word</a></li>' +
      '<li><a href="' + OUTLINE + '/lessons/">Sunday School lessons</a></li>' +
      '<li><a href="' + OUTLINE + '/">Reading His Word home</a></li></ul>' +
      '<p class="app-foot">Everything here is free and in the public domain (CC0).</p>';
    focusHead(box);
  };
  VIEWS.plan = VIEWS.today;

  /* ---------- service worker: register, update prompt ---------- */
  var swReg = null, reloading = false;
  function swVersion(cb) {
    if (!navigator.serviceWorker || !navigator.serviceWorker.controller || !window.MessageChannel) { cb(""); return; }
    var ch = new MessageChannel(); ch.port1.onmessage = function (e) { cb(e.data && e.data.version); };
    navigator.serviceWorker.controller.postMessage({ type: "VERSION" }, [ch.port2]);
  }
  function offerUpdate(worker) {
    toast("A new version of Reading His Word is ready.", "Update", function () { worker.postMessage({ type: "SKIP_WAITING" }); }, 0);
  }
  if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost" || location.hostname === "127.0.0.1")) {
    window.addEventListener("load", function () {
      // one service worker for the whole site (/, /lessons/, /study/), served from the root
      navigator.serviceWorker.register("/sw.js", { scope: "/" }).then(function (reg) {
        swReg = reg;
        if (reg.waiting && navigator.serviceWorker.controller) offerUpdate(reg.waiting);
        reg.addEventListener("updatefound", function () {
          var w = reg.installing; if (!w) return;
          w.addEventListener("statechange", function () { if (w.state === "installed" && navigator.serviceWorker.controller) offerUpdate(w); });
        });
      }).catch(function () { /* the site still works without it */ });
      var hadController = !!navigator.serviceWorker.controller;
      navigator.serviceWorker.addEventListener("controllerchange", function () {
        if (!hadController) { hadController = true; keepLoaded(); return; }   // first install: nothing to reload
        if (reloading) return; reloading = true; location.reload();
      });
    });
    var lastCheck = Date.now();
    document.addEventListener("visibilitychange", function () {
      if (document.visibilityState === "visible" && swReg && Date.now() - lastCheck > 36e5) { lastCheck = Date.now(); swReg.update().catch(function () {}); }
    });
  }

  /* ---------- remember the reader's place: passage, mode and scroll position ---------- */
  var restoreScroll = null, restoreHash = "", scrollTimer = null;
  window.addEventListener("scroll", function () {
    clearTimeout(scrollTimer);
    scrollTimer = setTimeout(function () {
      if (appRoute() || !/^#\/[a-z0-9-]+/.test(location.hash)) return;
      saveStudy(location.hash, null, Math.round(window.scrollY));
    }, 400);
  }, { passive: true });

  /* ---------- first visit: once the service worker takes over, keep what this page already loaded ---------- */
  function keepLoaded() {
    if (!window.performance || !performance.getEntriesByType) return;
    performance.getEntriesByType("resource").forEach(function (e) {
      var u = e.name;
      if (/\/api\.php/.test(u)) return;                                    // licensed text: never
      if ((u.indexOf(location.origin + location.pathname.replace(/[^/]*$/, "") + "data/") === 0) ||
          u.indexOf(OUTLINE + "/lessons/") === 0 || u === OUTLINE + "/search.json" || u === OUTLINE + "/series.json") fetch(u).catch(function () {});
    });
  }

  /* ---------- one-time move of notes from study.readinghisword.com ----------
     Before Reading His Word became one site, the app lived on study.readinghisword.com; its notes, plan and
     settings are in that origin's localStorage. The subdomain keeps a tiny migrate.html that hands them over:
     in a hidden frame by postMessage (automatic, once), or, opened directly, in this page's #fragment (never
     sent to a server). Nothing already on this device is overwritten, except that bookmarks, notes and read
     marks are merged (newest wins). */
  var MIGRATE_SKIP = { "rhw.app.saved": 1, "rhw.app.migrated": 1, "rhw.app.migrateTries": 1, "rhw.app.migrateFrom": 1 };
  function importOld(data) {
    if (!data || typeof data !== "object") return 0;
    var n = 0, total = 0;
    Object.keys(data).forEach(function (k) {
      var v = data[k];
      if (!/^rhw\.[A-Za-z0-9_.-]{1,40}$/.test(k) || MIGRATE_SKIP[k] || typeof v !== "string" || v.length > 2e6) return;
      total += v.length; if (total > 4e6) return;
      var parsed; try { parsed = JSON.parse(v); } catch (e) { return; }
      var mine = null; try { mine = JSON.parse(localStorage.getItem(k)); } catch (e) { /* none */ }
      if ((k === "rhw.app.marks" || k === "rhw.app.read") && parsed && typeof parsed === "object") {
        var merged = mine && typeof mine === "object" ? mine : {};
        Object.keys(parsed).forEach(function (x) {
          var a = merged[x], b = parsed[x];
          if (a == null || (k === "rhw.app.marks" && b && a && (b.ts || 0) > (a.ts || 0))) { merged[x] = b; n++; }
        });
        try { localStorage.setItem(k, JSON.stringify(merged)); } catch (e) { /* full */ }
      } else if (mine == null) {
        try { localStorage.setItem(k, v); n++; } catch (e) { /* full */ }
      }
    });
    db.set("migrated", Date.now());
    return n;
  }
  function migrateAuto() {
    var local = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
    var from = local ? db.get("migrateFrom", "") : OLD_ORIGIN;   // local tests name their own "old" origin
    if (!from || db.get("migrated", 0) || location.origin === from) return;
    if (!local && !/(^|\.)readinghisword\.com$/.test(location.hostname)) return;
    var tries = db.get("migrateTries", 0); if (tries >= 3) return;
    db.set("migrateTries", tries + 1);
    var fr = document.createElement("iframe"), done = false;
    fr.src = from + "/migrate.html"; fr.title = "Moving your notes"; fr.setAttribute("aria-hidden", "true"); fr.tabIndex = -1;
    fr.style.cssText = "position:absolute;width:1px;height:1px;border:0;left:-9999px;top:0";
    var finish = function () { done = true; window.removeEventListener("message", onMsg); setTimeout(function () { fr.remove(); }, 0); };
    var onMsg = function (e) {
      if (e.origin !== from || !e.data || e.data.type !== "rhw-migrate-data") return;
      var keys = Object.keys(e.data.data || {}).length, n = importOld(e.data.data);
      finish();
      if (keys && n) { toast("Your notes and reading plan came over from study.readinghisword.com."); route(); }
    };
    window.addEventListener("message", onMsg);
    fr.addEventListener("load", function () { try { fr.contentWindow.postMessage({ type: "rhw-migrate-request" }, from); } catch (e) { /* ignore */ } });
    setTimeout(function () { if (!done) finish(); }, 10000);
    document.body.appendChild(fr);
  }
  VIEWS.migrate = function (box, r) {   // #/app/migrate?d=<base64url JSON>, from migrate.html opened directly
    var n = 0;
    try {
      var b64 = (r.q.d || "").replace(/-/g, "+").replace(/_/g, "/");
      n = importOld(JSON.parse(decodeURIComponent(escape(atob(b64)))));
    } catch (e) { n = -1; }
    history.replaceState(null, "", location.pathname + "#/app/notes");
    toast(n < 0 ? "Those notes couldn’t be read." : "Brought over " + plural(n, "item") + " from study.readinghisword.com.");
    route();
  };

  /* ---------- online / offline ---------- */
  function netState() {
    document.body.classList.toggle("is-offline", !navigator.onLine);
  }
  window.addEventListener("offline", function () { netState(); toast("You’re offline. Saved books and lessons still work."); });
  window.addEventListener("online", function () { netState(); toast("Back online."); });

  /* ---------- start ---------- */
  // Opening the app with no address (home-screen icon) resumes the last passage.
  if ((!location.hash || location.hash === "#") && !/[?&]ref=/.test(location.search)) {
    var ls0 = lastStudy();
    if (ls0 && ls0.hash) {
      history.replaceState(null, "", location.pathname + location.search + ls0.hash);
      if (ls0.scroll) { restoreScroll = ls0.scroll; restoreHash = ls0.hash; }
    }
  }
  // Shortcuts like #/app/continue resolve before the study tool sees the address.
  if (/^#\/?app\/(study|continue)\b/.test(location.hash)) {
    var ls1 = lastStudy();
    history.replaceState(null, "", location.pathname + location.search + (/continue/.test(location.hash) ? continueHash() : (ls1 && ls1.hash) || "#/john/1"));
  }
  window.addEventListener("hashchange", route);
  window.addEventListener("load", function () { setTimeout(migrateAuto, 1500); });
  netState();
  showGetApp();
  route();
  if (study()) study().ready.then(function () { if (appRoute()) route(); });
  else document.addEventListener("DOMContentLoaded", function () { if (study()) study().ready.then(function () { var r = appRoute(); if (r && (r.view === "saved" || r.view === "search" || r.view === "lesson")) route(); }); });
})();
