/* Reading His Word — Bible study demo. Public domain (CC0). No frameworks. */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var BOOKS = {
    Mat: "Matthew", Mrk: "Mark", Luk: "Luke", Jhn: "John", Act: "Acts", Rom: "Romans", "1Co": "1 Corinthians",
    "2Co": "2 Corinthians", Gal: "Galatians", Eph: "Ephesians", Php: "Philippians", Col: "Colossians",
    "1Th": "1 Thessalonians", "2Th": "2 Thessalonians", "1Ti": "1 Timothy", "2Ti": "2 Timothy", Tit: "Titus",
    Phm: "Philemon", Heb: "Hebrews", Jas: "James", "1Pe": "1 Peter", "2Pe": "2 Peter", "1Jn": "1 John",
    "2Jn": "2 John", "3Jn": "3 John", Jud: "Jude", Rev: "Revelation",
    John: "John", Matt: "Matthew", Mark: "Mark", Luke: "Luke", Acts: "Acts", Phil: "Philippians", Jas2: "James",
    "1John": "1 John", "2John": "2 John", "3John": "3 John", "1Pet": "1 Peter", "2Pet": "2 Peter", Jude: "Jude"
  };
  var BOOK_ORDER = ["Mat","Mrk","Luk","Jhn","Act","Rom","1Co","2Co","Gal","Eph","Php","Col","1Th","2Th","1Ti","2Ti","Tit","Phm","Heb","Jas","1Pe","2Pe","1Jn","2Jn","3Jn","Jud","Rev"];
  // Interface language (i18n.js). Falls back to English if that file didn't load.
  var I18N = window.RHWI18N || { lang: "en", t: function (k) { return k; }, defaultTr: function () { return ["KJV", "NIV", "NASB", "CSB", "BSB"]; },
    bookName: function (id, en) { return en; }, psalm: function () { return "Psalm"; }, onChange: function () {} };
  function T() { return I18N.t.apply(I18N, arguments); }
  function trNoteUrl() { return (/^(uz|kk|ky|tg|tk)$/.test(I18N.lang) ? "/" + I18N.lang : "") + "/translations/"; }   // the note on our AI translations, in the reader's language where it exists
  // Month names many browsers lack (Chrome has no Kyrgyz, Tajik or Turkmen dates)
  var CA_DATES = {"uz": ["{d}-{m}, {y}", ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"]], "kk": ["{y} ж. {d} {m}", ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде", "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан"]], "ky": ["{y}-ж., {d}-{m}", ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"]], "tg": ["{d} {m} {y}", ["январ", "феврал", "март", "апрел", "май", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"]], "tk": ["{d} {m} {y}", ["ýanwar", "fewral", "mart", "aprel", "maý", "iýun", "iýul", "awgust", "sentýabr", "oktýabr", "noýabr", "dekabr"]]};
  function dateLocale() { var l = I18N.lang || "en"; return l === "en" ? "en-US" : /^(ar|bn|my)$/.test(l) ? l + "-u-nu-latn" : l; }   // Latin digits, as elsewhere (Bengali and Burmese too)
  function initBooks() {   // all names and the canonical order come from meta.json (OT then NT), renamed for the interface language
    if (window.RHWRef && RHWRef.setPsalm) RHWRef.setPsalm(I18N.psalm());
    BOOK_ORDER = (meta.books || []).map(function (b) {
      if (!b.en) b.en = b.name;
      b.name = I18N.bookName(b.id, b.en);
      BOOKS[b.id] = b.id === "Psa" ? I18N.psalm() : b.name; return b.id;
    });
  }

  /* ---------- storage (never throws) ---------- */
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem("rhw." + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem("rhw." + k, JSON.stringify(v)); } catch (e) { /* private mode */ } }
  };

  /* ---------- helpers ---------- */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  // Light sanitizer for HTML that comes from our own data pipeline.
  function clean(html) {
    var t = document.createElement("template");
    t.innerHTML = String(html || "");
    t.content.querySelectorAll("script,style,iframe,object,embed,form,link,meta").forEach(function (n) { n.remove(); });
    t.content.querySelectorAll("*").forEach(function (el) {
      Array.prototype.slice.call(el.attributes).forEach(function (a) {
        var n = a.name.toLowerCase();
        if (n.indexOf("on") === 0 || ((n === "href" || n === "src") && /^\s*javascript:/i.test(a.value))) el.removeAttribute(a.name);
      });
      if (el.tagName === "A" && /^https?:/i.test(el.getAttribute("href") || "")) { el.setAttribute("rel", "noopener"); }
    });
    return t.innerHTML;
  }
  var cache = {};
  /* [RETRY] (Dick, Dec 31, 2026: "father", H0001, came up as a dead entry) A dropped connection, or the offline helper's 503,
     is tried twice more before it counts as a failure. */
  function fetchRetry(url) {
    var wait = [600, 1800], again = function (x) {
      if (!wait.length || navigator.onLine === false) { if (x instanceof Error) throw x; return x; }
      return new Promise(function (ok) { setTimeout(ok, wait.shift()); }).then(one);
    };
    var one = function () { return fetch(url).then(function (r) { return r.status >= 500 ? again(r) : r; }, again); };
    return one();
  }
  function getJSON(url) {
    if (!cache[url]) {
      cache[url] = fetchRetry(url).then(function (r) {
        if (!r.ok) { var e = new Error(r.status + " " + url); e.status = r.status; throw e; }
        return r.json();
      });
      cache[url].catch(function () { delete cache[url]; });
    }
    return cache[url];
  }
  function normS(s) {
    var m = /^([GH])0*(\d+)/i.exec(String(s || ""));
    if (!m) return "";
    var n = m[2]; while (n.length < 4) n = "0" + n;
    return m[1].toUpperCase() + n;
  }
  function bookName(code) { return BOOKS[code] || code; }
  // "Jhn.3.16" / "John.3.16" / "Rom.5.8" -> {book, c, v, label, john}
  // Dotted references from the data (Gen.43.32). Not parseRef(), which reads what people type: while both had that name
  // (Dec 17, 2026 to Jan 1, 2027) no cross-reference, concordance or topic verse was a link.
  function dotRef(r) {
    var p = String(r || "").split(".");
    var b = p[0], c = parseInt(p[1], 10), v = parseInt(p[2], 10);
    var bk = bookById(b);
    return { book: b, c: c, v: v, bk: c > 0 ? bk : null, label: bookName(b) + (c ? " " + c + (v ? ":" + v : "") : "") };
  }
  function refHtml(r, label) {
    var p = dotRef(r);
    var text = esc(label || p.label);
    if (p.bk) return '<a href="#/' + p.bk.slug + "/" + p.c + "/" + (p.v || 1) + '">' + text + "</a>";
    return "<span>" + text + "</span>";
  }
  // A cross-reference's label comes from the data in English ("Genesis 41:54\u201357"); other readers get their own book name.
  function xrLabel(x) {
    var m = /^en\b/.test(I18N.lang || "en") ? null : / (\d[\d:\u2013-]*)$/.exec(x.t || "");
    return m && !/\d.*[A-Za-z]/.test(x.t.slice(2)) ? bookName(String(x.r).split(".")[0]) + " " + m[1] : x.t;
  }
  function el(html) { var t = document.createElement("template"); t.innerHTML = html.trim(); return t.content.firstChild; }

  /* ---------- state ---------- */
  var meta = null;
  var ALIAS = { Gen: "Gen", Exod: "Exo", Deut: "Deu", Josh: "Jos", Judg: "Jdg", Ruth: "Rut", "1Sam": "1Sa", "2Sam": "2Sa", "1Kgs": "1Ki", "2Kgs": "2Ki",
    "1Chr": "1Ch", "2Chr": "2Ch", Ezra: "Ezr", Esth: "Est", Ps: "Psa", Prov: "Pro", Eccl: "Ecc", Song: "Sng", Ezek: "Ezk", Joel: "Jol", Amos: "Amo",
    Obad: "Oba", Jonah: "Jon", Nah: "Nam", Zeph: "Zep", Zech: "Zec", John: "Jhn", Matt: "Mat", Mark: "Mrk", Luke: "Luk", Acts: "Act", Phil: "Php", "1John": "1Jn", "2John": "2Jn", "3John": "3Jn", "1Pet": "1Pe", "2Pet": "2Pe", Jude: "Jud" };
  function bookById(id) {
    id = ALIAS[id] || id;
    var bs = (meta && meta.books) || [];
    for (var i = 0; i < bs.length; i++) if (bs[i].id === id) return bs[i];
    return null;
  }
  function bookBySlug(slug) {
    var bs = (meta && meta.books) || [];
    for (var i = 0; i < bs.length; i++) if (bs[i].slug === slug) return bs[i];
    return null;
  }
  function curBook() { return bookBySlug(state.slug) || { id: "Jhn", slug: "john", name: "John", chapters: 21 }; }
  function curName() { return curBook().name; }
  function isOT() { return curBook().t === "ot" || (state.chapter && state.chapter.lang === "he"); }
  function textLang() { return state.chapter && state.chapter.lang === "he" ? "he" : "grc"; }
  function wordLang(s) { return /^H/.test(s || "") ? "he" : "grc"; }
  function ilAttrs() { return textLang() === "he" ? ' lang="he" dir="rtl"' : ' lang="grc" dir="ltr"'; }
  // Commentaries offered for the current chapter: only those with something to say on it
  // (a chapter introduction or at least one verse note). Dick Clark's outlines come last,
  // wherever one of his lessons covers the chapter (first, for readers with no commentary in their own language).
  function hasCommHere(cid) {
    var ch = state.chapter;
    if (!ch || ch.missing) return false;
    if (ch.verseOnly) return (ch.comms || []).indexOf(cid) >= 0;   /* [MODES] */
    if (ch.intro && ch.intro[cid]) return true;
    if (ch.prologue && ch.prologue[cid]) return true;   /* [MODES] book introduction (chapter 1 only) */
    return (ch.verses || []).some(function (x) { return x.comm && x.comm[cid]; });
  }
  function commsHere() {
    var t = curBook().t || "nt";
    var list = (meta.commentaries || []).filter(function (c) { return (!c.scope || c.scope === t) && hasCommHere(c.id); });
    // By language: the reader's own first (Rieger for German readers, the Kanttekeningen for Dutch), then English
    // with Dick's outlines at the end of the English group, then the rest; the usual order within each group
    var ul = String(I18N.lang || "en").split("-")[0];
    if ((state.mode === "range" && state.range ? lessonsInRange() : lessonsForChapter()).length) list = list.concat([DICK]);
    // Dick, Dec 17, 2026: where no commentary here is in the reader's language, his (translated) outlines come first,
    // so every language has at least one free commentary of its own
    var dickFirst = ul !== "en" && !list.some(function (c) { return c.lang === ul; });
    // Dick, Dec 18, 2026: the reader's own language first. His outlines count as home-language when the lessons on this
    // passage are translated into it; a divider (buildCommSelect) separates the home group from the others.
    var tl = outlineLang(), tm = tl && trReady[tl], dickHome = ul === "en" || !!(tm && (state.mode === "range" && state.range ? lessonsInRange() : lessonsForChapter()).some(function (l) { return tm[l.u]; }));
    var rank = function (c) { if (c === DICK) return dickFirst ? -1 : dickHome ? 0 : 1; var l = c.lang || "en"; return l === ul ? 0 : l === "en" ? 1 : 2; };
    commHomeN = 0;
    var ranked = list.map(function (c, i) { return [rank(c), i, c]; }).sort(function (x, y) { return x[0] - y[0] || x[1] - y[1]; });
    ranked.forEach(function (x) { if (x[0] <= 0) commHomeN++; });
    return ranked.map(function (x) { return x[2]; });
  }
  var commHomeN = 0;
  function commInfo(cid) {
    if (cid === DICK.id) return DICK;
    return (meta.commentaries || []).filter(function (c) { return c.id === cid; })[0] || null;
  }
  // The "Commentary" checkbox in the toolbar: off folds the sidebar away so the Bible text gets the full width.
  function commOff() { return !state.commOn; }
  var DEFAULT_COMM = "henry";   // Dick, Dec 4, 2026: Matthew Henry unless the reader picks another
  function effComm() {
    var list = commsHere(), ul = String(I18N.lang || "en").split("-")[0];
    var own = list.filter(function (c) { return c.lang && c.lang === ul; })[0] || (ul !== "en" && list[0] === DICK ? DICK : null);
    var pref = state.comm || (own ? own.id : DEFAULT_COMM);
    if (commOff()) return null;
    if (list.some(function (c) { return c.id === pref; })) return pref;
    return list[0] ? list[0].id : null;
  }
  function buildCommSelect() {
    var cs = $("commSel"), list = commsHere();
    cs.innerHTML = "";
    var homeN = commHomeN;
    list.forEach(function (c, i) {
      if (i === homeN && i > 0) { var sep = new Option("──────────", ""); sep.disabled = true; sep.className = "comm-sep"; cs.appendChild(sep); }
      cs.appendChild(new Option(c.name, c.id));
    });
    cs.hidden = !list.length;
    var c = effComm(); if (c) cs.value = c;
    updateBioLink();
    updateStudyLayout();
  }
  // a short note with Undo after a panel is closed with its ✕ (uses the page's #toast box)
  var hiddenTimer = null;
  function hiddenNote(msg, undo) {
    var t = $("toast"); if (!t) return;
    t.innerHTML = "<span>" + esc(msg) + '</span><button type="button" class="btn small primary">' + esc(T("undo")) + '</button><button type="button" class="toast-x" aria-label="' + esc(T("dismiss")) + '">✕</button>';
    t.hidden = false;
    t.querySelector(".btn").addEventListener("click", function () { t.hidden = true; undo(); });
    t.querySelector(".toast-x").addEventListener("click", function () { t.hidden = true; });
    clearTimeout(hiddenTimer); hiddenTimer = setTimeout(function () { t.hidden = true; }, 6000);
  }
  // With commentary off, the sidebar disappears entirely, unless a word study is open.
  function updateStudyLayout() {
    var off = commOff(), main = $("main"), wp = $("wordPanel"), card = document.querySelector("#study .commentary");
    if (!main || !card) return;
    card.hidden = off;
    main.classList.toggle("no-study", off && (!wp || wp.hidden));
    var cb = $("commOn"); if (cb) cb.checked = !off;
  }
  function updateBioLink() {
    var a = $("commBio"), info = commInfo(effComm());
    if (!a) return;
    if (info && info.bio) { a.href = I18N.lang === "en" ? info.bio : info.bio.replace(/^commentators\//, "commentators/" + String(I18N.lang).toLowerCase() + "/"); a.textContent = T("aboutX", info.author || info.name); a.hidden = false; }
    else a.hidden = true;
    // "read it on its own": the commentator's whole chapter without the Bible text (Dick Clark: his lesson outline)
    var al = $("commAlone"), cid = effComm();
    if (!al) return;
    if (!cid) { al.hidden = true; return; }
    if (cid === "dick") {
      var ls = (typeof lessonsForChapter === "function") ? lessonsForChapter() : [];
      if (ls.length) { al.href = lessonPage(ls[0].u); al.textContent = T(ls.length > 1 ? "readOutlines" : "readOutline"); al.hidden = false; }
      else al.hidden = true;
      return;
    }
    if (isD43(cid) || isRashiTr(cid) || isNatc(cid)) { al.hidden = true; return; }
    al.href = "commentary.html#" + cid + "/" + curBook().slug + "/" + state.c;
    al.textContent = T("readXOn", (info && info.name) || T("thisComm"), curName() + " " + state.c);
    al.hidden = false;
  }

  /* ---------- Dick Clark's outlines as a commentary (text fetched live from ReadingHisWord.com) ----------
     Each lesson is split into its numbered sections. Every section is keyed to the verses it treats:
     its own "(Read Genesis 38:1–11)"-style reference, else the "(v. 6)" notes inside it, else the
     section before it. The title, passage line, Last time, This week and Key verse items are left out. */
  // Same site since the move to readinghisword.com/study/; across sites only from the old subdomain or a preview.
  // a lesson's page on the main site, in the reader's language (every site language has all the outlines)
  function lessonPage(u) { var l = String(I18N.lang || "en").toLowerCase(); return OUTLINE_SITE + (l === "en" ? "" : "/" + l) + u; }
  var OUTLINE_SITE = /(^|\.)study\.readinghisword\.com$|claude/.test(location.hostname) || location.protocol === "file:" ? "https://readinghisword.com" : location.origin;
  var DICK = { id: "dick", name: "Dick Clark", author: "Dick Clark", bio: "commentators/dick-clark.html", license: T("pdCC0") };
  /* ---------- Door43 verse notes and study questions in Hindi, Telugu and Tamil ----------
     (Dick, Dec 9 and 11, 2026: Hindi, Telugu and Tamil are priorities, and the Study Tools must be fully featured in each.)
     Open translationNotes, translationQuestions and translationWords (Door43, CC BY-SA 4.0), converted by
     scripts/door43_resources.py into data/<lang>/tn/<book>/<chapter>.json, are merged into the chapter as one more
     commentary per language, so the commentary panel, verse highlighting and printing treat them like the others.
     To add a language: build its data/<lang>/, add it here, and give its pack in i18n.js d43Notes, d43Dict and d43Qs. */
  var D43_BY = { hi: "Bridge Connectivity Solutions", te: "Bridge Connectivity Solutions",
    ta: "Door43 World Missions Community, Bridge Connectivity Solutions" };
  var D43_LANGS = Object.keys(D43_BY);
  function d43Str(l, k) { var p = I18N.STR && I18N.STR[l]; return p && p[k] != null ? p[k] : ""; }
  function d43Lic(l) { return D43_BY[l] + ", Door43 · CC BY-SA 4.0"; }
  var D43 = D43_LANGS.map(function (l) {   // ids hitn, tetn, tatn
    return { id: l + "tn", name: d43Str(l, "d43Notes") || l + " notes", author: D43_BY[l], lang: l, license: d43Lic(l), d43: l };
  });
  function isD43(cid) { return D43.some(function (c) { return c.id === cid; }); }
  var d43Index = {};
  function d43Chapters(l, slug) {
    if (!d43Index[l]) d43Index[l] = getX("data/" + l + "/index.json").then(function (x) { return x || {}; });
    return d43Index[l].then(function (ix) { var e = ix[slug] || { n: [], q: [] }; return e.n.concat(e.q); });
  }
  function d43NoteHtml(n) {
    return (n[1] ? '<p class="hin-q"><span lang="' + (curBook().t === "ot" ? "he" : "grc") + '">' + n[1] + "</span></p>" : "") + n[2];
  }
  function d43QsHtml(l, qs) {
    return qs.length ? '<div class="hin-tq"><p class="hin-tq-h">' + esc(d43Str(l, "d43Qs")) + "</p>" + qs.map(function (q) {
      return "<details><summary>" + q[1] + "</summary><p>" + q[2] + "</p></details>";
    }).join("") + "</div>" : "";
  }
  function d43MergeOne(ch, l) {
    var cid = l + "tn", wrap = function (h) { return '<div lang="' + l + '">' + h + "</div>"; };
    var slug = curBook().slug, rg = ch.verseOnly ? (ch.range || { c1: state.c, c2: state.c }) : { c1: ch.chapter || state.c, c2: ch.chapter || state.c };
    return d43Chapters(l, slug).then(function (have) {
      var cs = []; for (var c = rg.c1; c <= rg.c2; c++) if (have.indexOf(c) >= 0) cs.push(c);
      if (!cs.length) return;
      return Promise.all(cs.map(function (c) { return getX("data/" + l + "/tn/" + slug + "/" + c + ".json").then(function (d) { return [c, d]; }); })).then(function (got) {
        got.forEach(function (g) {
          var c = g[0], d = g[1]; if (!d) return;
          var byV = {};
          (d.n || []).forEach(function (n) { (byV[n[0]] = byV[n[0]] || { n: [], q: [] }).n.push(n); });
          (d.q || []).forEach(function (q) { (byV[q[0]] = byV[q[0]] || { n: [], q: [] }).q.push(q); });
          if (ch.verseOnly) {
            ch.notes = ch.notes || {}; var list = ch.notes[cid] = ch.notes[cid] || [];
            (ch.verses || []).forEach(function (x) {
              var vc = x.c || c, e = byV[x.v];
              if (vc !== c || !e) return;
              list.push({ c: c, v: x.v, covers: true, html: wrap(e.n.map(d43NoteHtml).join("") + d43QsHtml(l, e.q)) });
            });
            if (list.length && (ch.comms || (ch.comms = [])).indexOf(cid) < 0) ch.comms.push(cid);
          } else {
            if (d.ci) { ch.intro = ch.intro || {}; ch.intro[cid] = wrap(d.ci); }
            if (d.bi && c === 1) { ch.prologue = ch.prologue || {}; ch.prologue[cid] = wrap(d.bi); }
            (ch.verses || []).forEach(function (x) {
              var e = byV[x.v]; if (!e) return;
              x.comm = x.comm || {}; x.comm[cid] = wrap(e.n.map(d43NoteHtml).join("") + d43QsHtml(l, e.q));
            });
          }
        });
      });
    }).catch(function () { /* that language's notes are simply missing */ });
  }
  function d43Merge(ch) {
    if (!ch || ch.missing || ch.d43Done) return ch;
    return Promise.all(D43_LANGS.map(function (l) { return d43MergeOne(ch, l); })).then(function () { ch.d43Done = true; return ch; }, function () { return ch; });
  }


  /* ---------- [NATCOMM] Commentaries first written in the reader's language (site-map chat; Dick, Dec 25, 2026) ----------
     Public-domain works first published in a site language, not translations: Lopukhin's Explanatory Bible (Russian,
     1904–1913). Kept in data/nc/<id>/<book>/<chapter>.json as {"bi": book introduction (chapter 1), "ci": chapter
     introduction, "v": {"<KJV verse>": html}, "r": {"<verse>": "c:v–v"}}, with data/nc/<id>/index.json = {book: [chapters]};
     verse numbers already mapped to the KJV. Merged like the Door43 notes, but only for readers of that language (or a
     reader who picked the work), so nobody else loads anything. To add one: build its folder and add it here. */
  var NATC = [
    { id: "lop", name: "Лопухин. Толковая Библия", author: "А. П. Лопухин и др.", lang: "ru",
      license: "Общественное достояние (1904–1913)", natc: true },
    { id: "calvin-de", name: "Calvin: Auslegung der Heiligen Schrift", author: "Johannes Calvin", lang: "de",
      license: "Gemeinfrei · lesekammer.de", bio: "commentators/calvin.html", natc: true }
  ];
  /* [OPENRES] Open-licensed notes already published in these languages (Dick, Dec 30, 2026), converted by
     scripts/open_resources.py: Aquifer Open Study Notes (adapted from Tyndale's), Biblica Study Notes, and Door43's notes and
     questions. All CC BY-SA 4.0. "zh" is the Traditional text in Simplified characters. */
  var OPEN_NC = {
    aosn: { by: "Tyndale House Publishers · Mission Mutual", lic: "Aquifer Open Study Notes © 2026 Mission Mutual, adapted from Tyndale Open Study Notes © 2023 Tyndale House Publishers · CC BY-SA 4.0",
      n: { ar: "ملاحظات دراسية (Aquifer)", fr: "Notes d’étude (Aquifer)", es: "Notas de estudio (Aquifer)", pt: "Notas de estudo (Aquifer)", hi: "अध्ययन टिप्पणियाँ (Aquifer)", sw: "Maelezo ya kujifunza (Aquifer)", ru: "Учебные примечания (Aquifer)", "zh-TW": "研讀註釋（Aquifer）", zh: "研读注释（Aquifer）" } },
    bib: { by: "Biblica", lic: "Biblica Study Notes © 2023 Biblica, Inc. · CC BY-SA 4.0",
      n: { ar: "ملاحظات دراسية (Biblica)", fr: "Notes d’étude (Biblica)", es: "Notas de estudio (Biblica)", pt: "Notas de estudo (Biblica)", hi: "अध्ययन टिप्पणियाँ (Biblica)", sw: "Maelezo ya kujifunza (Biblica)", ru: "Учебные примечания (Biblica)", nl: "Studieaantekeningen (Biblica)", "zh-TW": "研讀註釋（Biblica）", zh: "研读注释（Biblica）" } },
    tn: { by: "Door43", lic: "translationNotes, translationQuestions, Door43 World Missions Community · CC BY-SA 4.0",
      n: { ru: "Примечания и вопросы (Door43)", sw: "Maelezo na maswali (Door43)", tl: "Mga tala at tanong (Door43)", vi: "Ghi chú và câu hỏi (Door43)", bn: "টীকা ও প্রশ্ন (Door43)", ha: "Bayani da tambayoyi (Door43)", my: "မှတ်စုများနှင့် မေးခွန်းများ (Door43)", am: "ጥያቄዎች (Door43)" } }
  };
  Object.keys(OPEN_NC).forEach(function (k) {
    var o = OPEN_NC[k]; Object.keys(o.n).forEach(function (l) { NATC.push({ id: k + "-" + l.toLowerCase(), name: o.n[l], author: o.by, lang: l, license: o.lic, natc: true }); });
  });
  function isNatc(cid) { return NATC.some(function (c) { return c.id === cid; }); }
  var natcIndex = {};
  function natcChapters(id, slug) {
    if (!natcIndex[id]) natcIndex[id] = getX("data/nc/" + id + "/index.json").then(function (x) { return x || {}; });
    return natcIndex[id].then(function (ix) { return ix[slug] || []; });
  }
  function natcWanted() {
    var ul = I18N.lang === "pt-PT" ? "pt" : String(I18N.lang || "en");
    return NATC.filter(function (c) { return c.lang === ul || state.comm === c.id; });
  }
  function natcMergeOne(ch, nc) {
    var cid = nc.id, slug = curBook().slug, wrap = function (h) { return '<div class="natc" lang="' + nc.lang + '">' + h + "</div>"; };
    var rg = ch.verseOnly ? (ch.range || { c1: state.c, c2: state.c }) : { c1: ch.chapter || state.c, c2: ch.chapter || state.c };
    return natcChapters(cid, slug).then(function (have) {
      var cs = []; for (var c = rg.c1; c <= rg.c2; c++) if (have.indexOf(c) >= 0) cs.push(c);
      if (!cs.length) return;
      return Promise.all(cs.map(function (c) { return getX("data/nc/" + cid + "/" + slug + "/" + c + ".json").then(function (d) { return [c, d]; }); })).then(function (got) {
        got.forEach(function (g) {
          var c = g[0], d = g[1]; if (!d) return;
          var vv = d.v || {}, rr = d.r || {};
          var keys = Object.keys(vv).map(Number).sort(function (a, b) { return a - b; });
          if (ch.verseOnly) {
            ch.notes = ch.notes || {}; var list = ch.notes[cid] = ch.notes[cid] || [], seen = {};
            (ch.verses || []).forEach(function (x) {
              if ((x.c || c) !== c) return;
              var k = null; keys.forEach(function (n) { if (n <= x.v) k = n; });
              if (k === null || seen[k]) return;
              var r = rr[k] || (c + ":" + k), m = /:(\d+)[–-](\d+)$/.exec(r), end = m ? +m[2] : k;
              if (k !== x.v && end < x.v && list.length) return;
              seen[k] = 1;
              list.push({ c: c, v: k, range: r, covers: k === x.v || end >= x.v, preceding: k < x.v, html: wrap(vv[k]) });
            });
            if (!list.length && d.ci) list.push({ c: c, v: 0, intro: true, covers: true, html: wrap(d.ci) });
            if (list.length && (ch.comms || (ch.comms = [])).indexOf(cid) < 0) ch.comms.push(cid);
          } else {
            if (d.ci) { ch.intro = ch.intro || {}; ch.intro[cid] = wrap(d.ci); }
            if (d.bi && c === 1) { ch.prologue = ch.prologue || {}; ch.prologue[cid] = wrap(d.bi); }
            (ch.verses || []).forEach(function (x) {
              var h = vv[x.v]; if (!h) return;
              x.comm = x.comm || {}; x.comm[cid] = wrap(h);
              if (rr[x.v]) { x.commRange = x.commRange || {}; x.commRange[cid] = rr[x.v]; }
            });
          }
        });
      });
    }).catch(function () { /* that work is simply missing here */ });
  }
  function natcMerge(ch) {
    if (!ch || ch.missing || ch.plain) return ch;
    var ls = natcWanted().filter(function (c) { return !(ch.natcDone && ch.natcDone[c.id]); });
    if (!ls.length) return ch;
    return Promise.all(ls.map(function (c) {
      return natcMergeOne(ch, c).then(function () { (ch.natcDone = ch.natcDone || {})[c.id] = 1; });
    })).then(function () { return ch; }, function () { return ch; });
  }

  /* ---------- Rashi in other languages (Dick, Dec 16, 2026) ----------
     New translations of Rashi (CC0), kept in data/rashi/<lang>/<book>/<chapter>.json as { "<KJV verse>": [paragraphs] },
     one paragraph for each Hebrew paragraph of the "rashi" commentary on that verse, in the same order. Each language is
     one more commentary ("rashi-ko" …) that pairs every Hebrew paragraph with its translation in place of the English.
     Only the reader's own language is fetched (or one the reader picked), so English readers load nothing more.
     "torah": the translation covers Genesis to Deuteronomy only. To add a language: build its data/rashi/<lang>/ and add it here. */
  var RASHI_TR = {
    ko: { name: "라시 (한국어)" }, de: { name: "Raschi (Deutsch)" }, es: { name: "Rashi (español)" },
    fr: { name: "Rachi (français)" }, uk: { name: "Раші (українською)" },
    hi: { name: "राशी (हिन्दी)", torah: true }, zh: { name: "拉什（简体中文）", torah: true }
  };
  var TORAH = { genesis: 1, exodus: 1, leviticus: 1, numbers: 1, deuteronomy: 1 };
  var RASHI_L = Object.keys(RASHI_TR).map(function (l) {
    return { id: "rashi-" + l, name: RASHI_TR[l].name, author: "Rashi", lang: l, scope: "ot", rtl: true,
      license: T("pdCC0"), bio: "commentators/rashi.html", rashiTr: l };
  });
  function isRashiTr(cid) { return /^rashi-[a-z]+$/.test(cid || "") && RASHI_TR.hasOwnProperty(cid.slice(6)); }
  function rashiLangs() {
    var ul = String(I18N.lang || "en").split("-")[0], out = [];
    if (RASHI_TR[ul]) out.push(ul);
    var pick = isRashiTr(state.comm) ? state.comm.slice(6) : "";
    if (pick && out.indexOf(pick) < 0) out.push(pick);
    return out.filter(function (l) { return !RASHI_TR[l].torah || TORAH[curBook().slug]; });
  }
  function rashiTrHtml(heHtml, paras, l) {
    if (!heHtml || !paras || !paras.length) return null;
    var t = document.createElement("template"); t.innerHTML = heHtml;
    var he = t.content.querySelectorAll('p[lang="he"]');
    if (he.length !== paras.length) return null;   // out of step: leave this verse to the Hebrew-English Rashi
    var h = "";
    for (var i = 0; i < he.length; i++) h += he[i].outerHTML + (paras[i] ? '<p lang="' + l + '">' + paras[i] + "</p>" : "");
    return '<div class="rashi">' + h + "</div>";
  }
  function rashiMergeOne(ch, l) {
    var cid = "rashi-" + l, slug = curBook().slug, file = function (c) { return getX("data/rashi/" + l + "/" + slug + "/" + c + ".json"); };
    if (ch.verseOnly) {
      var src = (ch.notes && ch.notes.rashi) || [];
      if (!src.length) return Promise.resolve();
      var cs = []; src.forEach(function (n) { if (cs.indexOf(n.c) < 0) cs.push(n.c); });
      return Promise.all(cs.map(file)).then(function (ds) {
        var byC = {}; cs.forEach(function (c, i) { byC[c] = ds[i]; });
        var list = [];
        src.forEach(function (n) {
          var d = byC[n.c], h = d && rashiTrHtml(n.html, d[n.v], l);
          if (h) { var m = {}; for (var k in n) m[k] = n[k]; m.html = h; list.push(m); }
        });
        if (!list.length) return;
        ch.notes[cid] = list;
        if ((ch.comms || (ch.comms = [])).indexOf(cid) < 0) ch.comms.push(cid);
      });
    }
    if (!(ch.verses || []).some(function (x) { return x.comm && x.comm.rashi; })) return Promise.resolve();
    return file(ch.chapter || state.c).then(function (d) {
      if (!d) return;
      (ch.verses || []).forEach(function (x) {
        var h = x.comm && rashiTrHtml(x.comm.rashi, d[x.v], l);
        if (!h) return;
        x.comm[cid] = h;
        if (x.commRange && x.commRange.rashi) x.commRange[cid] = x.commRange.rashi;
      });
    });
  }
  function rashiMerge(ch) {
    if (!ch || ch.missing || ch.plain || curBook().t !== "ot") return ch;
    var ls = rashiLangs().filter(function (l) { return !(ch.rashiDone && ch.rashiDone[l]); });
    if (!ls.length) return ch;
    return Promise.all(ls.map(function (l) {
      return rashiMergeOne(ch, l).then(function () { (ch.rashiDone = ch.rashiDone || {})[l] = 1; }, function () { /* that language is simply missing */ });
    })).then(function () { return ch; }, function () { return ch; });
  }

  var lessons = null;          // [{u, p, h, d, s, ranges}]
  var lessonByUrl = {};
  var dickIndex = {};          // "genesis/39" -> [lesson urls] (built from every lesson's sections)
  var dickFigures = {};        // lesson url -> [{near, html}] maps, charts and images placed in the outline
  var outlineCache = {};
  var PREAMBLE = /^\s*(last\s+(time|times|week|weeks|few\s+weeks|lesson)|this\s+(time|week|lesson)|next\s+(time|week)|key\s+verses?)\b/i;
  var KEYVERSE = /^\s*key\s+verses?\b/i;   // Dick, Dec 21, 2026: only the material below the key verse goes into the commentary
  function normName(x) { return String(x || "").toLowerCase().replace(/[^a-z0-9]/g, ""); }
  function findBook(tok) {
    var n = normName(tok), bs = (meta && meta.books) || [], hit = null;
    if (!n || n.length < 2) return null;
    // Outlines and lesson passages are in English, so match the English name first, then the reader's language
    var key = function (x) { return normName(x.en || x.name); };
    for (var k = 0; k < 2; k++) {
      for (var i = 0; i < bs.length; i++) {
        var bn = k ? normName(bs[i].name) : key(bs[i]);
        if (!bn) continue;
        if (bn === n) return bs[i];
        if (bn.indexOf(n) === 0 && (!hit || bn.length < (k ? normName(hit.name) : key(hit)).length)) hit = bs[i];
      }
      if (hit) break;
    }
    if (!hit && n === "songofsolomon") hit = bookById("Sng");
    if (!hit && n === "psalm") hit = bookById("Psa");
    return hit;
  }
  // "Gen 2–3", "1 John 1:5–2:2", "Matthew 5:27–32, 19:1–12", "1 Kings 8 & 2 Chronicles 6–7", "Malachi 2:10–4", "Obadiah"
  function parsePassage(p) {
    var out = [], book = null;
    String(p || "").split(/\s*(?:,|&|;)\s*/).forEach(function (part) {
      var m = /^((?:[1-3]\s*)?[A-Za-z][A-Za-z .]*?)?\s*(?:(\d+)(?::(\d+))?(?:\s*[–—-]\s*(\d+)(?::(\d+))?)?)?(?:\s+etc\.?)?\s*$/.exec(part.trim());
      if (!m) return;
      if (m[1]) { var b = findBook(m[1]); if (!b) return; book = b; }
      if (!book) return;
      var c1 = m[2] ? +m[2] : (book.chapters === 1 && m[1] ? 1 : 0);
      if (!c1) return;
      var v1 = m[3] ? +m[3] : 0, c2 = c1, v2 = 0;
      if (m[4]) {
        if (m[5]) { c2 = +m[4]; v2 = +m[5]; }
        else if (v1 && +m[4] >= v1) { v2 = +m[4]; }
        else { c2 = +m[4]; }
      } else if (v1) v2 = v1;
      if (c2 < c1) c2 = c1;
      out.push({ b: book.slug, c1: c1, v1: v1, c2: c2, v2: v2 });
    });
    return out;
  }
  function loadLessons() {
    var j = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); };
    return Promise.all([
      (function () {   // the reader's language: /es/search.json …, with the English passage in pe
        var l = String(I18N.lang || "en").toLowerCase(), en = function () { return j(OUTLINE_SITE + "/search.json"); };
        return (l === "en" ? en() : j(OUTLINE_SITE + "/" + l + "/search.json").catch(en)).catch(function () { return []; });
      })(),
      getJSON("data/dick-index.json").catch(function () { return {}; }),
      getJSON("data/dick-figures.json").catch(function () { return {}; })
    ]).then(function (r) {
      lessons = (r[0] || []).map(function (l) { l.ranges = parsePassage(l.pe || l.p); lessonByUrl[l.u] = l; return l; });
      dickIndex = r[1] || {}; dickFigures = r[2] || {};
    });
  }
  function lessonsForChapter(cc) {
    if (!lessons) return [];
    var slug = curBook().slug, c = cc || state.c, seen = {}, out = [];
    (dickIndex[slug + "/" + c] || []).forEach(function (u) { if (lessonByUrl[u] && !seen[u]) { seen[u] = 1; out.push(lessonByUrl[u]); } });
    // Lessons whose passage covers this chapter: newer than the index, or parallel accounts
    // ("2 Kings 16, 2 Chronicles 28") whose sections are keyed to the other passage.
    lessons.forEach(function (l) {
      if (seen[l.u]) return;
      if (l.ranges.some(function (r) { return r.b === slug && r.c1 <= c && c <= r.c2; })) { seen[l.u] = 1; out.push(l); }
    });
    return out.sort(function (a, b) { return a.d < b.d ? -1 : a.d > b.d ? 1 : 0; });
  }
  // Translated outlines (Dick, Dec 6): data/outlines/<lang>/<lesson key>.html holds the outline with the same block
  // structure as the English one, so sections are found from the English text and shown from the translation.
  var trIndex = {};
  var trReady = {};
  function outlineLang() { var l = String(I18N.lang || "en"); return l === "en" ? null : l === "pt-PT" ? "pt" : l; } // Portugal reads the Brazilian outlines (Dick, Dec 18, 2026)
  function outlineTrList(lang) {
    if (!trIndex[lang]) trIndex[lang] = getJSON("data/outlines/" + lang + "/index.json").then(function (a) { var m = {}; (a || []).forEach(function (u) { m[u] = 1; }); trReady[lang] = m; return m; }, function () { trReady[lang] = {}; return {}; });
    return trIndex[lang];
  }
  function fetchTr(l) {
    var lang = outlineLang();
    if (!lang) return Promise.resolve(null);
    return outlineTrList(lang).then(function (m) {
      if (!m[l.u]) return null;
      return fetch("data/outlines/" + lang + "/" + l.u.replace(/^\/|\/$/g, "").replace(/\//g, "~") + ".html").then(function (r) { return r.ok ? r.text() : null; });
    }).catch(function () { return null; });
  }
  function fetchOutline(l) {
    var ck = l.u + "|" + (outlineLang() || "en");
    if (!outlineCache[ck]) {
      outlineCache[ck] = Promise.all([fetch(OUTLINE_SITE + l.u).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }), fetchTr(l)])
        .then(function (h) { return segmentOutline(h[0], l, h[1]); });
      outlineCache[ck].catch(function () { delete outlineCache[ck]; });
    }
    return outlineCache[ck];
  }
  function ownText(li) {
    var t = "";
    li.childNodes.forEach(function (n) { if (!(n.nodeType === 1 && /^(OL|UL)$/.test(n.tagName))) t += n.textContent; });
    return t.replace(/\s+/g, " ").trim();
  }
  // first Scripture reference in a heading: "(Read John 1:6–8)", "(Joel 1:2–4)", "(1:10–2:1)", "(Read 2 Samuel 13)"
  function headingRef(t, book, c) {
    var re = /(?:\b((?:[1-3]\s*)?[A-Z][a-z]+(?:\s+of\s+[A-Z][a-z]+)?)\.?\s+)?(\d+):(\d+)(?:\s*[–—-]\s*(?:(\d+):)?(\d+))?/g, m;
    while ((m = re.exec(t))) {
      var b = m[1] ? findBook(m[1]) : null;
      if (m[1] && !b && !/^(Read|See|Cf|Compare|Also)$/i.test(m[1])) continue;
      b = b || book; if (!b) continue;
      var c1 = +m[2], v1 = +m[3], c2 = m[4] ? +m[4] : c1, v2 = m[5] ? +m[5] : v1;
      if (!m[4] && m[5] && +m[5] < v1) { c2 = +m[5]; v2 = 999; }
      return { b: b.slug, book: b, c1: c1, v1: v1, c2: c2, v2: v2 };
    }
    m = /\bRead\s+((?:[1-3]\s*)?[A-Z][a-z]+)\s+(\d+)(?:\s*[–—-]\s*(\d+))?(?![\d:])/.exec(t);
    if (m && findBook(m[1])) { var bk = findBook(m[1]); return { b: bk.slug, book: bk, c1: +m[2], v1: 1, c2: m[3] ? +m[3] : +m[2], v2: 999 }; }
    return null;
  }
  function dickLic(hs) {
    var tr = (hs || []).some(function (x) { return x && x.tr; });
    return '<p class="lic">' + esc(DICK.name) + " · " + esc(DICK.license) + (tr ? " · " + esc(T("dickTrNote")) : "") + "</p>";
  }
  var BLOCKS = "p,li,ol,ul,div,table,figure,blockquote,h1,h2,h3,h4,h5,h6";
  /* Figures waiting for a lesson that isn't written yet: "passage:gen-49" in dick-figures.json, with {verse, word} in place
     of "near". Same rule as waitingFigures() in build/build.mjs. */
  function waitingFigures(art, url) {
    var u = /^\/lessons\/\d{4}-\d\d-\d\d-([a-z0-9]*[a-z]+)-(\d+)(?:-(\d+))?/.exec(url || ""), out = [];
    if (!u) return out;
    Object.keys(dickFigures).forEach(function (key) {
      var k = /^passage:(.+)-(\d+)$/.exec(key);
      if (!k || k[1] !== u[1] || !(+k[2] === +u[2] || (+u[3] > +u[2] && +k[2] > +u[2] && +k[2] <= +u[3]))) return;
      var items = Array.prototype.map.call(art.querySelectorAll("li, p"), function (el) { return (el.tagName === "LI" ? ownText(el) : el.textContent).replace(/\s+/g, " ").trim(); });
      dickFigures[key].forEach(function (f) {
        var on = items.filter(function (t) {
          var re = /\bvv?\.\s*(\d+)[a-z]?(?:\s*[–—-]\s*(\d+))?/g, m;
          while ((m = re.exec(t))) { var b = +(m[2] || m[1]); if (+m[1] <= f.verse && f.verse <= b && b - m[1] < 5) return true; }
          return false;
        });
        var named = function (t) { return t.indexOf(f.word) >= 0; };
        var near = on.filter(named)[0] || on[on.length - 1] || items.filter(named).pop();
        if (near) out.push({ near: near, html: f.html });
      });
    });
    return out;
  }
  function segmentOutline(html, l, trHtml) {
    var doc = new DOMParser().parseFromString(html, "text/html");
    var art = doc.querySelector("article.outline");
    var secs = [];
    if (!art) return secs;
    var tmap = null;   // English block -> translated block
    if (trHtml) {
      var tart = new DOMParser().parseFromString(trHtml, "text/html").querySelector("article");
      // a translation made without the pictures: take them out of the English, so the two still match; they go into both below
      if (tart && !tart.querySelector("figure, .lex, .cite-note")) art.querySelectorAll("figure, .lex, .cite-note").forEach(function (x) { x.remove(); });
      var eb = art.querySelectorAll(BLOCKS), tb = tart ? tart.querySelectorAll(BLOCKS) : [];
      if (eb.length && eb.length === tb.length) { tmap = new Map(); for (var q = 0; q < eb.length; q++) tmap.set(eb[q], tb[q]); secs.tr = true; }
    }
    var r0 = l.ranges[0], book = r0 ? bookBySlug(r0.b) : null, c = r0 ? r0.c1 : 1, prev = null, idx = 0;
    var figs = (dickFigures[l.u] || []).concat(waitingFigures(art, l.u));
    // the lesson page already carries its figures (since Dec 5): don't add them a second time
    var figKey = function (x) { var im = x.querySelector("img"); return im ? im.getAttribute("src").split("/").pop() : x.textContent.replace(/\s+/g, ""); }, have = {};
    art.querySelectorAll("figure, .lex, .cite-note").forEach(function (x) { have[figKey(x)] = 1; });
    figs.forEach(function (f) {   // place maps, charts and images where they stood in the original outline
      var best = null;
      var near = f.near.replace(/\s+/g, " ").trim();
      art.querySelectorAll("li, p").forEach(function (el) {
        if (best) return;
        var t = (el.tagName === "LI" ? ownText(el) : el.textContent).replace(/\s+/g, " ");
        if (t.indexOf(near) >= 0) best = el;
      });
      if (!best) return;
      var holder = document.createElement("div"); holder.innerHTML = f.html;
      var fig = holder.firstElementChild; if (!fig || have[figKey(fig)]) return;
      var tbest = tmap && tmap.get(best), tfig = tbest ? fig.cloneNode(true) : null;
      if (best.tagName === "LI") { var sub = best.querySelector(":scope > ol, :scope > ul"); best.insertBefore(fig, sub || null); }
      else best.parentNode.insertBefore(fig, best.nextSibling);
      if (tbest) {
        if (tbest.tagName === "LI") { var tsub = tbest.querySelector(":scope > ol, :scope > ul"); tbest.insertBefore(tfig, tsub || null); }
        else tbest.parentNode.insertBefore(tfig, tbest.nextSibling);
      }
    });
    var add = function (node, header, wrapTag, attrs) {
      var full = node.textContent.replace(/\s+/g, " ");
      var ref = headingRef(header, book, c);
      if (!ref) {
        var vs = [], m, re = /\bvv?\.\s*(\d+)(?:\s*[–—-]\s*(\d+))?/g;
        while ((m = re.exec(full))) { vs.push(+m[1]); if (m[2]) vs.push(+m[2]); }
        if (vs.length && book) ref = { b: book.slug, book: book, c1: c, v1: Math.min.apply(null, vs), c2: c, v2: Math.max.apply(null, vs) };
      }
      if (!ref) ref = prev ? { b: prev.b, book: prev.book, c1: prev.c1, v1: prev.v1, c2: prev.c1, v2: prev.v1, weak: true }
                           : (book ? { b: book.slug, book: book, c1: c, v1: 1, c2: c, v2: 1, weak: true } : null);
      if (!ref) return;
      book = ref.book; c = ref.c2;
      prev = ref;
      var shown = (tmap && tmap.get(node)) || node;
      var wrap = wrapTag ? "<" + wrapTag + attrs + ">" + shown.outerHTML + "</" + wrapTag + ">" : shown.outerHTML;
      secs.push({ ref: ref, html: wrap, lesson: l, n: idx++, tr: shown !== node });
    };
    var kvEl = null, kvLi = null;   // everything up to and including the Key verse item is left out
    Array.prototype.forEach.call(art.children, function (el) {
      if (kvEl) return;
      if (el.tagName === "P" && KEYVERSE.test(el.textContent)) { kvEl = el; return; }
      if (/^(OL|UL)$/.test(el.tagName)) Array.prototype.forEach.call(el.children, function (li) { if (!kvEl && li.tagName === "LI" && KEYVERSE.test(ownText(li))) { kvEl = el; kvLi = li; } });
    });
    var pastKv = !kvEl;
    Array.prototype.forEach.call(art.children, function (el) {
      if (!pastKv) {
        if (el !== kvEl) return;
        pastKv = true;
        if (!kvLi) return;
        var after = false;
        Array.prototype.forEach.call(el.children, function (li) {
          if (li === kvLi) { after = true; return; }
          if (!after || li.tagName !== "LI" || PREAMBLE.test(ownText(li))) return;
          add(li, ownText(li), el.tagName.toLowerCase(), el.getAttribute("type") ? ' type="' + el.getAttribute("type") + '"' : "");
        });
        return;
      }
      if (el.tagName === "P") {
        if (el.classList.contains("center") || !el.textContent.trim()) return;   // title and passage lines
        if (PREAMBLE.test(el.textContent)) return;
        add(el, el.textContent, "", "");
      } else if (/^(OL|UL)$/.test(el.tagName)) {
        Array.prototype.forEach.call(el.children, function (li) {
          if (li.tagName !== "LI") return;
          var head = ownText(li);
          if (PREAMBLE.test(head)) return;
          add(li, head, el.tagName.toLowerCase(), el.getAttribute("type") ? ' type="' + el.getAttribute("type") + '"' : "");
        });
      } else if (el.textContent.trim() || el.querySelector("img,svg")) {
        add(el, el.textContent, "", "");
      }
    });
    return secs;
  }
  function refLabel(r) {
    var n = (r.book && r.book.name) || "";
    if (r.weak) return n + " " + r.c1;
    if (r.c1 === r.c2) return n + " " + r.c1 + ":" + r.v1 + (r.v2 && r.v2 !== r.v1 && r.v2 < 999 ? "–" + r.v2 : r.v2 >= 999 ? "–end" : "");
    return n + " " + r.c1 + ":" + r.v1 + "–" + r.c2 + ":" + (r.v2 >= 999 ? "end" : r.v2);
  }
  function dickSections(cands, htmls, cc) {
    var slug = curBook().slug, c = cc || state.c, all = [];
    htmls.forEach(function (secs) { (secs || []).forEach(function (s) { if (s.ref.b === slug && s.ref.c1 <= c && c <= s.ref.c2) all.push(s); }); });
    return all;
  }
  function pickDick(all) {
    var slug = curBook().slug, c = state.c, v = state.v, x = c * 1000 + v;
    var start = function (s) { return s.ref.c1 * 1000 + s.ref.v1; };
    var cover = all.filter(function (s) { return !s.ref.weak && s.ref.v1 && start(s) <= x && x <= s.ref.c2 * 1000 + s.ref.v2; });
    if (cover.length) return { list: cover, how: "" };
    var before = all.filter(function (s) { return start(s) <= x; });
    if (before.length) {
      var top = Math.max.apply(null, before.map(start));
      return { list: before.filter(function (s) { return start(s) === top; }), how: T("nearestPrec") };
    }
    var after = all.slice().sort(function (a, b) { return start(a) - start(b); });
    return { list: after.length ? [after[0]] : [], how: after.length ? T("firstSection") : "" };
  }
  /* Dick, Dec 9, 2026: link the references to other passages in his outlines ("See 1 John 3:20"), with the verses in a
     pop-up (refpop.js). Only references that name the book; never a bare "(v. 5)" or one inside the lesson's own passage. */
  var refScan = { key: "", fn: null };
  function refScanner(l) {
    var lang = String(I18N.lang || "en"), key = lang + "|" + l.u;
    if (refScan.key === key) return refScan.fn;
    var names = {}, bs = (meta && meta.books) || [];
    bs.forEach(function (b) { names[b.id] = b.name; });
    var list = window.RHWPop.names(lang, names, I18N.psalm ? I18N.psalm() : "");
    if (lang !== "en") list = list.concat(window.RHWPop.names("en"));   // an outline not yet translated is in English
    var ex = (l.ranges || []).map(function (r) { var b = bookBySlug(r.b); return b ? { id: b.id, c1: r.c1, v1: r.v1, c2: r.c2, v2: r.v2 } : null; }).filter(Boolean);
    refScan = { key: key, fn: window.RHWPop.scanner({ names: list, exclude: ex, lang: lang, sep: lang === "de" ? "," : ":", cjk: /^zh/.test(lang) }) };
    return refScan.fn;
  }
  function linkRefs(html, l) {
    if (!window.RHWPop || !meta) return html;
    try {
      var t = document.createElement("template"); t.innerHTML = html;
      window.RHWPop.linkify(t.content, refScanner(l), function (h) {
        var a = document.createElement("a"), g = window.RHWPop.parse(h.r), b = g && bookById(g.id);
        a.className = "ref xref"; a.setAttribute("data-r", h.r);
        if (b) a.href = "#/" + b.slug + "/" + g.c1 + "/" + (g.v1 || 1);
        return a;
      });
      return t.innerHTML;
    } catch (e) { return html; }
  }
  /* Dick, Dec 9-10, 2026: the same linked references, with the verses in a pop-up, in every English commentary (the
     commentators' abbreviations, "Sa1 3:4", "1Kgs 2:3", "Mr 2:3", are in refpop.js). Not the German and Dutch ones. */
  var COMM_NOLINK = { rieger: 1, kant: 1 };
  RASHI_L.forEach(function (c) { COMM_NOLINK[c.id] = 1; });
  NATC.forEach(function (c) { COMM_NOLINK[c.id] = 1; });   // [NATCOMM] references in Synodal numbering   // Rashi in other languages: references not in English
  var commScans = {};
  function linkComm(html, cid) {
    if (COMM_NOLINK[cid] || !window.RHWPop || !meta) return html;
    var bk = curBook().id, key = cid + " " + bk;   // "Jud" depends on the commentator and the book (refpop.js)
    var commScan = commScans[key] || (commScans[key] = window.RHWPop.commScanner(cid, bk));
    try {
      var t = document.createElement("template"); t.innerHTML = html;
      window.RHWPop.linkify(t.content, commScan, function (h) {
        var a = document.createElement("a"), g = window.RHWPop.parse(h.r), b = g && bookById(g.id);
        a.className = "ref xref"; a.setAttribute("data-r", h.r);
        if (b) a.href = "#/" + b.slug + "/" + g.c1 + "/" + (g.v1 || 1);
        return a;
      });
      window.RHWPop.commFix(t.content);
      return t.innerHTML;
    } catch (e) { return html; }
  }
  // The verses in a pop-up: the reader's language's own Bible, else one the reader chose; never a Bible in another language
  // that nobody asked for (Dick, Dec 23, 2026). With none, the pop-up stays shut and the link still opens the passage.
  function popBible() {
    var L = String(I18N.lang || "en").split("-")[0], own = I18N.defaultTr ? I18N.defaultTr() : [];
    var ids = L !== "en" ? own.concat(trList()) : trList().concat(own);
    ids = ids.concat((meta && meta.translations || []).filter(function (t) { return (t.lang || "en") === L; }).map(function (t) { return t.id; }));
    var out = ids.filter(function (id, i) { return plainDir(id) && ids.indexOf(id) === i; }).map(function (id) { return { dir: plainDir(id), label: id }; });
    if (!out.length) return null;
    out[0].next = out.slice(1, 5);   // tried in turn when the first lacks the book
    return out[0];
  }
  function popLabel(g) {
    var b = bookById(g.id), n = b ? (b.id === "Psa" && I18N.psalm ? I18N.psalm() : b.name) : g.id, sep = I18N.lang === "de" ? "," : ":";
    var a = g.c1 + (g.v1 ? sep + g.v1 : "");
    if (g.c2 === g.c1 && g.v2 === g.v1) return n + " " + a;
    return n + " " + a + "–" + (g.c2 !== g.c1 ? g.c2 + (g.v2 ? sep + g.v2 : "") : g.v2);
  }
  if (window.RHWPop) window.RHWPop.init({
    sel: "a.ref[data-r], a.xref[data-r]", base: "", bible: popBible, label: popLabel,
    href: function (g) { var b = bookById(g.id); return b ? "#/" + b.slug + "/" + g.c1 + "/" + (g.v1 || 1) : null; },
    text: { open: T("openInStudy"), more: "…", err: T("dataErr") }
  });
  function sectionHtml(s, isCur) {
    var l = s.lesson, url = lessonPage(l.u);
    return '<div class="dick-sec' + (isCur ? " is-cur" : "") + '"><p class="comm-ref">' + esc(refLabel(s.ref)) + "</p>" +
      '<div class="outline-body">' + linkRefs(clean(s.html), l) + "</div>" +
      '<p class="lesson-meta">' + esc(T("fromLesson", fmtDate(l.d), l.p)) + ' · <a href="' + esc(url) + '">' + esc(T("fullOutline")) + "</a></p></div>";
  }
  function fmtDate(d, short) {
    var ca = CA_DATES[I18N.lang], dp = /^(\d{4})-(\d\d)-(\d\d)/.exec(d);
    if (ca && dp) return ca[0].replace("{d}", +dp[3]).replace("{m}", ca[1][+dp[2] - 1]).replace("{y}", dp[1]);
    return new Date(d + "T12:00:00").toLocaleDateString(dateLocale(), short ? { month: "short", day: "numeric", year: "numeric" } : { year: "numeric", month: "long", day: "numeric" });
  }
  /* Parallel accounts: a lesson on this chapter whose sections are all keyed to its other passage
     is shown whole, under its own heading; each section keeps its own reference label. */
  function parallelHtml(cands, htmls, inHere) {
    var have = {}, out = "";
    inHere.forEach(function (sec) { have[sec.lesson.u] = 1; });
    cands.forEach(function (l, i) {
      var secs = htmls[i];
      if (have[l.u] || !secs || !secs.length) return;
      var where = [];
      secs.forEach(function (sec) { var k = ((sec.ref.book && sec.ref.book.name) || "") + " " + sec.ref.c1; if (where.indexOf(k) < 0) where.push(k); });
      out += '<div class="dick-parallel"><h3 class="dick-par-h">' + esc(T("fromParallel", where.join(", "))) + "</h3>" +
        '<p class="lesson-meta">' + esc(T("lessonOf", fmtDate(l.d), l.p)) + "</p>" +
        secs.map(function (sec) { return sectionHtml(sec, false); }).join("") + "</div>";
    });
    return out;
  }
  /* [MODES] range mode: Dick Clark's sections on the verses in the range (they may span chapters) */
  function lessonsInRange() {
    var rg = state.range, seen = {}, out = [];
    for (var c = rg.c1; c <= rg.c2; c++) lessonsForChapter(c).forEach(function (l) { if (!seen[l.u]) { seen[l.u] = 1; out.push(l); } });
    return out;
  }
  function renderDickRange(body) {
    var rg = state.range, key = state.key, cands = lessonsInRange();
    if (!cands.length) { body.innerHTML = '<p class="note">' + esc(T("dickNoneVerses")) + "</p>"; return; }
    body.innerHTML = '<p class="loading">' + esc(T("loading")) + "</p>";
    Promise.all(cands.map(function (l) { return fetchOutline(l).catch(function () { return null; }); })).then(function (htmls) {
      if (state.key !== key || effComm() !== DICK.id) return;
      var a = rg.c1 * 1000 + rg.v1, z = rg.c2 * 1000 + rg.v2, all = [];
      for (var c = rg.c1; c <= rg.c2; c++) dickSections(cands, htmls, c).forEach(function (sec) { if (all.indexOf(sec) < 0) all.push(sec); });
      var start = function (x) { return x.ref.c1 * 1000 + (x.ref.v1 || 1); }, end = function (x) { return x.ref.c2 * 1000 + (x.ref.v2 || 999); };
      var list = all.filter(function (x) { return !x.ref.weak && start(x) <= z && a <= end(x); });
      if (!list.length) {
        var before = all.filter(function (x) { return start(x) <= a; });
        if (before.length) { var top = Math.max.apply(null, before.map(start)); list = before.filter(function (x) { return start(x) === top; }); }
      }
      list.sort(function (x, y) { return start(x) - start(y) || (x.lesson.d < y.lesson.d ? -1 : 1) || x.n - y.n; });
      var par = parallelHtml(cands, htmls, all);
      var sel = state.hl ? state.c * 1000 + state.v : -1;
      body.innerHTML = '<p class="dick-top">' + esc(T("dickOn", routeLabel())) + '. <a href="' + hashFor(rg.c1, 0, "", "", "chapter") + '">' + esc(T("allHisNotes", dispName() + " " + rg.c1)) + "</a></p>" +
        (list.length ? list.map(function (x) { return sectionHtml(x, sel >= start(x) && sel <= end(x)); }).join("") : par ? "" : '<p class="note">' + esc(T("dickNoSections")) + "</p>") + par +
        dickLic(htmls);
    });
  }
  function renderDick(body) {
    if (state.mode === "range" && state.range) { renderDickRange(body); return; }   /* [MODES] */
    var slug = curBook().slug, c = state.c, v = state.v;
    var cands = lessonsForChapter();
    if (!cands.length) { body.innerHTML = '<p class="note">' + esc(T("dickNoneCh")) + "</p>"; return; }
    body.innerHTML = '<p class="loading">' + esc(T("loading")) + "</p>";
    Promise.all(cands.map(function (l) { return fetchOutline(l).catch(function () { return null; }); })).then(function (htmls) {
      if (state.v !== v || state.c !== c || curBook().slug !== slug || effComm() !== DICK.id) return;
      var start = function (s) { return s.ref.c1 * 1000 + s.ref.v1; };
      var all = dickSections(cands, htmls).sort(function (x, y) {
        return start(x) - start(y) || (x.lesson.d < y.lesson.d ? -1 : x.lesson.d > y.lesson.d ? 1 : 0) || x.n - y.n;
      });
      var par = parallelHtml(cands, htmls, all);
      if (!all.length && !par) {
        body.innerHTML = '<p class="note">' + esc(T("dickLoadErr")) + " " + cands.map(function (l) {
          return '<a href="' + esc(lessonPage(l.u)) + '">' + esc(l.p) + " (" + esc(fmtDate(l.d, true)) + ")</a>"; }).join(", ") + "</p>";
        return;
      }
      // the whole chapter, in verse order; the notes on the selected verse are highlighted
      var cur = state.hl ? pickDick(all).list : [];
      var nLessons = {}; all.forEach(function (s) { nLessons[s.lesson.u] = 1; });
      if (state.mode === "verse") {   /* [MODES] verse mode: only the sections on this verse */
        var pick = pickDick(all);
        body.innerHTML = '<p class="dick-top">' + esc(T("dickOn", curName() + " " + c + ":" + v)) + (pick.how ? " · " + esc(pick.how) : "") +
          '. <a href="' + hashFor(c, 0, "", "", "chapter") + '">' + esc(T("allHisNotes", curName() + " " + c)) + "</a></p>" +
          pick.list.map(function (s) { return sectionHtml(s, true); }).join("") + par + dickLic(htmls);
        return;
      }
      body.innerHTML = '<p class="dick-top">' + esc(T(Object.keys(nLessons).length > 1 ? "dickAllN" : "dickAll", curName() + " " + c, Object.keys(nLessons).length)) +
        (state.hl ? ". " + esc(T("dickHl", v)) + ' <button type="button" class="linkish" id="dickJump">' + esc(T("jumpVerse", v)) + "</button></p>" : ".</p>") +
        all.map(function (s) { return sectionHtml(s, cur.indexOf(s) >= 0); }).join("") + par +
        dickLic(htmls);
      // mark the outline items that cite the selected verse: "(v. 12)", "(v. 12b)", "(vv. 11–13)"
      body.querySelectorAll(".dick-sec li").forEach(function (li) {
        var t = ownText(li), m, re = /\bvv?\.\s*(\d+)[a-z]?(?:\s*[–—-]\s*(\d+))?/g, hit = false;
        while ((m = re.exec(t))) { var a1 = +m[1], a2 = m[2] ? +m[2] : a1; if (a1 <= v && v <= a2) hit = true; }
        var sec = li.closest(".dick-sec");
        if (hit && sec && sec.classList.contains("is-cur")) li.classList.add("v-cur");
      });
      var jump = $("dickJump");
      if (jump) jump.addEventListener("click", function () {
        var t = body.querySelector(".v-cur") || body.querySelector(".dick-sec.is-cur");
        if (t) t.scrollIntoView({ behavior: "smooth", block: "center" });
      });
    });
  }

  function bookCount(st, id) {
    var n = 0; (st.byBook || []).forEach(function (x) { if (x[0] === id) n = x[1]; }); return n;
  }
  var state = {
    slug: "", c: 0, v: 0, word: "", chapter: null, wordTab: store.get("wordTab", "lex"),
    tr: store.get("tr", null), comm: (store.get("comm", null) === "none" ? null : store.get("comm", null)), commOn: store.get("commOn", store.get("comm", null) !== "none") !== false, ed: store.get("ed", "SBL"),
    allIL: store.get("il", true) !== false,   // the "Interlinear" checkbox (Dick, Dec 4, 2026): on = under every verse, off = none
    mode: "chapter", hl: false   /* [MODES] "chapter" or "verse"; hl: a verse is chosen in chapter mode */
  };
  var routeSeq = 0;
  var lastFocus = null;

  /* ---------- routing [MODES] ----------
     Chapter mode: #/john/3 (the whole chapter); #/john/3?v=16 (verse 16 highlighted); &w=G3779 opens a word study.
       A bare book (#/john) opens chapter 1.
     Verse mode:   #/john/3/16, or the old #/john/3/16/G3779. Only that verse's data is fetched.
     Range mode:   #/john/3/16-18, #/genesis/38/27-39:6 (up to three chapters); ?v=17 or ?v=39:2 highlights a verse.
                   Only the verses in the range are fetched. */
  function parseHash() {
    var m = /^#\/?([a-z0-9-]+)(?:\/(\d+))?(?:\/(\d+)(?:-(?:(\d+):)?(\d+))?)?(?:\/([GHgh]\d+))?\/?(?:\?([^#]*))?/.exec(location.hash || "");
    if (!m || !bookBySlug(m[1])) return { slug: "john", mode: "chapter", c1: 1, v1: 0, c2: 1, v2: 0, selC: 0, selV: 0, word: "" };
    var q = {};
    (m[7] || "").split("&").forEach(function (kv) { var p = kv.split("="); if (p[0]) { try { q[p[0]] = decodeURIComponent(p[1] || ""); } catch (e) { q[p[0]] = ""; } } });
    var c1 = m[2] ? parseInt(m[2], 10) : 1;
    var r = { slug: m[1], mode: "chapter", c1: c1, v1: 0, c2: c1, v2: 0, selC: 0, selV: 0, word: q.w ? normS(q.w) : (m[6] ? normS(m[6]) : "") };
    var sel = /^(?:(\d+):)?(\d+)$/.exec(q.v || "");
    if (sel) { r.selC = sel[1] ? +sel[1] : c1; r.selV = +sel[2]; }
    if (m[3] && !m[5]) { r.mode = "verse"; r.v1 = r.v2 = +m[3]; }
    else if (m[3]) {
      r.mode = "range"; r.v1 = +m[3]; r.c2 = m[4] ? +m[4] : c1; r.v2 = +m[5];
      if (r.c2 < c1 || (r.c2 === c1 && r.v2 < r.v1)) { r.c2 = c1; r.v2 = r.v1; }
      if (r.c2 === c1 && r.v2 === r.v1) r.mode = "verse";
    }
    return r;
  }
  // Links within the current mode. In chapter and range modes v selects (highlights) a verse; v = 0 selects none.
  // Dick, Dec 9, 2026: links that open a whole chapter select no verse, so the reader starts at the top.
  function hashFor(c, v, word, slug, mode) {
    mode = mode || state.mode;
    var bslug = slug || curBook().slug;
    if (mode === "range" && state.range && bslug === curBook().slug) return rangeHash(bslug, state.range, c, v, word);
    if (mode === "range") mode = "verse";
    var base = "#/" + bslug + "/" + c;
    if (mode === "verse") return base + "/" + (v || 1) + (word ? "/" + word : "");
    var q = [];
    if (v) q.push("v=" + v);
    if (word) q.push("w=" + word);
    return base + (q.length ? "?" + q.join("&") : "");
  }
  function rangeHash(slug, rg, c, v, word) {
    var h = "#/" + slug + "/" + rg.c1 + "/" + rg.v1 + "-" + (rg.c2 !== rg.c1 ? rg.c2 + ":" : "") + rg.v2, q = [];
    if (v) q.push("v=" + (c && c !== rg.c1 ? c + ":" : "") + v);
    if (word) q.push("w=" + word);
    return h + (q.length ? "?" + q.join("&") : "");
  }
  function go(c, v, word, slug, mode) { var h = hashFor(c, v, word, slug, mode); if (location.hash !== h) location.hash = h; }
  function selV() { return state.mode === "verse" || state.hl ? state.v : 0; }
  function firstV() { return state.mode === "chapter" ? 0 : 1; }
  function vnums() { var ch = state.chapter; return (ch && (ch.vlist || (ch.verses || []).map(function (x) { return x.v; }))) || []; }
  function dispName() { var b = curBook(); return b.id === "Psa" ? I18N.psalm() : b.name; }
  function routeLabel() {
    var rg = state.range, n = dispName();
    if (psaSyn()) {   // [RU] Synodal psalm numbers
      if (state.mode === "chapter" || !rg) return n + " " + synChap(state.c);
      var a = kjvToSyn(rg.c1, rg.v1);
      if (state.mode === "verse") return n + " " + a[0] + ":" + a[1];
      var z = rg.v2 >= 999 ? [kjvToSyn(rg.c2, 0)[0], rg.v2] : kjvToSyn(rg.c2, rg.v2);
      return n + " " + a[0] + ":" + a[1] + "–" + (z[0] !== a[0] ? z[0] + ":" : "") + z[1];
    }
    if (state.mode === "chapter" || !rg) return n + " " + state.c;
    if (state.mode === "verse") return n + " " + rg.c1 + ":" + rg.v1;
    return n + " " + rg.c1 + ":" + rg.v1 + "–" + (rg.c2 !== rg.c1 ? rg.c2 + ":" : "") + rg.v2;
  }
  function synTitle() {   // [RU] «Псалом 22 (23)»: the Synodal number, then the KJV number when it differs
    var rg = state.range, syn = routeLabel(), n = dispName(), kjv;
    if (state.mode === "chapter" || !rg) kjv = String(state.c);
    else if (state.mode === "verse") kjv = rg.c1 + ":" + rg.v1;
    else kjv = rg.c1 + ":" + rg.v1 + "–" + (rg.c2 !== rg.c1 ? rg.c2 + ":" : "") + rg.v2;
    return syn === n + " " + kjv ? syn : syn + " (" + kjv + ")";
  }
  function applyStudyMode() {
    ["chapter", "verse", "range"].forEach(function (m) { document.body.classList.toggle("mode-" + m, state.mode === m); });
    var byVerse = state.mode !== "chapter";
    $("prevCh").setAttribute("aria-label", T(byVerse ? "prevV" : "prevCh"));
    $("nextCh").setAttribute("aria-label", T(byVerse ? "nextV" : "nextCh"));
  }
  // The passage box shows the current reference; "Read all of …" links lead back to the whole chapter.
  function setRefBox() {
    var i = $("refInput");
    if (i && document.activeElement !== i) i.value = routeLabel();
    var c = state.range ? state.range.c1 : state.c;
    document.querySelectorAll(".read-all").forEach(function (a) {
      // verse mode: the button on the verse card; range mode: the one in the toolbar
      a.hidden = state.mode === "chapter" || (a.id === "readAll") !== (state.mode === "verse");
      a.href = hashFor(c, 0, "", "", "chapter");
      a.textContent = T("readAllOf", dispName() + " " + (psaSyn() ? synChap(c) : c));
    });
  }
  function refNote(msg) {
    var m = $("refMsg"); if (!m) return;
    m.innerHTML = esc(msg); m.hidden = !msg;
  }

  function onRoute() {
    if (isAppRoute()) return;   /* [PWA] #/app/... views belong to pwa.js */
    var r = parseHash();
    var bookChanged = r.slug !== state.slug;
    state.slug = r.slug;
    var maxC = curBook().chapters;
    if (r.c1 > maxC) refNote(T(maxC === 1 ? "hasChapter" : "hasChapters", curBook().name, maxC));
    r.c1 = Math.min(Math.max(1, r.c1 || 1), maxC);
    r.c2 = Math.min(Math.max(r.c1, r.c2 || r.c1), maxC, r.c1 + 2);
    var key = r.mode === "chapter" ? "chapter|" + r.slug + "|" + r.c1 : r.mode + "|" + r.slug + "|" + r.c1 + ":" + r.v1 + "-" + r.c2 + ":" + r.v2;
    var reload = key !== state.key;
    state.key = key;
    state.mode = r.mode;
    applyStudyMode();
    if (bookChanged) buildChapterSelect();
    // Each mode loads only what it shows: the chapter, or just the verse or range (verse.php).
    var token = ++routeSeq;
    var p = (!reload ? Promise.resolve(state.chapter) : r.mode === "chapter" ? loadChapter(r.c1) : loadVerses(r)).then(function (d) { return glLoad(curBook().slug).then(function () { return d; }, function () { return d; }); }).then(d43Merge).then(natcMerge).then(rashiMerge).then(trcMerge);   /* [TRCOMM] */
    p.then(function (ch) {
      if (token !== routeSeq) return; // a newer route won
      var c = r.c1, v;
      if (r.mode === "chapter") {
        state.range = null;
        var vs = vnums(); v = r.selV;
        state.hl = v > 0 && vs.length > 0;
        if (vs.length && vs.indexOf(v) < 0) v = v > vs[vs.length - 1] ? vs[vs.length - 1] : vs[0];
        if (!vs.length) v = v || 1;
      } else {
        var rg = (ch && ch.range) || { c1: r.c1, v1: r.v1, c2: r.c2, v2: r.v2 };
        state.range = rg;
        if (ch && ch.range && (rg.c1 !== r.c1 || rg.v1 !== r.v1 || rg.c2 !== r.c2 || rg.v2 !== r.v2)) {
          if (r.v1 !== 999 && r.v2 !== 999) {
            var lastC = rg.c2, lastV = (ch.vlist2 || ch.vlist || [])[(ch.vlist2 || ch.vlist || []).length - 1];
            refNote(T(rg.c1 === rg.c2 && rg.v1 === rg.v2 ? "hasVersesOne" : "hasVersesUpTo", dispName() + " " + lastC, lastV, rg.v1));
          }
          if (rg.c1 === rg.c2 && rg.v1 === rg.v2) state.mode = "verse";
          state.key = state.mode + "|" + r.slug + "|" + rg.c1 + ":" + rg.v1 + "-" + rg.c2 + ":" + rg.v2;
          history.replaceState(null, "", state.mode === "verse" ? hashFor(rg.c1, rg.v1, r.word, "", "verse") : rangeHash(r.slug, rg, r.selC, r.selV, r.word));
          applyStudyMode();
        }
        if (state.mode === "verse") { c = rg.c1; v = rg.v1; state.hl = true; }
        else {
          var sk = r.selC * 1000 + r.selV;
          var inR = r.selV && sk >= rg.c1 * 1000 + rg.v1 && sk <= rg.c2 * 1000 + rg.v2 &&
            ((ch && ch.verses) || []).some(function (x) { return x.v === r.selV && (x.c || rg.c1) === r.selC; });
          state.hl = !!inR; c = inR ? r.selC : rg.c1; v = inR ? r.selV : rg.v1;
        }
      }
      var verseChanged = reload || v !== state.v || c !== state.c;
      state.c = c; state.v = v;
      if (reload) {
        buildCommSelect();
        renderChapter();
        ensureLive().then(function () { if (state.chapter === ch) { renderChapter(); renderVerse(false); } });
        var cur = state.mode !== "verse" && state.hl && document.querySelector('.prow[data-c="' + state.c + '"][data-v="' + state.v + '"]');
        if (cur && state.v > 1 && (state.allIL || window.innerWidth >= 1000)) cur.scrollIntoView({ block: "start" }); else window.scrollTo(0, 0);
      }
      if (verseChanged) renderVerse(); else { markSelected(); renderCommentary(); }
      if (r.word !== state.word || verseChanged) {
        state.word = r.word;
        if (r.word) openWord(r.word); else closeWord(true);
      }
      setRefBox();
      document.title = routeLabel() + (state.mode === "chapter" && state.hl ? ":" + state.v : "") + " — " + T("brand");
    });
  }

  /* [TRCOMM] Dec 21, 2026: translated Matthew Henry and translated Strong's entries, in the reader's interface language.
     Data (written by import_mh.py / import_lex.py): data/mh/index.json {lang: {book: [chapters]}} and
     data/mh/<lang>/<book>/<c>.json {"intro"|"<commRange or c:v>": [paragraph html, ...]};
     data/lex/index.json {lang: ["G00", ...]} and data/lex/<lang>/<G00>.json {"G0001": html}.
     Henry: the translated paragraphs replace the English ones in the loaded chapter (the English kept in _mhEn), so every
     view (verse, chapter, range, print) shows them; a small bar above the commentary switches back to the English
     (remembered as rhw.mhEn). Strong's: a translated entry opens first in the Dictionary tab; the English stays below it.
     English readers, and languages or chapters with nothing translated, fetch nothing here (or only the index) and see no change. */
  var TRC_FALLBACK = { "pt-PT": "pt" };
  var trcEn = store.get("mhEn", false) === true;
  function trcLang(kind) {   // the interface language if the index lists it for this kind ("mh" or "lex"), else ""
    var l = String(I18N.lang || "en");
    if (l === "en") return Promise.resolve("");
    return getX("data/" + kind + "/index.json").then(function (ix) {
      if (!ix) return "";
      return ix[l] ? l : (TRC_FALLBACK[l] && ix[TRC_FALLBACK[l]] ? TRC_FALLBACK[l] : "");
    });
  }
  function trcLangName() {
    var l = String(I18N.lang || ""), x = (I18N.LANGS || []).filter(function (o) { return o.code === l; })[0];
    return x ? x.name : l;
  }
  // The translation keeps the English paragraphs: each non-empty <p> gets its translated paragraph, in order.
  function trcHtml(en, ps) {
    if (!en || !ps || !ps.length) return null;
    var t = document.createElement("template"); t.innerHTML = en;
    var p = Array.prototype.filter.call(t.content.querySelectorAll("p"), function (e) { return e.innerHTML.replace(/\s+/g, " ").trim(); });
    if (!p.length) return ps.length === 1 ? ps[0] : null;
    if (p.length !== ps.length) return null;   // out of step: keep the English for this section
    p.forEach(function (e, i) { e.innerHTML = ps[i]; });
    return t.innerHTML;
  }
  // TRC_EN maps each translated section back to its English, so a chapter (or a range sliced from chapters already in
  // memory, which shares their verse objects) always finds the English, whichever text it holds just now
  var TRC_EN = {};
  function trcOrig(h) { return TRC_EN[h] || h; }
  function trcSet(o, k, en, tr) {   // remember the English and the translation; trcApply shows one or the other
    if (!o || !en) return;
    // hidden (non-enumerable) so code that lists a chapter's commentaries by key never sees them
    if (!o._mhEn) Object.defineProperty(o, "_mhEn", { value: {}, writable: true });
    o._mhEn[k] = en;
    if (tr) { if (!o._mhTr) Object.defineProperty(o, "_mhTr", { value: {}, writable: true }); o._mhTr[k] = tr; TRC_EN[tr] = en; }
  }
  function trcApply(ch) {
    if (!ch) return;
    var pick = function (o) { return function (k) { return trcEn ? o._mhEn[k] : ((o._mhTr && o._mhTr[k]) || o._mhEn[k]); }; };
    if (ch.intro && ch.intro._mhEn) ch.intro.henry = pick(ch.intro)("henry");
    if (ch.prologue && ch.prologue._mhEn) ch.prologue.henry = pick(ch.prologue)("henry");
    (ch.verses || []).forEach(function (x) { if (x.comm && x.comm._mhEn) x.comm.henry = pick(x.comm)("henry"); });
    ((ch.notes && ch.notes.henry) || []).forEach(function (n) { if (n._mhEn) n.html = pick(n)("html"); });
  }
  function trcHas(ch) { return !!(ch && ch.mhTr); }
  function trcMerge(ch) {
    if (!ch || ch.missing || ch.plain) return ch;
    var slug = curBook().slug;
    return trcLang("mh").then(function (l) {
      if (!l) return ch;
      return getX("data/mh/index.json").then(function (ix) {
        var have = (ix && ix[l] && ix[l][slug]) || [];
        var file = function (c) { return have.indexOf(+c) >= 0 ? getX("data/mh/" + l + "/" + slug + "/" + c + ".json") : Promise.resolve(null); };
        if (ch.verseOnly) {
          var src = (ch.notes && ch.notes.henry) || [], cs = [];
          src.forEach(function (n) { if (cs.indexOf(n.c) < 0) cs.push(n.c); });
          return Promise.all(cs.map(file)).then(function (ds) {
            src.forEach(function (n) {
              var d = ds[cs.indexOf(n.c)]; if (!d) return;
              var en = trcOrig(n.html);
              var tr = trcHtml(en, d[n.intro ? "intro" : (n.range || n.c + ":" + n.v)]);
              trcSet(n, "html", en, tr); if (tr) ch.mhTr = l;
            });
            trcApply(ch); return ch;
          });
        }
        var c = ch.chapter || state.c;
        return file(c).then(function (d) {
          if (!d) return ch;
          var one = function (o, k, en) { var tr = trcHtml(en, d[k]); trcSet(o, "henry", en, tr); if (tr) ch.mhTr = l; };
          if (ch.intro && ch.intro.henry) one(ch.intro, "intro", trcOrig(ch.intro.henry));
          if (ch.prologue && ch.prologue.henry) one(ch.prologue, "prologue", trcOrig(ch.prologue.henry));
          (ch.verses || []).forEach(function (x) {
            if (!(x.comm && x.comm.henry)) return;
            one(x.comm, (x.commRange && x.commRange.henry) || (c + ":" + x.v), trcOrig(x.comm.henry));
          });
          trcApply(ch); return ch;
        });
      });
    }, function () { return ch; });
  }
  // the bar above Henry's notes: "Translated from the English · Show the English original" (or back to the translation)
  // Scripture quoted in a translation comes from that language's Bible; name it where its licence asks for credit
  var TRC_BIBLE = { sw: "ONEN", hi: "IRV", bn: "BENIRV", ta: "TAIRV", te: "TEIRV", tl: "ASD", am: "OAB", ha: "HCB", ln: "OLCB", yo: "OYCB", ug: "UMK" };
  function trcCredit() {
    var id = TRC_BIBLE[I18N.lang], v = id && LIVE.filter(function (x) { return x.id === id; })[0];
    return v ? ' <span class="trc-credit">' + esc(v.name + (/Biblica/.test(v.notice) ? " © Biblica, Inc." : /Bridge/.test(v.notice) ? " © Bridge Connectivity Solutions" : /Kalam/.test(v.notice) ? " © Mukeddes Kalam – Uyghur Bible Translation Committee" : " · door43.org")) +
      ', <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></span>' : "";
  }
  function trcBar(body, cid) {
    if (cid !== "henry" || !trcHas(state.chapter) || !body || body.querySelector(".trc-bar")) return;
    body.insertAdjacentHTML("afterbegin", '<p class="note trc-bar">' + (trcEn ? "" : '<a href="' + trNoteUrl() + '">' + esc(T("trcNote", trcLangName())) + "</a> · ") +
      '<button type="button" class="linkish">' + esc(trcEn ? T("trcShowTr", trcLangName()) : T("trcShowEn")) + "</button>" + (trcEn ? "" : " · " + trcCredit()).replace(/^ · $/, "") + "</p>");
    body.querySelector(".trc-bar button").addEventListener("click", function () {
      trcEn = !trcEn; store.set("mhEn", trcEn);
      trcApply(state.chapter);
      delete body.dataset.key;
      renderCommentary(); renderPrintComm();
      var b = body.querySelector(".trc-bar button"); if (b) b.focus();
    });
  }
  // Dictionary tab: the translated Strong's entry first and open; the English Strong's stays, folded, below it
  function trLexFill(tp, s) {
    if (!/^[GH]\d{4}/.test(s || "")) return;
    var b = s.slice(0, 3);
    trcLang("lex").then(function (l) {
      if (!l) return null;
      return getX("data/lex/index.json").then(function (ix) {
        return ix && ix[l] && ix[l].indexOf(b) >= 0 ? getX("data/lex/" + l + "/" + b + ".json") : null;
      });
    }).then(function (d) {
      var h = d && d[s.slice(0, 5)];
      if (!h || state.word !== s || state.wordTab !== "lex" || !tp.isConnected || tp.querySelector(".lex-tr")) return;
      var en = tp.querySelector("details.lex:not(.hw-art)"), l = lexName("strongs");
      var box = document.createElement("details");
      box.className = "lex lex-tr"; box.open = true; box.lang = String(I18N.lang);
      box.innerHTML = "<summary>" + esc(l.name) + " <small>· " + esc(T("trcLexNote", trcLangName())) + "</small></summary>" + '<div class="lex-body">' + clean(h) + "</div>";
      if (en) { if (en === tp.querySelector("details.lex[open]:not(.hw-art)")) en.open = false; en.parentNode.insertBefore(box, en); }
      else tp.appendChild(box);
    });
  }
  /* [/TRCOMM] */

  /* [GLOSS] translated interlinear glosses and parsing terms (Dec 21, 2026); data/gloss/<lang>/<book>.json keyed "Strong's\tEnglish gloss" */
  var GL_LANGS = { uz: 1, kk: 1, ky: 1, tg: 1, tk: 1, ug: 1, ta: 1, te: 1, hi: 1, ar: 1, es: 1, ru: 1, ko: 1, zh: 1, "zh-TW": 1, nl: 1, bn: 1, my: 1, am: 1, de: 1, fr: 1, ha: 1, ht: 1, it: 1, ln: 1, pl: 1, pt: 1, sw: 1, tl: 1, uk: 1, vi: 1, yo: 1 }, GLM = null, GLMORPH = null, glKey = "";
  function glLang() { var l = String(I18N.lang || "en"); if (!GL_LANGS[l]) l = l.split("-")[0]; return GL_LANGS[l] ? l : ""; }
  function glLoad(slug) {
    var l = glLang(); if (!l) { GLM = GLMORPH = null; glKey = ""; return Promise.resolve(); }
    if (glKey === l + "/" + slug) return Promise.resolve();
    return Promise.all([getX("data/gloss/" + l + "/" + slug + ".json"), getX("data/gloss/" + l + "/_morph.json")]).then(function (r) {
      GLM = r[0] || null; GLMORPH = r[1] || null; glKey = l + "/" + slug;
    }, function () { GLM = GLMORPH = null; });
  }
  function glT(s, gl) { return (gl && GLM && GLM[(s || "") + "\t" + gl]) || gl || ""; }
  function glMd(md) { return md && GLMORPH ? md.split(", ").map(function (t) { return GLMORPH[t] || t; }).join(/^(ar|ug)$/.test(glLang()) ? "، " : ", ") : (md || ""); }
  function glDir() { return GLM && /^(ar|ug)$/.test(glLang()) ? "rtl" : "ltr"; }
  function loadChapter(c) {
    $("parallel").innerHTML = '<p class="loading">' + esc(T("loadingX", curName() + " " + c)) + "</p>";
    return glLoad(curBook().slug).then(function () {}, function () {}).then(function () { return getJSON("data/" + curBook().slug + "/" + c + ".json").then(function (ch) {
      state.chapter = ch; return ch;
    }, function () {
      return plainChapter(c).then(function (ch) { state.chapter = ch || { chapter: c, verses: [], missing: true }; return state.chapter; });
    }); });
  }
  /* Offline with the chapter not saved: build a text-only chapter from Bible versions saved on the Offline page (or any
     version file the browser still has), so a reader who downloaded only a version can read it (Dec 5, 2026). */
  function plainChapter(c) {
    var b = curBook(), ids = [];
    trList().concat(savedVersions()).forEach(function (id) { if (plainDir(id) && ids.indexOf(id) < 0) ids.push(id); });
    return Promise.all(ids.map(function (id) {
      return getJSON(plainDir(id) + "/" + b.id + ".json").then(function (bk) { return { id: id, ch: bk[String(c)] }; }, function () { return null; });
    })).then(function (got) {
      got = got.filter(function (g) { return g && g.ch; });
      if (!got.length) return null;
      var nums = {};
      got.forEach(function (g) { Object.keys(g.ch).forEach(function (v) { nums[v] = 1; }); });
      var verses = Object.keys(nums).map(Number).sort(function (a, b2) { return a - b2; }).map(function (v) {
        var t = {}; got.forEach(function (g) { if (g.ch[v]) t[g.id] = g.ch[v]; });
        return { v: v, texts: t };
      });
      var live = {}; got.forEach(function (g) { live[g.id] = true; });
      return { chapter: c, verses: verses, plain: true, plainIds: got.map(function (g) { return g.id; }), live: live };
    });
  }
  /* [MODES] a verse or range: from verse.php (only those verses' data), or sliced from chapters already in
     memory, or, with no verse.php (local preview) or offline with the chapters saved, from the chapter files. */
  function loadVerses(r) {
    var slug = curBook().slug, fulls = [];
    for (var c = r.c1; c <= r.c2; c++) fulls.push("data/" + slug + "/" + c + ".json");
    $("parallel").innerHTML = '<p class="loading">Loading…</p>';
    var fromFiles = function () { return Promise.all(fulls.map(function (f) { return getJSON(f); })).then(function (ds) { return sliceRange(ds, r); }); };
    var url = "verse.php?b=" + encodeURIComponent(slug) + "&c=" + r.c1 + "&v=" + r.v1 + (r.mode === "range" ? "&c2=" + r.c2 + "&v2=" + r.v2 : "");
    var p = fulls.every(function (f) { return cache[f]; }) ? fromFiles() : getJSON(url).catch(fromFiles);
    return p.then(function (ch) {
      if (!ch || !ch.verses || !ch.verses.length) throw new Error("empty");
      state.chapter = ch; return ch;
    }).catch(function () {
      state.chapter = { chapter: r.c1, verses: [], missing: true }; return state.chapter;
    });
  }
  function sliceRange(ds, r) {   // the same shape verse.php returns
    var d1 = ds[0], d2 = ds[ds.length - 1];
    if (!d1 || !d1.verses || !d1.verses.length) return { chapter: r.c1, verses: [], missing: true };
    var nums = function (d) { return ((d && d.verses) || []).map(function (x) { return x.v; }); };
    var vlist = nums(d1), vlist2 = nums(d2);
    var clampV = function (v, list) { if (v > list[list.length - 1]) return list[list.length - 1]; for (var i = 0; i < list.length; i++) if (list[i] >= v) return list[i]; return list[list.length - 1]; };
    var c1 = r.c1, c2 = r.c1 + ds.length - 1, v1 = clampV(r.v1, vlist), v2 = clampV(r.v2, vlist2);
    if (c2 === c1 && v2 < v1) v2 = v1;
    var a = c1 * 1000 + v1, z = c2 * 1000 + v2, verses = [];
    ds.forEach(function (d, i) {
      var cc = c1 + i;
      ((d && d.verses) || []).forEach(function (x) { var k = cc * 1000 + x.v; if (k >= a && k <= z && verses.length < 200) { x.c = cc; verses.push(x); } });
    });
    var last = verses[verses.length - 1];
    var ids = [];
    ds.forEach(function (d) {
      Object.keys((d && d.intro) || {}).forEach(function (k) { if (ids.indexOf(k) < 0) ids.push(k); });
      ((d && d.verses) || []).forEach(function (x) { Object.keys(x.comm || {}).forEach(function (k) { if (ids.indexOf(k) < 0) ids.push(k); }); });
    });
    var notes = {};
    ids.forEach(function (cid) {
      var list = [], first = verses[0];
      if (!(first.comm && first.comm[cid])) {
        var b = commForIn(d1, cid, v1, c1);
        if (b && b.intro) list.push({ c: c1, v: 0, html: b.html, covers: true, intro: true });
        else if (b) list.push({ c: c1, v: b.verse.v, range: b.range, html: b.html, covers: b.covers, preceding: true });
      }
      verses.forEach(function (x) {
        if (x.comm && x.comm[cid]) list.push({ c: x.c, v: x.v, range: (x.commRange && x.commRange[cid]) || (x.c + ":" + x.v), html: x.comm[cid], covers: true });
      });
      if (list.length) notes[cid] = list;
    });
    return { chapter: c1, lang: d1.lang, verseOnly: true, range: { c1: c1, v1: v1, c2: last.c, v2: last.v },
      verses: verses, vlist: vlist, vlist2: vlist2, comms: Object.keys(notes), notes: notes };
  }

  function neighborBook(d) {
    var bs = meta.books || [], b = curBook();
    for (var i = 0; i < bs.length; i++) if (bs[i].slug === b.slug) return bs[i + d] || null;
    return null;
  }
  function stepChapter(d) {
    var b = curBook(), n = state.c + d;
    if (n >= 1 && n <= b.chapters) return go(n, firstV());
    var nb = neighborBook(d);
    if (nb) go(d > 0 ? 1 : nb.chapters, firstV(), "", nb.slug);
  }
  function buildChapterSelect() {   /* [MODES] the passage box replaced the book and chapter menus */
    $("edWrap").hidden = curBook().t === "ot";
  }

  /* ---------- selections ---------- */
  function trList() {
    var all = (meta.translations || []).map(function (t) { return t.id; });
    // Default (Dick, Dec 4, 2026): KJV, NIV, NASB, ESV. Where the licensed ones can't load (offline, preview), KJV + BSB.
    var sel = (state.tr || I18N.defaultTr()).filter(function (id) { return all.indexOf(id) >= 0; });
    if (sel.length < 1) sel.push(((meta.translations || []).filter(function (t) { return (t.lang || "en") === String(I18N.lang).split("-")[0]; })[0] || {}).id || all[0]);
    var out = all.filter(function (id) { return sel.indexOf(id) >= 0; }).slice(0, 4);
    // the interface language's own translations come first (Spanish columns lead on the Spanish site)
    var mine = function (id) { var t = (meta.translations || []).filter(function (x) { return x.id === id; })[0]; return t && (t.lang || "en") === String(I18N.lang).split("-")[0] ? 0 : 1; };
    var pref = I18N.defaultTr(), rank = function (id) { var k = pref.indexOf(id); return k < 0 ? 99 : k; };
    return out.map(function (id, i) { return [mine(id), mine(id) ? i : rank(id), i, id]; })
      .sort(function (a, b) { return a[0] - b[0] || a[1] - b[1] || a[2] - b[2]; }).map(function (x) { return x[3]; });
  }
  /* ---------- licensed translations, fetched live through the site's api.php ---------- */
  var LIVE = [
    { id: "NIV", name: "New International Version (2011)", live: true,
      notice: "Scripture quotations marked NIV are taken from the Holy Bible, New International Version®, NIV®. Copyright © 1973, 1978, 1984, 2011 by Biblica, Inc.™ Used by permission. All rights reserved worldwide." },
    { id: "NASB", name: "New American Standard Bible (1995)", live: true,
      notice: "Scripture quotations marked NASB are taken from the (NASB®) New American Standard Bible®, Copyright © 1960, 1971, 1977, 1995 by The Lockman Foundation. Used by permission. All rights reserved. lockman.org" },
    { id: "ESV", name: "English Standard Version", live: true,
      notice: "Scripture quotations marked ESV are from the ESV® Bible (The Holy Bible, English Standard Version®), © 2001 by Crossway, a publishing ministry of Good News Publishers. Used by permission. All rights reserved. The ESV text may not be quoted in any publication made available to the public by a Creative Commons license. The ESV may not be translated into any other language." },
    { id: "CSB", name: "Christian Standard Bible", live: true,
      notice: "Scripture quotations marked CSB have been taken from the Christian Standard Bible®, Copyright © 2017 by Holman Bible Publishers. Used by permission. Christian Standard Bible® and CSB® are federally registered trademarks of Holman Bible Publishers." },
    { id: "NKJV", name: "New King James Version", live: true,
      notice: "Scripture marked NKJV is taken from the New King James Version®. Copyright © 1982 by Thomas Nelson. Used by permission. All rights reserved." },
    { id: "NLT", name: "New Living Translation", live: true,
      notice: "Scripture quotations marked NLT are taken from the Holy Bible, New Living Translation, copyright © 1996, 2004, 2015 by Tyndale House Foundation. Used by permission of Tyndale House Publishers, Carol Stream, Illinois 60188. All rights reserved." },
    { id: "NASB20", name: "New American Standard Bible (2020)", live: true,
      notice: "Scripture quotations marked NASB 2020 are taken from the (NASB®) New American Standard Bible®, Copyright © 1960, 1971, 1977, 1995, 2020 by The Lockman Foundation. Used by permission. All rights reserved. lockman.org" },
    { id: "CEV", name: "Contemporary English Version", live: true,
      notice: "Scripture quotations marked CEV are from the Contemporary English Version, Second Edition, Copyright © 2006 American Bible Society. Used by permission. All rights reserved." },
    { id: "GNT", name: "Good News Translation", live: true,
      notice: "Scripture quotations marked GNT are from the Good News Translation® (Today’s English Version, Second Edition), Copyright © 1992 American Bible Society. Used by permission. All rights reserved." },
    // More public-domain English Bibles from eBible.org (Dick, Dec 20, 2026: every public-domain Bible of sound scholarship)
    { id: "MSB", name: "Majority Standard Bible (2025)", live: true, notice: "Majority Standard Bible (Berean Bible Translation Committee): dedicated to the public domain." },
    { id: "RV1885", name: "Revised Version (1885)", live: true, notice: "Revised Version (1881–1885): public domain." },
    { id: "WBS", name: "Webster Bible (1833)", live: true, notice: "Noah Webster’s revision of the King James Version (1833): public domain." },
    { id: "BBE", name: "Bible in Basic English (1965)", live: true, notice: "The Bible in Basic English (1949/1965): distributed as public domain; check the law in your country before reprinting." },
    { id: "ASVBT", name: "American Standard Version, Byzantine Text (1901)", live: true, notice: "American Standard Version conformed to the Byzantine Text New Testament (eBible.org): public domain." },
    { id: "JPS1917", name: "JPS Tanakh (1917; Old Testament)", live: true, notice: "The Holy Scriptures according to the Masoretic Text (Jewish Publication Society, 1917): public domain. Text from Sefaria." },
    { id: "ROTH", name: "Rotherham’s Emphasized Bible (1902)", live: true, notice: "The Emphasised Bible by J. B. Rotherham (1902): public domain." },
    { id: "WEY", name: "Weymouth New Testament (1903)", live: true, notice: "Richard Francis Weymouth, The New Testament in Modern Speech (1903): public domain." },
    { id: "NOY", name: "Noyes Translation (1869; New Testament, Job, Psalms, Prophets)", live: true, notice: "George R. Noyes’ translations (1846–1869): public domain." },
    { id: "TYN", name: "Tyndale Bible (1525–1530; New Testament, Pentateuch, Jonah)", live: true, notice: "William Tyndale’s translations (1525–1530): public domain." },
    { id: "VULG", name: "Biblia Sacra Vulgata (Clementine, 1592)", live: true, lang: "la", notice: "Clementine Vulgate (1592): public domain." },
    { id: "HEBM", name: "תנ״ך עברית מודרנית (Modern Hebrew Bible)", live: true, lang: "he", notice: "Modern Hebrew Bible (eBible.org): public domain." },
    { id: "LUT1545", name: "Luther 1545 (heutige Rechtschreibung)", live: true, lang: "de", notice: "Luther 1545, Bolsinger’s modern-spelling edition: public domain." },
    { id: "RV1865", name: "Reina-Valera 1865 (Spanish)", live: true, lang: "es", notice: "Reina-Valera 1865: public domain." },
    { id: "MARTIN", name: "Bible David Martin (1744)", live: true, lang: "fr", notice: "Bible David Martin (1744): public domain." },
    { id: "ITAFB", name: "Bibbia della libertà (Italian Freedom Bible)", live: true, lang: "it", notice: "Bibbia della libertà italiana (eBible.org): public domain." },
    { id: "KOR1910", name: "성경전서 1911 (Korean Bible 1910)", live: true, lang: "ko", notice: "Korean Bible, 1910 translation (eBible.org): public domain. A few verses are missing from this text." },
    // Dec 20, 2026 (Dick: add every public-domain or freely licensed Bible found): CrossWire SWORD and eBible.org texts
    { id: "ACV", name: "A Conservative Version (2005)", live: true, notice: "A Conservative Version (Walter L. Porter): public domain." },
    { id: "NHEB", name: "New Heart English Bible (2010)", live: true, notice: "New Heart English Bible: public domain." },
    { id: "CPDV", name: "Catholic Public Domain Version (2009)", live: true, notice: "Catholic Public Domain Version (Ronald L. Conte Jr.): public domain." },
    { id: "ANDERSON", name: "Anderson New Testament (1864)", live: true, notice: "Henry T. Anderson, The New Testament (1864): public domain." },
    { id: "GODBEY", name: "Godbey New Testament (1902)", live: true, notice: "W. B. Godbey, Translation of the New Testament (1902): public domain." },
    { id: "HAWEIS", name: "Haweis New Testament (1795)", live: true, notice: "Thomas Haweis, The New Testament (1795): public domain." },
    { id: "MONTGOMERY", name: "Montgomery New Testament (1924)", live: true, notice: "Helen Barrett Montgomery, The Centenary Translation of the New Testament (1924): public domain." },
    { id: "TWENTIETH", name: "Twentieth Century New Testament (1904)", live: true, notice: "The Twentieth Century New Testament (1904): public domain." },
    { id: "WORSLEY", name: "Worsley New Testament (1770)", live: true, notice: "John Worsley, The New Testament (1770): public domain." },
    { id: "MURDOCK", name: "Murdock New Testament, from the Syriac Peshitta (1851)", live: true, notice: "James Murdock, The New Testament … from the Syriac Peshito (1851): public domain." },
    { id: "ETHERIDGE", name: "Etheridge New Testament, from the Syriac Peshitta (1849)", live: true, notice: "J. W. Etheridge, The Peschito Syriac New Testament (1849): public domain." },
    { id: "DIAGLOTT", name: "Emphatic Diaglott (1864; New Testament)", live: true, notice: "Benjamin Wilson, The Emphatic Diaglott (1864): public domain." },
    { id: "GHT", name: "Garth's Hyper-literal Translation (New Testament)", live: true, notice: "Garth's Hyper-literal Translation: public domain." },
    { id: "MENGE", name: "Menge-Bibel (1939)", live: true, lang: "de", notice: "Menge-Bibel (1939): distributed as public domain; check the law in your country before reprinting." },
    { id: "ZUR1931", name: "Zürcher Bibel (1931)", live: true, lang: "de", notice: "Zürcher Bibel (1931): distributed as public domain; check the law in your country before reprinting." },
    { id: "ELB1871", name: "Elberfelder Bibel (1871)", live: true, lang: "de", notice: "Elberfelder Bibel (1871): public domain." },
    { id: "TAFEL", name: "Tafelbibel (1911)", live: true, lang: "de", notice: "Tafelbibel (1911): public domain." },
    { id: "ALBRECHT", name: "Albrecht: Neues Testament und Psalmen (1926)", live: true, lang: "de", notice: "Ludwig Albrecht, Das Neue Testament (1926): public domain." },
    { id: "ALLIOLI", name: "Allioli-Bibel (1839)", live: true, lang: "de", notice: "Allioli-Bibel (1839): public domain." },
    { id: "GRUENEWALD", name: "Grünewald-Bibel (1924)", live: true, lang: "de", notice: "Grünewaldbibel (1924): public domain." },
    { id: "TORRESAMAT", name: "Torres Amat (1884)", live: true, lang: "es", notice: "La Sagrada Biblia, Torres Amat (1884): public domain." },
    { id: "PLATENSE", name: "Biblia Platense (Straubinger, 1951)", live: true, lang: "es", notice: "Biblia Platense, Mons. Juan Straubinger: distributed as public domain; check the law in your country before reprinting." },
    { id: "SCIO", name: "Scío de San Miguel, Nuevo Testamento (1797)", live: true, lang: "es", notice: "Felipe Scío, Nuevo Testamento (1797): public domain." },
    { id: "RV1858", name: "Reina-Valera, Nuevo Testamento (1858)", live: true, lang: "es", notice: "Reina-Valera Nuevo Testamento (1858): public domain." },
    { id: "CRAMPON", name: "Bible Crampon (1923)", live: true, lang: "fr", notice: "La Sainte Bible, Augustin Crampon (1923): public domain." },
    { id: "BBA", name: "Bible annotée (Bonnet et Bovet, 1900)", live: true, lang: "fr", notice: "La Bible annotée (1900): public domain." },
    { id: "KAHN", name: "Bible du Rabbinat (Zadoc Kahn, 1899; Ancien Testament)", live: true, lang: "fr", notice: "Bible du Rabbinat français, Zadoc Kahn: public domain." },
    { id: "GEN1669", name: "Nouveau Testament de Genève (1669)", live: true, lang: "fr", notice: "Le Nouveau Testament, Bible de Genève (1669): public domain." },
    { id: "OLTRAMARE", name: "Nouveau Testament Oltramare (1874)", live: true, lang: "fr", notice: "Le Nouveau Testament, Hugues Oltramare (1874): public domain." },
    { id: "STAPFER", name: "Nouveau Testament Stapfer (1889)", live: true, lang: "fr", notice: "Le Nouveau Testament, Edmond Stapfer (1889): public domain." },
    { id: "SYNODALE", name: "Version synodale (1921; NT et Psaumes)", live: true, lang: "fr", notice: "Version synodale (1921): public domain." },
    { id: "GLAIRE", name: "Vulgate de l’abbé Glaire (1873)", live: true, lang: "fr", notice: "La Sainte Bible, traduction Glaire (1873): public domain." },
    { id: "GIGUET", name: "Septante de Giguet (1872; Ancien Testament)", live: true, lang: "fr", notice: "La Sainte Bible, traduction de la Septante par P. Giguet (1872): public domain." },
    { id: "LEUVEN", name: "Leuvense Bijbel (1548)", live: true, lang: "nl", notice: "Leuvense Bijbel (1548): public domain." },
    { id: "GDANSKA", name: "Biblia Gdańska (1881)", live: true, lang: "pl", notice: "Biblia Gdańska (1881): public domain." },
    { id: "WUJEK", name: "Biblia Wujka (1911)", live: true, lang: "pl", notice: "Biblia ks. Jakuba Wujka (1911): public domain." },
    { id: "MAKARIJ", name: "Пятикнижие Моисея, пер. архим. Макария (1825)", live: true, lang: "ru", notice: "Пятикнижие, перевод архимандрита Макария: public domain." },
    { id: "VULGS", name: "Biblia Sacra Vulgata (Sixtina, 1590)", live: true, lang: "la", notice: "Sixtine Vulgate (1590): public domain." },
    { id: "TISCH", name: "Tischendorf, Novum Testamentum Graece (8th ed., 1872)", live: true, lang: "grc", notice: "Tischendorf’s Greek New Testament, 8th edition: public domain." },
    { id: "BENIRV", name: "ইন্ডিয়ান রিভাইজড ভার্সন (Bengali IRV)", live: true, lang: "bn", notice: "Indian Revised Version (IRV) Bengali © 2018–2019 Bridge Connectivity Solutions. Search-and-replace errors in the source text corrected by ReadingHisWord.com, 2026. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "BCV", name: "বাংলা সমকালীন সংস্করণ (Open Bengali Contemporary Version)", live: true, lang: "bn", notice: "Biblica® Open Bengali Contemporary Version © 2019, 2022 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "HCB", name: "Littafi Mai Tsarki, Sabon Rai Don Kowa (Hausa Contemporary Bible)", live: true, lang: "ha", notice: "Biblica® Open Hausa Contemporary Bible © 2009, 2020 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "OLCB", name: "Mokanda na Bomoi (Lingala Contemporary Bible)", live: true, lang: "ln", notice: "Biblica® Open Lingala Contemporary Bible © 2020 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "JUDSON", name: "မြန်မာ သမ္မာကျမ်းစာ (Judson Bible, 1835)", live: true, lang: "my", notice: "Judson Burmese Bible (1835): public domain." },
    // Our own AI translations of the whole Bible, public domain (Dick, Dec 22, 2026: "Publish all translated works"). Principles: /translations/
    { id: "UZLV", name: "Muqaddas Kitob: oʻzbekcha RHW tarjimasi (RHW Uzbek Liberty Version, 2026)", live: true, lang: "uz", notice: "Ibroniy, oromiy va yunon tillaridan sunʼiy intellekt (AI) yordamida qilingan yangi tarjima. Jamoat mulki (CC0): erkin oʻqing, nusxa oling va tarqating. · RHW Uzbek Liberty Version: a new AI translation from the Hebrew, Aramaic and Greek, essentially literal, public domain (CC0). How it was made: readinghisword.com/translations/" },
    { id: "KKLV", name: "Киелі Кітап: RHW қазақша «Бостандық» аудармасы (RHW Kazakh Liberty Version, 2026)", live: true, lang: "kk", notice: "Еврей, арамей және грек тілдерінен жасанды интеллект (AI) көмегімен жасалған жаңа аударма. Қоғамдық игілік (CC0): еркін оқыңыз, көшіріңіз және таратыңыз. · RHW Kazakh Liberty Version: a new AI translation from the Hebrew, Aramaic and Greek, essentially literal, public domain (CC0). How it was made: readinghisword.com/translations/" },
    { id: "KYLV", name: "Ыйык Китеп: RHW кыргызча «Эркиндик» котормосу (RHW Kyrgyz Liberty Version, 2026)", live: true, lang: "ky", notice: "Еврей, арамей жана грек тилдеринен жасалма интеллект (AI) жардамы менен жасалган жаңы котормо. Коомдук менчик (CC0): эркин окуңуз, көчүрүңүз жана таратыңыз. · RHW Kyrgyz Liberty Version: a new AI translation from the Hebrew, Aramaic and Greek, essentially literal, public domain (CC0). How it was made: readinghisword.com/translations/" },
    { id: "TGLV", name: "Китоби Муқаддас: Тарҷумаи тоҷикии RHW (RHW Tajik Liberty Version, 2026)", live: true, lang: "tg", notice: "Тарҷумаи нав аз забонҳои ибронӣ, оромӣ ва юнонӣ бо ёрии зеҳни сунъӣ (AI). Моликияти умумӣ (CC0): озодона хонед, нусха гиред ва паҳн кунед. · RHW Tajik Liberty Version: a new AI translation from the Hebrew, Aramaic and Greek, essentially literal, public domain (CC0). How it was made: readinghisword.com/translations/" },
    { id: "TKLV", name: "Mukaddes Kitap: RHW türkmençe «Erkinlik» terjimesi (RHW Turkmen Liberty Version, 2026)", live: true, lang: "tk", notice: "Ýewreý, arameý we grek dillerinden emeli aň (AI) kömegi bilen edilen täze terjime. Jemgyýetçilik eýeçiligi (CC0): erkin okaň, göçüriň we ýaýradyň. · RHW Turkmen Liberty Version: a new AI translation from the Hebrew, Aramaic and Greek, essentially literal, public domain (CC0). How it was made: readinghisword.com/translations/" },
    { id: "RVR1995", name: "Reina-Valera 1995 (Spanish)", live: true, lang: "es",
      notice: "Texto bíblico: Reina-Valera 95® © Sociedades Bíblicas Unidas, 1995. Used by permission." },
    { id: "RVR1909", name: "Reina-Valera 1909 (Spanish)", live: true, lang: "es", notice: "Reina-Valera 1909: public domain." },
    // Licensed Spanish and Portuguese texts on the site's API.Bible plan (Dick, Dec 17, 2026): offered, never a default
    { id: "LBLA", name: "La Biblia de las Américas (Spanish)", live: true, lang: "es",
      notice: "La Biblia de las Américas Copyright © 1986, 1995, 1997 by The Lockman Foundation Derechos Reservados All Rights Reserved" },
    { id: "NBLA", name: "Nueva Biblia de las Américas (Spanish)", live: true, lang: "es",
      notice: "Nueva Biblia de las Américas Copyright © 2005 by The Lockman Foundation La Habra, California 90631 Sociedad no comercial Derechos Reservados (All Rights Reserved) http://www.NuevaBiblia.com (Español) http://www.lockman.org (English) Versión de texto 2019 Texto derivado de La Biblia de las Américas © Copyright 1986, 1995, 1997 by The Lockman Foundation" },
    { id: "NTV", name: "Nueva Traducción Viviente (Spanish)", live: true, lang: "es",
      notice: "Santa Biblia, Nueva Traducción Viviente, copyright © 2010 by Tyndale House Foundation. Used by permission of Tyndale House Publishers, a Division of Tyndale House Ministries, Carol Stream, Illinois 60188. All rights reserved." },
    { id: "DHH", name: "Dios habla hoy, 4ª edición (Spanish)", live: true, lang: "es",
      notice: "Copyright: Dios habla hoy ®, Cuarta edición © Sociedades Bíblicas Unidas, 2023. Otras ediciones: 1966, 1970, 1979, 1983, 1994. Dios habla hoy ® es una marca registrada de Sociedades Bíblicas Unidas, y puede ser usada solamente bajo licencia." },
    { id: "JND", name: "Bible J.N. Darby (French)", live: true, lang: "fr", notice: "Bible J.N. Darby (1885): texte libre de droits." },
    { id: "LUT1912", name: "Lutherbibel 1912 (German)", live: true, lang: "de", notice: "Lutherbibel 1912: gemeinfrei (public domain)." },
    { id: "ELB1905", name: "Elberfelder Bibel 1905, unrevidiert (German)", live: true, lang: "de", notice: "Elberfelder Bibel (1905): gemeinfrei (public domain)." },
    { id: "OCCB", name: "当代译本 Chinese Contemporary Bible (Simplified)", live: true, lang: "zh",
      notice: "Biblica® Open Chinese Contemporary Bible™ (Simplified Script) Copyright © 1979, 2005, 2007, 2011, 2022 by Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "OCCBT", name: "當代譯本 Chinese Contemporary Bible (Traditional)", live: true, lang: "zh",
      notice: "Biblica® Open Chinese Contemporary Bible™ (Traditional Script) Copyright © 1979, 2005, 2007, 2012, 2023 by Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "BLT", name: "Bíblia Livre Para Todos (Portuguese)", live: true, lang: "pt",
      notice: "Bíblia Livre Para Todos © Dr. Jonathan Gallagher, CC BY-SA 4.0 (an exception to this site's CC0 dedication)." },
    { id: "ARA", name: "Almeida Revista e Atualizada (Portuguese)", live: true, lang: "pt",
      notice: "ARA © 1993 Sociedade Bíblica do Brasil." },
    { id: "ARC", name: "Almeida Revista e Corrigida (Portuguese)", live: true, lang: "pt",
      notice: "ARC © 2009 Sociedade Bíblica do Brasil. Todos os direitos reservados." },
    { id: "RC69", name: "Almeida Revista e Corrigida 1969 (Portuguese)", live: true, lang: "pt",
      notice: "RC69 © 1969 Sociedade Bíblica do Brasil. Todos os direitos reservados." },
    { id: "NAA", name: "Nova Almeida Atualizada (Portuguese)", live: true, lang: "pt",
      notice: "NAA © 2017 Sociedade Bíblica do Brasil." },
    { id: "NTLH", name: "Nova Tradução na Linguagem de Hoje (Portuguese)", live: true, lang: "pt",
      notice: "Nova Tradução na Linguagem de Hoje ® Copyright © 2000 Sociedade Bíblica do Brasil. Todos os direitos reservados." },
    { id: "TB", name: "Tradução Brasileira (Portuguese)", live: true, lang: "pt",
      notice: "TB © 1917, 2010 Sociedade Bíblica do Brasil. Todos os direitos reservados." },
    { id: "NVT", name: "Nova Versão Transformadora (Portuguese)", live: true, lang: "pt",
      notice: "Bíblia Sagrada, Nova Versão Transformadora © 2016 por Editora Mundo Cristão. Copyright atribuído a Tyndale House Foundation, 2021. Todos os direitos reservados." },
    { id: "DB1885", name: "Diodati 1885 (Italian)", live: true, lang: "it", notice: "Bibbia Diodati 1885: pubblico dominio (public domain)." },
    { id: "PCV1939", name: "Petrus Canisius 1939 (Dutch, Catholic)", live: true, lang: "nl", notice: "Petrus Canisiusvertaling (1939): distributed as public domain; check the law in your country before reprinting." },
    { id: "SV", name: "Statenvertaling (Dutch, 1637)", live: true, lang: "nl", notice: "Statenvertaling (1637, spelling 1917): publiek domein (public domain)." },
    { id: "UBG", name: "Uwspółcześniona Biblia Gdańska (Polish)", live: true, lang: "pl",
      notice: "Uwspółcześniona Biblia Gdańska © 2018 Fundacja Wrota Nadziei, CC BY-ND 4.0 (shown unchanged; an exception to this site's CC0 dedication)." },
    { id: "OPLNT", name: "Słowo Życia (Open Polish Living New Testament; New Testament only)", live: true, lang: "pl", notice: "Open Polish Living New Testament (Słowo Życia, otwarty dostęp) © 1991, 2005, 2016 Biblica, Inc. The original work by Biblica, Inc. is available for free at www.biblica.com and open.bible. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: headings omitted; KJV verse numbering." },
    { id: "ALM1911", name: "Almeida 1911 (Portuguese)", live: true, lang: "pt", notice: "Bíblia Sagrada, tradução de João Ferreira de Almeida (reimpressão de 1911): domínio público (public domain)." },
    { id: "KP1905", name: "Біблія Куліша–Пулюя 1905 (Ukrainian)", live: true, lang: "uk", notice: "Біблія в перекладі П. Куліша та І. Пулюя (1905): суспільне надбання (public domain)." },
    { id: "ONPU", name: "Відкритий новий переклад українською 2022 (Ukrainian; New Testament only)", live: true, lang: "uk", notice: "Biblica® Open New Ukrainian Translation 2022, © Biblica, Inc., CC BY-SA 4.0 (an exception to this site's CC0 dedication)." },
    { id: "VI1934", name: "Kinh Thánh 1934 (Vietnamese)", live: true, lang: "vi", notice: "Kinh Thánh, Bản Truyền Thống 1925/1934: distributed as public domain; check the law in your country before reprinting. Garbled letters in nine verses of the source text (such as Matthew 6:10 and Isaiah 55:8) corrected by ReadingHisWord.com, 2026." },
    { id: "OVCB", name: "Kinh Thánh Hiện Đại (Vietnamese Contemporary Bible)", live: true, lang: "vi", notice: "Biblica® Open Vietnamese Contemporary Bible™ © 1982, 1987, 1994, 2005, 2015 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "LSG", name: "Louis Segond 1910 (French)", live: true, lang: "fr", notice: "Bible Louis Segond (1910) : domaine public (public domain)." },
    { id: "OST", name: "Ostervald 1877 (French)", live: true, lang: "fr", notice: "Bible Ostervald (révision de 1877) : domaine public (public domain)." },
    { id: "PGR", name: "Perret-Gentil et Rilliet (French)", live: true, lang: "fr", notice: "Bible Perret-Gentil (AT, 1847) et Rilliet (NT, 1858) : domaine public (public domain)." },
    { id: "SBL", name: "Sainte Bible libre pour le monde (French)", live: true, lang: "fr", notice: "Sainte Bible libre pour le monde (eBible.org) : domaine public (public domain)." },
    { id: "CUVS", name: "和合本 Chinese Union Version (Simplified)", live: true, lang: "zh", notice: "和合本 Chinese Union Version (1919): public domain." },
    { id: "CUVT", name: "和合本 Chinese Union Version (Traditional)", live: true, lang: "zh", notice: "和合本 Chinese Union Version (1919): public domain. 本站僅在指獨一真神的「神」字前保留敬空（擡頭）；原始資料在別神、神像、神蹟、神人等處也加了空格，另有破折號後的多餘空格，本站已在 253 節經文中刪除。 This site keeps the honorific space only before 神 meaning God; the source text also had it before other gods, idols, 神蹟 (miracles) and 神人, and after some dashes, and this site removed those in 253 verses." },
    { id: "WCB", name: "世界中文圣经 World Chinese Bible", live: true, lang: "zh", notice: "世界中文圣经 World Chinese Bible (eBible.org): public domain." },
    { id: "FEB", name: "免费的易读圣经 Free Easy-to-read Bible (Chinese; New Testament only)", live: true, lang: "zh", notice: "免费的易读圣经 Free Easy-to-read Bible © 2022 Free Bible Ministry, Inc. (www.freebibleministry.org), developed from the Free Bible Version. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: footnotes omitted; KJV verse numbering." },
    { id: "RIV", name: "Riveduta 1927 (Italian)", live: true, lang: "it", notice: "Bibbia Riveduta (Luzzi, 1927): pubblico dominio (public domain)." },
    { id: "OGI", name: "Біблія Огієнка (Ukrainian)", live: true, lang: "uk", notice: "Біблія в перекладі Івана Огієнка: distributed as public domain; check the law in your country before reprinting." },
    { id: "UFB", name: "Біблія свободи (Ukrainian Freedom Bible)", live: true, lang: "uk", notice: "Біблія свободи (eBible.org): суспільне надбання (public domain)." },
    { id: "TKW", name: "Textbibel 1899 (German)", live: true, lang: "de", notice: "Textbibel von Kautzsch und Weizsäcker (1899): gemeinfrei (public domain)." },
    { id: "OV", name: "OpenVertaling (Dutch)", live: true, lang: "nl", notice: "OpenVertaling (eBible.org): publiek domein (public domain)." },
    { id: "BPM", name: "Bíblia Portuguesa Mundial (Portuguese)", live: true, lang: "pt", notice: "Bíblia Portuguesa Mundial (eBible.org): domínio público (public domain)." },
    { id: "ONBVP", name: "Open Nova Bíblia Viva (Portuguese)", live: true, lang: "pt", notice: "Open Nova Bíblia Viva © 2007, 2010 Biblica, Inc. The original work by Biblica, Inc. is available for free at www.biblica.com and open.bible. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: headings, psalm titles and footnotes omitted; KJV verse numbering." },
    { id: "BES", name: "La Biblia en Español Sencillo (Spanish)", live: true, lang: "es", notice: "La Biblia en Español Sencillo (eBible.org): dominio público (public domain)." },
    { id: "BLM", name: "Santa Biblia libre para el mundo (Spanish)", live: true, lang: "es", notice: "Santa Biblia libre para el mundo (eBible.org): dominio público (public domain)." },
    { id: "BLL", name: "Santa Biblia libre Latinoamericana (Spanish)", live: true, lang: "es", notice: "Santa Biblia libre Latinoamericana (eBible.org): dominio público (public domain)." },
    { id: "ONBV", name: "Open Nueva Biblia Viva (Spanish)", live: true, lang: "es", notice: "Open Nueva Biblia Viva © 2006, 2008 Biblica, Inc. The original work by Biblica, Inc. is available for free at www.biblica.com and open.bible. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: section headings and footnotes omitted; KJV verse numbering." },
    { id: "PDDPT", name: "Palabra de Dios para ti (Spanish)", live: true, lang: "es", notice: "Palabra de Dios para ti © 2020 Asociación Bíblica Latinoamericana. Licensed under CC BY 4.0 (an exception to this site’s CC0 dedication). Changes: headings, footnotes and Strong’s tags omitted; KJV verse numbering; omission brackets removed. The licensor does not necessarily endorse these changes." },
    { id: "ONEN", name: "Neno: Biblia Takatifu (Swahili)", live: true, lang: "sw", notice: "Biblica® Open Kiswahili Contemporary Version (Neno) © 1984, 1989, 2009, 2015 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "SWLV", name: "Biblia Takatifu: Tafsiri ya RHW «Uhuru» (RHW Swahili Liberty Version, 2026)", live: true, lang: "sw", notice: "Tafsiri mpya kutoka Kiebrania, Kiaramu na Kigiriki, iliyofanywa kwa msaada wa akili bandia (AI). Mali ya umma (CC0): soma, nakili na sambaza bila malipo. · RHW Swahili Liberty Version: a new AI translation from the Hebrew, Aramaic and Greek, essentially literal, public domain (CC0). How it was made: readinghisword.com/translations/" },
    { id: "BIBLA", name: "Bib La 1985 (Haitian Creole)", live: true, lang: "ht", notice: "Bib La (1985): domèn piblik (public domain)." },
    { id: "BSA", name: "Bib Sen An (Haitian Creole)", live: true, lang: "ht", notice: "Bib Sen An, CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "IRV", name: "इंडियन रिवाइज्ड वर्जन (Hindi IRV)", live: true, lang: "hi", notice: "Indian Revised Version (Hindi) © Bridge Connectivity Solutions, CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "HCV", name: "सरल हिन्दी बाइबल (Hindi Contemporary Version)", live: true, lang: "hi", notice: "Biblica® Open Hindi Contemporary Version™ © 1978, 2009, 2016, 2019 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "TAIRV", name: "இண்டியன் ரிவைஸ்டு வெர்ஸன் (Tamil IRV)", live: true, lang: "ta", notice: "Indian Revised Version (Tamil) © 2017, 2019 Bridge Connectivity Solutions, CC BY-SA 4.0 (an exception to this site’s CC0 dedication). The text here follows the IRV except in these verses, where this site corrected evident typos in the IRV text (doubled letters, repeated words, misspelled words, stray punctuation and stray verse numbers, many of them in the names கர்த்தர் and யெகோவா): Gen 1:2; 2:1; 3:7; 9:26; 24:48; 36:24; Exod 6:26; 16:7, 23; 20:7; 30:37; Lev 16:8–9, 13; 23:11, 17; Num 6:12; 8:7; 20:13; 23:13; 31:3, 28; Deut 10:16; 13:18; Josh 3:9; 15:11; 1 Sam 1:28; 25:26; 2 Sam 1:19; 5:20; 23:16; 1 Kgs 1:21; 8:13; 10:21; 19:10; 2 Kgs 4:7; 10:16; 19:1; 20:1–5, 8–9, 18–19; 21:5, 7, 9, 12; 22:4, 13, 15, 17–18, 20; 2 Chr 3:14; Ps 7:17; 31:6; 96:5; 132:17; Song 7:9; Isa 65:5; Jer 4:4; 13:23; 28:9; Ezek 12:19; 32:26; 34:30; Mic 5:7; Zech 14:13; Matt 4:10; 20:28; 25:35; 28:6; Mark 3:17; Luke 1:46; 2:38; 16:24; 17:5; 19:8; John 10:31; 11:26; 14:27; 20:2; Acts 1:1; 2:25; 8:24; 9:4, 27; 14:3; 15:16; 20:9; 21:20; Rom 8:36; 9:18; 10:20; 15:11; 1 Cor 1:30; 2:8; 6:14; 7:35; 10:9; 2 Cor 10:17; Eph 5:19; Col 3:16; 1 Thess 1:6; 1 Tim 1:20; 2 Tim 1:8; 2:22; 4:2; Heb 8:11; 12:14; 1 John 3:9; Rev 1:10; 14:13; 21:5. This site also removes the speaker labels (மணவாளன், மணவாளி) in the Song of Songs and the stanza letters in Psalm 119 that the IRV runs into the ends of verses, and, throughout, the stray doubled consonant the IRV left where கர்த்தர் was changed to யெகோவா or before a word that does not take it (e.g. அதைக் யெகோவாவுடைய → அதை யெகோவாவுடைய; அதைக் திருடர்களுடைய → அதைத் திருடர்களுடைய)." },
    { id: "OTCV", name: "திறந்தநிலை தமிழ் சமகால பதிப்பு (Open Indian Tamil Contemporary Version)", live: true, lang: "ta", notice: "Open Indian Tamil Contemporary Version (திறந்தநிலை தமிழ் சமகால பதிப்பு) © 2005, 2020, 2022 Biblica, Inc. The original work by Biblica, Inc. is available for free at www.biblica.com and open.bible. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: headings and footnotes omitted; psalm titles placed in verse 1; KJV verse numbering." },
    { id: "TEIRV", name: "ఇండియన్ రివైజ్డ్ వెర్షన్ (Telugu IRV)", live: true, lang: "te", notice: "Indian Revised Version (Telugu) © 2017, 2019 Bridge Connectivity Solutions, CC BY-SA 4.0 (an exception to this site’s CC0 dedication). The text here follows the IRV except in these verses, where this site corrected evident errors in the IRV text (a garbled word, stray verse numbers, a reversed name, and words placed under the wrong verse number): 2 Sam 3:7; 6:1–2; Matt 17:20–21; 18:5, 10–12; 23:13–14; Mark 7:15–16; 11:25–26; Luke 17:35–37; Acts 8:37–38; 15:33–34; 28:28–29; 1 Cor 3:6." },
    { id: "OTSA", name: "ఉచిత తెలుగు సమకాలీన అనువాదం (Open Telugu Contemporary Version)", live: true, lang: "te", notice: "Open Telugu Contemporary Version (ఉచిత తెలుగు సమకాలీన అనువాదం) © 1976, 1990, 2022, 2024 Biblica, Inc. The original work by Biblica, Inc. is available for free at www.biblica.com and open.bible. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: headings and footnotes omitted; psalm titles placed in verse 1; KJV verse numbering." },
    { id: "OAB", name: "የአማርኛ ULB (የተሻሻለ) — Amharic Unlocked Literal Bible, Revised", live: true, lang: "am", notice: "የአማርኛ ULB (የተሻሻለ) — Amharic Unlocked Literal Bible, Revised. Based on the Amharic Unlocked Literal Bible v7.2; original work available at https://door43.org/. License: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), an exception to this site’s CC0 dedication. Revised by ReadingHisWord.com: Joshua, Isaiah, Jeremiah and Ezekiel (whole books) and Deuteronomy 2–4, 9–12 and 14 newly translated from the Hebrew; the divine name ያህዌ rendered እግዚአብሔር throughout (1,567 verses); Job 4, 8, 25, 31, Psalm 136, Matthew 1 and John 3 newly translated; a few evident errors corrected. Not endorsed by Door43." },
    { id: "AMLV", name: "መጽሐፍ ቅዱስ፦ የRHW «ነጻነት» ትርጉም (RHW Amharic Liberty Version, 2026)", live: true, lang: "am", notice: "ከዕብራይስጥ፣ ከአራማይክና ከግሪክ በሰው ሠራሽ አስተውሎት (AI) እገዛ የተዘጋጀ አዲስ ትርጉም። የሕዝብ ንብረት ነው (CC0)፤ በነጻ ያንብቡ፣ ይቅዱ፣ ያሰራጩ። · RHW Amharic Liberty Version: a new AI translation from the Hebrew, Aramaic and Greek, essentially literal, public domain (CC0). How it was made: readinghisword.com/translations/" },
    { id: "OYCB", name: "Bíbélì Mímọ́ ní Èdè Yorùbá Òde-Òní (Yoruba Contemporary Bible)", live: true, lang: "yo", notice: "Biblica® Open Yoruba Contemporary Bible™ © 2009, 2017 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). One misprint corrected by ReadingHisWord.com (Acts 16:31)." },
    { id: "ASD", name: "Ang Salita ng Diyos (Tagalog Contemporary Bible)", live: true, lang: "tl", notice: "Biblica® Open Ang Salita ng Diyos™ © 2009, 2011, 2014, 2025 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." },
    { id: "ADB", name: "Ang Dating Biblia (1905)", live: true, lang: "tl" },
    { id: "SYN", name: "Синодальный перевод (1876)", live: true, lang: "ru" },
    { id: "FB", name: "Библия свободы (Russian Freedom Bible)", live: true, lang: "ru" },
    { id: "UMK", name: "مۇقەددەس كالام (Uyghur Bible, Arabic script)", live: true, lang: "ug", notice: "مۇقەددەس كالام (Muqeddes Kalam, Arabic script) © 2010 Mukeddes Kalam – Uyghur Bible Translation Committee. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: KJV verse numbering; notes and headings omitted; Psalm 77:10 and 77:20, missing from the eBible edition, supplied from the same translation’s Cyrillic edition." },
    { id: "UMKL", name: "Muqeddes Kalam (Uyghur Bible, Latin script)", live: true, lang: "ug", notice: "Muqeddes Kalam (Latin script) © 2010 Mukeddes Kalam – Uyghur Bible Translation Committee. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication). Changes: KJV verse numbering; notes and headings omitted; Psalm 77:10 and 77:20, missing from the eBible edition, supplied from the same translation’s Cyrillic edition." },
    { id: "KRV", name: "개역한글판 (Korean Revised Version, 1961)", live: true, lang: "ko", notice: "개역한글판 (Korean Revised Version, 1961), 대한성서공회 (Korean Bible Society). The Korean Bible Society states that its copyright term (저작재산권 보호기간) expired on December 31, 2011. Check the law in your country before reprinting." },
    { id: "AVD", name: "ترجمة فاندايك (Smith–Van Dyck, Arabic)", live: true, lang: "ar", notice: "ترجمة سميث وفاندايك (1865): ملك عام (public domain)." },
    { id: "ONAV", name: "كتاب الحياة (Arabic Contemporary Version)", live: true, lang: "ar", notice: "Biblica® Open New Arabic Version (Ketab El Hayat) © 1988, 1997, 2012 Biblica, Inc. Licensed under CC BY-SA 4.0 (an exception to this site’s CC0 dedication)." }
  ];
  // Live translations need the server-side api.php (on the real site), not the private preview.
  var LIVE_OK = !/claude|claudeusercontent|localhost|127\.0\.0\.1/.test(location.hostname);
  function trShort(id) { return id === "NASB20" ? "NASB 2020" : id === "RVR1995" ? "RVR 1995" : id === "RVR1909" ? "RVR 1909" : id === "JND" ? "Darby (FR)" : id === "LUT1912" ? "Luther 1912" : id === "ELB1905" ? "Elberfelder" : id === "OCCB" ? "当代译本" : id === "OCCBT" ? "當代譯本" : id === "BLT" ? "Bíblia Livre" : id === "DB1885" ? "Diodati" : id === "PCV1939" ? "Canisius 1939" : id === "SV" ? "Statenvertaling" : id === "UBG" ? "Biblia Gdańska" : id === "ALM1911" ? "Almeida 1911" : id === "KP1905" ? "Куліш–Пулюй" : id === "ONPU" ? "НПУ 2022" : id === "VI1934" ? "KT 1934" : id === "OVCB" ? "Hiện Đại" : (TR_SHORT[id] || id); }
  var TR_SHORT = {"AMLV": "Liberty (am)", "SWLV": "Liberty (sw)", "UZLV": "Liberty (uz)", "KKLV": "Liberty (kk)", "KYLV": "Liberty (ky)", "TGLV": "Liberty (tg)", "TKLV": "Liberty (tk)", "ACV": "ACV", "NHEB": "NHEB", "CPDV": "CPDV", "ANDERSON": "Anderson", "GODBEY": "Godbey", "HAWEIS": "Haweis", "MONTGOMERY": "Montgomery", "TWENTIETH": "20th C.", "WORSLEY": "Worsley", "MURDOCK": "Murdock", "ETHERIDGE": "Etheridge", "DIAGLOTT": "Diaglott", "GHT": "GHT", "MENGE": "Menge", "ZUR1931": "Zürcher 1931", "ELB1871": "Elberf. 1871", "TAFEL": "Tafelbibel", "ALBRECHT": "Albrecht", "ALLIOLI": "Allioli", "GRUENEWALD": "Grünewald", "TORRESAMAT": "Torres Amat", "PLATENSE": "Straubinger", "SCIO": "Scío", "RV1858": "RV 1858", "CRAMPON": "Crampon", "BBA": "Bible annotée", "KAHN": "Zadoc Kahn", "GEN1669": "Genève 1669", "OLTRAMARE": "Oltramare", "STAPFER": "Stapfer", "SYNODALE": "Synodale", "GLAIRE": "Glaire", "GIGUET": "Giguet LXX", "LEUVEN": "Leuven 1548", "GDANSKA": "Gdańska 1881", "WUJEK": "Wujek", "MAKARIJ": "Макарий", "VULGS": "Sixtina", "TISCH": "Tischendorf", "BENIRV": "IRV বাংলা", "BCV": "BCV", "HCB": "HCB", "OLCB": "OLCB", "JUDSON": "Judson", "ASVBT": "ASV-BT", "JPS1917": "JPS 1917", "ROTH": "Rotherham", "WEY": "Weymouth", "NOY": "Noyes", "TYN": "Tyndale", "VULG": "Vulgata", "HEBM": "עברית", "LUT1545": "Luther 1545", "RV1865": "RV 1865", "MARTIN": "Martin", "ITAFB": "Libertà", "KOR1910": "1910", "MSB": "MSB", "RV1885": "RV", "WBS": "Webster", "BBE": "BBE", "LBLA": "LBLA", "NBLA": "NBLA", "NTV": "NTV", "DHH": "DHH", "ARA": "ARA", "ARC": "ARC", "RC69": "RC 1969", "NAA": "NAA", "NTLH": "NTLH", "TB": "TB", "NVT": "NVT", "TAIRV": "IRV தமிழ்", "TEIRV": "IRV తెలుగు", "KRV": "개역한글", "OAB": "ULB (የተሻሻለ)", "OYCB": "OYCB", "ASD": "ASD", "ADB": "ADB", "UMK": "كالام", "UMKL": "Kalam (latin)", "SYN": "СП", "FB": "Библия свободы", "ONBV": "Nueva Biblia Viva", "PDDPT": "Palabra de Dios para ti", "ONBVP": "Nova Bíblia Viva", "OTCV": "TCV தமிழ்", "OTSA": "TCV తెలుగు", "OPLNT": "Słowo Życia", "FEB": "易读圣经", "LSG": "Louis Segond 1910", "OST": "Ostervald", "PGR": "Perret-Gentil", "SBL": "Bible libre", "CUVS": "和合本", "CUVT": "和合本（繁）", "WCB": "世界中文圣经", "RIV": "Riveduta", "OGI": "Огієнко", "UFB": "Біблія свободи", "TKW": "Textbibel", "OV": "OpenVertaling", "BPM": "Bíblia Mundial", "BES": "Español Sencillo", "BLM": "Biblia Libre", "BLL": "Biblia Libre LA", "ONEN": "Neno", "BIBLA": "Bib La", "BSA": "Bib Sen An", "IRV": "IRV", "HCV": "सरल हिन्दी", "AVD": "فاندايك", "ONAV": "كتاب الحياة"};
  function isLive(id) { return LIVE.some(function (t) { return t.id === id; }); }
  // Public-domain Bibles kept on this server as study/<dir>/<Book>.json: read directly (not through api.php), so the
  // service worker can store them and they work offline once a book is saved (Dec 5, 2026, for readers in China).
  var LOCALDIR = {"AMLV": "amlv", "SWLV": "swlv", "UZLV": "uzlv", "KKLV": "kklv", "KYLV": "kylv", "TGLV": "tglv", "TKLV": "tklv", "ACV": "acv", "NHEB": "nheb", "CPDV": "cpdv", "ANDERSON": "anderson", "GODBEY": "godbey", "HAWEIS": "haweis", "MONTGOMERY": "montgomery", "TWENTIETH": "twenty", "WORSLEY": "worsley", "MURDOCK": "murdock", "ETHERIDGE": "etheridge", "DIAGLOTT": "diaglott", "GHT": "ght", "MENGE": "germenge", "ZUR1931": "gerzurcher", "ELB1871": "gerelb1871", "TAFEL": "gertafel", "ALBRECHT": "geralbrecht", "ALLIOLI": "gerallioli1839", "GRUENEWALD": "gergruenewald", "TORRESAMAT": "spatorresamat1884", "PLATENSE": "spaplatense", "SCIO": "spasciont", "RV1858": "spavnt", "CRAMPON": "frecrampon", "BBA": "freba", "KAHN": "frekhan", "GEN1669": "fregeneve1669", "OLTRAMARE": "freoltramare1874", "STAPFER": "frestapfer1889", "SYNODALE": "fresynodale1921", "GLAIRE": "frevulgglaire", "GIGUET": "frelxxgiguet", "LEUVEN": "nldleuv1548", "GDANSKA": "polgdanska", "WUJEK": "polwujek1911", "MAKARIJ": "rusmakarij", "VULGS": "vulgsistine", "TISCH": "tisch", "BENIRV": "benirv", "BCV": "benobcv", "HCB": "hausa", "OLCB": "lingala", "JUDSON": "judson", "ASVBT": "asvbt", "JPS1917": "jps1917", "ROTH": "rotherham", "WEY": "weymouth", "NOY": "noyes", "TYN": "tyndale", "VULG": "vulgate", "HEBM": "hebmod", "LUT1545": "luther1545", "RV1865": "rv1865", "MARTIN": "martin1744", "ITAFB": "itafb", "KOR1910": "kor1910", "MSB": "msb", "RV1885": "rv1885", "WBS": "webster", "BBE": "bbe", "SV": "sv", "ALM1911": "alm", "KP1905": "kp", "LSG": "lsg", "OST": "ost", "PGR": "pgr", "SBL": "sbl", "CUVS": "cuvs", "CUVT": "cuvt", "WCB": "wcb", "RIV": "riv", "OGI": "ogi", "UFB": "ufb", "TKW": "tkw", "OV": "ov", "BPM": "bpm", "BES": "bes", "BLM": "blm", "BLL": "bll", "BIBLA": "bibla", "AVD": "avd",
    // Dec 5, 2026: the free (public-domain and open-licence) versions that used to come only through API.Bible, now as
    // files from eBible.org. A book a file lacks (BLT's Old Testament, Canisius' Daniel) still comes through api.php.
    "RVR1909": "rv1909", "JND": "jnd", "LUT1912": "lut1912", "ELB1905": "elb1905", "OCCB": "occb", "OCCBT": "occbt", "BLT": "blt", "DB1885": "db1885",
    "PCV1939": "pcv1939", "UBG": "ubg", "ONPU": "onpu", "VI1934": "vi1934", "OVCB": "ovcb", "ONEN": "onen", "BSA": "bsa", "IRV": "irv", "HCV": "hcv", "ONAV": "onav", "TAIRV": "tairv", "TEIRV": "teirv", "KRV": "krv", "OAB": "oab", "OYCB": "oycb", "ASD": "asd", "ADB": "adb",
    "SYN": "syn", "FB": "rusfb", "ONBV": "spaonbv", "PDDPT": "pddpt", "ONBVP": "poronbv", "OTCV": "otcv", "OTSA": "otsa", "OPLNT": "oplnt", "FEB": "feb", "UMK": "umk", "UMKL": "umkl"};
  // The Bibles built into the chapter data, also as plain per-book files, so any free version can be downloaded on its own
  var BUILTINDIR = {"KJV": "kjv", "BSB": "bsb", "WEB": "web", "ASV": "asv", "YLT": "ylt", "Darby": "darby", "Geneva": "geneva", "DRC": "drc"};
  function plainDir(id) { return LOCALDIR[id] || BUILTINDIR[id] || null; }
  // Footnotes for our own Bibles (passages in the KJV but not in the critical text): <dir>/notes.json, {book: {"17:21": note}}
  function bibleNotes(dir) { return /^[a-z]{2,3}lv$/.test(dir) ? getJSON(dir + "/notes.json").catch(function () { return {}; }) : Promise.resolve({}); }
  function fnHtml(x, id) { var n = x.notes && x.notes[id]; return n ? '<sup class="fn-m" aria-hidden="true">*</sup><small class="fn">* ' + esc(n) + "</small>" : ""; }
  function savedVersions() { try { var v = JSON.parse(localStorage.getItem("rhw.app.saved") || "{}").versions || {}; return Object.keys(v); } catch (e) { return []; } }
  function ensureLive() {
    var ch = state.chapter, b = curBook();
    if (!LIVE_OK || !ch || !ch.verses || !ch.verses.length) return Promise.resolve();
    var need = trList().filter(function (id) { return isLive(id) && !(ch.live && ch.live[id]); });
    // [MODES] chapter mode asks for the chapter; verse and range modes ask for just their verses
    var reqs = [];
    if (!ch.verseOnly) reqs.push({ c: state.c, q: "" });
    else {
      var rg = ch.range || { c1: state.c, v1: ch.verses[0].v, c2: state.c, v2: ch.verses[0].v };
      for (var c = rg.c1; c <= rg.c2; c++) {
        var a = c === rg.c1 ? rg.v1 : 1;
        var z = c === rg.c2 ? rg.v2 : c === rg.c1 ? (ch.vlist || [])[(ch.vlist || []).length - 1] || 0 : 0;
        reqs.push({ c: c, q: a === 1 && !z ? "" : "&v=" + a + (z > a ? "&v2=" + z : "") });
      }
    }
    return Promise.all(need.map(function (id) {
      if (LOCALDIR[id]) {
        return Promise.all([getJSON(LOCALDIR[id] + "/" + b.id + ".json"), bibleNotes(LOCALDIR[id])]).then(function (got) {
          var book = got[0], nb = got[1][b.id] || {};
          if (state.chapter !== ch) return;
          ch.verses.forEach(function (x) { var t = book[String(x.c || state.c)] && book[String(x.c || state.c)][x.v]; if (t) { x.texts = x.texts || {}; x.texts[id] = t; var n = nb[(x.c || state.c) + ":" + x.v]; if (n) { x.notes = x.notes || {}; x.notes[id] = n; } } });
          ch.live = ch.live || {}; ch.live[id] = true;
        }).catch(function () { return viaApi(id); });
      }
      return viaApi(id);
    }));
    function viaApi(id) {
      return Promise.all(reqs.map(function (rq) {
        return getJSON("api.php?t=" + id + "&b=" + encodeURIComponent(b.id) + "&c=" + rq.c + rq.q).then(function (r) {
          if (state.chapter !== ch) return;
          ch.verses.forEach(function (x) { if ((x.c || state.c) !== rq.c) return; var t = r.verses && r.verses[x.v]; if (t) { x.texts = x.texts || {}; x.texts[id] = t; } });
          if (r.fums) { try { window._BAPI && window._BAPI.t(r.fums); } catch (e) { /* FUMS is best effort */ } }
        });
      })).then(function () { if (state.chapter === ch) { ch.live = ch.live || {}; ch.live[id] = true; } }).catch(function () { /* leave "not available" */ });
    }
  }
  function liveNotices() {
    var box = $("liveNotices"); if (!box) return;
    var notes = trList().map(function (id) {
      var t = LIVE.filter(function (x) { return x.id === id; })[0] || (meta.translations || []).filter(function (x) { return x.id === id; })[0];
      return t && (t.notice || t.note) ? "<p>" + esc(t.notice || t.note).replace(/readinghisword\.com\/translations\//, '<a href="' + trNoteUrl() + '">$&</a>') + "</p>" : "";
    }).filter(Boolean);
    box.innerHTML = notes.join("");
    box.hidden = !notes.length;
  }
  function trName(id) { var t = (meta.translations || []).filter(function (x) { return x.id === id; })[0]; return t ? t.name : id; }
  function verseObj(v) { var vs = (state.chapter && state.chapter.verses) || []; for (var i = 0; i < vs.length; i++) if (vs[i].v === v && (vs[i].c == null || vs[i].c === state.c)) return vs[i]; return null; }
  function wordsFor(vo) {
    return ((vo && vo.words) || []).filter(function (w) { return !w.ed || !w.ed.length || w.ed.indexOf(state.ed) >= 0; });
  }

  // [RU] Russian readers know the Psalms by their Synodal (Septuagint) numbers: «Псалом 22» is KJV Psalm 23, «Пс 118:105» is
  // KJV 119:105 (Dick, Dec 17, 2026: Option A). On the Russian site the passage box reads and shows Synodal psalm numbers and the
  // heading adds the KJV number, «Псалом 22 (23)»; the site itself (links, data) stays in KJV numbering. Other books are unchanged.
  // Rows: [Synodal psalm, first verse, last verse, KJV psalm, KJV first verse]; psalms not listed are numbered alike
  // (rusrc/bible/MAPPING.md; verse 1 of many Synodal psalms is the title, which the KJV prints before verse 1).
  var SYN_PSA = [[3,2,9,3,1],[4,2,9,4,1],[5,2,13,5,1],[6,2,11,6,1],[7,2,18,7,1],[8,2,10,8,1],[9,2,21,9,1],[9,22,39,10,1],[10,1,7,11,1],[11,2,9,12,1],[12,2,6,13,1],[13,1,7,14,1],[14,1,5,15,1],[15,1,11,16,1],[16,1,15,17,1],[17,2,51,18,1],[18,2,15,19,1],[19,2,10,20,1],[20,2,14,21,1],[21,2,32,22,1],[22,1,6,23,1],[23,1,10,24,1],[24,1,22,25,1],[25,1,12,26,1],[26,1,14,27,1],[27,1,9,28,1],[28,1,11,29,1],[29,2,13,30,1],[30,2,25,31,1],[31,1,11,32,1],[32,1,22,33,1],[33,2,23,34,1],[34,1,28,35,1],[35,2,13,36,1],[36,1,40,37,1],[37,2,23,38,1],[38,2,14,39,1],[39,2,18,40,1],[40,2,14,41,1],[41,2,12,42,1],[42,1,5,43,1],[43,2,27,44,1],[44,2,18,45,1],[45,2,12,46,1],[46,2,10,47,1],[47,2,15,48,1],[48,2,21,49,1],[49,1,23,50,1],[50,3,21,51,1],[51,3,11,52,1],[52,2,7,53,1],[53,3,9,54,1],[54,2,24,55,1],[55,2,14,56,1],[56,2,12,57,1],[57,2,12,58,1],[58,2,18,59,1],[59,3,14,60,1],[60,2,9,61,1],[61,2,13,62,1],[62,2,12,63,1],[63,2,11,64,1],[64,2,14,65,1],[65,1,20,66,1],[66,2,8,67,1],[67,2,36,68,1],[68,2,37,69,1],[69,2,6,70,1],[70,1,24,71,1],[71,1,20,72,1],[72,1,28,73,1],[73,1,23,74,1],[74,2,11,75,1],[75,2,13,76,1],[76,2,21,77,1],[77,1,72,78,1],[78,1,13,79,1],[79,2,20,80,1],[80,2,17,81,1],[81,1,8,82,1],[82,2,19,83,1],[83,2,13,84,1],[84,2,14,85,1],[85,1,17,86,1],[86,2,2,87,1],[86,3,7,87,3],[87,2,19,88,1],[88,2,53,89,1],[89,2,6,90,1],[89,7,17,90,7],[90,1,16,91,1],[91,2,16,92,1],[92,1,5,93,1],[93,1,23,94,1],[94,1,11,95,1],[95,1,13,96,1],[96,1,12,97,1],[97,1,9,98,1],[98,1,9,99,1],[99,1,5,100,1],[100,1,8,101,1],[101,2,29,102,1],[102,1,22,103,1],[103,1,35,104,1],[104,1,45,105,1],[105,1,48,106,1],[106,1,43,107,1],[107,2,14,108,1],[108,1,31,109,1],[109,1,7,110,1],[110,1,10,111,1],[111,1,10,112,1],[112,1,9,113,1],[113,1,8,114,1],[113,9,26,115,1],[114,1,9,116,1],[115,1,10,116,10],[116,1,2,117,1],[117,1,29,118,1],[118,1,176,119,1],[119,1,7,120,1],[120,1,8,121,1],[121,1,9,122,1],[122,1,4,123,1],[123,1,8,124,1],[124,1,5,125,1],[125,1,6,126,1],[126,1,5,127,1],[127,1,6,128,1],[128,1,8,129,1],[129,1,8,130,1],[130,1,3,131,1],[131,1,18,132,1],[132,1,3,133,1],[133,1,3,134,1],[134,1,21,135,1],[135,1,26,136,1],[136,1,9,137,1],[137,1,8,138,1],[138,1,24,139,1],[139,2,14,140,1],[140,1,10,141,1],[141,1,7,142,1],[142,1,12,143,1],[143,1,15,144,1],[144,1,21,145,1],[145,1,10,146,1],[146,1,11,147,1],[147,1,9,147,12]];
  function synOn() { return I18N.lang === "ru"; }
  function synToKjv(c, v) {
    var rs = SYN_PSA.filter(function (r) { return r[0] === c; });
    if (!rs.length) return [c, v];
    if (!v) return [rs[0][3], 0];
    for (var i = 0; i < rs.length; i++) if (v >= rs[i][1] && v <= rs[i][2]) return [rs[i][3], rs[i][4] + v - rs[i][1]];
    if (v < rs[0][1]) return [rs[0][3], rs[0][4]];   // a Synodal title verse: the KJV prints the title in verse 1
    var l = rs[rs.length - 1]; return [l[3], l[4] + v - l[1]];
  }
  function kjvToSyn(c, v) {
    var rs = SYN_PSA.filter(function (r) { return r[3] === c; });
    if (!rs.length) return [c, v];
    if (!v) return [rs[0][0], 0];
    var best = rs[0];
    for (var i = 0; i < rs.length; i++) {
      if (v >= rs[i][4] && v <= rs[i][4] + rs[i][2] - rs[i][1]) return [rs[i][0], rs[i][1] + v - rs[i][4]];
      if (rs[i][4] <= v) best = rs[i];
    }
    return [best[0], v < best[4] ? best[1] : best[2]];   // a KJV verse joined to the one before in the Synodal
  }
  function synChap(c) {   // KJV psalm → its Synodal number(s): 23 → "22", 116 → "114–115"
    var cs = SYN_PSA.filter(function (r) { return r[3] === c; }).map(function (r) { return r[0]; }).filter(function (x, i, a) { return a.indexOf(x) === i; });
    return cs.length ? cs[0] + (cs.length > 1 ? "–" + cs[cs.length - 1] : "") : String(c);
  }
  function psaSyn() { return synOn() && curBook().id === "Psa"; }
  // [NUM] A reference in the current book, written the way the reader's Bibles number it (Dick, Dec 17, 2026: "follow local
  // language conventions wherever possible re: numbering"). Russian Psalms: the Synodal number first, then the KJV number in
  // brackets when it differs, «Псалом 22:1 (23:1)», as the passage box does. c2/v2: the end of a range (0 = none);
  // name: the book's name to use (default: the current book's name).
  function locRef(c, v1, c2, v2, name) {
    var num = function (a, b, d, e) {
      var s = String(a) + (b ? ":" + b : "");
      if (d && d !== a) s += "–" + d + (e ? ":" + e : "");
      else if (e && e !== b) s += "–" + e;
      return s;
    };
    var kjv = num(c, v1, c2, v2);
    if (!psaSyn()) return (name || curName()) + " " + kjv;
    var syn;
    if (!v1) syn = (!c2 || c2 === c) ? synChap(c) : num(kjvToSyn(c, 0)[0], 0, kjvToSyn(c2, 0)[0], 0);
    else {
      var a = kjvToSyn(c, v1), z = v2 ? kjvToSyn(c2 || c, v2) : null;
      syn = num(a[0], a[1], z ? z[0] : 0, z ? z[1] : 0);
    }
    return dispName() + " " + syn + (syn !== kjv ? " (" + kjv + ")" : "");
  }
  // A Sermons-box entry's reference ("Psalms 21:1", "John 15:26-16:4": English numbering, often an English book name) for the
  // reader's language; English readers see it as stored, and anything that doesn't parse is left as it is.
  function sermonRef(x, c) {
    var ref = String(x.ref || "");
    if (String(I18N.lang || "en").split("-")[0] === "en") return ref;
    var m = /^(.*?)\s*(\d+)(?::(\d+))?(?:\s*[-–]\s*(\d+)(?::(\d+))?)?\s*$/.exec(ref);
    if (!m || !m[1] || +m[2] !== +c) return ref;
    var c1 = +m[2], v1 = m[3] ? +m[3] : 0, c2 = 0, v2 = 0;
    if (m[5]) { c2 = +m[4]; v2 = +m[5]; }
    else if (m[4]) { if (v1) v2 = +m[4]; else c2 = +m[4]; }
    return locRef(c1, v1, c2, v2, dispName());   // "Psalm 51:17", not "Psalms 51:17"
  }
  // RHWRef.parse, with Synodal psalm numbers read as such on the Russian site
  function parseRef(text) {
    var r = window.RHWRef.parse(text, meta.books);
    if (!r.ok || r.id !== "Psa" || !synOn()) return r;
    var a, b;
    if (r.mode === "chapter") { r.c1 = r.c2 = synToKjv(r.c1, 0)[0]; }
    else if (r.mode === "verse") { a = synToKjv(r.c1, r.v1); r.c1 = r.c2 = a[0]; r.v1 = r.v2 = a[1]; }
    else {
      a = synToKjv(r.c1, r.v1); b = r.v2 >= 999 ? [synToKjv(r.c2, 0)[0], 999] : synToKjv(r.c2, r.v2);
      if (r.v1 <= 1 && r.v2 >= 999 && b[0] === a[0]) { r.mode = "chapter"; r.c1 = r.c2 = a[0]; r.v1 = r.v2 = 0; }
      else {
        r.c1 = a[0]; r.v1 = r.v1 <= 1 && r.v2 >= 999 ? 1 : a[1]; r.c2 = b[0]; r.v2 = b[1];
        if (r.c1 === r.c2 && r.v1 === r.v2) r.mode = "verse";
      }
    }
    r.hash = window.RHWRef.hash(r);
    return r;
  }

  /* ---------- [MODES] passage box: type a reference, with book-name suggestions (ref.js) ----------
     An ARIA combobox: arrow keys move through the suggestions, Enter or Tab picks one, Escape closes. */
  function setupRefBox() {
    var form = $("refForm"), inp = $("refInput"), list = $("refList"), msg = $("refMsg"), active = -1, opts = [];
    if (!form || !inp || !window.RHWRef) return;
    var close = function () { list.hidden = true; inp.setAttribute("aria-expanded", "false"); inp.removeAttribute("aria-activedescendant"); active = -1; };
    var show = function () {
      opts = window.RHWRef.suggest(inp.value, meta.books, 8);
      // nothing to suggest once the box holds exactly one book's full name
      if (opts.length === 1 && opts[0].name.toLowerCase() === inp.value.trim().toLowerCase()) opts = [];
      list.innerHTML = opts.map(function (b, i) {
        return '<li role="option" id="refOpt' + i + '" aria-selected="false">' + esc(b.id === "Psa" ? "Psalms" : b.name) +
          ' <small>' + b.chapters + (b.chapters === 1 ? " chapter" : " chapters") + "</small></li>";
      }).join("");
      list.hidden = !opts.length;
      inp.setAttribute("aria-expanded", opts.length ? "true" : "false");
      inp.removeAttribute("aria-activedescendant"); active = -1;
    };
    var pick = function (i) {
      var b = opts[i]; if (!b) return;
      inp.value = (b.id === "Psa" ? "Psalm" : b.name) + " ";
      close(); inp.focus(); refNote("");
    };
    var move = function (d) {
      if (list.hidden) show();
      if (!opts.length) return;
      active = (active + d + opts.length) % opts.length;
      list.querySelectorAll("li").forEach(function (li, i) { li.setAttribute("aria-selected", i === active ? "true" : "false"); });
      inp.setAttribute("aria-activedescendant", "refOpt" + active);
    };
    inp.addEventListener("input", function () { refNote(""); show(); });
    inp.addEventListener("focus", function () {   // select the reference so typing replaces it (unless typing already began)
      var v0 = inp.value;
      setTimeout(function () { if (inp.value === v0) { try { inp.select(); } catch (e) { /* ignore */ } } }, 0);
    });
    inp.addEventListener("blur", function () { setTimeout(function () { close(); if (document.activeElement !== inp && !inp.value.trim()) setRefBox(); }, 150); });
    inp.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
      else if ((e.key === "Enter" || e.key === "Tab") && !list.hidden && active >= 0) { e.preventDefault(); pick(active); }
      else if (e.key === "Escape") {
        e.stopPropagation();
        if (!list.hidden) close(); else { inp.blur(); setRefBox(); }
      }
    });
    list.addEventListener("mousedown", function (e) { e.preventDefault(); });   // keep focus in the box
    list.addEventListener("click", function (e) { var li = e.target.closest("li[role=option]"); if (li) pick(+li.id.replace("refOpt", "")); });
    form.addEventListener("submit", function (e) {
      e.preventDefault(); close();
      var r = parseRef(inp.value);
      if (!r.ok) { showRefError(r); return; }
      refNote("");
      inp.blur();
      if (location.hash === r.hash) setRefBox(); else location.hash = r.hash;
    });
    msg.addEventListener("click", function (e) {
      var b = e.target.closest("[data-try]"); if (!b) return;
      inp.value = b.dataset.try;
      if (b.dataset.go) form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit", { cancelable: true }));
      else { inp.focus(); show(); }
    });
  }
  function showRefError(r) {
    var m = $("refMsg"), html = esc(r.msg);
    if (r.options) html += " " + r.options.map(function (n) { return '<button type="button" class="linkish" data-try="' + esc(n + " ") + '">' + esc(n) + "</button>"; }).join(" or ") + "?";
    else if (r.suggest) html += ' Try <button type="button" class="linkish" data-try="' + esc(r.suggest) + '" data-go="1">' + esc(r.suggest) + "</button>.";
    m.innerHTML = html; m.hidden = false;
  }

  /* ---------- toolbar ---------- */
  function buildToolbar() {
    setupRefBox();   /* [MODES] one passage box instead of book, chapter and verse menus */
    // the arrows step by chapter in chapter mode, by verse in verse and range modes
    $("prevCh").addEventListener("click", function () { if (state.mode === "chapter") stepChapter(-1); else stepVerse(-1); });
    $("nextCh").addEventListener("click", function () { if (state.mode === "chapter") stepChapter(1); else stepVerse(1); });
    $("prevV").addEventListener("click", function () { stepVerse(-1); });
    $("nextV").addEventListener("click", function () { stepVerse(1); });

    // translations picker
    // [TRPICK] (Dick, Dec 23, 2026) The reader's own language is open at the top; every other language is one closed row.
    // Chosen Bibles show as chips, a search box finds any Bible or language, and the list scrolls inside the menu.
    var list = $("trList"), groups = {}, LN = {}, mineL = String(I18N.lang).split("-")[0];
    ((window.RHWI18N && RHWI18N.LANGS) || []).forEach(function (l) { LN[l.code] = l.name; });
    (meta.translations || []).forEach(function (t) { var g = t.lang || "en"; (groups[g] = groups[g] || []).push(t); });
    if (LN.pt) LN.pt = "Português";   // both Portuguese versions share one group
    if (LN.zh && LN["zh-TW"]) LN.zh = "中文";   // and both Chinese ones
    LN.la = LN.la || "Latina"; LN.he = LN.he || "עברית"; LN.grc = LN.grc || "Ἑλληνική";
    // language names in the reader's language and in English, where the browser knows them
    var names = function (code) {
      try { var d = new Intl.DisplayNames([code], { type: "language", fallback: "none" }); return d.resolvedOptions().locale.split("-")[0] === code ? d : null; } catch (e) { return null; }
    };
    var dnMine = names(mineL), dnEn = names("en");
    var lname = function (d, g) { try { return (d && d.of(g)) || ""; } catch (e) { return ""; } };
    // many readers in Central Asia also read Russian, so it comes right after their own language
    var near = { uz: ["ru"], kk: ["ru"], ky: ["ru"], tg: ["ru"], tk: ["ru"] }[mineL] || [];
    var order = [mineL].concat(near, "en", Object.keys(groups).sort(function (a, b) { return (LN[a] || a).localeCompare(LN[b] || b); }))
      .filter(function (g, i, arr) { return groups[g] && arr.indexOf(g) === i; });
    var YEAR = { DRC: 1752 }, prefTr = I18N.defaultTr();
    var yr = function (t) { if (YEAR[t.id]) return YEAR[t.id]; var m = /\b(1[0-9]{3})\b/.exec(t.name || ""); return m ? +m[1] : 9999; };
    var fold = function (x) { return String(x).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[ʻʼ’‘'`]/g, ""); };
    // [PDFIRST] (Dick, Dec 30, 2026: "I want to promote PD material/content over licensed / by permission stuff") In every
    // group the public-domain Bibles come first and are labeled, then openly licensed ones, then those shown by permission.
    // CHK: handed out as public domain, but not confirmed under US law; the same list is in build/app-feed.mjs.
    var CHK = { MENGE: 1, ZUR1931: 1, PCV1939: 1, PLATENSE: 1, OGI: 1, KRV: 1, BBE: 1, VI1934: 1 }, pdLabel = T("pdCC0").replace(/\s*[(（]CC0[)）]/, "");
    var licRank = function (t) { return CHK[t.id] ? 1 : /CC BY/.test(t.notice || "") ? 2 : isLive(t.id) && !LOCALDIR[t.id] ? 3 : 0; };
    var pdFirst = function (ts) { return ts.map(function (t, i) { return [licRank(t), i, t]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; }); };
    var item = function (t, g) {
      var nm = String(t.name).replace(/ \((Spanish|French|German|Portuguese|Italian|Dutch|Polish|Ukrainian|Vietnamese|Swahili|Haitian Creole)\)$/, ""), sh = trShort(t.id);
      var e = el('<label class="tr-item"><input type="checkbox" value="' + esc(t.id) + '"> <span><b>' + esc(sh) + "</b>" + (nm === sh ? "" : " " + esc(nm)) + (licRank(t) ? "" : ' <i class="tr-pd">' + esc(pdLabel) + "</i>") + "</span></label>");
      e.setAttribute("data-k", fold([t.id, sh, t.name, LN[g] || g, lname(dnMine, g), lname(dnEn, g)].join(" ")));
      return e;
    };
    var fold2 = function (cls, head, n) {   // a closed row: its heading and how many Bibles it holds
      return el('<details class="' + cls + '"><summary><span class="tr-h">' + head + '</span> <span class="tr-n">' + n + "</span></summary></details>");
    };
    var fill = function (box, g) {
      var all = groups[g], add = function (to, ts) { var w = el('<div class="tr-items"></div>'); pdFirst(ts).forEach(function (t) { w.appendChild(item(t, g)); }); to.appendChild(w); };
      // big groups: the default Bibles and the modern ones first, the older ones (by date) behind a closed row
      var older = all.filter(function (t) { return yr(t) < 1950 && prefTr.indexOf(t.id) < 0; }).sort(function (a, b) { return yr(a) - yr(b); });
      if (all.length > 8 && older.length > 3 && older.length < all.length) {
        var first = all.filter(function (t) { return older.indexOf(t) < 0; }), rk = function (t) { var k = prefTr.indexOf(t.id); return k < 0 ? 99 : k; };
        add(box, first.map(function (t, i) { return [rk(t), i, t]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; }));
        var o = fold2("tr-old", esc(T("trOlder")), older.length); add(o, older); box.appendChild(o);
      } else add(box, all);
    };
    list.innerHTML = '<div class="tr-top"><div class="tr-bar"><span class="tr-title" id="trTitle">' + esc(T("show1to4")) + '</span><button type="button" class="tr-close" aria-label="' + esc(T("close")) + '">✕</button></div>' +
      '<div class="tr-chips" id="trChips"></div><input type="search" class="tr-find" id="trFind" autocomplete="off" spellcheck="false" placeholder="' + esc(T("search")) + '" aria-label="' + esc(T("search")) + '"></div>' +
      '<div class="tr-scroll" id="trScroll" tabindex="-1"><p class="tr-none" role="status" hidden>' + esc(T("noMatch")) + "</p></div>";
    var scr = $("trScroll"), find = $("trFind");
    order.forEach(function (g) {
      var box, own = g === mineL, tip = lname(dnMine, g), nm = LN[g] || g;
      if (own) box = el('<div class="tr-group tr-own"><h4 class="tr-lang">' + esc(nm) + "</h4></div>");
      else box = fold2("tr-group tr-other", '<span lang="' + esc(g) + '">' + esc(nm) + "</span>" + (tip && fold(tip) !== fold(nm) ? ' <small>' + esc(tip) + "</small>" : ""), groups[g].length);
      fill(box, g); scr.appendChild(box);
    });
    if (/^(ar|ug|he|fa|ur)$/.test(I18N.lang)) list.setAttribute("dir", "rtl");   // right-to-left languages start top right
    // search: show the matching Bibles and open the rows that hold them; clearing it closes them again
    find.addEventListener("input", function () {
      var q = fold(find.value).trim().split(/\s+/).filter(Boolean), hits = 0;
      Array.prototype.forEach.call(scr.querySelectorAll(".tr-item"), function (e) {
        var k = e.getAttribute("data-k"), on = q.every(function (w) { return k.indexOf(w) >= 0; }); e.hidden = !on; if (on) hits++;
      });
      Array.prototype.forEach.call(scr.querySelectorAll(".tr-group, .tr-old"), function (e) {
        e.hidden = !e.querySelector(".tr-item:not([hidden])"); if (e.tagName === "DETAILS") e.open = !!q.length && !e.hidden;
      });
      scr.querySelector(".tr-none").hidden = hits > 0; scr.scrollTop = 0;
    });
    find.addEventListener("keydown", function (e) { if (e.key === "Enter") e.preventDefault(); });
    var setTr = function (ids) {
      state.tr = ids; store.set("tr", ids); syncTrPicker(); renderChapter(); renderVerse(false);
      ensureLive().then(function () { renderChapter(); renderVerse(false); });
    };
    list.addEventListener("change", function (e) {
      if (e.target.type !== "checkbox") return;
      setTr(Array.prototype.map.call(list.querySelectorAll("input:checked"), function (i) { return i.value; }));
    });
    $("trChips").addEventListener("click", function (e) {
      var b = e.target.closest("[data-chip]"); if (!b) return;
      e.stopPropagation();   // the chip is about to go, so the "click outside" test would close the menu
      var ids = trList().filter(function (x) { return x !== b.getAttribute("data-chip"); }); if (!ids.length) return;
      setTr(ids); var n = $("trChips").querySelector("[data-chip]"); (n || find).focus({ preventScroll: true });
    });
    var closeTr = function (back) { $("trMenu").open = false; if (back) $("trMenu").querySelector("summary").focus(); };
    list.querySelector(".tr-close").addEventListener("click", function () { closeTr(true); });
    $("trMenu").addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !$("trMenu").open) return;
      e.preventDefault(); e.stopPropagation(); if (find.value) { find.value = ""; find.dispatchEvent(new Event("input")); } else closeTr(true);
    });
    syncTrPicker();
    // Keep the whole menu on screen: as wide as fits, and only as tall as the room below the button, so the list scrolls inside it
    var fitTr = function (e) {
      var m = $("trMenu"); if (!m.open) return;
      var vv = window.visualViewport, vh = vv ? vv.height : window.innerHeight, vw = document.documentElement.clientWidth, W = Math.min(620, vw - 24);
      if (e && e.type === "toggle") { var room = vh - m.getBoundingClientRect().bottom - 18; if (room < 380) window.scrollBy(0, Math.min(380 - room, m.getBoundingClientRect().top - 8)); }
      var r = m.getBoundingClientRect(), left = list.dir === "rtl" ? r.right - W : r.left;
      left = Math.max(12, Math.min(left, vw - 12 - W));
      // on phones the toolbar scrolls sideways and would cut the menu off, so there it is placed on the screen itself
      var phone = vw < 700, bar = document.querySelector(".tabbar"), low = phone && bar && getComputedStyle(bar).display !== "none" && vh > window.innerHeight - 80 ? bar.offsetHeight : 0;
      list.style.position = phone ? "fixed" : "absolute"; list.style.top = phone ? (r.bottom + 6) + "px" : "";
      list.style.width = W + "px"; list.style.right = "auto"; list.style.left = (phone ? 12 : left - r.left) + "px";
      list.style.maxHeight = Math.max(240, Math.min(640, vh - r.bottom - 18 - low)) + "px";
    };
    window.addEventListener("scroll", function () { fitTr(); }, { passive: true });
    if (window.visualViewport) window.visualViewport.addEventListener("resize", function () { fitTr(); });
    $("trMenu").addEventListener("toggle", fitTr);
    window.addEventListener("resize", fitTr);
    document.addEventListener("click", function (e) {
      var m = $("trMenu"); if (m.open && !m.contains(e.target)) m.open = false;
    });

    var ed = $("edSel");
    var texts = meta.greekTexts && meta.greekTexts.length ? meta.greekTexts : [{ id: "SBL", name: "SBLGNT / MGNT" }];
    texts.forEach(function (t) { ed.appendChild(new Option(t.name, t.id)); });
    if (!texts.some(function (t) { return t.id === state.ed; })) state.ed = texts[0].id;
    ed.value = state.ed;
    ed.addEventListener("change", function () { state.ed = ed.value; store.set("ed", state.ed); keepPlace(function () { renderVerse(false); renderChapter(); }); });

    var all = $("allIL");
    all.checked = state.allIL;
    var applyMode = function () { $("main").classList.add("reading"); $("main").classList.toggle("no-il", !state.allIL); };
    applyMode();
    all.addEventListener("change", function () { state.allIL = all.checked; store.set("il", state.allIL); keepPlace(function () { applyMode(); renderChapter(); }); });

    var cs = $("commSel");
    cs.addEventListener("change", function () { state.comm = cs.value; store.set("comm", state.comm); updateBioLink(); renderCommentary(); renderPrintComm(); });
    var co = $("commOn");
    if (co) { co.checked = state.commOn; co.addEventListener("change", function () { state.commOn = co.checked; store.set("commOn", state.commOn); keepPlace(function () { buildCommSelect(); renderCommentary(); renderPrintComm(); }); }); }
    wireHelp($("commHelp"), $("commHelpBox"), function () { return T("helpComm"); });
    var cx = $("commClose");
    if (cx && co) cx.addEventListener("click", function () { co.checked = false; co.dispatchEvent(new Event("change")); co.focus(); hiddenNote(T("commHidden"), function () { co.checked = true; co.dispatchEvent(new Event("change")); }); });
    // the word study panel lives in the sidebar too: bring the sidebar back while it's open
    if (window.MutationObserver && $("wordPanel")) new MutationObserver(updateStudyLayout).observe($("wordPanel"), { attributes: true, attributeFilter: ["hidden"] });

    $("printBtn").addEventListener("click", function () { window.print(); });

    var cr = $("credits");
    (meta.credits || []).forEach(function (c) { var li = document.createElement("li"); li.innerHTML = clean(c); cr.appendChild(li); });
  }
  // ✕ on each translation's heading removes it (Dick, Dec 4, 2026); the last one can't be removed
  function trX(id, ids) {
    if (ids.length < 2) return "";
    return '<button type="button" class="tr-x" data-tr-x="' + esc(id) + '" aria-label="' + esc(T("removeX", trName(id))) + '" title="' + esc(T("removeTrTitle", trShort(id))) + '">✕</button>';
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-tr-x]");
    if (!b) return;
    var id = b.getAttribute("data-tr-x"), ids = trList().filter(function (x) { return x !== id; });
    if (!ids.length) return;
    state.tr = ids; store.set("tr", ids); syncTrPicker(); renderChapter(true); renderVerse(false);
  });
  function syncTrPicker() {
    var sel = trList();
    var boxes = $("trList").querySelectorAll("input[type=checkbox]");
    Array.prototype.forEach.call(boxes, function (b) {
      b.checked = sel.indexOf(b.value) >= 0;
      b.disabled = (b.checked && sel.length <= 1) || (!b.checked && sel.length >= 4);
    });
    $("trCount").textContent = sel.length;
    var chips = $("trChips");
    if (chips) chips.innerHTML = sel.map(function (id) {
      return '<span class="tr-chip" title="' + esc(trName(id)) + '">' + esc(trShort(id)) + (sel.length > 1 ? ' <button type="button" data-chip="' + esc(id) + '" aria-label="' + esc(T("removeX", trName(id))) + '">✕</button>' : "") + "</span>";
    }).join("");
  }
  function stepVerse(d) {
    var ch = state.chapter, nb;
    if (state.mode === "chapter") {   // highlight the next verse within the chapter
      var vs = vnums(), i = vs.indexOf(state.v), n = i >= 0 ? vs[i + d] : null;
      if (n != null) go(state.c, n);
      else if (d > 0) stepChapter(1);
      else if (state.c > 1) go(state.c - 1, 999); else { nb = neighborBook(-1); if (nb) go(nb.chapters, 999, "", nb.slug); }
      return;
    }
    // verse and range modes: the verse just after (or before) the passage, crossing chapters and books
    var rg = state.range || { c1: state.c, v1: state.v, c2: state.c, v2: state.v };
    if (d > 0) {
      var l2 = (ch && (ch.vlist2 || ch.vlist)) || [], j = l2.indexOf(rg.v2);
      if (j >= 0 && l2[j + 1] != null) return go(rg.c2, l2[j + 1], "", "", "verse");
      if (rg.c2 < curBook().chapters) return go(rg.c2 + 1, 1, "", "", "verse");
      nb = neighborBook(1); if (nb) go(1, 1, "", nb.slug, "verse");
    } else {
      var l1 = (ch && ch.vlist) || [], k = l1.indexOf(rg.v1);
      if (k > 0) return go(rg.c1, l1[k - 1], "", "", "verse");
      if (rg.c1 > 1) return go(rg.c1 - 1, 999, "", "", "verse");
      nb = neighborBook(-1); if (nb) go(nb.chapters, 999, "", nb.slug, "verse");
    }
  }

  /* [KEEPPLACE] (Dick, Dec 31, 2026: "if I turn the interlinear on or off, it throws off my place on the page") Run fn, which
     changes the height of the verses, and leave the verse being read where it was on the screen. The verse is the selected one
     if it is in view, else the first one that starts below the toolbar. Switching back without scrolling in between returns
     to exactly the same spot. */
  var kept = null, keeping = false;
  function keepPlace(fn) {
    if (keeping) return fn();   // one inside another: the outer one does the work
    keeping = true; try { keepPlaceNow(fn); } finally { keeping = false; }
  }
  function keepPlaceNow(fn) {
    var bar = document.querySelector(".toolbar"), box = $("parallel");
    var line = function () { var h = box && box.querySelector(".prow.head"); return Math.max(0, bar ? bar.getBoundingClientRect().bottom : 0, h ? h.getBoundingClientRect().bottom : 0); };
    var top = line(), vh = window.innerHeight, key = null, y = 0, ht = 0, below = false, b = box && box.getBoundingClientRect();
    if (b && b.height && b.bottom <= top) { below = true; y = b.bottom; }   // reading something under the verses
    else if (b && b.height && b.top < vh) {
      var span = null, first = null, cur = null;
      Array.prototype.some.call(box.querySelectorAll(".prow[data-v]"), function (n) {
        var q = n.getBoundingClientRect(); if (q.bottom <= top + 4) return false; if (q.top >= vh - 24) return true;
        if (q.top < top - 2) span = [n, q]; else { first = first || [n, q]; if (n.classList.contains("is-cur")) cur = [n, q]; }
        return false;
      });
      var a = cur || first || span, again = kept && Math.abs(window.pageYOffset - kept.scroll) < 3 && box.querySelector(kept.key);
      if (again) { key = kept.key; y = kept.y; ht = kept.ht; }
      else if (a) { key = '.prow[data-c="' + a[0].getAttribute("data-c") + '"][data-v="' + a[0].getAttribute("data-v") + '"]'; y = a[1].top; ht = a[1].height; }
    }
    var spot = null;   // one verse alone (no table): hold whatever stands just below the toolbar
    if (!below && !key && window.pageYOffset > 0) {
      for (var sy = top + 20; sy < vh - 60 && !spot; sy += 40) { var e0 = document.elementFromPoint(window.innerWidth / 2, sy); if (e0 && e0.closest("#main") && !e0.closest("#interlinear, #parseLine") && e0.getBoundingClientRect().height < vh) spot = e0; }
      if (spot) y = spot.getBoundingClientRect().top;
    }
    fn();
    var to = null, now = 0;
    if (spot && spot.isConnected && spot.getClientRects().length) { to = y; now = spot.getBoundingClientRect().top; }
    if (below) { to = y; now = box.getBoundingClientRect().bottom; }
    else if (key) {
      var n2 = box.querySelector(key); if (!n2) { kept = null; return; }
      var q2 = n2.getBoundingClientRect(); now = q2.top;
      to = y >= top - 2 || Math.abs(q2.height - ht) < 2 ? y : line();
    }
    if (to !== null && Math.abs(now - to) > 1) window.scrollTo({ top: window.pageYOffset + now - to, behavior: "instant" });
    kept = key ? { key: key, y: y, ht: ht, scroll: window.pageYOffset } : null;
  }
  function renderChapter() { keepPlace(drawChapter); }
  function drawChapter() {
    var ch = state.chapter, ids = trList();
    if (ch && ch.plain) ids = ch.plainIds.slice(0, 4);
    var rg = state.mode === "range" && state.range, cross = rg && rg.c2 !== rg.c1;
    $("chTitle").textContent = psaSyn() ? synTitle() : state.mode === "chapter" ? curName() + " " + state.c : routeLabel();
    if (state.mode === "chapter") {
      $("prevCh").disabled = state.c <= 1 && !neighborBook(-1);
      $("nextCh").disabled = state.c >= curBook().chapters && !neighborBook(1);
    } else { $("prevCh").disabled = false; $("nextCh").disabled = false; }
    var box = $("parallel");
    if (!ch || !ch.verses || !ch.verses.length) {
      box.innerHTML = '<p class="loading">' + esc(T("textNA", routeLabel())) + "</p>";
      return;
    }
    if (ch.verseOnly && state.mode === "verse") {   /* [MODES] verse mode shows the verse card, not a table */
      box.innerHTML = ""; box.removeAttribute("role");
      markSelected(); renderPrintComm(); liveNotices();
      return;
    }
    var html = ['<div class="prow head" role="row" style="--n:' + ids.length + '"><div role="columnheader"><span class="sr-only">' + esc(T("verse")) + "</span></div>"];
    ids.forEach(function (id) { html.push('<div role="columnheader"><abbr title="' + esc(trName(id)) + '">' + esc(trShort(id)) + "</abbr>" + trX(id, ids) + "</div>"); });
    html.push("</div>");
    ch.verses.forEach(function (x) {
      var xc = x.c || state.c;
      html.push('<div class="prow" role="row" id="v' + (cross ? xc + "-" : "") + x.v + '" data-c="' + xc + '" data-v="' + x.v + '" style="--n:' + ids.length + '">');
      html.push('<a class="vnum" href="' + hashFor(xc, x.v) + '" aria-label="' + esc(T("selectX", curName() + " " + xc + ":" + x.v)) + '">' + (cross ? xc + ":" : "") + x.v + "</a>");
      ids.forEach(function (id) {
        var t = x.texts && x.texts[id];
        html.push('<div class="pcell' + (t ? "" : " missing") + '" role="cell" dir="auto" data-tr="' + esc(id) + '"><span class="tl">' + esc(trShort(id)) + "</span>" +
          (t ? esc(t) + fnHtml(x, id) : esc(T("notAvail"))) + "</div>");
      });
      if (state.allIL) {
        var ws = wordsFor(x);
        if (ws.length) html.push('<div class="il-row"><div class="interlinear"' + ilAttrs() + ">" + ws.map(wordCard).join("") + "</div></div>");
      }
      html.push("</div>");
    });
    box.setAttribute("role", "table");
    box.setAttribute("aria-label", T("inParallel", state.mode === "chapter" ? curName() + " " + state.c : routeLabel()));
    box.innerHTML = (ch.plain ? '<p class="note plain-note">' + esc(T("plainNote")) + "</p>" : "") + html.join("");
    markSelected();
    applyDictLinks();
    renderPrintComm();
    liveNotices();
  }
  function markSelected() {
    document.querySelectorAll(".prow.is-cur").forEach(function (r) { r.classList.remove("is-cur"); r.querySelector(".vnum").removeAttribute("aria-current"); });
    document.querySelectorAll(".prow > .sv-link").forEach(function (a) { a.remove(); });
    var row = state.hl && document.querySelector('.prow[data-c="' + state.c + '"][data-v="' + state.v + '"]');
    if (row) {
      row.classList.add("is-cur"); row.querySelector(".vnum").setAttribute("aria-current", "true");
      // [MODES] chapter mode: highlighting a verse doesn't leave the chapter; this link opens verse mode
      var a = document.createElement("a");
      a.className = "sv-link"; a.href = hashFor(state.c, state.v, "", "", "verse");
      a.textContent = T("studyAlone", curName() + " " + state.c + ":" + state.v);
      row.insertBefore(a, row.querySelector(":scope > .il-row"));
    }
    highlightWord();
    notifyApp();   /* [PWA] */
  }

  /* ---------- current verse: interlinear ---------- */
  function wordCard(w, i) {
    var s = normS(w.s);
    if (GLM && w.gl && !w._gl) { w = Object.assign({}, w, { gl: glT(w.s, w.gl), md: glMd(w.md), _gl: 1 }); }
    var lg = wordLang(s);
    return '<div class="iw' + (w.ti ? " ti" : "") + '" data-s="' + esc(s) + '"' + (w.ti ? ' title="' + esc(T("psalmTitle")) + '"' : "") + ">" +
      '<button type="button" class="iw-g" lang="' + lg + '" data-s="' + esc(s) + '" data-i="' + i + '" aria-label="' + esc(T("wordStudyX", w.g + (w.gl ? ", " + w.gl : ""))) + '">' + esc(w.g) + "</button>" +
      (w.tr ? '<span class="iw-tr" dir="' + (phonRtl() ? "rtl" : "ltr") + '">' + esc(phon(w.tr, w.s)) + "</span>" : "") +
      '<span class="iw-gl" dir="' + glDir() + '">' + esc(w.gl || "") + "</span>" +
      (w.m ? '<button type="button" class="iw-m" data-m="' + esc(w.m) + '" data-md="' + esc(w.md || "") + '" aria-label="' + esc(T("parsingX", w.m + (w.md ? ": " + w.md : ""))) + '">' + esc(w.m) +
        (w.md ? '<span class="tip" role="tooltip">' + esc(w.md) + "</span>" : "") + "</button>" : "") +
      (s ? '<button type="button" class="iw-s" data-s="' + esc(s) + '" tabindex="-1" aria-hidden="true">' + esc(s) + "</button>" : "") +
      "</div>";
  }
  function renderVerse() {
    var vo = verseObj(state.v);
    markSelected();
    $("curTitle").innerHTML = (state.mode === "verse" ? "" : esc(T("interlinear")) + " · ") + '<span class="ref">' + esc(curName()) + " " + state.c + ":" + state.v + "</span>";
    setRefBox();   /* [MODES] "Read all of …" links */
    var ids = trList();
    $("curTexts").innerHTML = vo ? ids.filter(function (id) { return vo.texts && vo.texts[id]; }).map(function (id) {
      return '<span class="t" dir="auto" data-tr="' + esc(id) + '"><span class="tlabel">' + esc(trShort(id)) + trX(id, ids) + "</span>" + esc(vo.texts[id]) + fnHtml(vo, id) + "</span>";
    }).join("") : "";
    applyDictLinks();
    renderCurExtra();
    var ws = wordsFor(vo);
    var edName = ($("edSel").selectedOptions[0] || {}).text || state.ed;
    $("interlinear").innerHTML = ws.length ? ws.map(wordCard).join("") :
      '<p class="il-empty">' + esc(vo && vo.words && vo.words.length ? T("noWordsEd", edName) : T(textLang() === "he" ? "ilNAHeb" : "ilNAGrk")) + "</p>";
    $("interlinear").setAttribute("lang", textLang());
    if (textLang() === "he") $("interlinear").setAttribute("dir", "rtl"); else $("interlinear").removeAttribute("dir");
    $("parseLine").textContent = "";
    var vs = vnums();
    $("prevV").disabled = !neighborBook(-1) && state.c <= 1 && vs.length && vs[0] === state.v;
    $("nextV").disabled = !neighborBook(1) && state.c >= curBook().chapters && vs.length && vs[vs.length - 1] === state.v;
    renderVerseXref(vo);
    renderCommentary();
    highlightWord();
  }

  /* ---------- commentary ---------- */
  function renderVerseXref(vo) {   /* [MODES] verse mode: the verse's cross-references */
    var box = $("verseXref"); if (!box) return;
    if (state.mode !== "verse") { box.hidden = true; box.innerHTML = ""; return; }
    var xr = ((vo && vo.xref) || []).slice().sort(function (a, b) { return (b.votes || 0) - (a.votes || 0); });
    box.hidden = false;
    box.innerHTML = '<h3 class="xr-h">' + esc(T("tabXref")) + "</h3>" + (xr.length ? '<ul class="chips">' + xr.slice(0, 30).map(function (x) {
      return "<li>" + refHtml(x.r, xrLabel(x)) + "</li>"; }).join("") + "</ul>" +
      (xr.length > 30 ? '<p class="note">' + esc(T("moreXref", xr.length - 30)) + "</p>" : "")
      : '<p class="note">' + esc(T("noXref")) + "</p>");
  }
  function commFor(cid, v) {
    var ch = state.chapter;
    if (ch && ch.verseOnly) {   /* [MODES] picked by verse.php */
      var n = ch.notes && ch.notes[cid];
      if (!n || !n.length) return null;
      return { intro: !!n[0].intro, html: n[0].html, range: n[0].range || (n[0].c + ":" + n[0].v), covers: n[0].covers };
    }
    return commForIn(ch, cid, v, state.c);
  }
  function commForIn(chap, cid, v, cnum) {
    var vs = (chap && chap.verses) || [];
    var best = null;
    for (var i = 0; i < vs.length; i++) {
      if (vs[i].v > v) break;
      if (vs[i].comm && vs[i].comm[cid]) best = vs[i];
    }
    if (!best) {
      var it = chap && chap.intro && chap.intro[cid];
      return it ? { intro: true, html: it, covers: true } : null;
    }
    var range = best.commRange && best.commRange[cid];
    var covers = best.v === v;
    if (!covers && range) {
      var m = /(\d+):(\d+)(?:\s*[-–]\s*(?:(\d+):)?(\d+))?/.exec(range);
      if (m) { var endC = m[3] ? +m[3] : +m[1], endV = m[4] ? +m[4] : +m[2]; covers = endC > cnum || (endC === cnum && endV >= v); }
    }
    return { verse: best, html: best.comm[cid], range: range || (cnum + ":" + best.v), covers: covers };
  }
  /* ---------- Bible dictionary (Easton 1897), Nave's topics, KJV counts, Harmony (Dick, Dec 5, 2026) ---------- */
  var xcache = {};
  function getX(url) {
    if (!xcache[url]) xcache[url] = fetchRetry(url).then(function (r) { if (r.status >= 500) delete xcache[url]; return r.ok ? r.json() : null; }).catch(function () { delete xcache[url]; return null; });
    return xcache[url];
  }
  function rngLabel(x) {
    var p = String(x).split("."), b = p.shift();
    return bookName(b) + " " + p.join(":").replace(/-(\d+):/, "\u2013$1:").replace(/-/g, "\u2013");
  }
  function rngHtml(x) { return refHtml(x, rngLabel(x)); }
  function reEsc(x) { return x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function linkText(el, list, src) {   // [NATDICT] src: which dictionary (default Easton)
    var tn = null;
    for (var i = el.childNodes.length - 1; i >= 0; i--) if (el.childNodes[i].nodeType === 3) { tn = el.childNodes[i]; break; }
    if (!tn) return;
    var s = tn.nodeValue, hits = [];
    list.forEach(function (p) {
      var m = new RegExp("(^|[^\\w\\u00C0-\\u024F])(" + reEsc(p[0]) + ")(?![\\w\\u00C0-\\u024F])").exec(s);
      if (m) { var a = m.index + m[1].length; hits.push([a, a + m[2].length, p[1]]); }
    });
    if (!hits.length) return;
    hits.sort(function (a, b) { return a[0] - b[0]; });
    var frag = document.createDocumentFragment(), pos = 0;
    hits.forEach(function (h) {
      if (h[0] < pos) return;
      frag.appendChild(document.createTextNode(s.slice(pos, h[0])));
      var a = document.createElement("a");
      a.className = "dict"; a.href = "#"; a.dataset.d = h[2]; if (src) a.dataset.src = src; a.textContent = s.slice(h[0], h[1]);
      frag.appendChild(a); pos = h[1];
    });
    frag.appendChild(document.createTextNode(s.slice(pos)));
    tn.parentNode.replaceChild(frag, tn);
  }
  /* [NATDICT] A Bible dictionary written in the reader's language (site-map chat; Dick, Dec 25, 2026): Archimandrite
     Nikifor's Bible Encyclopedia (Russian, 1891–1892, public domain), data/dict/nik/<n/100>.json. Its words are linked in
     the Synodal text where the article itself cites the verse (data/dict/nik/links/<book>.json, KJV numbering:
     [[word as printed, article, headword]]), and the "this verse" panel lists them. Only Russian readers load it. */
  /* [OPENRES] d-<lang>: free dictionaries in 19 languages (German: Calwer Bibellexikon, 1912, public domain) (Dick, Dec 30, 2026; scripts/open_resources.py): Aquifer
     Open Bible Dictionary (adapted from Tyndale's), Biblica key terms, translationWords. An entry with an empty word is an
     article that cites the verse without a word to link. A language can have several, the first linked first. */
  var NDICT = { ru: [{ src: "nik", tr: ["SYN"], label: "Словарь" }, { src: "d-ru", label: "Словарь" }] };
  var NDLABEL = { uz: "Lugʻat", de: "Bibellexikon", ha: "Ƙamus", am: "መዝገበ ቃላት", my: "အဘိဓာန်", tg: "Луғат", ar: "قاموس الكتاب", fr: "Dictionnaire", es: "Diccionario", pt: "Dicionário", hi: "शब्दकोश", sw: "Kamusi", "zh-TW": "聖經詞典", zh: "圣经词典", nl: "Woordenboek", vi: "Từ điển", tl: "Diksiyonaryo", bn: "অভিধান", uk: "Словник" };
  Object.keys(NDLABEL).forEach(function (l) { NDICT[l] = [{ src: "d-" + l.toLowerCase(), label: NDLABEL[l] }]; });
  function ndicts() { return NDICT[I18N.lang === "pt-PT" ? "pt" : String(I18N.lang || "en")] || []; }
  function applyNatDictLinks() { ndicts().reduce(function (p, nd) { return p.then(function () { return applyNatDict(nd); }); }, Promise.resolve()); }
  function ndTrs(nd) {
    if (nd.tr) return nd.tr;
    var L = I18N.lang === "pt-PT" ? "pt" : String(I18N.lang || "en").split("-")[0];
    return ((meta && meta.translations) || []).concat(LIVE).filter(function (t) { return t.lang === L; }).map(function (t) { return t.id; });
  }
  function applyNatDict(nd) {
    var bk = curBook(); if (!bk) return;
    return getX("data/dict/" + nd.src + "/links/" + bk.slug + ".json").then(function (L) {
      if (!L || curBook().slug !== bk.slug) return;
      document.querySelectorAll(ndTrs(nd).map(function (t) { return '.prow [data-tr="' + t + '"], #curTexts [data-tr="' + t + '"]'; }).join(",") || "nothing").forEach(function (el) {
        var done = " " + (el.dataset.ndl || "") + " ";
        if (done.indexOf(" " + nd.src + " ") >= 0) return;
        el.dataset.ndl = (done + nd.src).trim();
        var row = el.closest(".prow"), c = row ? +(row.dataset.c || state.c) : state.c, v = row ? +row.dataset.v : state.v;
        var list = L[c] && L[c][v];
        if (list) linkText(el, list.filter(function (x) { return x[0]; }).map(function (x) { return [x[0], String(x[1])]; }), nd.src);
      });
    });
  }
  function applyDictLinks() {
    applyNatDictLinks();   // [NATDICT]
    var bk = curBook(); if (!bk) return;
    getX("data/dict/links/" + bk.slug + ".json").then(function (L) {
      if (!L || curBook().slug !== bk.slug) return;
      document.querySelectorAll('.prow [data-tr="KJV"], #curTexts [data-tr="KJV"]').forEach(function (el) {
        if (el.dataset.dl) return;
        el.dataset.dl = "1";
        var row = el.closest(".prow"), c = row ? +(row.dataset.c || state.c) : state.c, v = row ? +row.dataset.v : state.v;
        var list = L[c] && L[c][v];
        if (list) linkText(el, list);
      });
    });
  }
  function bucketOf(slug) { var c = (slug || "").charAt(0); return /[a-z]/.test(c) ? c : "a"; }
  function showDictCard(title, html) {
    var card = $("dictCard");
    $("dictTitle").textContent = title;
    $("dictBody").innerHTML = html;
    card.hidden = false;
    if (window.matchMedia && window.matchMedia("(max-width: 900px)").matches) card.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  var DICTS = { nik: "Библейская энциклопедия архим. Никифора (1891–1892)", easton: "Easton\u2019s Bible Dictionary (1897)", smith: "Smith\u2019s Bible Dictionary (1863)", isbe: "International Standard Bible Encyclopedia (1915)" };
  function dictFile(src, slug) {
    if (src === "nik" || /^d-/.test(src)) return Promise.resolve("data/dict/" + src + "/" + Math.floor(+slug / 100) + ".json");   // [NATDICT]
    if (src !== "isbe") return Promise.resolve("data/dict/" + src + "/" + bucketOf(slug) + ".json");
    return getX("data/dict/isbe/buckets.json").then(function (b) { return "data/dict/isbe/" + ((b && b[slug.slice(0, 2)]) || bucketOf(slug)) + ".json"; });
  }
  // src: easton | smith | isbe; base: the Easton slug the reader started from (for the switcher)
  function openDict(slug, src, base) {
    src = src || "easton";
    Promise.all([dictFile(src, slug).then(getX), getX("data/dict/alias.json")]).then(function (r) {
      var e = r[0] && r[0][slug]; if (!e) return;
      var al = r[1] || {}, eb = src === "easton" ? slug : base, alt = eb ? (al[eb] || {}) : {};
      var tabs = "";
      if (eb && (alt.smith || alt.isbe)) {
        var t = { easton: eb, smith: alt.smith, isbe: alt.isbe };
        tabs = '<p class="dict-tabs">' + ["easton", "smith", "isbe"].filter(function (k) { return t[k]; }).map(function (k) {
          return k === src ? "<b>" + esc(DICTS[k].replace(/ \(\d+\)$/, "")) + "</b>" :
            '<a href="#" class="dict" data-d="' + esc(t[k]) + '" data-src="' + k + '" data-base="' + esc(eb) + '">' + esc(DICTS[k].replace(/ \(\d+\)$/, "")) + "</a>";
        }).join(" \u00b7 ") + "</p>";
      }
      $("dictBody").dataset.src = src; $("dictBody").dataset.base = eb || "";
      showDictCard(e.h, tabs + '<div class="dict-entry">' + clean(e.html) + "</div>" + (/^d-/.test(src) ? "" : '<p class="lic">' + esc(DICTS[src]) + " \u00b7 " + (src === "nik" ? "Общественное достояние" : "Public domain") + "</p>"));   // [NATDICT]
    });
  }
  /* [NAVE-L10N] Nave's Topical Bible headings in the reader's language (site-map chat; Dick, Dec 26, 2026).
     data/topics/nave/<lang>/<bucket>.json = {slug: {h: name, l: [item labels by index, null = keep English]}} and
     <lang>/index.json = [[slug, name]]. References stay as they are. Where two English topics share one translated name
     (Hagar/Agar → Agar), they open together and show as one chip. English is shown beside each heading. Add a language
     by building its folder and adding it here. */
  var NAVEL = { es: { lic: "Nave\u2019s Topical Bible (1896), dominio p\u00fablico \u00b7 Traducido al espa\u00f1ol para ReadingHisWord.com (CC0)", see: "V\u00e9ase" }, pt: { lic: "Nave\u2019s Topical Bible (1896), dom\u00ednio p\u00fablico \u00b7 Traduzido para o portugu\u00eas para ReadingHisWord.com (CC0)", see: "Veja" }, zh: { lic: "Nave\u2019s Topical Bible\uff081896\uff09\uff0c\u516c\u6709\u9886\u57df \u00b7 ReadingHisWord.com \u8bd1\u4e3a\u4e2d\u6587\uff08CC0\uff09", see: "\u89c1" }, "zh-tw": { lic: "Nave\u2019s Topical Bible\uff081896\uff09\uff0c\u516c\u6709\u9818\u57df \u00b7 ReadingHisWord.com \u8b6f\u70ba\u4e2d\u6587\uff08CC0\uff09", see: "\u898b" }, ko: { lic: "Nave\u2019s Topical Bible(1896), \ud37c\ube14\ub9ad \ub3c4\uba54\uc778 \u00b7 ReadingHisWord.com \ud55c\uad6d\uc5b4 \ubc88\uc5ed(CC0)", see: "\ucc38\uc870:" }, fr: { lic: "Nave\u2019s Topical Bible (1896), domaine public \u00b7 Traduit en fran\u00e7ais pour ReadingHisWord.com (CC0)", see: "Voir" }, hi: { lic: "Nave\u2019s Topical Bible (1896), \u0938\u093e\u0930\u094d\u0935\u091c\u0928\u093f\u0915 \u0921\u094b\u092e\u0947\u0928 \u00b7 ReadingHisWord.com \u0915\u0947 \u0932\u093f\u090f \u0939\u093f\u0928\u094d\u0926\u0940 \u0905\u0928\u0941\u0935\u093e\u0926 (CC0)", see: "\u0926\u0947\u0916\u0947\u0902" }, sw: { lic: "Nave\u2019s Topical Bible (1896), kikoa cha umma \u00b7 Imetafsiriwa kwa Kiswahili kwa ajili ya ReadingHisWord.com (CC0)", see: "Tazama" }, ta: { lic: "Nave\u2019s Topical Bible (1896), \u0baa\u0bca\u0ba4\u0bc1 \u0b89\u0bb0\u0bbf\u0bae\u0bc8\u0b95\u0bcd \u0b95\u0bb3\u0bae\u0bcd \u00b7 ReadingHisWord.com-\u0b95\u0bcd\u0b95\u0bbe\u0b95\u0ba4\u0bcd \u0ba4\u0bae\u0bbf\u0bb4\u0bbf\u0bb2\u0bcd \u0bae\u0bca\u0bb4\u0bbf\u0baa\u0bc6\u0baf\u0bb0\u0bcd\u0b95\u0bcd\u0b95\u0baa\u0bcd\u0baa\u0b9f\u0bcd\u0b9f\u0ba4\u0bc1 (CC0)", see: "\u0b95\u0bbe\u0ba3\u0bcd\u0b95" }, te: { lic: "Nave\u2019s Topical Bible (1896), \u0c2a\u0c2c\u0c4d\u0c32\u0c3f\u0c15\u0c4d \u0c21\u0c4a\u0c2e\u0c48\u0c28\u0c4d \u00b7 ReadingHisWord.com \u0c15\u0c4b\u0c38\u0c02 \u0c24\u0c46\u0c32\u0c41\u0c17\u0c41\u0c32\u0c4b\u0c15\u0c3f \u0c05\u0c28\u0c41\u0c35\u0c26\u0c3f\u0c02\u0c1a\u0c2c\u0c21\u0c3f\u0c02\u0c26\u0c3f (CC0)", see: "\u0c1a\u0c42\u0c21\u0c41\u0c2e\u0c41" }, bn: { lic: "Nave\u2019s Topical Bible (1896), \u09aa\u09be\u09ac\u09b2\u09bf\u0995 \u09a1\u09cb\u09ae\u09c7\u0987\u09a8 \u00b7 ReadingHisWord.com-\u098f\u09b0 \u099c\u09a8\u09cd\u09af \u09ac\u09be\u0982\u09b2\u09be\u09af\u09bc \u0985\u09a8\u09c2\u09a6\u09bf\u09a4 (CC0)", see: "\u09a6\u09c7\u0996\u09c1\u09a8" }, ru: { lic: "Nave\u2019s Topical Bible (1896), \u043e\u0431\u0449\u0435\u0441\u0442\u0432\u0435\u043d\u043d\u043e\u0435 \u0434\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0435 \u00b7 \u043f\u0435\u0440\u0435\u0432\u0435\u0434\u0435\u043d\u043e \u043d\u0430 \u0440\u0443\u0441\u0441\u043a\u0438\u0439 \u044f\u0437\u044b\u043a \u0434\u043b\u044f ReadingHisWord.com (CC0)", see: "\u0421\u043c." }, ar: { lic: "Nave\u2019s Topical Bible (1896)\u060c \u0645\u0644\u0643 \u0639\u0627\u0645 \u00b7 \u062a\u064f\u0631\u062c\u0645 \u0625\u0644\u0649 \u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0644\u0645\u0648\u0642\u0639 ReadingHisWord.com (CC0)", see: "\u0627\u0646\u0638\u0631" } };
  function naveL() { var l = I18N.lang === "zh-TW" ? "zh-tw" : String(I18N.lang || "en").split("-")[0]; return NAVEL[l] ? l : null; }
  function topicName(slug) {
    var lg = naveL();
    return getX("data/topics/nave/" + (lg ? lg + "/" : "") + "index.json").then(function (ix) {
      var m = {}; (ix || []).forEach(function (r) { m[r[0]] = r[1]; }); return m;
    });
  }
  function openTopic(slug) {
    var lg = naveL();
    if (lg) return openTopicL(slug, lg);
    Promise.all([getX("data/topics/nave/" + bucketOf(slug) + ".json"), topicName()]).then(function (r) {
      var e = r[0] && r[0][slug], names = r[1] || {};
      if (!e) return;
      var html = (e.items || []).map(function (it) {
        return '<div class="topic-item' + (it[2] ? " sub" : "") + '">' + (it[0] ? "<b>" + esc(it[0]) + "</b> " : "") +
          (it[1] || []).map(function (x) { return rngHtml(x); }).join(", ") + "</div>";
      }).join("");
      if (e.see && e.see.length) html += '<p class="topic-see">' + esc(T("topicSee")) + " " + e.see.map(function (x) {
        return '<button type="button" class="linkish" data-topic="' + esc(x) + '">' + esc(names[x] || x) + "</button>";
      }).join(", ") + "</p>";
      showDictCard(e.h, html + '<p class="lic">Nave’s Topical Bible (1896) · Public domain</p>');
    });
  }
  function openTopicL(slug, lg) {
    Promise.all([getX("data/topics/nave/" + lg + "/index.json"), getX("data/topics/nave/index.json")]).then(function (q) {
      var ix = q[0] || [], names = {}, en = {}, nm, grp;
      ix.forEach(function (r) { names[r[0]] = r[1]; });
      (q[1] || []).forEach(function (r) { en[r[0]] = r[1]; });
      nm = names[slug];
      grp = nm ? ix.filter(function (r) { return r[1] === nm; }).map(function (r) { return r[0]; }) : [slug];
      grp = [slug].concat(grp.filter(function (x) { return x !== slug; }));
      return Promise.all(grp.map(function (s) {
        return Promise.all([getX("data/topics/nave/" + bucketOf(s) + ".json"), getX("data/topics/nave/" + lg + "/" + bucketOf(s) + ".json")]).then(function (r) {
          return [s, r[0] && r[0][s], (r[1] && r[1][s]) || { l: [] }];
        });
      })).then(function (parts) {
        parts = parts.filter(function (p) { return p[1]; });
        if (!parts.length) return;
        var html = '<p class="nave-en" lang="en">' + parts.map(function (p) { return esc(p[1].h); }).join(" \u00b7 ") + "</p>";
        parts.forEach(function (p) {
          var e = p[1], tr = p[2];
          var body = (e.items || []).map(function (it, i) {
            if (parts.length > 1 && !(it[1] || []).length && String(tr.l[i] || "").replace(/\s+/g, "").toUpperCase() === (((NAVEL[lg] && NAVEL[lg].see) || "Véase") + nm).replace(/\s+/g, "").toUpperCase()) return "";   // points to itself once merged
            var lab = tr.l[i] || it[0], eng = tr.l[i] && tr.l[i] !== it[0] ? ' <span class="nave-en" lang="en">(' + esc(it[0]) + ")</span>" : "";
            return '<div class="topic-item' + (it[2] ? " sub" : "") + '">' + (lab ? "<b>" + esc(lab) + "</b>" + eng + " " : "") +
              (it[1] || []).map(function (x) { return rngHtml(x); }).join(", ") + "</div>";
          }).join("");
          if (body && parts.length > 1) body = '<h4 class="topic-part">' + esc(e.h) + "</h4>" + body;
          html += body;
          var see = (e.see || []).filter(function (x) { return grp.indexOf(x) < 0; });
          if (see.length) html += '<p class="topic-see">' + esc(T("topicSee")) + " " + see.map(function (x) {
            return '<button type="button" class="linkish" data-topic="' + esc(x) + '">' + esc(names[x] || en[x] || x) + "</button>";
          }).join(", ") + "</p>";
        });
        showDictCard(nm || parts[0][1].h, html + '<p class="lic">' + esc(NAVEL[lg].lic) + "</p>");
      });
    });
  }
  function renderCurExtra() {
    var box = $("curExtra"); if (!box) return;
    var bk = curBook(), c = state.c, v = state.v, key = bk.slug + "|" + c + "|" + v;
    box.dataset.key = key; box.innerHTML = "";
    var parts = [];
    var done = function () { if (box.dataset.key === key) box.innerHTML = parts.filter(Boolean).join(""); };
    var pTopics = Promise.all([getX("data/topics/byverse/" + bk.slug + ".json"), topicName()]).then(function (r) {
      var t = r[0] && r[0][c] && r[0][c][v], names = r[1] || {};
      if (t && t.length) { var seenN = {}; t = t.filter(function (x) { var n = names[x] || x; if (seenN[n]) return false; seenN[n] = 1; return true; }); }   // [NAVE-L10N] one chip per translated name
      if (t && t.length) parts[0] = '<p class="cur-topics"><span class="xlabel">' + esc(T("topicsLabel")) + "</span> " + t.map(function (x) {
        return '<button type="button" class="chip" data-topic="' + esc(x) + '">' + esc(names[x] || x) + "</button>";
      }).join(" ") + "</p>";
    });
    var pHarm = /^(Mat|Mrk|Luk|Jhn)$/.test(bk.id) ? getX("data/extra/harmony.json").then(function (h) {
      if (!h) return;
      var abs = c * 1000 + v, hit = null, use = null;
      var span = function (one) {
        var p = one.split("."), m;
        if (p.length === 2) { m = /^(\d+)(?:-(\d+))?$/.exec(p[1]); return m ? [+m[1] * 1000, (m[2] ? +m[2] : +m[1]) * 1000 + 999] : null; }
        m = /^(\d+)\.(\d+)(?:-(?:(\d+)\.)?(\d+))?$/.exec(p.slice(1).join(".")); if (!m) return null;
        return [+m[1] * 1000 + +m[2], m[4] ? (m[3] ? +m[3] : +m[1]) * 1000 + +m[4] : +m[1] * 1000 + +m[2]];
      };
      var covers = function (refs) {
        var r = refs && refs[bk.id]; if (!r) return false;
        return r.split(",").some(function (one) { var z = span(one); return z && abs >= z[0] && abs <= z[1]; });
      };
      (h.sections || []).some(function (sec) {
        if (!covers(sec.refs)) return false;
        hit = sec; use = sec.refs;
        (sec.sub || []).some(function (sb) { if (covers(sb.refs)) { use = sb.refs; return true; } return false; });
        return true;
      });
      if (!hit) return;
      var others = Object.keys(use).filter(function (k) { return k !== bk.id; }).map(function (k) {
        return use[k].split(",").map(rngHtml).join(", ");
      });
      parts[1] = '<p class="cur-harmony"><span class="xlabel">' + esc(T("harmonyLabel")) + '</span> <a href="harmony.html#s' + esc(hit.n) + '">§' + esc(hit.n) + " " + esc(hit.title) + "</a>" +
        (others.length ? " · " + esc(T("harmonyPar")) + " " + others.join("; ") : "") + "</p>";
    }) : Promise.resolve();
    var pImg = getX("data/images/bypassage/" + bk.slug + ".json").then(function (d) {
      var list = (d && d[c]) || [];
      list = list.filter(function (x) { return x[3] == null || (v >= x[3] && v <= (x[4] == null ? 999 : x[4])); }).slice(0, 8);
      if (!list.length) return;
      parts[2] = '<div class="cur-images"><span class="xlabel">' + esc(T("imagesLabel")) + '</span> <a class="img-all" href="images/?b=' + esc(bk.slug) + '">' + esc(T("imagesAll")) + "</a>" +
        '<div class="img-strip">' + list.map(function (x) {
          return '<a href="images/' + esc(x[0]) + '.html" title="' + esc(x[1]) + '"><img src="' + esc(x[2]) + '" alt="' + esc(x[1]) + '" loading="lazy" width="120" height="84"></a>';
        }).join("") + "</div></div>";
    });
    var nds = ndicts();   // [NATDICT] [OPENRES]
    var pNDict = nds.length ? Promise.all(nds.map(function (nd) { return getX("data/dict/" + nd.src + "/links/" + bk.slug + ".json").catch(function () { return null; }); })).then(function (Ls) {
      var seen = {}, chips = [];
      Ls.forEach(function (L, i) {
        ((L && L[c] && L[c][v]) || []).forEach(function (x) {
          var k = nds[i].src + x[1]; if (seen[k]) return; seen[k] = 1;
          chips.push('<a href="#" class="dict chip" data-d="' + esc(String(x[1])) + '" data-src="' + esc(nds[i].src) + '">' + esc(x[2]) + "</a>");
        });
      });
      if (chips.length) parts[3] = '<p class="cur-ndict"><span class="xlabel">' + esc(nds[0].label) + "</span> " + chips.join(" ") + "</p>";
    }) : null;
    Promise.all([pTopics, pHarm, pImg, pNDict]).then(done);
  }
  function fillKjvCounts(s) {
    if (!/^[GH]\d{4}/.test(s || "")) return;
    var id = s.slice(0, 5);
    getX("data/extra/kjvcounts/" + id.slice(0, 3) + ".json").then(function (d) {
      var e = d && d[id], el = $("kjvAv");
      if (!e || !el || state.word !== s) return;
      var av = e.av.filter(function (r) { return !/^(the|of|on|a|an|to|and|in|by|for|with|unto)$/i.test(r[0]); });
      el.innerHTML = "<b>" + esc(T("kjvHead")) + "</b> " + av.slice(0, 12).map(function (r) { return esc(r[0]) + " (" + r[1] + ")"; }).join(", ") +
        (e.av.length > 12 ? ", …" : "") + " — " + esc(T("kjvTotal", e.t)) + (e.partial ? " " + esc(T("kjvPartial")) : "");
      el.hidden = false;
    });
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a.dict[data-d]");
    if (a) {
      e.preventDefault();
      var src = a.dataset.src || (a.closest("#dictBody") && $("dictBody").dataset.src) || "easton";
      openDict(a.dataset.d, src, a.dataset.base || (src === "easton" ? null : $("dictBody").dataset.base));
      return;
    }
    var sy = e.target.closest("[data-syn]");
    if (sy) { e.preventDefault(); openSyn(sy.dataset.syn); return; }
    var t = e.target.closest("[data-topic]");
    if (t) { e.preventDefault(); openTopic(t.dataset.topic); return; }
    if (e.target.closest("#dictClose")) { $("dictCard").hidden = true; }
  });
  /* Sermons on this chapter (Dick, Dec 5, 2026): data/sermons/<book-slug>.json, {"<ch>": [{id,title,ref,v1,v2,vol,no}]};
     each sermon is a static page sermons/<id>.html. Sermons on the chosen verse are listed first. */
  var sermonCache = {};
  // Hindi translations of sermons (Dick, Dec 9, 2026): study/sermons/hi/, listed in data/sermons/hi.json
  // Telugu translations added Dec 12, 2026: study/sermons/te/, listed in data/sermons/te.json
  // Korean translations added Dec 12, 2026: study/sermons/ko/, listed in data/sermons/ko.json
  // Tamil translations added Dec 16, 2026: study/sermons/ta/, listed in data/sermons/ta.json
  // Spanish and Arabic translations added Dec 20, 2026: study/sermons/es/ and ar/, listed in data/sermons/es.json and ar.json
  // German, French, Italian, Dutch, Polish, Portuguese, Haitian Creole, Lingala, Hausa, Amharic and Bengali added Dec 25, 2026
  var TR_SERM = { hi: "हिन्दी", te: "తెలుగు", ko: "한국어", ta: "தமிழ்", es: "Español", ar: "العربية", ug: "ئۇيغۇرچە", de: "Deutsch", fr: "Français", it: "Italiano", nl: "Nederlands", pl: "Polski", pt: "Português", ht: "Kreyòl ayisyen", ln: "Lingála", ha: "Hausa", am: "አማርኛ", bn: "বাংলা", ru: "Русский", uk: "Українська", zh: "简体中文", "zh-tw": "繁體中文", sw: "Kiswahili", vi: "Tiếng Việt", tl: "Tagalog", yo: "Yorùbá", my: "မြန်မာဘာသာ" };
  var trSerm = {}, trSermP = {};
  function trSermLoad(l) {
    if (!TR_SERM[l]) return Promise.resolve();
    if (!trSermP[l]) trSermP[l] = fetch("data/sermons/" + l + ".json").then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; }).then(function (a) { var o = trSerm[l] = {}; (a || []).forEach(function (id) { o[id] = 1; }); });
    return trSermP[l];
  }
  // A reader in a translated language needs that list only; an English reader sees links to every translation.
  function hiSermLoad() {
    var rl = String(I18N.lang || "en").split("-")[0];
    return rl === "en" ? Promise.all(Object.keys(TR_SERM).map(trSermLoad)) : trTitles(serDir());
  }
  // [SERTITLES] Dick, Dec 27, 2026: the box speaks the reader's language throughout. data/sermons/t/<dir>.json =
  // {p: {<preacher>: name}, no: "№ {0}", t: {<id>: title}, n: {<id>: its number or label, where not just "no"}}; built by scripts/sermon_titles.py.
  var serT = {}, serTP = {};
  function serDir() { return I18N.lang === "zh-TW" ? "zh-tw" : String(I18N.lang || "en").split("-")[0]; }
  function trTitles(d) {
    if (!TR_SERM[d]) return Promise.resolve();
    if (!serTP[d]) serTP[d] = fetch("data/sermons/t/" + d + ".json").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }).then(function (o) { serT[d] = { p: o.p || {}, no: o.no || "{0}", t: o.t || {}, n: o.n || {} }; });
    return serTP[d];
  }
  function serTr(id) {
    var ls = Object.keys(TR_SERM).filter(function (l) { return trSerm[l] && trSerm[l][id]; });
    if (!ls.length) return "";
    var links = ls.map(function (l) { return '<a href="sermons/' + l + "/" + esc(id) + '.html" lang="' + l + '"' + (l === "ar" || l === "ug" ? ' dir="rtl"' : "") + ">" + TR_SERM[l] + "</a>"; }).join(" · ");
    return ' <details class="ser-tr"><summary>In ' + ls.length + " other language" + (ls.length > 1 ? "s" : "") + "</summary>" + links + "</details>";
  }
  function renderSermons() {
    var card = $("sermonCard"), body = $("serBody");
    if (!card || !body || !state.chapter) return;
    var bk = curBook(), slug = bk.slug, c = state.c, v = state.v;
    var key = slug + "|" + c + "|" + v + "|" + state.mode + "|" + (I18N.lang || "en");
    if (body.dataset.key === key) return;
    var show = function (list) {
      if (body.dataset.pending !== key) return;
      body.dataset.key = key;
      // Dick, Dec 17, 2026: only sermons available in the reader's language (chosen, or from the browser).
      // English readers: the English sermons; hi/te/ko/ta readers: the sermons translated into their language;
      // other languages: sermons written in that language (x.lang, e.g. "zh" for both Chinese scripts).
      var rl = String(I18N.lang || "en").split("-")[0], sd = serDir(), ST = rl === "en" ? null : serT[sd], trSet = ST && ST.t;
      list = (list || []).filter(function (x) { return x.lang ? x.lang === rl : (rl === "en" || !!(trSet && trSet[x.id])); });
      if (!list.length) { card.hidden = true; body.innerHTML = ""; return; }
      var on = [], other = [];
      list.forEach(function (x) { (state.mode === "verse" && v >= (x.v1 || 1) && v <= (x.v2 || x.v1 || 999) ? on : other).push(x); });
      var li = function (x) {
        // Spurgeon sermons in our original-wording edition have no url; the rest still open at CCEL (x.url).
        var href = (trSet && !x.lang) ? ("sermons/" + sd + "/" + encodeURIComponent(x.id) + ".html") : (x.url || ("sermons/" + encodeURIComponent(x.id) + ".html"));
        var ext = x.url && !(trSet && !x.lang);
        var tt = trSet && !x.lang && trSet[x.id];
        if (tt) {
          var pr = ST.p[x.id.replace(/-\d+$/, "")] || x.by || "", nr = ST.n[x.id] || (x.no && /^\d+$/.test(x.no) ? ST.no.replace("{0}", x.no) : "");
          return '<li><a href="' + esc(href) + '">' + esc(tt) + '</a> <small class="muted">' + esc(sermonRef(x, c)) + " · " + esc(pr) + (nr ? " · " + esc(nr) : "") + "</small></li>";
        }
        return '<li><a href="' + esc(href) + '"' + (ext ? ' target="_blank" rel="noopener"' : "") + (x.lang ? ' lang="' + esc(x.lang) + '"' : "") + ">" + esc(x.title) + '</a> <small class="muted">' + esc(sermonRef(x, c)) +
          " · " + esc(x.by || "C. H. Spurgeon") + (x.no ? " · " + (/^\d/.test(x.no) ? (rl === "en" ? "No. " + esc(x.no) : ST ? esc(ST.no.replace("{0}", x.no)) : esc(x.no)) : esc(x.no)) : "") + (ext ? " · CCEL" : "") +
          (!trSet && rl === "en" ? serTr(x.id) : "") + "</small></li>";
      };
      // Dick, Dec 9, 2026: a short list, so the commentary above stays beside the text; the rest open on request
      // Dick, Dec 17, 2026: church fathers' letters (x.kind === "letter") get their own list below the sermons.
      var sorted = on.concat(other), lets = sorted.filter(function (x) { return x.kind === "letter"; });
      sorted = sorted.filter(function (x) { return x.kind !== "letter"; });
      var letBlock = function (head) {
        if (!lets.length) return "";
        var la = lets.slice(0, 60), lt = la.slice(0, 3), lr = la.slice(3);
        return '<details class="sermon-drop"' + (sorted.length ? "" : " open") + '><summary>' + esc(head) + ' <span class="sermon-n">(' + lets.length + ")</span></summary>" +
          '<ul class="sermon-list">' + lt.map(li).join("") + "</ul>" +
          (lr.length ? '<details class="sermon-more"><summary>' + esc(T("showMore", lr.length)) + '</summary><ul class="sermon-list">' + lr.map(li).join("") + "</ul></details>" : "") + "</details>";
      };
      var all = sorted.slice(0, 60), top = all.slice(0, 3), rest = all.slice(3);
      var head = T("sermonsOn", on.length ? locRef(c, v) : locRef(c));
      var lhead = T("lettersOn", on.length ? locRef(c, v) : locRef(c));
      if (!all.length) { body.innerHTML = letBlock(lhead); card.hidden = false; return; }
      var html = '<details class="sermon-drop"><summary>' + esc(head) + ' <span class="sermon-n">(' + sorted.length + ")</span></summary>" +
        '<ul class="sermon-list">' + top.map(li).join("") + "</ul>" +
        (rest.length ? '<details class="sermon-more"><summary>' + esc(T("showMore", rest.length)) + '</summary><ul class="sermon-list">' + rest.map(li).join("") + "</ul></details>" : "") +
        // the "(in English)" note fits only English readers now that the box shows sermons in the reader's language
        (rl === "en" ? '<p class="note sermon-note">' + esc(T("sermonsNote")) + "</p>" : "") + "</details>" + letBlock(lhead);
      body.innerHTML = html; card.hidden = false;
    };
    body.dataset.pending = key;
    Promise.all([sermonCache[slug] || fetch("data/sermons/" + slug + ".json").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }),
      hiSermLoad()])
      .then(function (d) { sermonCache[slug] = d[0] || {}; show(sermonCache[slug][c]); });
  }
  function renderCommentary() {
    var body = $("commBody");
    var cid = effComm();
    var info = commInfo(cid);
    updateBioLink();
    updateStudyLayout();
    renderSermons();
    if (commOff()) { body.innerHTML = ""; return; }
    if (!cid) { body.innerHTML = '<p class="note">' + esc(T("noCommFor", curName() + " " + state.c)) + "</p>"; return; }
    if (cid === DICK.id) { renderDick(body); return; }
    if (state.mode !== "verse" && state.chapter && !state.chapter.missing) { renderCommList(body, cid, info); return; }   /* [MODES] */
    delete body.dataset.key;
    var c = commFor(cid, state.v);
    if (!c) { body.innerHTML = '<p class="note">' + esc(T("noCommentOn", info ? info.name : cid, curName() + " " + state.c + ":" + state.v)) + "</p>"; return; }
    var label = esc(c.intro ? T("introTo", curName() + " " + state.c) : T("onX", curName() + " " + c.range.replace("-", "–")));
    if (!c.covers) label += " · " + esc(T("nearestComm"));
    body.innerHTML = '<p class="comm-top"><a href="' + hashFor(state.c, 0, "", "", "chapter") + '">' + esc(T("commOnAll", info ? info.name : cid, curName() + " " + state.c)) + "</a></p>" +   /* [MODES] */
      '<p class="comm-ref">' + label + "</p>" + linkComm(clean(c.html), cid) +
      (info && info.license ? '<p class="lic">' + esc(info.name) + " · " + esc(info.license) + "</p>" : "");
    trcBar(body, cid);   /* [TRCOMM] */
  }
  /* [MODES] chapter mode: the commentator's whole chapter in verse order, introduction first.
     Range mode: the notes on the range (with the note already in force at its first verse).
     The note on the chosen verse is highlighted and scrolled into view. Built once per passage. */
  var commChapterObj = null;
  function commEndAbs(r, c, v) {
    var m = /(\d+):(\d+)(?:\s*[-–]\s*(?:(\d+):)?(\d+))?/.exec(r || "");
    if (!m) return c * 1000 + v;
    return (m[3] ? +m[3] : +m[1]) * 1000 + (m[4] ? +m[4] : +m[2]);
  }
  function renderCommList(body, cid, info) {
    var key = cid + "|" + state.key + (trcHas(state.chapter) ? "|tr" : ""), nm = curName();   /* [TRCOMM] redraw once the translation is in */
    if (body.dataset.key !== key || commChapterObj !== state.chapter) {
      var ch = state.chapter, items = [];
      if (ch.verseOnly) {
        ((ch.notes && ch.notes[cid]) || []).forEach(function (n) {
          var r = n.range || (n.c + ":" + n.v);
          items.push({ s: n.c * 1000 + (n.v || 0), e: n.intro ? n.c * 1000 : commEndAbs(r, n.c, n.v), html: n.html,
            label: n.intro ? T("introTo", nm + " " + n.c) : T("onX", nm + " " + r.replace("-", "–")) + (n.preceding ? " · " + T("beginsBefore") : "") });
        });
      } else {
        var pro = state.c === 1 && ch.prologue && ch.prologue[cid];   // the book introduction, before chapter 1
        if (pro) items.push({ s: state.c * 1000, e: state.c * 1000, html: pro, label: T("introTo", nm) });
        var it = ch.intro && ch.intro[cid];
        if (it) items.push({ s: state.c * 1000, e: state.c * 1000, html: it, label: T("introTo", nm + " " + state.c) });
        (ch.verses || []).forEach(function (x) {
          if (!(x.comm && x.comm[cid])) return;
          var r = (x.commRange && x.commRange[cid]) || (state.c + ":" + x.v);
          items.push({ s: state.c * 1000 + x.v, e: commEndAbs(r, state.c, x.v), html: x.comm[cid], label: T("onX", nm + " " + r.replace("-", "–")) });
        });
      }
      var rc1 = state.range ? state.range.c1 : state.c;
      body.innerHTML = '<p class="comm-top">' + (state.mode === "chapter" ? esc(T("commOnAll", info ? info.name : cid, nm + " " + state.c)) :
        esc(T("commOn", info ? info.name : cid, routeLabel())) + ' · <a href="' + hashFor(rc1, 0, "", "", "chapter") + '">' + esc(T("wholeChapter")) + "</a>") +
        ' <span class="c-jump-wrap" hidden>· <button type="button" class="linkish" id="commJump"></button></span></p>' +
        (items.length ? items.map(function (x) {
          return '<div class="c-item" data-s="' + x.s + '" data-e="' + x.e + '"><p class="comm-ref">' + esc(x.label) + "</p>" + linkComm(clean(x.html), cid) + "</div>";
        }).join("") : '<p class="note">' + esc(T("noNotesHere")) + "</p>") +
        (info && info.license ? '<p class="lic">' + esc(info.name) + " · " + esc(info.license) + "</p>" : "");
      body.dataset.key = key; commChapterObj = state.chapter;
      trcBar(body, cid);   /* [TRCOMM] */
      $("commJump").addEventListener("click", function () { scrollCommTo(body, true); });
    }
    var nodes = body.querySelectorAll(".c-item"), hit = [], sel = state.c * 1000 + state.v;
    nodes.forEach(function (n) { n.classList.remove("is-cur"); });
    if (state.hl) {
      nodes.forEach(function (n) { var a = +n.dataset.s, b = +n.dataset.e; if (a % 1000 && a <= sel && sel <= b) hit.push(n); });
      if (!hit.length) { var prev = null; nodes.forEach(function (n) { if (+n.dataset.s % 1000 && +n.dataset.s <= sel) prev = n; }); if (prev) hit.push(prev); }
      hit.forEach(function (n) { n.classList.add("is-cur"); });
    }
    var jw = body.querySelector(".c-jump-wrap");
    if (jw) { jw.hidden = !hit.length; $("commJump").textContent = T("jumpNote", state.v); }
    if (hit.length) scrollCommTo(body, false);
  }
  function scrollCommTo(body, force) {
    var t = body.querySelector(".c-item.is-cur"); if (!t) return;
    if (body.scrollHeight > body.clientHeight + 4) body.scrollTop = t.offsetTop - 8;   // desktop: the panel scrolls by itself
    else if (force) t.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function renderPrintComm() {
    var cid = effComm(), box = $("printComm");
    if (state.mode !== "chapter") { box.innerHTML = ""; return; }   /* [MODES] verse and range modes print their own commentary panel */
    var info = commInfo(cid);
    if (!cid) { box.innerHTML = ""; return; }
    var head = "<h2>" + esc(T("commOn", info ? info.name : T("commentary"), curName() + " " + state.c)) + "</h2>";
    if (cid === DICK.id) {
      var cands = lessonsForChapter(), want = curBook().slug + "/" + state.c;
      box.innerHTML = "";
      Promise.all(cands.map(function (l) { return fetchOutline(l).catch(function () { return null; }); })).then(function (hs) {
        if (curBook().slug + "/" + state.c !== want || effComm() !== DICK.id) return;
        var all = dickSections(cands, hs).sort(function (x, y) { return (x.ref.c1 * 1000 + x.ref.v1) - (y.ref.c1 * 1000 + y.ref.v1) || (x.lesson.d < y.lesson.d ? -1 : 1) || x.n - y.n; });
        var par = parallelHtml(cands, hs, all);
        box.innerHTML = all.length || par ? head + all.map(function (s) {
          return '<div class="pc-item"><p class="comm-ref">' + esc(refLabel(s.ref)) + " · " + esc(T("lessonOfDate", fmtDate(s.lesson.d))) + "</p>" + clean(s.html) + "</div>";
        }).join("") + par : "";
      });
      return;
    }
    var vs = (state.chapter && state.chapter.verses) || [];
    var it = state.chapter && state.chapter.intro && state.chapter.intro[cid];
    var pro = state.c === 1 && state.chapter && state.chapter.prologue && state.chapter.prologue[cid];   /* [MODES] */
    var parts = (pro ? ['<div class="pc-item"><p class="comm-ref">' + esc(T("introTo", curName())) + "</p>" + clean(pro) + "</div>"] : []).concat(
      it ? ['<div class="pc-item"><p class="comm-ref">' + esc(T("introTo", curName() + " " + state.c)) + "</p>" + clean(it) + "</div>"] : []).concat(
      vs.filter(function (x) { return x.comm && x.comm[cid]; }).map(function (x) {
        var r = (x.commRange && x.commRange[cid]) || (state.c + ":" + x.v);
        return '<div class="pc-item"><p class="comm-ref">' + esc(curName()) + " " + esc(r) + "</p>" + clean(x.comm[cid]) + "</div>";
      }));
    box.innerHTML = parts.length ? head + parts.join("") : "";
  }

  /* ---------- word study ---------- */
  var wordData = null;      // entry from words file (or null)
  var wordToken = null;     // token clicked in the verse
  function bucket(s) { return "data/words/" + s.slice(0, 3) + ".json"; }
  function findToken(s) {
    var vo = verseObj(state.v);
    var ws = (vo && vo.words) || [];
    for (var i = 0; i < ws.length; i++) if (normS(ws[i].s) === s) return ws[i];
    return null;
  }
  var wordFail = false;   // the entry could not be fetched (not the same as having no entry)
  function openWord(s) {
    var panel = $("wordPanel");
    wordToken = findToken(s);
    panel.hidden = false;
    panel.innerHTML = '<p class="loading">' + esc(T("loadWord")) + "</p>";
    if (isSheet()) { document.body.classList.add("sheet-open"); }
    resetSidebar();
    highlightWord();
    wordFail = false;
    return getJSON(bucket(s)).then(function (b) { return b && b[s]; }, function (e) { if (state.word === s) wordFail = !(e && e.status === 404); return null; }).then(function (d) {
      if (state.word !== s) return;
      wordData = d || null;
      renderWord(s);
    });
  }
  function closeWord(fromRoute) {
    var panel = $("wordPanel");
    if (panel.hidden) return;
    panel.hidden = true; panel.innerHTML = "";
    document.body.classList.remove("sheet-open");
    state.word = ""; wordData = null;
    highlightWord();
    if (!fromRoute) go(state.c, selV());
    if (lastFocus && document.contains(lastFocus)) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} }
  }
  function isSheet() { return window.innerWidth < 1000; }
  function highlightWord() {
    document.querySelectorAll(".iw.hl").forEach(function (n) { n.classList.remove("hl"); });
    if (state.word) document.querySelectorAll('#interlinear .iw[data-s="' + state.word + '"]').forEach(function (n) { n.classList.add("hl"); });
  }

  var TABS = [["lex", "tabLex", "tabLexS"], ["conc", "tabConc", "tabConcS"], ["ety", "tabEty", "tabEtyS"], ["xref", "tabXref", "tabXrefS"]];   // [id, label key, short label key]
  /* ---------- pronunciation (Dick, Dec 4, 2026): the browser's own speech voices, nothing hosted ----------
     Uses a Hebrew (he/iw) or Greek (el) voice when the device has one: modern Israeli and modern Greek
     pronunciation. Without one, an English voice reads the transliteration as a rough guide. */
  var SPEECH = !!(window.speechSynthesis && window.SpeechSynthesisUtterance);
  function voiceFor(lg) {
    if (!SPEECH) return null;
    var want = lg === "he" ? /^(he|iw)\b/i : /^el\b/i;
    var vs = speechSynthesis.getVoices().filter(function (v) { return want.test(v.lang.replace("_", "-")); });
    vs.sort(function (a, b) { return (b.localService ? 0 : 1) - (a.localService ? 0 : 1); });   // prefer the higher-quality online voices
    return vs[0] || null;
  }
  if (SPEECH) { try { speechSynthesis.getVoices(); speechSynthesis.addEventListener("voiceschanged", function () { speechSynthesis.getVoices(); }); } catch (e) { /* ignore */ } }
  function speakable(text, lg) {
    var t = String(text || "").normalize("NFD");
    if (lg === "he") return t.replace(/[\u0591-\u05AF\u05BD\u05C0\u05C3\u05C6]/g, "").replace(/\u05BE/g, " ").normalize("NFC");   // drop cantillation, sof pasuq, maqaf
    // polytonic → monotonic Greek, which modern voices read reliably
    return t.replace(/[\u0313\u0314\u0342\u0345\u0306\u0304]/g, "").replace(/\u0300/g, "\u0301").normalize("NFC");
  }
  // Recorded pronunciations of each lexicon lemma (study/audio/<Strong's>.mp3, made with the Thorsten voice; CC0).
  // Each word plays once, then again after a 1.5-second pause (Dick, Dec 4, 2026).
  var player = null, repeatTimer = null;
  function playLemma(s, text, tr, lg, btn) {
    try {
      if (player) { player.pause(); }
      clearTimeout(repeatTimer);
      var a = player = new Audio("audio/" + encodeURIComponent(s) + ".mp3"), plays = 0;
      if (btn) btn.classList.add("playing");
      a.onended = function () {
        if (++plays < 2 && player === a) repeatTimer = setTimeout(function () { if (player === a) { a.currentTime = 0; a.play(); } }, 1500);
        else if (btn) btn.classList.remove("playing");
      };
      player.onerror = function () { if (btn) btn.classList.remove("playing"); speakWord(text, tr, lg, btn); };
      var p = player.play(); if (p && p.catch) p.catch(function () { if (btn) btn.classList.remove("playing"); speakWord(text, tr, lg, btn); });
    } catch (e) { speakWord(text, tr, lg, btn); }
  }
  function speakWord(text, tr, lg, btn) {
    if (!SPEECH) return;
    clearTimeout(repeatTimer); speechSynthesis.cancel();
    var v = voiceFor(lg), u;
    if (v) { u = new SpeechSynthesisUtterance(speakable(text, lg)); u.voice = v; u.lang = v.lang; u.rate = 0.75; }
    else if (tr) { u = new SpeechSynthesisUtterance(String(tr).replace(/['ʼʽ’]/g, "").replace(/\./g, "-").toLowerCase()); u.lang = "en-US"; u.rate = 0.7; }
    else return;
    if (btn) btn.classList.add("playing");
    var again = new SpeechSynthesisUtterance(u.text); again.voice = u.voice; again.lang = u.lang; again.rate = u.rate;
    u.onend = function () { clearTimeout(repeatTimer); repeatTimer = setTimeout(function () { speechSynthesis.speak(again); }, 1500); };
    again.onend = u.onerror = again.onerror = function () { if (btn) btn.classList.remove("playing"); };
    speechSynthesis.speak(u);
  }
  function speakBtn(text, tr, lg, small, strongs) {
    // the lemma has a recording; the form in the verse uses the device's own voice, and only if it has one
    if (!strongs && !(SPEECH && voiceFor(lg))) return "";
    var tip = T(strongs ? "hearIt" : "hearForm");
    return '<button type="button" class="speak' + (small ? " small" : "") + '"' + (strongs ? ' data-s="' + esc(strongs) + '"' : "") + ' data-say="' + esc(text) + '" data-tr="' + esc(tr || "") + '" data-lg="' + lg + '" aria-label="' + esc(tip) + '" title="' + esc(tip) + '">' +
      '<svg viewBox="0 0 24 24" width="' + (small ? 16 : 20) + '" height="' + (small ? 16 : 20) + '" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>';
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button.speak");
    if (!b) return;
    if (b.getAttribute("data-s")) playLemma(b.getAttribute("data-s"), b.getAttribute("data-say"), b.getAttribute("data-tr"), b.getAttribute("data-lg"), b);
    else speakWord(b.getAttribute("data-say"), b.getAttribute("data-tr"), b.getAttribute("data-lg"), b);
  });

  // The transliteration in the reader's own script or spelling (phon.js; Dick, Dec 20, 2026). English keeps the original.
  function phon(tr, strong) { try { return tr && window.RHWPhon ? window.RHWPhon.conv(tr, /^H/.test(strong || ""), String(I18N.lang || "en")) : tr; } catch (e) { return tr; } }
  function phonRtl() { return !!(window.RHWPhon && window.RHWPhon.rtl(String(I18N.lang || "en"))); }
  function renderWord(s) {
    var d = wordData || {}, t = wordToken || {};
    var lemma = d.lemma || t.lemma || t.g || s;
    var tr = phon(d.tr || "", s);
    var gloss = (t.gl && GLM && GLM[(t.s || "") + "\t" + t.gl]) || d.gloss || t.gl || "";
    var st = d.stats || {};
    var panel = $("wordPanel");
    var sub = [];
    if (tr) sub.push("<i>" + esc(tr) + "</i>");
    if (gloss) sub.push("“" + esc(gloss) + "”");
    sub.push("<b>" + esc(s) + "</b>");
    if (st.ot) sub.push(esc(T("xOT", st.ot)) + (bookCount(st, curBook().id) ? ", " + esc(T("xIn", bookCount(st, curBook().id), curName())) : ""));
    if (st.nt) sub.push(esc(T("xNT", st.nt)) + (bookCount(st, curBook().id) ? ", " + esc(T("xIn", bookCount(st, curBook().id), curName())) : ""));
    var html = '<div class="wp-head"><div><h2 class="wp-lemma" translate="no" id="wpTitle" lang="' + wordLang(s) + '"' + (wordLang(s) === "he" ? ' dir="rtl"' : "") + ' tabindex="-1">' + esc(lemma) + "</h2>" + speakBtn(lemma, tr, wordLang(s), false, s) +
      '<p class="wp-sub">' + sub.join(" · ") + (t.g && t.g !== lemma ? " · " + esc(T("inRef", curName() + " " + state.c + ":" + state.v)) + ': <span lang="' + wordLang(s) + '">' + esc(t.g) + "</span>" + speakBtn(t.g, t.tr, wordLang(s), true) : "") + "</p></div>" +
      '<button type="button" class="help-q" id="wpHelp" aria-expanded="false" aria-controls="wpHelpBox" aria-label="' + esc(T("helpBtn")) + '" title="' + esc(T("helpBtn")) + '">?</button>' +
      '<button type="button" class="btn small wp-close" id="wpClose">' + esc(T("close")) + ' <span aria-hidden="true">✕</span></button></div>' +
      '<p class="help-box" id="wpHelpBox" hidden></p>';
    html += '<div class="tabs" role="tablist" aria-label="' + esc(T("wordStudy")) + '">' + TABS.map(function (tb) {
      var on = tb[0] === state.wordTab;
      return '<button type="button" role="tab" class="tab" id="tab-' + tb[0] + '" data-tab="' + tb[0] + '" aria-controls="tp" aria-selected="' + on + '" tabindex="' + (on ? 0 : -1) + '"><span class="long">' + esc(T(tb[1])) + '</span><span class="short" aria-hidden="true">' + esc(T(tb[2])) + "</span></button>";
    }).join("") + "</div>";
    html += '<div class="tabpanel" id="tp" role="tabpanel" translate="no" aria-labelledby="tab-' + state.wordTab + '"></div>';
    panel.innerHTML = html;
    if (!wordData) panel.querySelector(".wp-sub").insertAdjacentHTML("afterend", wordFail ? '<p class="note">' + esc(T("dataErr")) + ' <button type="button" class="btn small" id="wpRetry">' + esc(T("tryAgain")) + "</button></p>" : '<p class="note">' + esc(T("wordNA", s)) + "</p>");
    if ($("wpRetry")) $("wpRetry").addEventListener("click", function () { openWord(s); });
    $("wpClose").addEventListener("click", function () { closeWord(false); });
    wireHelp($("wpHelp"), $("wpHelpBox"), wordHelpText);
    var tabs = panel.querySelector(".tabs");
    tabs.addEventListener("click", function (e) { var b = e.target.closest(".tab"); if (b) selectTab(b.dataset.tab, false); });
    tabs.addEventListener("keydown", function (e) {
      var i = TABS.findIndex(function (x) { return x[0] === state.wordTab; });
      var n = e.key === "ArrowRight" ? i + 1 : e.key === "ArrowLeft" ? i - 1 : e.key === "Home" ? 0 : e.key === "End" ? TABS.length - 1 : null;
      if (n == null) return;
      e.preventDefault(); selectTab(TABS[(n + TABS.length) % TABS.length][0], true);
    });
    renderTab();
    var head = panel.querySelector(".wp-head");
    if (head) panel.style.setProperty("--wp-head-h", head.offsetHeight + "px");
    var h = $("wpTitle"); if (h) { try { h.focus({ preventScroll: !isSheet() }); } catch (e) {} }
    if (!isSheet()) {
      var r = panel.getBoundingClientRect();
      if (r.top < 0 || r.top > window.innerHeight - 80) resetSidebar(true);
    } else { panel.scrollTop = 0; }
  }
  /* Help icons (Dick, Dec 5, 2026): a faded "?" beside the panel's close button opens a few plain lines on what the
     panel is for. In the word panel the text follows the open tab. */
  var HELPKEY = { lex: "helpLex", conc: "helpConc", ety: "helpEty", xref: "helpXref" };
  function wordHelpText() { return T(HELPKEY[state.wordTab] || "helpLex") + (state.wordTab === "ety" ? " " + T("helpLxx") : "") + " " + T("helpSpeak"); }
  function wireHelp(btn, box, textFn) {
    if (!btn || !box) return;
    btn.title = T("helpBtn"); btn.setAttribute("aria-label", T("helpBtn"));
    var show = function (on) { box.hidden = !on; btn.setAttribute("aria-expanded", on ? "true" : "false"); if (on) box.textContent = textFn(); };
    btn.addEventListener("click", function () { show(box.hidden); });
    btn.addEventListener("keydown", function (e) { if (e.key === "Escape" && !box.hidden) { e.preventDefault(); show(false); } });
    box.refresh = function () { if (!box.hidden) box.textContent = textFn(); };
  }
  function selectTab(id, focus) {
    state.wordTab = id; store.set("wordTab", id);
    document.querySelectorAll("#wordPanel .tab").forEach(function (b) {
      var on = b.dataset.tab === id; b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; if (on && focus) b.focus();
    });
    $("tp").setAttribute("aria-labelledby", "tab-" + id);
    var hb = $("wpHelpBox"); if (hb && hb.refresh) hb.refresh();
    renderTab();
  }
  function renderTab() {
    var tp = $("tp"); if (!tp) return;
    var fn = { lex: tabLex, conc: tabConc, ety: tabEty, xref: tabXref }[state.wordTab] || tabLex;
    fn(tp);
  }
  function lexList() { return /^H/.test(state.word) ? (meta.hebrewLexicons || []) : (meta.lexicons || []); }
  function lexName(id) {
    var l = lexList().filter(function (x) { return x.id === id; })[0] || { id: id, name: id };
    if (id === "gesenius") l = { id: id, name: "Gesenius' Hebrew and Chaldee Lexicon (Tregelles, 1857)", license: l.license };
    return l;
  }
  function tabLex(tp) {
    var lex = (wordData && wordData.lex) || {};
    // Dick, Dec 4, 2026: Strong's first (and the one opened), then BDB, then Gesenius, then the STEPBible brief lexicon.
    // Greek follows the same pattern: Strong's, Abbott-Smith, LSJ, then TBESG.
    var PREF = ["strongs", "bdb", "gesenius", "thayer", "abbott", "lsj", "tbesh", "tbesg"];
    var order = lexList().map(function (l) { return l.id; }).sort(function (a, b) {
      var x = PREF.indexOf(a), y = PREF.indexOf(b); return (x < 0 ? 99 : x) - (y < 0 ? 99 : y);
    });
    Object.keys(lex).forEach(function (k) { if (order.indexOf(k) < 0) order.push(k); });
    var ids = order.filter(function (k) { return lex[k]; });
    if (!ids.length) { tp.innerHTML = wordFail ? "" : '<p class="note">' + esc(T("noLex")) + "</p>"; return; }
    tp.innerHTML = ids.map(function (k, i) {
      var l = lexName(k);
      return '<details class="lex"' + (i === 0 ? " open" : "") + "><summary>" + esc(l.name) + (l.license ? " <small>· " + esc(l.license) + "</small>" : "") + "</summary>" +
        '<div class="lex-body">' + clean(lex[k]) + "</div></details>";
    }).join("");
    positionScans(tp);
    fillSynonyms(tp, state.word);
    fillD43Words(tp, state.word);
    trLexFill(tp, state.word);   /* [TRCOMM] */
  }
  // Hindi, Telugu and Tamil readers: the key-term articles of Door43's translationWords (CC BY-SA 4.0) for this Strong's number
  function fillD43Words(tp, s) {
    var l = String(I18N.lang);
    if (D43_LANGS.indexOf(l) < 0) return;
    var m = /^([GH])0*(\d+)/.exec(s || ""); if (!m) return;
    var key = m[1] + (+m[2]);
    getX("data/" + l + "/tw/strongs.json").then(function (ix) {
      var ids = ix && ix.s && ix.s[key];
      if (!ids || !ids.length || state.word !== s || String(I18N.lang) !== l) return;
      var box = document.createElement("div"), gl = d43Str(l, "d43Gloss");
      box.className = "hw-box"; box.lang = l;
      box.innerHTML = "<h3>" + esc(d43Str(l, "d43Dict")) + "</h3>" + ids.slice(0, 6).map(function (id, i) {
        return '<details class="lex hw-art" data-hw="' + esc(id) + '"' + (i === 0 ? " open" : "") + "><summary>" + esc(ix.t[id] || id) + '</summary><div class="lex-body"></div></details>';
      }).join("") + (gl ? '<p class="hw-gl"><a href="glossary/">' + esc(gl) + "</a></p>" : "") + '<p class="lic">' + esc(d43Lic(l)) + "</p>";
      tp.insertBefore(box, tp.firstChild);
      var load = function (d) {
        var b = d.querySelector(".lex-body"); if (b.dataset.done) return; b.dataset.done = "1";
        getX("data/" + l + "/tw/" + d.dataset.hw + ".json").then(function (a) { b.innerHTML = a ? clean(a.h) : ""; });
      };
      box.querySelectorAll(".hw-art").forEach(function (d) { if (d.open) load(d); d.addEventListener("toggle", function () { if (d.open) load(d); }); });
      box.addEventListener("click", function (e) {   // a link to another article opens it in place
        var a = e.target.closest("a.hw"); if (!a) return; e.preventDefault();
        var id = a.dataset.hw, ex = box.querySelector('.hw-art[data-hw="' + id + '"]');
        if (!ex) {
          ex = document.createElement("details"); ex.className = "lex hw-art"; ex.dataset.hw = id;
          ex.innerHTML = "<summary>" + esc((ix.t && ix.t[id]) || id) + '</summary><div class="lex-body"></div>';
          ex.addEventListener("toggle", function () { if (ex.open) load(ex); });
          box.insertBefore(ex, box.querySelector(".lic"));
        }
        ex.open = true; load(ex); ex.scrollIntoView({ behavior: "smooth", block: "nearest" });
      });
    });
  }
  // Trench (1880) and Girdlestone (1897) synonym studies (Dick, Dec 5, 2026)
  var SYNBOOK = { trench: "R. C. Trench, Synonyms of the New Testament (1880)", girdlestone: "R. B. Girdlestone, Synonyms of the Old Testament (1897)" };
  function fillSynonyms(tp, s) {
    if (!/^[GH]\d{4}/.test(s || "")) return;
    getX("data/syn/bystrong.json").then(function (b) {
      var list = b && b[s.slice(0, 5)];
      if (!list || !list.length || state.word !== s) return;
      var box = document.createElement("div");
      box.className = "syn-box";
      box.innerHTML = "<h3>" + esc(T("synHead")) + '</h3><p class="note">' + esc(T("synNote")) + "</p><ul class=\"syn-list\">" + list.map(function (r) {
        return '<li><button type="button" class="linkish" data-syn="' + esc(r[0] + ":" + r[1]) + '">' + esc(r[2]) + "</button> <small class=\"muted\">" +
          esc(r[0] === "trench" ? "Trench" : "Girdlestone") + (r[0] === "girdlestone" ? " \u00b7 " + esc(T("synApprox")) : "") + "</small></li>";
      }).join("") + "</ul>";
      tp.appendChild(box);
    });
  }
  function openSyn(key) {
    var p = key.split(":");
    getX("data/syn/" + p[0] + ".json").then(function (d) {
      var e = (d || []).filter(function (x) { return x.id === p[1]; })[0];
      if (!e) return;
      $("dictBody").dataset.src = ""; $("dictBody").dataset.base = "";
      showDictCard(e.title, '<div class="dict-entry syn-entry">' + clean(e.html) + "</div>" + '<p class="lic">' + esc(SYNBOOK[p[0]]) + " \u00b7 Public domain</p>");
    });
  }
  // Gesenius page scans: open the scroll box near the entry (data-f = fraction of the two stacked columns)
  function positionScans(root) {
    root.querySelectorAll(".ges-scan").forEach(function (box) {
      var go = function () { if (box.offsetParent) box.scrollTop = Math.max(0, parseFloat(box.dataset.f || 0) * box.scrollHeight - 16); };
      go();
      var d = box.closest("details");
      if (d) d.addEventListener("toggle", function () { if (d.open) go(); });
    });
  }
  function opt(v, label, sel) { return '<option value="' + esc(v) + '"' + (v === sel ? " selected" : "") + ">" + esc(label) + "</option>"; }
  var concState = { book: "", form: "", gloss: "", limit: 100 };
  function tabConc(tp) {
    var occ = (wordData && wordData.occ) || [];
    if (!occ.length) { tp.innerHTML = '<p class="note">' + esc(T("noConc")) + "</p>"; return; }
    var books = {}, forms = {}, glosses = {};
    occ.forEach(function (o) { var b = String(o[0]).split(".")[0]; books[b] = (books[b] || 0) + 1; forms[o[1]] = (forms[o[1]] || 0) + 1; var g = (o[3] || "").toLowerCase(); if (g) glosses[g] = (glosses[g] || 0) + 1; });
    var bookKeys = Object.keys(books).sort(function (a, b) { var ia = BOOK_ORDER.indexOf(a), ib = BOOK_ORDER.indexOf(b); return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib); });
    var byCount = function (o) { return Object.keys(o).sort(function (a, b) { return o[b] - o[a] || a.localeCompare(b); }); };
    tp.innerHTML = '<div class="filters">' +
      '<label>' + esc(T("book")) + '<select class="sel" data-f="book">' + opt("", T("allBooks", occ.length), concState.book) + bookKeys.map(function (b) { return opt(b, bookName(b) + " (" + books[b] + ")", concState.book); }).join("") + "</select></label>" +
      '<label>' + esc(T("form")) + '<select class="sel" data-f="form" lang="' + wordLang(state.word) + '">' + opt("", T("allForms"), concState.form) + byCount(forms).map(function (f) { return opt(f, f + " (" + forms[f] + ")", concState.form); }).join("") + "</select></label>" +
      '<label>' + esc(T("rendering")) + '<select class="sel" data-f="gloss">' + opt("", T("allRenderings"), concState.gloss) + byCount(glosses).map(function (g) { return opt(g, g + " (" + glosses[g] + ")", concState.gloss); }).join("") + "</select></label>" +
      '</div><p class="stat-line" id="concCount" aria-live="polite"></p><ul class="occ-list" id="occList"></ul><div id="concMore"></div>';
    tp.querySelector(".filters").addEventListener("change", function (e) {
      var f = e.target.dataset.f; if (!f) return;
      concState[f] = e.target.value; concState.limit = 100; drawOcc(occ);
    });
    drawOcc(occ);
  }
  function drawOcc(occ) {
    var cur = curBook().id + "." + state.c + "." + state.v;
    var rows = occ.filter(function (o) {
      return (!concState.book || String(o[0]).split(".")[0] === concState.book) &&
        (!concState.form || o[1] === concState.form) &&
        (!concState.gloss || (o[3] || "").toLowerCase() === concState.gloss);
    });
    $("concCount").textContent = T("occCount", rows.length, occ.length) + (rows.length > concState.limit ? " " + T("showingN", concState.limit) : "");
    $("occList").innerHTML = rows.slice(0, concState.limit).map(function (o) {
      return '<li' + (o[0] === cur ? ' class="cur"' : "") + '><span class="r">' + refHtml(o[0]) + '</span><span><span class="f" lang="' + wordLang(state.word) + '">' + esc(o[1]) + '</span> <span class="g">' + esc(o[3] || "") + '</span>' + (o[2] ? '<span class="m">' + esc(o[2]) + "</span>" : "") + "</span></li>";
    }).join("");
    var more = $("concMore");
    more.innerHTML = rows.length > concState.limit ? '<button type="button" class="btn small more">' + esc(T("showMore", Math.min(100, rows.length - concState.limit))) + "</button>" : "";
    var b = more.querySelector("button");
    if (b) b.addEventListener("click", function () { concState.limit += 100; drawOcc(occ); });
  }
  function bars(pairs, labelFn, max, cls) {
    var top = Math.max.apply(null, pairs.map(function (p) { return p[1]; }).concat([1]));
    return '<ul class="bars' + (cls ? " " + cls : "") + '">' + pairs.slice(0, max || 30).map(function (p) {
      var lab = labelFn ? labelFn(p[0]) : p[0];
      return '<li><span class="lab" title="' + esc(lab) + '">' + esc(lab) + '</span><span class="bar" aria-hidden="true"><i style="width:' + Math.max(2, Math.round(p[1] / top * 100)) + '%"></i></span><span class="n">' + p[1] + "×</span></li>";
    }).join("") + "</ul>";
  }
  function tabEty(tp) {
    var d = wordData || {}, st = d.stats || {}, out = [];
    out.push("<h3>" + esc(T("rootFamily")) + "</h3>");
    if (d.family && d.family.length) {
      out.push('<ul class="chips">' + d.family.map(function (f) {
        var s = normS(f.s);
        return '<li><button type="button" data-open="' + esc(s) + '"><span lang="' + wordLang(s) + '">' + esc(f.lemma || s) + "</span></button> <small class=\"muted\">" + esc(s) + (f.gloss ? " · " + esc(f.gloss) : "") + "</small></li>";
      }).join("") + "</ul>");
    } else out.push('<p class="note">' + esc(T("noFamily")) + "</p>");
    out.push("<h3>" + esc(T("howTranslated")) + "</h3>");
    out.push('<p class="stat-line kjv-av" id="kjvAv" hidden></p>');
    if (st.renderings && st.renderings.length) {
      if (st.ot) out.push('<p class="stat-line">' + esc(T("occOT", st.ot)) + (bookCount(st, curBook().id) ? ", " + esc(T("nIn", bookCount(st, curBook().id), curName())) : "") + ".</p>");
      out.push('<p class="stat-line">' + (st.nt ? esc(T("occNT", st.nt)) + (bookCount(st, curBook().id) ? ", " + esc(T("nIn", bookCount(st, curBook().id), curName())) : "") + "." : "") + "</p>");
      out.push(bars(st.renderings, function (r) { return "“" + r + "”"; }, 15, "rend"));
    } else out.push('<p class="note">' + esc(T("noStats")) + "</p>");
    if (st.byBook && st.byBook.length) {
      out.push("<h3>" + esc(T("whereOccurs")) + "</h3>");
      var bb = st.byBook.slice().sort(function (a, b) { return BOOK_ORDER.indexOf(a[0]) - BOOK_ORDER.indexOf(b[0]); });
      out.push(bars(bb, bookName, 40));
    }
    if (d.forms && d.forms.length) {
      out.push("<h3>" + esc(T("forms")) + "</h3>");
      out.push('<ul class="chips">' + d.forms.slice(0, 60).map(function (f) { return '<li><span lang="' + wordLang(state.word) + '">' + esc(f[0]) + "</span> <small class=\"muted\">" + esc(f[1]) + "×</small></li>"; }).join("") + "</ul>");
    }
    // Septuagint renderings (Dick, Dec 5, 2026): a historical witness, not Scripture; never listed among the translations.
    var lxxRefs = function (refs) {
      return (refs || []).length ? ' <span class="lxx-eg">' + refs.map(function (r) { return refHtml(r); }).join(", ") + "</span>" : "";
    };
    var lxxMax = 1;
    if (d.lxxr && d.lxxr.length && /^H/.test(state.word)) {
      out.push("<h3>" + esc(T("lxxHead")) + '</h3><p class="note">' + esc(T("lxxNote")) + "</p>");
      d.lxxr.forEach(function (r) { lxxMax = Math.max(lxxMax, r[3]); });
      out.push('<ul class="lxx-list">' + d.lxxr.map(function (r) {
        var gk = '<span class="greek" lang="grc">' + esc(r[0]) + "</span>";
        return "<li>" + (r[1] ? '<button type="button" class="linkish" data-open="' + esc(normS(r[1])) + '">' + gk + "</button>" : gk) +
          ' <small class="muted">' + esc(r[1] || "") + (r[2] ? " · " + esc(r[2]) : "") + "</small>" +
          ' <span class="lxx-n"><span class="lxx-bar" style="width:' + Math.max(3, Math.round(60 * r[3] / lxxMax)) + 'px"></span>' + r[3] + "×</span>" + lxxRefs(r[4]) + "</li>";
      }).join("") + "</ul>");
    } else if (d.lxxh && d.lxxh.length && /^G/.test(state.word)) {
      out.push("<h3>" + esc(T("lxxHeadG")) + '</h3><p class="note">' + esc(T("lxxNoteG")) + "</p>");
      d.lxxh.forEach(function (r) { lxxMax = Math.max(lxxMax, r[3]); });
      out.push('<ul class="lxx-list">' + d.lxxh.map(function (r) {
        return '<li><button type="button" class="linkish" data-open="' + esc(normS(r[0])) + '"><span class="hebrew" lang="he" dir="rtl">' + esc(r[1] || r[0]) + "</span></button>" +
          ' <small class="muted">' + esc(r[0]) + (r[2] ? " · " + esc(r[2]) : "") + "</small>" +
          ' <span class="lxx-n"><span class="lxx-bar" style="width:' + Math.max(3, Math.round(60 * r[3] / lxxMax)) + 'px"></span>' + r[3] + "×</span>" + lxxRefs(r[4]) + "</li>";
      }).join("") + "</ul>");
    } else if (d.lxx && d.lxx.length && /^H/.test(state.word)) {
      out.push("<h3>" + esc(T("lxxHead")) + '</h3><p class="note">' + esc(T("lxxNoteAS")) + "</p>");
      out.push(d.lxx.map(function (g) {
        return '<div class="bridge"><span class="hebrew" lang="he" dir="rtl">' + esc(d.lemma || "") + '</span><span class="arrow" aria-hidden="true">↔</span>' +
          '<button type="button" class="linkish" data-open="' + esc(normS(g.s)) + '"><span class="greek" lang="grc">' + esc(g.lemma || g.s) + '</span></button> <small class="muted">' + esc(g.s || "") + (g.gloss ? " · " + esc(g.gloss) : "") + "</small></div>";
      }).join(""));
    } else if (d.lxx && d.lxx.length) {
      out.push("<h3>" + esc(T("lxxHeadG")) + '</h3><p class="note">' + esc(T("lxxNoteASG")) + "</p>");
      out.push(d.lxx.map(function (h) {
        return '<div class="bridge"><span class="hebrew" lang="he" dir="rtl">' + esc(h.lemma || "") + '</span> <small class="muted">' + esc(h.h || "") + (h.gloss ? " · " + esc(h.gloss) : "") +
          '</small><span class="arrow" aria-hidden="true">↔</span><span class="greek" lang="grc">' + esc(d.lemma || "") + "</span></div>";
      }).join(""));
    }
    tp.innerHTML = out.join("");
    fillKjvCounts(state.word);
    tp.querySelectorAll("[data-open]").forEach(function (b) { b.addEventListener("click", function () { go(state.c, state.v, b.dataset.open); }); });
  }
  function tabXref(tp) {
    var vo = verseObj(state.v), xr = (vo && vo.xref) || [], out = [];
    out.push("<h3>" + esc(T("xrefFor", curName() + " " + state.c + ":" + state.v)) + "</h3>");
    if (xr.length) {
      var groups = {};
      xr.forEach(function (x) { var k = String(x.src || T("other")).split("|").join(" & "); (groups[k] = groups[k] || []).push(x); });
      Object.keys(groups).sort().forEach(function (k) {
        var list = groups[k].slice().sort(function (a, b) { return (b.votes || 0) - (a.votes || 0); });
        out.push('<p class="stat-line"><b>' + esc(k === "TSK" ? "Treasury of Scripture Knowledge" : k) + "</b></p>");
        out.push('<ul class="ref-list">' + list.map(function (x) {
          return "<li>" + refHtml(x.r, xrLabel(x)) + (x.votes ? '<span class="src">' + esc(T("nVotes", x.votes)) + "</span>" : "") + "</li>";
        }).join("") + "</ul>");
      });
    } else out.push('<p class="note">' + esc(T("noXref")) + "</p>");
    var d = wordData || {}, cur = curBook().id + "." + state.c + "." + state.v, seen = {};
    var refs = [];
    (d.sameWordXref || []).forEach(function (r) { var k = typeof r === "string" ? r : r && r.r; if (k && !seen[k] && k !== cur) { seen[k] = 1; refs.push(k); } });
    (d.occ || []).forEach(function (o) { var k = o[0]; if (!seen[k] && k !== cur) { seen[k] = 1; refs.push(k); } });
    out.push("<h3>" + esc(T("otherVerses")).replace("{0}", "<span lang=\"" + wordLang(state.word) + "\">" + esc(d.lemma || (wordToken && wordToken.lemma) || state.word) + "</span>") + "</h3>");
    if (refs.length) {
      out.push('<ul class="chips">' + refs.slice(0, 40).map(function (r) { return "<li>" + refHtml(r) + "</li>"; }).join("") + "</ul>");
      if (d.occ && d.occ.length) out.push('<p class="note">' + esc(T("seeConc", d.occ.length)) + "</p>");
    } else out.push('<p class="note">' + esc(T("noOther")) + "</p>");
    tp.innerHTML = out.join("");
  }

  /* ---------- interlinear clicks (delegated) ---------- */
  document.addEventListener("click", function (e) {
    var g = e.target.closest(".iw-g, .iw-s");
    if (g) {
      lastFocus = g;
      var row = g.closest(".prow");
      var v = row ? +row.dataset.v : state.v, wc = row && row.dataset.c ? +row.dataset.c : state.c;
      concState = { book: "", form: "", gloss: "", limit: 100 };
      if (state.word === g.dataset.s && v === state.v && wc === state.c) { closeWord(false); return; }
      go(wc, v, g.dataset.s);
      return;
    }
    var sr = e.target.closest("a.sref[data-s]");
    if (sr) { e.preventDefault(); go(state.c, state.v, normS(sr.dataset.s)); return; }
    var rf = e.target.closest("a.ref[data-r]");
    if (rf) {
      var pr = dotRef(rf.dataset.r.split("-")[0]);
      if (pr.bk) { e.preventDefault(); go(pr.c, pr.v || 1, "", pr.bk.slug, state.mode === "chapter" ? "chapter" : "verse"); }
      return;
    }
    var m = e.target.closest(".iw-m");
    if (m) {
      $("parseLine").innerHTML = "<b>" + esc(m.dataset.m) + "</b>" + (m.dataset.md ? " — " + esc(m.dataset.md) : "");
      if (m.closest(".il-row")) {
        var r = m.closest(".prow");
        if (r && (+r.dataset.v !== state.v || +(r.dataset.c || state.c) !== state.c)) go(+(r.dataset.c || state.c), +r.dataset.v);
        setTimeout(function () { $("parseLine").innerHTML = "<b>" + esc(m.dataset.m) + "</b>" + (m.dataset.md ? " — " + esc(m.dataset.md) : ""); }, 60);
      }
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      var m = $("trMenu"); if (m && m.open) { m.open = false; m.querySelector("summary").focus(); return; }
      if (!$("wordPanel").hidden) closeWord(false);
    }
  });

  /* ---------- desktop sidebar: sticky without an inner scroller ----------
     The sidebar scrolls with the page while it is taller than the window and
     pins once its top (scrolling up) or bottom (scrolling down) comes into view. */
  /* ---------- sticky toolbar (Dick, Dec 17, 2026: "freeze the nav bar like we freeze the version headers/tabs") ----------
     The toolbar sticks to the top of the window (style.css); the translation-label row and the sidebar sit just below it,
     so --tb-h follows the toolbar's height (it wraps on narrow windows and grows when a passage message shows). */
  function tbHeight() { var t = document.querySelector(".toolbar"); return t ? Math.round(t.getBoundingClientRect().height) : 0; }
  function setTbVar() { document.documentElement.style.setProperty("--tb-h", tbHeight() + "px"); }
  setTbVar();
  if (window.ResizeObserver && document.querySelector(".toolbar")) new ResizeObserver(setTbVar).observe(document.querySelector(".toolbar"));
  window.addEventListener("resize", setTbVar);

  var sb = { top: 16, lastY: window.scrollY };
  function sidebarTick() {
    var aside = $("study");
    if (isSheet()) { aside.style.top = ""; sb.lastY = window.scrollY; return; }
    var top0 = tbHeight() + 16;   // just below the sticky toolbar
    var h = aside.offsetHeight, vh = window.innerHeight;
    var min = Math.min(top0, vh - h - 16);
    var dy = window.scrollY - sb.lastY; sb.lastY = window.scrollY;
    sb.top = Math.max(min, Math.min(top0, sb.top - dy));
    aside.style.top = sb.top + "px";
  }
  function resetSidebar(scrollIntoView) {
    var top0 = tbHeight() + 16;
    sb.top = top0; sb.lastY = window.scrollY;
    $("study").style.top = top0 + "px";
    if (scrollIntoView && !isSheet()) {
      var r = $("study").getBoundingClientRect();
      if (r.top < top0) window.scrollBy(0, r.top - top0);
    }
  }
  window.addEventListener("scroll", sidebarTick, { passive: true });
  window.addEventListener("resize", function () {
    if (!$("wordPanel").hidden) document.body.classList.toggle("sheet-open", isSheet());
    sidebarTick();
  });

  /* ---------- [PWA] hooks for the installable app layer (pwa.js) ----------
     pwa.js owns every #/app/... route (Library, Today, Notes, Saved, Search, Install).
     This block only lets it share the study tool's helpers and hear which verse is shown. */
  function isAppRoute() { return /^#\/?app(\/|$)/.test(location.hash || ""); }
  var readyResolve = null;
  var studyReady = new Promise(function (res) { readyResolve = res; });
  function notifyApp() {
    var b = curBook(), ch = state.chapter;
    try {
      document.dispatchEvent(new CustomEvent("rhw:view", { detail: {
        slug: b.slug, book: b.name, id: b.id, c: state.c, v: state.v, mode: state.mode, hl: state.hl, label: routeLabel(), hash: location.hash,
        missing: !!(ch && ch.missing), verses: ((ch && ch.verses) || []).length
      } }));
    } catch (e) { /* old browsers: the app layer just won't decorate verses */ }
  }
  window.RHW_STUDY = {
    ready: studyReady,
    meta: function () { return meta; },
    parsePassage: function (p) { return parsePassage(p); },
    bookBySlug: function (s) { return bookBySlug(s); },
    findBook: function (t) { return findBook(t); },
    clean: clean, esc: esc,
    refHash: function (text) { return window.RHWRef && meta ? parseRef(text) : { ok: false }; },
    verseText: function (v) {   // first available translation of a verse in the open chapter
      var vo = verseObj(v), ids = trList();
      for (var i = 0; vo && vo.texts && i < ids.length; i++) if (vo.texts[ids[i]] && !isLive(ids[i])) return { id: ids[i], text: vo.texts[ids[i]] };
      return null;
    },
    // every free version that can be downloaded whole (no licensed text)
    freeVersions: function () {
      var out = [], add = function (id, name, lang) { var d = plainDir(id); if (d) out.push({ id: id, dir: d, name: name, short: trShort(id), lang: lang || "en" }); };
      (meta.translations || []).forEach(function (t) { if (!isLive(t.id)) add(t.id, t.name, t.lang); });
      LIVE.forEach(function (t) { if (LOCALDIR[t.id]) add(t.id, t.name, t.lang); });
      return out;
    },
    localBibles: function () { return trList().filter(function (id) { return LOCALDIR[id]; }).map(function (id) { return { id: id, dir: LOCALDIR[id], name: trShort(id) }; }); },
    localDir: function (id) { return LOCALDIR[id] || null; },
    current: function () { var b = curBook(); return { slug: b.slug, book: b.name, c: state.c, v: state.v, mode: state.mode, hl: state.hl }; }
  };

  I18N.onChange(function () {
    state.tr = null; try { localStorage.removeItem("rhw.tr"); } catch (e) { /* private mode */ }
    location.reload();
  });

  // Copying from the interlinear gives just the Hebrew or Greek words, one verse per line (Dick, Dec 4, 2026).
  // The transliteration, gloss, parsing and Strong's lines are also unselectable (style.css), so a mixed
  // selection that includes the translations copies those plus only the original-language words.
  document.addEventListener("copy", function (e) {
    var sel = window.getSelection && window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount || !e.clipboardData) return;
    var rng = sel.getRangeAt(0), root = rng.commonAncestorContainer;
    if (root.nodeType !== 1) root = root.parentNode;
    var inIL = root.closest && root.closest(".interlinear");
    var scope = inIL || root;
    if (!inIL && (!scope.querySelector || !scope.querySelector(".interlinear") || scope.querySelector(".pcell, .t"))) return;
    var lines = [];
    var boxes = inIL ? [inIL] : Array.prototype.slice.call(scope.querySelectorAll(".interlinear"));
    boxes.forEach(function (box) {
      if (!rng.intersectsNode(box)) return;
      var ws = Array.prototype.filter.call(box.querySelectorAll(".iw"), function (w) { return rng.intersectsNode(w); })
        .map(function (w) { var g = w.querySelector(".iw-g"); return g ? g.textContent.trim() : ""; }).filter(Boolean);
      if (ws.length) lines.push(ws.join(" ").replace(/([\u05BE])\s+/g, "$1"));   // no space after a maqaf
    });
    if (!lines.length) return;
    e.clipboardData.setData("text/plain", lines.join("\n"));
    e.preventDefault();
  });

  /* ---------- start ---------- */
  // [WHO] the commentators' names in the reader's language, as on their bio pages (build/commentators-i18n.json)
  var whoP = String(I18N.lang || "en") === "en" ? Promise.resolve(null) : getJSON("data/pages/who/" + I18N.lang + ".json").catch(function () { return null; });
  Promise.all([getJSON("data/meta.json"), whoP]).then(function (two) {
    var who = two[1], m = two[0];
    if (who && m) (m.commentaries || []).forEach(function (c) {
      if (who[c.id]) c.name = c.author = who[c.id];
      if (c.license === "Public domain" && who._pd) c.license = who._pd;
    });
    if (who && who["dick-clark"]) DICK.name = DICK.author = who["dick-clark"];
    meta = m || {};
    meta.translations = meta.translations || [];
    initBooks();
    if (LIVE_OK) Array.prototype.splice.apply(meta.translations, [1, 0].concat(LIVE));
    meta.commentaries = (meta.commentaries || []).concat(D43);   // Hindi, Telugu and Tamil notes (data/<lang>/, Dec 9 and 11, 2026)
    meta.commentaries = meta.commentaries.concat(RASHI_L);
    meta.commentaries = meta.commentaries.concat(NATC);   // [NATCOMM] Lopukhin for Russian readers (data/nc/, Dec 25, 2026)       // Rashi in Korean, German, Spanish, French, Ukrainian, Hindi, Chinese (data/rashi/, Dec 16, 2026)
    buildToolbar();
    if (readyResolve) readyResolve(meta);   /* [PWA] */
    // A link can choose the commentary for this visit: ?comm=dick from a lesson's "Study …" button, ?comm=rashi from
    // Rashi's page (Dick, Dec 4, 2026). It turns the sidebar on but doesn't change the reader's saved choice.
    var commQ = /[?&]comm=([a-z0-9-]+)/.exec(location.search);
    if (commQ) {
      state.comm = commQ[1]; state.commOn = true;
      var cbx = $("commOn"); if (cbx) cbx.checked = true;
      if (!/[?&]ref=/.test(location.search)) history.replaceState(null, "", location.pathname + location.hash);
    }
    // The home page's passage box sends /study/?ref=John+3:16 (it works without JavaScript there).
    var refQ = /[?&]ref=([^&#]*)/.exec(location.search);
    if (refQ && window.RHWRef) {
      var pr = parseRef(decodeURIComponent(refQ[1].replace(/\+/g, " ")));
      history.replaceState(null, "", location.pathname + (pr.ok ? pr.hash : (location.hash || "#/john/1")));
      if (!pr.ok) setTimeout(function () { showRefError(pr); }, 0);
    }
    if (!isAppRoute() && !(/^#\/?([a-z0-9-]+)/.exec(location.hash) && bookBySlug(/^#\/?([a-z0-9-]+)/.exec(location.hash)[1]))) history.replaceState(null, "", "#/john/1");
    window.addEventListener("hashchange", onRoute);
    onRoute();
    loadLessons().then(function () { if (state.chapter) { buildCommSelect(); renderCommentary(); renderPrintComm(); } });
    if (outlineLang()) outlineTrList(outlineLang()).then(function () { if (state.chapter) { buildCommSelect(); renderCommentary(); } });
  }).catch(function (err) {
    $("parallel").innerHTML = '<p class="loading">' + esc(T("dataErr")) + " (" + esc(err.message) + ")</p>";
  });
})();
