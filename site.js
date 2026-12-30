// ReadingHisWord.com: small enhancements on top of the pre-built pages.
// Every page works without this script except email sign-up, confirm and unsubscribe,
// which talk to the Apps Script backend (window.RHW_API, set in config.js).
(function () {
  'use strict';

  var API = window.RHW_API;
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var LANG = document.documentElement.lang || 'en';
  // Interface text for pages in other languages (set by the page; English otherwise)
  var T = window.RHW_T || {};
  function tr(k, en) { return T[k] || en; }
  document.documentElement.classList.add('js');

  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  // Month names many browsers lack (Chrome has no Kyrgyz, Tajik or Turkmen dates, and gives "M12" for Uzbek and Kazakh)
  var CA_DATES = {"uz": ["{d}-{m}, {y}", ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"]], "kk": ["{y} ж. {d} {m}", ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде", "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан"]], "ky": ["{y}-ж., {d}-{m}", ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"]], "tg": ["{d} {m} {y}", ["январ", "феврал", "март", "апрел", "май", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"]], "tk": ["{d} {m} {y}", ["ýanwar", "fewral", "mart", "aprel", "maý", "iýun", "iýul", "awgust", "sentýabr", "oktýabr", "noýabr", "dekabr"]]};
  function prettyDate(ymd, short) {
    if (!ymd) return '';
    var p = ymd.split('-');
    if (CA_DATES[LANG]) return CA_DATES[LANG][0].replace('{d}', Number(p[2])).replace('{m}', CA_DATES[LANG][1][Number(p[1]) - 1]).replace('{y}', p[0]);
    if (LANG !== 'en' && window.Intl) {
      try {
        // Western digits for Bengali and Burmese, as the build writes them
        return new Intl.DateTimeFormat(/^(bn|my)$/.test(LANG) ? LANG + '-u-nu-latn' : LANG, { year: 'numeric', month: short ? 'short' : 'long', day: 'numeric', timeZone: 'UTC' })
          .format(new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])));
      } catch (e) { /* fall through to English */ }
    }
    var m = MONTHS[Number(p[1]) - 1];
    return (short ? m.slice(0, 3) : m) + ' ' + Number(p[2]) + ', ' + p[0];
  }
  function api(params) {
    var qs = Object.keys(params).map(function (k) { return encodeURIComponent(k) + '=' + encodeURIComponent(params[k]); }).join('&');
    return fetch(API + '?' + qs, { redirect: 'follow' }).then(function (r) {
      if (!r.ok) throw new Error('Network error');
      return r.json();
    });
  }
  function param(name) {
    var m = new RegExp('[?&]' + name + '=([^&#]*)').exec(location.search);
    return m ? decodeURIComponent(m[1].replace(/\+/g, ' ')) : '';
  }

  var PRE = (/^\/[a-z]{2}(?:-[a-z]{2})?(?=\/)/.exec(location.pathname) || [''])[0];   // '/es', '/zh-tw' … on that language's pages
  var indexPromise = null;
  function lessonIndex() {
    if (!indexPromise) {
      var en = function () { return fetch('/search.json').then(function (r) { return r.json(); }); };
      // each language has its own list (passages, headings and series in that language)
      indexPromise = (PRE ? fetch(PRE + '/search.json').then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).catch(en) : en())
        .catch(function (e) { indexPromise = null; throw e; });
    }
    return indexPromise;
  }

  /* ---------- one app for the whole site: the service worker at /sw.js (scope /) ----------
     It keeps pages and lessons you've opened for offline reading. The pages work fine without it. */
  if ('serviceWorker' in navigator && location.protocol === 'https:' || /^(localhost|127\.0\.0\.1)$/.test(location.hostname)) {
    window.addEventListener('load', function () {
      if (navigator.serviceWorker) navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(function () {});
    });
  }

  /* ---------- old #/ links from the previous version of the site ---------- */
  function redirectOldHash() {
    var h = location.hash.replace(/^#\/?/, '');
    if (!location.hash || location.hash.indexOf('#/') !== 0) return false;
    var parts = h.split('/');
    var a = parts[0], b = parts[1] || '';
    var go = function (to) { location.replace(to); };
    switch (a) {
      case '': go('/'); return true;
      case 'about': go('/about/'); return true;
      case 'series': go(b ? '/series/' + encodeURIComponent(b) + '/' : '/'); return true;
      case 'resource': go(b ? '/resources/' + encodeURIComponent(b) + '/' : '/'); return true;
      case 'subscribe': go('/subscribe/' + (b ? '?start=' + encodeURIComponent(b) : '')); return true;
      case 'confirm': go('/confirm/?t=' + encodeURIComponent(b)); return true;
      case 'unsubscribe': go('/unsubscribe/?t=' + encodeURIComponent(b)); return true;
      case 'lesson':
        if (!b) { go('/'); return true; }
        lessonIndex().then(function (all) {
          var l = all.filter(function (x) { return x.id === b; })[0];
          go(l ? l.u : '/');
        }).catch(function () { go('/l/' + encodeURIComponent(b) + '/'); });
        return true;
    }
    return false;
  }
  if (redirectOldHash()) return;

  /* ---------- language menu: remember the choice (shared with the Study Tools as rhw.lang) ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-setlang]'), function (a) {
    a.addEventListener('click', function () {
      try { localStorage.setItem('rhw.lang', JSON.stringify(a.getAttribute('data-setlang'))); } catch (e) { /* private mode */ }
    });
  });
  document.addEventListener('click', function (e) {
    Array.prototype.forEach.call(document.querySelectorAll('details.lang-menu[open]'), function (d) { if (!d.contains(e.target)) d.removeAttribute('open'); });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    Array.prototype.forEach.call(document.querySelectorAll('details.lang-menu[open]'), function (d) { d.removeAttribute('open'); d.querySelector('summary').focus(); });
  });

  /* ---------- copy outline (with its formatting, for Word or Google Docs) ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-copy]'), function (b) {
    var label = b.textContent;
    b.addEventListener('click', function () {
      var el = document.querySelector(b.getAttribute('data-copy'));
      if (!el) return;
      var done = function (ok) {
        b.textContent = ok ? tr('copied', 'Copied ✓') : tr('copyFail', 'Select the outline and copy it');
        setTimeout(function () { b.textContent = label; }, 2500);
      };
      var html = el.innerHTML, text = el.innerText;
      if (navigator.clipboard && window.ClipboardItem) {
        navigator.clipboard.write([new ClipboardItem({
          'text/html': new Blob([html], { type: 'text/html' }),
          'text/plain': new Blob([text], { type: 'text/plain' })
        })]).then(function () { done(true); }, function () {
          navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
        });
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
      } else {
        var r = document.createRange(); r.selectNodeContents(el);
        var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
        var ok = false; try { ok = document.execCommand('copy'); } catch (e) { /* unsupported */ }
        sel.removeAllRanges(); done(ok);
      }
    });
  });

  /* ---------- print buttons ---------- */
  // KakaoTalk share (Korean pages). The Kakao SDK is fetched only when the button is tapped; the key works only on readinghisword.com.
  Array.prototype.forEach.call(document.querySelectorAll('[data-kakao]'), function (b) {
    b.hidden = false;
    b.addEventListener('click', function () {
      var go = function () {
        try {
          if (!window.Kakao.isInitialized()) window.Kakao.init('a9d4b970ce342c3e4335939635e78950');
          window.Kakao.Share.sendScrap({ requestUrl: location.href });
        } catch (e) {}
      };
      if (window.Kakao) return go();
      var sc = document.createElement('script');
      sc.src = 'https://t1.kakaocdn.net/kakao_js_sdk/2.8.2/kakao.min.js';
      sc.integrity = 'sha384-zt/G7/KfaRQ9dT/QIkS0ujMtzouJqzuSJcXVQu50x0rl/+mD1dc70AeOejVbMD9E';
      sc.crossOrigin = 'anonymous';
      sc.onload = go;
      document.head.appendChild(sc);
    });
  });
  // the phone's share sheet (KakaoTalk, WhatsApp, LINE…), where the browser has one
  if (navigator.share) Array.prototype.forEach.call(document.querySelectorAll('[data-share]'), function (b) {
    b.hidden = false;
    b.addEventListener('click', function () { navigator.share({ title: document.title, url: location.href }).catch(function () {}); });
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-print]'), function (b) {
    b.addEventListener('click', function () { window.print(); });
  });

  /* ---------- search on the home page ---------- */
  var q = document.getElementById('q');
  if (q) {
    var results = document.getElementById('results');
    var grid = document.getElementById('series-grid');
    q.closest('label').hidden = false;
    var run = function () {
      var term = q.value.trim().toLowerCase();
      if (!term) { results.innerHTML = ''; grid.style.display = ''; return; }
      lessonIndex().then(function (all) {
        if (q.value.trim().toLowerCase() !== term) return;
        var words = term.split(/\s+/);
        var hits = all.filter(function (l) {
          var hay = (l.p + ' ' + l.h + ' ' + l.s + ' ' + (l.pe || '') + ' ' + (l.he || '') + ' ' + prettyDate(l.d)).toLowerCase();
          return words.every(function (w) { return hay.indexOf(w) >= 0; });
        }).slice(0, 80);
        grid.style.display = 'none';
        results.innerHTML = hits.length
          ? '<ul class="card lesson-list" style="margin-bottom:10px">' + hits.map(function (l) {
            return '<li><a class="lesson-row" href="' + esc((l.pe ? PRE : '') + l.u) + '"><span class="date">' + esc(prettyDate(l.d, true)) + '</span>' +
              '<span class="title"><span class="series-name">' + esc(l.s) + '</span><strong>' + esc(l.p) + '</strong>' +
              (l.h && l.h !== l.p ? ' <span>— ' + esc(l.h) + '</span>' : '') + '</span><span class="arrow" aria-hidden="true">→</span></a></li>';
          }).join('') + '</ul>'
          : '<div class="card empty">' + esc(tr('noMatch', 'No lessons match “{0}”.')).replace('{0}', esc(q.value)) + '</div>';
      }).catch(function () { results.innerHTML = '<div class="card empty">' + esc(tr('searchDown', 'Search isn’t available right now.')) + '</div>'; });
    };
    q.addEventListener('input', run);
    if (q.value) run();
  }

  /* ---------- reading-plan sign-up ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('.sub-form'), function (form) {
    var start = param('start');
    if (start && form.start) {
      var opt = Array.prototype.filter.call(form.start.options, function (o) { return o.value === start; })[0];
      if (opt) opt.selected = true;
      else {
        lessonIndex().then(function (all) {
          var l = all.filter(function (x) { return x.id === start; })[0];
          if (!l) return;
          var o = document.createElement('option');
          o.value = l.id;
          o.textContent = tr('from', 'From this lesson: {0}').replace('{0}', l.p + ' (' + l.s + ')');
          o.selected = true;
          form.start.insertBefore(o, form.start.firstChild);
        }).catch(function () {});
      }
      if (form.email) form.email.focus();
    }
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var msg = form.querySelector('.form-msg');
      var btn = form.querySelector('button');
      var email = form.email.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { msg.className = 'form-msg err'; msg.textContent = tr('invalid', 'Please enter a valid email address.'); return; }
      btn.disabled = true; btn.textContent = tr('sending', 'Sending…'); msg.textContent = '';
      api({ action: 'subscribe', lang: document.documentElement.lang || 'en', email: email, frequency: form.querySelector('input[name=frequency]:checked').value, start: form.start ? form.start.value : '', website: form.website.value })
        .then(function (d) {
          msg.className = 'form-msg ' + (d.ok ? 'ok' : 'err');
          msg.textContent = d.ok ? d.message : d.error;
          if (d.ok) form.email.value = '';
        })
        .catch(function () { msg.className = 'form-msg err'; msg.textContent = tr('net', 'Couldn’t reach the server. Please try again.'); })
        .then(function () { btn.disabled = false; btn.textContent = tr('btn', 'Start my reading plan'); });
    });
  });

  /* ---------- confirm / unsubscribe links from emails ---------- */
  var tokenCard = document.querySelector('[data-token-action]');
  if (tokenCard) {
    var action = tokenCard.getAttribute('data-token-action');
    var h1 = tokenCard.querySelector('h1');
    var out = tokenCard.querySelector('.token-msg');
    var W = {}; try { W = JSON.parse(tokenCard.getAttribute('data-words') || '{}'); } catch (e) { /* the English below */ }
    var token = param('t');
    if (!token) { h1.textContent = W.fail || 'Hmm, that didn’t work'; out.textContent = W.incomplete || 'That link is incomplete. Please use the link from your email.'; }
    else {
      api({ action: action, token: token, lang: document.documentElement.lang || 'en' }).then(function (d) {
        h1.textContent = d.ok ? (W.ok || (action === 'confirm' ? 'You’re subscribed' : 'Unsubscribed')) : (W.fail || 'Hmm, that didn’t work');
        out.textContent = d.ok ? d.message : d.error;
      }).catch(function () {
        h1.textContent = W.fail || 'Hmm, that didn’t work';
        out.textContent = W.net || 'Couldn’t reach the server. Please try the link again in a moment.';
      });
    }
  }

  /* ---------- Scripture references in lesson outlines: the verses in a pop-up (refpop.js, lesson pages only) ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    if (!window.RHWPop || !document.querySelector('a.xref[data-r]')) return;
    // RHW_POP (translated lessons): that language's book names, its Bibles, and the pop-up's words
    var X = window.RHW_POP || {}, sep = X.sep || ':', names = X.names || {};
    window.RHWPop.init({
      sel: 'a.xref[data-r]', base: '/study/',
      bible: function () { var b = X.bible; return b ? { dir: b[0].dir, label: b[0].label, next: b.slice(1) } : { dir: 'kjv', label: 'KJV' }; },
      label: function (g) {
        var n = names[g.id] || window.RHWPop.en[g.id] || g.id, a = g.c1 + (g.v1 ? sep + g.v1 : '');
        if (g.id === 'Psa' && !X.names) n = 'Psalm';
        if (g.c2 === g.c1 && g.v2 === g.v1) return n + ' ' + a;
        return n + ' ' + a + '–' + (g.c2 !== g.c1 ? g.c2 + (g.v2 ? sep + g.v2 : '') : g.v2);
      },
      text: { open: X.open || 'Open in Study Tools', more: '…', err: X.err || 'The verses couldn’t be loaded just now.' }
    });
  });

  /* ---------- home page: a familiar verse in another language, a different one each visit (Dec 9, 2026) ---------- */
  (function () {
    var box = document.getElementById('homeVerse'), data = document.getElementById('hvData');
    if (!box || !data) return;
    var items; try { items = JSON.parse(data.textContent); } catch (e) { return; }
    if (!items.length) return;
    var last = ''; try { last = localStorage.getItem('rhw.hv') || ''; } catch (e) {}
    function show() {
      var pool = items.filter(function (x) { return x.l !== last; });
      var x = pool[Math.floor(Math.random() * pool.length)] || items[0];
      last = x.l; try { localStorage.setItem('rhw.hv', last); } catch (e) {}
      box.querySelector('.hv-body').innerHTML = '<span class="hv-lang">' + esc(x.n) + '</span>' +
        '<q class="hv-text" lang="' + esc(x.l) + '" dir="auto" title="' + esc(x.b) + '">' + esc(x.t) + '</q>' +
        '<span class="hv-mine">' + esc(x.m) + ' <a href="' + esc(x.h) + '">' + esc(x.r) + '</a></span>';
      box.classList.remove('hv-in'); void box.offsetWidth; box.classList.add('hv-in');
    }
    show();
    var more = box.querySelector('.hv-more'); if (more) more.addEventListener('click', show);
  })();
})();
