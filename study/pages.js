/* Reading His Word: the reader's language on the Study Tools' stand-alone pages (search, harmony of the Gospels,
 * M'Cheyne's calendar, one commentator alone). Public domain (CC0).
 *
 * The pages themselves are in English, and stay readable without JavaScript. For another language this loads
 * data/pages/<lang>.json (made by scripts/pages_data.mjs from build/islands/ and the site's language files) and fills in
 *   data-p="group.key"        the element's text         data-ph="group.key"   its HTML (our own wording, with links)
 *   data-pbook="Gen"          a book name, keeping the chapter and verse numbers after it
 *   a[data-home]              the main site's page in that language
 * RHWPages = { lang, dir, d (the file, or null for English), ready (a promise), t(group, key, english, …) } */
(function (root) {
  "use strict";
  var LANGS = "es pt-PT pt fr it de nl pl uk ru ht sw am yo ha ln ar ug uz kk ky tg tk hi ta te bn my zh zh-TW ko vi tl".split(" ");
  function low(x) { return String(x || "").toLowerCase(); }
  function pick() {   // the saved choice, else the browser's language: the same rules as i18n.js
    var c = null; try { c = JSON.parse(localStorage.getItem("rhw.lang")); } catch (e) { /* private mode */ }
    if (c) return c;
    var P = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"];
    for (var i = 0; i < P.length; i++) {
      var f = low(P[i]).replace(/^fil(?=-|$)/, "tl"), b = f.split("-")[0];
      if (b === "en") return "en";
      if (b === "zh") return /hant|tw|hk|mo/.test(f) ? "zh-TW" : "zh";
      if (/^pt-(pt|ao|mz|cv|gw|st|tl)/.test(f)) return "pt-PT";
      var x = LANGS.filter(function (l) { return low(l) === f || low(l) === b; })[0];
      if (x) return x;
    }
    return "en";
  }
  var lang = pick(); if (LANGS.indexOf(lang) < 0) lang = "en";
  var api = root.RHWPages = { lang: lang, d: null, dir: "ltr", prefix: lang === "en" ? "" : "/" + low(lang) };
  function get(d, path) { var i = path.indexOf("."), g = d && d[path.slice(0, i)]; return g && g[path.slice(i + 1)]; }
  api.t = function (group, key, en) {
    var s = (api.d && api.d[group] && api.d[group][key]) || en, a = arguments;
    return String(s).replace(/\{(\d)\}/g, function (m, i) { return a[+i + 3] == null ? "" : a[+i + 3]; });
  };
  api.book = function (id, en) { return (api.d && api.d.books && api.d.books[id]) || en || id; };
  function fill() {
    var d = api.d; if (!d) return;
    var h = document.documentElement; h.lang = d.tag || lang; if (d.rtl) { h.dir = "rtl"; api.dir = "rtl"; }
    var all = function (sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); };
    all("[data-p]", function (e) { var v = get(d, e.getAttribute("data-p")); if (v) e.textContent = v; });
    all("[data-ph]", function (e) { var v = get(d, e.getAttribute("data-ph")); if (v) e.innerHTML = v; });
    all("[data-pbook]", function (e) { var v = d.books[e.getAttribute("data-pbook")]; if (v) e.textContent = v + (/\s[\d–:,\s-]+$/.exec(e.textContent) || [""])[0]; });
    all("[data-pday]", function (e) {
      var p = e.getAttribute("data-pday").split("-");
      if (d.months) { e.textContent = p[1] + " " + d.months[p[0] - 1]; return; }
      try { e.textContent = new Intl.DateTimeFormat(/^(ar|bn|my)$/.test(lang) ? lang + "-u-nu-latn" : lang, { month: "short", day: "numeric", timeZone: "UTC" }).format(new Date(Date.UTC(2001, p[0] - 1, +p[1]))); } catch (x) { /* English */ }
    });
    all("a[data-home]", function (e) { e.href = api.prefix + e.getAttribute("data-home"); });
    var t = document.querySelector("h1"); if (t && !api.keepTitle) document.title = t.textContent + " — " + (d.nav.brand || "Reading His Word");
    var c = document.querySelector('.lang-pop a[data-setlang="' + lang + '"]'), s = document.querySelector(".lang-menu summary");
    if (c && s) {
      all(".lang-pop a[aria-current]", function (e) { e.removeAttribute("aria-current"); }); c.setAttribute("aria-current", "true");
      var f = c.querySelector("svg, .lang-mark"), o = s.firstElementChild; if (f && o) s.replaceChild(f.cloneNode(true), o);
    }
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".lang-pop a[data-setlang]");
    if (a) { try { localStorage.setItem("rhw.lang", JSON.stringify(a.getAttribute("data-setlang"))); } catch (x) { return; } e.preventDefault(); location.reload(); return; }
    Array.prototype.forEach.call(document.querySelectorAll("details.lang-menu[open]"), function (d) { if (!d.contains(e.target)) d.removeAttribute("open"); });
  });
  api.ready = lang === "en" ? Promise.resolve(null) :
    fetch("/study/data/pages/" + lang + ".json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
      api.d = d;
      if (document.readyState === "loading") return new Promise(function (ok) { document.addEventListener("DOMContentLoaded", function () { fill(); ok(d); }); });
      fill(); return d;
    }).catch(function () { return null; });
})(window);
