/**
 * ReadingHisWord.com — backend (Google Apps Script)
 *
 * Runs in Dick's Google account. It:
 *   1. Indexes the Sunday School Lessons folder in Drive (hourly).
 *   2. Serves the library and rendered lesson outlines as JSON to the site build
 *      (GitHub Actions pre-renders every page from it; see build/build.mjs).
 *      Only documents inside the lessons folder can ever be served.
 *   3. Handles email sign-up (double opt-in), confirmation and unsubscribe.
 *   4. Sends each subscriber the next outline in their chosen series, daily or weekly, and invites
 *      them to pick a new series when they finish one.
 *
 * First-time setup: run setup() once from the editor, then deploy as a web app
 * (Execute as: Me, Who has access: Anyone).
 */

const CONFIG = {
  LIBRARY_FOLDER_ID: '1Bhw76UfoRGHOOc5nsQ08m7_A8zslbH_m', // Southview Baptist Church › Sunday School Lessons
  SITE_URL: 'https://readinghisword.com',
  SITE_NAME: 'Reading His Word',
  TIMEZONE: 'America/Chicago',      // Southview Baptist Church, Lincoln NE
  SEND_HOUR: 6,                     // emails go out at or after 6 a.m. local time
  WEEKLY_DAY: 0,                    // weekly plans go out on Sundays (0 = Sunday … 6 = Saturday)
  MAX_CONFIRMATIONS_PER_DAY: 40,    // protects the 100-recipient/day Gmail quota from sign-up abuse
  REPLY_TO: 'lessons@readinghisword.com', // forwards to Dick's Gmail (Namecheap Redirect Email, added Dec 18, 2026)
  ALERT_TO: 'crotalus@gmail.com',   // where quota warnings go
  FROM: 'lessons@readinghisword.com',  // Gmail "Send mail as" alias, sent through Namecheap's SMTP (added Dec 18, 2026)
  HOURLY_CAP: 45,                   // Namecheap allows 50 outgoing emails an hour; the rest wait for the next hour
  QUOTA_RESERVE: 10,                // recipients kept back each day for confirmations and alerts
  ALERT_AT: 70,                     // warn Dick when a day's sends reach this many
  INDEX_TIME_BUDGET_MS: 4.5 * 60 * 1000,
};

/* ------------------------------------------------------------------ */
/* Setup & triggers                                                    */
/* ------------------------------------------------------------------ */

function setup() {
  const ss = getSpreadsheet_();
  ensureSheet_(ss, 'Subscribers', SUB_HEADERS_);
  ensureSheet_(ss, 'Index', ['id', 'seriesOrder', 'series', 'date', 'passage', 'heading', 'name', 'modified']);
  const s1 = ss.getSheetByName('Sheet1');
  if (s1 && ss.getSheets().length > 1) ss.deleteSheet(s1);

  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('hourly').timeBased().everyHours(1).create();

  rebuildIndex();
  Logger.log('Setup complete. Data sheet: ' + ss.getUrl());
}

function hourly() {
  rebuildIndex();
  sendScheduled_();
  // X and Facebook posts (Social.gs). Off unless the script property SOCIAL_ON is "1"; a failure here
  // never stops the index or the emails.
  try { socialHourly_(); } catch (e) { console.error('Social posting: ' + (e && e.stack || e)); }
}

function getSpreadsheet_() {
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('SS_ID');
  if (id) return SpreadsheetApp.openById(id);
  const ss = SpreadsheetApp.create('ReadingHisWord.com – Data');
  props.setProperty('SS_ID', ss.getId());
  return ss;
}

function ensureSheet_(ss, name, headers) {
  let sh = ss.getSheetByName(name);
  if (!sh) sh = ss.insertSheet(name);
  if (sh.getLastRow() === 0) {
    sh.getRange(1, 1, 1, headers.length).setValues([headers]).setFontWeight('bold');
    sh.setFrozenRows(1);
  }
  return sh;
}

/* ------------------------------------------------------------------ */
/* Library index                                                       */
/* ------------------------------------------------------------------ */

function rebuildIndex() {
  const started = Date.now();
  const sh = getSpreadsheet_().getSheetByName('Index');
  const old = {};
  readRows_(sh).forEach(function (r) { old[r.id] = r; });

  const root = DriveApp.getFolderById(CONFIG.LIBRARY_FOLDER_ID);
  const rows = [];

  const seriesFolders = root.getFolders();
  while (seriesFolders.hasNext()) {
    const f = seriesFolders.next();
    if (isHiddenFolder_(f.getName())) continue;
    const m = f.getName().match(/^\s*(\d+)\s*[.)-]?\s*(.+)$/);
    const order = m ? Number(m[1]) : 999;
    const title = m ? m[2].trim() : f.getName();
    collectDocs_(f, order, title, rows);
  }
  collectDocs_(root, 1000, 'Other Lessons', rows, true);

  // Drop "Copy of X" when X also exists.
  const names = {};
  rows.forEach(function (r) { names[r.name] = true; });
  const filtered = rows.filter(function (r) {
    return !(/^Copy of /i.test(r.name) && names[r.name.replace(/^Copy of /i, '')]);
  });

  // Fill in headings (first line of each doc), reusing what we already know.
  filtered.forEach(function (r) {
    const prev = old[r.id];
    if (prev && String(prev.modified) === r.modified && prev.heading) {
      r.heading = prev.heading;
    } else if (Date.now() - started < CONFIG.INDEX_TIME_BUDGET_MS) {
      try { r.heading = firstLine_(r.id); } catch (e) { r.heading = ''; }
    } else {
      r.heading = prev ? prev.heading : '';
      if (!prev || !prev.heading) r.modified = ''; // retry next run
    }
  });

  filtered.sort(function (a, b) {
    return a.seriesOrder - b.seriesOrder || (a.date < b.date ? -1 : a.date > b.date ? 1 : 0);
  });

  const headers = ['id', 'seriesOrder', 'series', 'date', 'passage', 'heading', 'name', 'modified'];
  const values = filtered.map(function (r) { return headers.map(function (h) { return r[h]; }); });
  sh.getRange(2, 1, Math.max(sh.getLastRow() - 1, 1), headers.length).clearContent();
  if (values.length) {
    sh.getRange(2, 1, values.length, headers.length).setNumberFormat('@').setValues(values);
  }
  CacheService.getScriptCache().remove('library_meta');
  return values.length;
}

function collectDocs_(folder, order, seriesTitle, rows, shallow) {
  const files = folder.getFilesByType(MimeType.GOOGLE_DOCS);
  while (files.hasNext()) {
    const file = files.next();
    const name = file.getName();
    const parsed = parseName_(name);
    rows.push({
      id: file.getId(),
      seriesOrder: order,
      series: seriesTitle,
      date: parsed.date,
      passage: parsed.passage,
      heading: '',
      name: name,
      modified: String(file.getLastUpdated().getTime()),
    });
  }
  if (shallow) return;
  const subs = folder.getFolders();
  while (subs.hasNext()) {
    const sub = subs.next();
    if (isHiddenFolder_(sub.getName())) continue; // e.g. "Drafts": kept in Drive, never shown on the site
    collectDocs_(sub, order, seriesTitle, rows);
  }
}

/** Folders named "Drafts", "Archive", "Hidden", "Resources", or starting with "_" are skipped. */
function isHiddenFolder_(name) {
  return /^\s*(_|drafts?\b|archive\b|hidden\b|resources?\b|not for site\b)/i.test(name);
}

function parseName_(name) {
  const d = name.match(/(\d{4})(\d{2})(\d{2})/);
  const date = d ? d[1] + '-' + d[2] + '-' + d[3] : '';
  let t = name.replace(/^(Copy of\s+)?Sunday School Lesson\s*/i, '');
  // Drop the date wherever it sits (start, middle or end), plus placeholders like "2022????".
  t = t.replace(/\s*[-–]?\s*(\d{8}|\d{4}\?+)\s*[-–]?\s*/g, ' - ');
  t = t.replace(/^[\s\-–]+|[\s\-–]+$/g, '').replace(/\s+-\s+-\s+/g, ' - ');
  t = t.replace(/_/g, ':').trim();
  return { date: date, passage: t || name };
}

function firstLine_(id) {
  const paras = DocumentApp.openById(id).getBody().getParagraphs();
  for (let i = 0; i < paras.length && i < 10; i++) {
    const t = paras[i].getText().trim();
    if (t) return t.length > 140 ? t.slice(0, 137) + '…' : t;
  }
  return '';
}

function getIndex_() {
  const cache = CacheService.getScriptCache();
  const hit = cacheGetBig_(cache, 'library_meta');
  if (hit) return JSON.parse(hit);
  const rows = readRows_(getSpreadsheet_().getSheetByName('Index'));
  cachePutBig_(cache, 'library_meta', JSON.stringify(rows), 3600);
  return rows;
}

function libraryPayload_() {
  const rows = getIndex_();
  const bySeries = {};
  const list = [];
  rows.forEach(function (r) {
    const key = r.seriesOrder + '|' + r.series;
    if (!bySeries[key]) {
      bySeries[key] = { order: Number(r.seriesOrder), title: r.series, slug: slug_(r.series), lessons: [] };
      list.push(bySeries[key]);
    }
    bySeries[key].lessons.push([r.id, r.date, r.passage, r.heading, String(r.modified || '')]);
  });
  list.sort(function (a, b) { return a.order - b.order; });
  return { ok: true, updated: new Date().toISOString(), series: list };
}

/* ------------------------------------------------------------------ */
/* Rendering a Google Doc outline to safe HTML                         */
/* ------------------------------------------------------------------ */

const GLYPH_CSS_ = {
  NUMBER: 'decimal', LATIN_UPPER: 'upper-alpha', LATIN_LOWER: 'lower-alpha',
  ROMAN_UPPER: 'upper-roman', ROMAN_LOWER: 'lower-roman',
  BULLET: 'disc', HOLLOW_BULLET: 'circle', SQUARE_BULLET: 'square',
};
const DEFAULT_LEVEL_CSS_ = ['decimal', 'lower-alpha', 'lower-roman', 'decimal', 'lower-alpha', 'lower-roman', 'decimal', 'lower-alpha', 'lower-roman'];

function getLesson_(id) {
  const rows = getIndex_();
  let idx = -1;
  for (let i = 0; i < rows.length; i++) if (rows[i].id === id) { idx = i; break; }
  if (idx < 0) return null; // not in the lessons folder: never served

  const r = rows[idx];
  const cache = CacheService.getScriptCache();
  const key = 'lesson_' + id + '_' + r.modified;
  const hit = cacheGetBig_(cache, key);
  let rendered;
  if (hit) rendered = JSON.parse(hit);
  else {
    rendered = renderDoc_(id);
    cachePutBig_(cache, key, JSON.stringify(rendered), 21600);
  }

  const sameSeries = rows.filter(function (x) { return x.series === r.series; });
  const pos = sameSeries.findIndex(function (x) { return x.id === id; });
  const link = function (x) { return x ? { id: x.id, date: x.date, passage: x.passage, heading: x.heading } : null; };

  return {
    id: id, series: r.series, seriesSlug: slug_(r.series), date: r.date, passage: r.passage,
    heading: r.heading, html: rendered.full, sections: rendered.sectionCount,
    prev: link(sameSeries[pos - 1]), next: link(sameSeries[pos + 1]),
  };
}

/** Returns {full, preface, sections[], sectionCount}. Each section is self-contained HTML. */
function renderDoc_(id) {
  const body = DocumentApp.openById(id).getBody();
  const n = body.getNumChildren();

  // A section starts at each top-level list item whose first character is bold.
  const starts = [];
  for (let i = 0; i < n; i++) {
    const c = body.getChild(i);
    if (c.getType() === DocumentApp.ElementType.LIST_ITEM && c.asListItem().getNestingLevel() === 0) {
      const t = c.asListItem().editAsText();
      if (t.getText().trim() && t.isBold(firstNonSpace_(t.getText()))) starts.push(i);
    }
  }

  const full = renderRange_(body, 0, n);
  const preface = starts.length ? renderRange_(body, 0, starts[0]) : '';
  const sections = starts.map(function (s, k) { return renderRange_(body, s, k + 1 < starts.length ? starts[k + 1] : n); });
  return { full: full, preface: preface, sections: sections, sectionCount: sections.length };
}

function firstNonSpace_(s) {
  const m = s.search(/\S/);
  return m < 0 ? 0 : m;
}

/** Renders children [from, to). List numbering is counted from the top of the doc so it stays correct. */
function renderRange_(body, from, to) {
  const out = [];
  const counters = {};
  let depth = 0;
  const liOpen = [];
  const emit = function (s, i) { if (i >= from) out.push(s); };

  const closeTo = function (level, i) {
    while (depth > level + 1) {
      if (liOpen[depth - 1]) emit('</li>', i);
      emit('</ol>', i);
      depth--;
    }
  };
  const openTo = function (level, i) {
    while (depth < level + 1) {
      if (depth > 0 && !liOpen[depth - 1]) { emit('<li class="nomark">', i); liOpen[depth - 1] = true; }
      emit('<ol>', i);
      liOpen[depth] = false;
      depth++;
    }
  };

  if (from >= to) return '';
  for (let i = 0; i < to; i++) {
    if (i === from) { depth = 0; liOpen.length = 0; } // nothing before the range was emitted
    const child = body.getChild(i);
    const type = child.getType();

    if (type === DocumentApp.ElementType.LIST_ITEM) {
      const li = child.asListItem();
      const level = li.getNestingLevel();
      const listId = li.getListId();
      const arr = counters[listId] || (counters[listId] = []);
      arr[level] = (arr[level] || 0) + 1;
      arr.length = level + 1;

      closeTo(level, i);
      openTo(level, i);
      if (liOpen[level]) emit('</li>', i);
      let glyph = null;
      try { glyph = li.getGlyphType(); } catch (e) { glyph = null; }
      const css = (glyph && GLYPH_CSS_[String(glyph)]) || DEFAULT_LEVEL_CSS_[level] || 'decimal';
      emit('<li value="' + arr[level] + '" style="list-style-type:' + css + '">' + inlineHtml_(li), i);
      liOpen[level] = true;
      continue;
    }

    if (type === DocumentApp.ElementType.PARAGRAPH) {
      const p = child.asParagraph();
      const text = p.getText();
      if (!text.trim() && p.getNumChildren() <= 1) continue; // ignore blank lines; keep lists intact
      closeTo(-1, i);
      if (i < from) continue;
      const h = String(p.getHeading());
      const tag = h === 'TITLE' || h === 'HEADING1' ? 'h2' : h === 'HEADING2' || h === 'SUBTITLE' ? 'h3' : /^HEADING/.test(h) ? 'h4' : 'p';
      const align = String(p.getAlignment()) === 'CENTER' ? ' class="center"' : '';
      out.push('<' + tag + align + '>' + inlineHtml_(p) + '</' + tag + '>');
      continue;
    }

    if (type === DocumentApp.ElementType.HORIZONTAL_RULE) {
      closeTo(-1, i);
      emit('<hr>', i);
      continue;
    }

    if (type === DocumentApp.ElementType.TABLE) {
      closeTo(-1, i);
      if (i < from) continue;
      const t = child.asTable();
      const rowsHtml = [];
      for (let r = 0; r < t.getNumRows(); r++) {
        const row = t.getRow(r);
        const cells = [];
        for (let c = 0; c < row.getNumCells(); c++) cells.push('<td>' + escapeHtml_(row.getCell(c).getText()).replace(/\n/g, '<br>') + '</td>');
        rowsHtml.push('<tr>' + cells.join('') + '</tr>');
      }
      out.push('<table>' + rowsHtml.join('') + '</table>');
    }
  }
  // close everything (always emitted)
  while (depth > 0) {
    if (liOpen[depth - 1]) out.push('</li>');
    out.push('</ol>');
    depth--;
  }
  return out.join('');
}

function inlineHtml_(container) {
  let html = '';
  for (let k = 0; k < container.getNumChildren(); k++) {
    const el = container.getChild(k);
    const t = el.getType();
    if (t === DocumentApp.ElementType.TEXT) html += textHtml_(el.asText());
    else if (t === DocumentApp.ElementType.HORIZONTAL_RULE) html += '<hr>';
  }
  return html;
}

function textHtml_(t) {
  const s = t.getText();
  if (!s) return '';
  const idx = t.getTextAttributeIndices();
  let html = '';
  for (let i = 0; i < idx.length; i++) {
    const start = idx[i];
    const end = i + 1 < idx.length ? idx[i + 1] : s.length;
    const seg = s.substring(start, end);
    if (!seg) continue;
    let h = escapeHtml_(seg).replace(/[\r\n\u000b]/g, '<br>');
    if (t.isBold(start)) h = '<strong>' + h + '</strong>';
    if (t.isItalic(start)) h = '<em>' + h + '</em>';
    const url = t.getLinkUrl(start);
    if (url && /^(https?:|mailto:)/i.test(url)) h = '<a href="' + escapeHtml_(url) + '" target="_blank" rel="noopener">' + h + '</a>';
    else if (t.isUnderline(start)) h = '<u>' + h + '</u>';
    html += h;
  }
  return html;
}

/* ------------------------------------------------------------------ */
/* Web app                                                             */
/* ------------------------------------------------------------------ */

function doGet(e) {
  const p = (e && e.parameter) || {};
  let res;
  try {
    switch (p.action) {
      case 'library': res = libraryPayload_(); break;
      case 'lesson': res = getLesson_(String(p.id || '')) || { ok: false, error: 'Lesson not found.' }; if (res.id) res.ok = true; break;
      case 'subscribe': res = subscribe_(p); break;
      case 'confirm': res = confirm_(String(p.token || ''), p.lang); break;
      case 'unsubscribe': res = unsubscribe_(String(p.token || ''), p.lang); break;
      default: res = { ok: true, name: CONFIG.SITE_NAME };
    }
  } catch (err) {
    console.error(err);
    res = { ok: false, error: mail_(p && p.lang).t('oops') };
  }
  return ContentService.createTextOutput(JSON.stringify(res)).setMimeType(ContentService.MimeType.JSON);
}

/* ------------------------------------------------------------------ */
/* Subscriptions                                                       */
/* A reading plan = one series, from a starting lesson to the end of   */
/* that series, one outline per email, daily or weekly. When it ends,   */
/* the reader is invited to choose a new plan.                          */
/* ------------------------------------------------------------------ */

const SUB_HEADERS_ = ['email', 'frequency', 'status', 'token', 'created', 'confirmed', 'pendingFrequency', 'pendingStart', 'lastConfirmSent', 'startLessonId', 'lastLessonId', 'nextDue', 'sentCount', 'lang'];

/* The confirmation and "series finished" emails, and the short messages on the sign-up pages, in the reader's language
   (Dick, Dec 30, 2026). The wording comes from the site: /email/words/<code>.json, written by the build from
   build/islands/<code>.json (group "mail") with the series names; English below when it can't be read. */
const MAIL_EN_ = {
 "checkInbox": "Almost done — check your inbox for a confirmation link.",
 "justSent": "We just sent you a confirmation email. Please check your inbox (and spam folder).",
 "badEmail": "Please enter a valid email address.",
 "libDown": "The library isn’t available right now. Please try again later.",
 "paused": "Sign-ups are temporarily paused. Please try again tomorrow.",
 "oops": "Something went wrong. Please try again later.",
 "badConfirm": "That confirmation link isn’t valid.",
 "badLink": "That link isn’t valid.",
 "already": "Your reading plan is already active.",
 "unsubbed": "You’ve been unsubscribed. You won’t receive any more emails.",
 "cSubject": "Confirm your reading plan",
 "cDaily": "Please confirm your Reading His Word reading plan: one outline a day through <strong>{0}</strong>, starting with {1}.",
 "cWeekly": "Please confirm your Reading His Word reading plan: one outline a week through <strong>{0}</strong>, starting with {1}.",
 "cBtn": "Confirm and send my first lesson",
 "cIgnore": "If you didn’t ask for this, just ignore this email and nothing will be sent.",
 "okDaily": "You’re subscribed: one outline a day through {0}, starting with {1}.",
 "okWeekly": "You’re subscribed: one outline a week through {0}, starting with {1}.",
 "firstNow": "Your first lesson is on its way now.",
 "firstTomorrow": "Your first lesson will arrive tomorrow morning.",
 "fSubject": "You finished {0}. Choose your next reading plan",
 "fEyebrow": "Reading plan complete",
 "fHead": "You’ve finished {0}.",
 "fBody": "Well done. Every lesson in the series has come your way, all {0}. Would you like to keep going with another series?",
 "fStart": "Start {0}",
 "fOr": "Or choose any series:",
 "fCount": "({0} lessons)",
 "fStop": "If you’d rather stop here, there’s nothing to do. No more emails will come unless you start a new plan.",
 "fWhy": "You received this because you finished a Reading His Word reading plan."
};
const mailCache_ = {};
function mail_(lang) {
  const c = normLang_(lang);
  if (mailCache_[c]) return mailCache_[c];
  let d = null;
  if (c !== 'en') {
    try {
      const store = CacheService.getScriptCache(), hit = store.get('mail_' + c);
      if (hit) d = JSON.parse(hit);
      else {
        const res = UrlFetchApp.fetch(CONFIG.SITE_URL + '/email/words/' + c + '.json', { muteHttpExceptions: true });
        if (res.getResponseCode() === 200) { d = JSON.parse(res.getContentText()); store.put('mail_' + c, JSON.stringify(d), 21600); }
      }
    } catch (e) { console.error('Email words ' + c + ': ' + (e && e.message || e)); }
  }
  const w = (d && d.w) || {}, names = (d && d.series) || {};
  return (mailCache_[c] = {
    lang: d ? c : 'en', prefix: d ? '/' + c.toLowerCase() : '', rtl: !!d && (c === 'ar' || c === 'ug'),
    t: function (k) { const a = Array.prototype.slice.call(arguments, 1); return String(w[k] || MAIL_EN_[k]).replace(/\{(\d)\}/g, function (m, i) { return a[Number(i)]; }); },
    series: function (title) { return names[slug_(title)] || title; },
  });
}
/** A lesson's passage as that language's pages show it (/es/search.json …), or the English. */
function passageIn_(lang, lesson) {
  const M = mail_(lang);
  if (!M.prefix) return lesson.passage;
  try {
    const x = JSON.parse(UrlFetchApp.fetch(CONFIG.SITE_URL + M.prefix + '/search.json').getContentText()).find(function (l) { return l.id === lesson.id; });
    if (x && x.p) return x.p;
  } catch (e) { console.error('Passage in ' + M.lang + ': ' + (e && e.message || e)); }
  return lesson.passage;
}

function subscribe_(p) {
  const M = mail_(p.lang);
  if (p.website) return { ok: true, message: M.t('checkInbox') }; // honeypot
  const email = String(p.email || '').trim().toLowerCase();
  const freq = p.frequency === 'daily' ? 'daily' : 'weekly';
  if (!/^[^\s@<>,;]+@[^\s@<>,;]+\.[a-z]{2,}$/i.test(email) || email.length > 254) {
    return { ok: false, error: M.t('badEmail') };
  }
  const start = resolveStart_(String(p.start || ''));
  if (!start) return { ok: false, error: M.t('libDown') };

  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = subscribersSheet_();
    const rows = readRows_(sh);
    const now = new Date();
    let row = rows.find(function (r) { return r.email === email; });

    if (row && row.lastConfirmSent && now - new Date(row.lastConfirmSent) < 10 * 60 * 1000) {
      return { ok: true, message: M.t('justSent') };
    }
    if (!takeConfirmationSlot_()) {
      return { ok: false, error: M.t('paused') };
    }

    if (!row) {
      row = { email: email, frequency: freq, status: 'pending', token: Utilities.getUuid().replace(/-/g, ''), created: now.toISOString(), sentCount: '0' };
      appendRow_(sh, row);
    } else if (row.status === 'unsubscribed') {
      row.status = 'pending';
    }
    row.lang = normLang_(p.lang);
    row.pendingFrequency = freq;
    row.pendingStart = start.id;
    row.lastConfirmSent = now.toISOString();
    writeRow_(sh, row);

    const link = CONFIG.SITE_URL + M.prefix + '/confirm/?t=' + row.token;
    const what = M.t(freq === 'daily' ? 'cDaily' : 'cWeekly', escapeHtml_(M.series(start.series)), escapeHtml_(passageIn_(row.lang, start)));
    const html = emailShell_((M.rtl ? '<div dir="rtl" style="text-align:right">' : '') +
      '<p style="margin:0 0 16px">' + what + '</p>' +
      '<p style="margin:0 0 24px"><a href="' + link + '" style="background:#1f3a5f;color:#fff;padding:12px 20px;border-radius:6px;text-decoration:none;display:inline-block">' + escapeHtml_(M.t('cBtn')) + '</a></p>' +
      '<p style="margin:0;color:#6b6358;font-size:13px">' + escapeHtml_(M.t('cIgnore')) + '</p>' + (M.rtl ? '</div>' : ''), null, row.lang);
    sendMail_({ to: email, subject: SUBJECT_PREFIX_ + M.t('cSubject'), htmlBody: html, body: M.t('cSubject') + ': ' + link });
    return { ok: true, message: M.t('checkInbox') };
  } finally {
    lock.releaseLock();
  }
}

/** start may be a lesson id, a series slug, or empty (= first lesson in the library). */
function resolveStart_(start) {
  const rows = getIndex_();
  if (!rows.length) return null;
  let hit = rows.find(function (r) { return r.id === start; });
  if (!hit && start) hit = rows.find(function (r) { return slug_(r.series) === start; });
  return hit || rows[0];
}

function confirm_(token, lang) {
  let M = mail_(lang);   // the page's language until the subscriber's own is known
  if (!/^[a-f0-9]{32}$/.test(token)) return { ok: false, error: M.t('badConfirm') };
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = subscribersSheet_();
    const row = readRows_(sh).find(function (r) { return r.token === token; });
    if (!row) return { ok: false, error: M.t('badConfirm') };
    if (row.lang) M = mail_(row.lang);
    if (!row.pendingStart && row.status !== 'pending') {
      return { ok: true, message: M.t('already') };
    }
    row.status = 'active';
    if (row.pendingFrequency) row.frequency = row.pendingFrequency;
    if (row.pendingStart) { row.startLessonId = row.pendingStart; row.lastLessonId = ''; }
    row.pendingFrequency = '';
    row.pendingStart = '';
    row.confirmed = new Date().toISOString();
    row.nextDue = today_();
    writeRow_(sh, row);

    // Send the first lesson right away.
    let sentNow = false;
    try { sentNow = sendNext_(sh, row, {}); } catch (e) { console.error(e); }
    const start = getIndex_().find(function (r) { return r.id === row.startLessonId; });
    return {
      ok: true, frequency: row.frequency,
      message: (start ? M.t(row.frequency === 'daily' ? 'okDaily' : 'okWeekly', M.series(start.series), passageIn_(row.lang, start)) + ' ' : '') +
        M.t(sentNow ? 'firstNow' : 'firstTomorrow'),
    };
  } finally {
    lock.releaseLock();
  }
}

function unsubscribe_(token, lang) {
  let M = mail_(lang);
  if (!/^[a-f0-9]{32}$/.test(token)) return { ok: false, error: M.t('badLink') };
  const sh = subscribersSheet_();
  const row = readRows_(sh).find(function (r) { return r.token === token; });
  if (!row) return { ok: false, error: M.t('badLink') };
  if (row.lang) M = mail_(row.lang);
  row.status = 'unsubscribed';
  writeRow_(sh, row);
  return { ok: true, message: M.t('unsubbed') };
}

function takeConfirmationSlot_() {
  const props = PropertiesService.getScriptProperties();
  const key = 'confirms_' + Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'yyyyMMdd');
  const n = Number(props.getProperty(key) || 0);
  if (n >= CONFIG.MAX_CONFIRMATIONS_PER_DAY) return false;
  props.setProperty(key, String(n + 1));
  return true;
}

function subscribersSheet_() {
  const ss = getSpreadsheet_();
  const sh = ss.getSheetByName('Subscribers');
  // Add any missing columns (keeps older sheets working).
  const have = sh.getRange(1, 1, 1, Math.max(sh.getLastColumn(), 1)).getValues()[0].filter(String);
  SUB_HEADERS_.forEach(function (h) {
    if (have.indexOf(h) < 0) { sh.getRange(1, have.length + 1).setValue(h).setFontWeight('bold'); have.push(h); }
  });
  return sh;
}

/* ------------------------------------------------------------------ */
/* Scheduled emails                                                    */
/* ------------------------------------------------------------------ */

function sendScheduled_() {
  const hour = Number(Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'H'));
  if (hour < CONFIG.SEND_HOUR) return;
  const today = today_();
  const weeklyDayToday = isWeeklyDay_(today);
  const sh = subscribersSheet_();
  const rendered = {};
  // Who is due: daily readers first (they notice a missed day), then weekly; the longest-waiting first.
  const due = readRows_(sh).filter(function (row) {
    if (row.status !== 'active' || !row.nextDue) return false;
    if (row.frequency === 'daily') return row.nextDue <= today;
    return weeklyDayToday && weeklyDayOnOrBefore_(row.nextDue) <= today; // weekly: Sundays only, new lessons included
  }).sort(function (a, b) {
    const fa = a.frequency === 'daily' ? 0 : 1, fb = b.frequency === 'daily' ? 0 : 1;
    return fa - fb || String(a.nextDue).localeCompare(String(b.nextDue));
  });
  let held = 0;
  due.forEach(function (row) {
    // Keep a reserve for sign-up confirmations; anything held goes out next hour or tomorrow.
    if (MailApp.getRemainingDailyQuota() <= CONFIG.QUOTA_RESERVE || sentThisHour_() >= CONFIG.HOURLY_CAP) { held++; return; }
    try { sendNext_(sh, row, rendered); } catch (e) { console.error('Send to row failed: ' + (e && e.stack || e)); }
  });
  quotaCheck_(held, due.length);
}

/** Counts what went out today and warns Dick once a day when sends near Gmail's 100-recipient limit or any are held back. */
function quotaCheck_(held, dueCount) {
  const props = PropertiesService.getScriptProperties();
  const day = Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'yyyyMMdd');
  const sent = Number(props.getProperty('sent_' + day) || 0);
  if (held) props.setProperty('held_' + day, String(held));
  if ((held || sent >= CONFIG.ALERT_AT) && !props.getProperty('alerted_' + day) && MailApp.getRemainingDailyQuota() > 0) {
    props.setProperty('alerted_' + day, '1');
    MailApp.sendEmail({ to: CONFIG.ALERT_TO, name: CONFIG.SITE_NAME, subject: SUBJECT_PREFIX_ + 'Email quota warning',
      body: 'Reading-plan emails sent today: ' + sent + '. Due this hour: ' + dueCount + '. Held back for lack of quota: ' + held +
        '. Gmail allows about 100 recipients a day from this account (' + MailApp.getRemainingDailyQuota() + ' left now).\n\n' +
        'Held emails go out automatically the next hour or the next day. (Sends are also capped at ' + CONFIG.HOURLY_CAP + ' an hour for Namecheap.) If this keeps happening, it is time for stage 2 ' +
        '(sending from readinghisword.com through another service).' });
  }
  // Tidy old counters (keeps Script Properties small).
  Object.keys(props.getProperties()).forEach(function (k) {
    const m = /^(sent|held|alerted|hour)_(\d{8})\d*$/.exec(k);
    if (m && m[2] < Utilities.formatDate(new Date(Date.now() - 7 * 864e5), CONFIG.TIMEZONE, 'yyyyMMdd')) props.deleteProperty(k);
  });
}

/** Every email goes out through here: from lessons@readinghisword.com when Gmail has that alias (otherwise from the
 *  Gmail account itself), with the site's name, the reply-to address (when set), and daily and hourly counts. */
function sendMail_(o) {
  o.name = CONFIG.SITE_NAME;
  if (CONFIG.REPLY_TO) o.replyTo = CONFIG.REPLY_TO;
  if (hasFromAlias_()) {
    const opts = { from: CONFIG.FROM, name: o.name };
    if (o.replyTo) opts.replyTo = o.replyTo;
    if (o.htmlBody) opts.htmlBody = o.htmlBody;
    GmailApp.sendEmail(o.to, o.subject, o.body || '', opts);
  } else {
    MailApp.sendEmail(o);
  }
  const props = PropertiesService.getScriptProperties();
  const now = new Date();
  ['sent_' + Utilities.formatDate(now, CONFIG.TIMEZONE, 'yyyyMMdd'), 'hour_' + Utilities.formatDate(now, CONFIG.TIMEZONE, 'yyyyMMddHH')]
    .forEach(function (k) { props.setProperty(k, String(Number(props.getProperty(k) || 0) + 1)); });
}

let fromAlias_ = null;
/** Whether Gmail's "Send mail as" list includes CONFIG.FROM (checked once per run). */
function hasFromAlias_() {
  if (fromAlias_ === null) {
    try { fromAlias_ = !!CONFIG.FROM && GmailApp.getAliases().indexOf(CONFIG.FROM) >= 0; }
    catch (e) { console.error('Alias check failed: ' + e); fromAlias_ = false; }
  }
  return fromAlias_;
}

/** Emails sent so far this clock hour (Namecheap's SMTP limit is per hour). */
function sentThisHour_() {
  const k = 'hour_' + Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'yyyyMMddHH');
  return Number(PropertiesService.getScriptProperties().getProperty(k) || 0);
}

/** Run once from the editor after changing mail settings: re-authorizes Gmail and sends Dick one test from the alias. */
function testFromAddress() {
  sendMail_({ to: CONFIG.ALERT_TO, subject: SUBJECT_PREFIX_ + 'Test from ' + CONFIG.FROM,
    body: 'This test came through sendMail_. Alias found: ' + hasFromAlias_() + '.' });
}

/** The series a lesson belongs to, and whether lessons are still being added to it (it holds the newest dated lesson). */
function seriesInfo_(rows, seriesName) {
  let newest = null;
  rows.forEach(function (r) { if (r.date && (!newest || r.date > newest.date)) newest = r; });
  return { name: seriesName, ongoing: !!newest && newest.series === seriesName };
}

/**
 * Sends the subscriber's next lesson in their plan's series. When the series is finished,
 * sends a "choose your next plan" email instead and marks the plan completed
 * (unless the series is still being written, in which case they wait for new lessons).
 * Returns true if an email went out.
 */
function sendNext_(sh, row, renderedCache) {
  const rows = getIndex_();
  const start = rows.find(function (r) { return r.id === row.startLessonId; });
  if (!start) return false;
  const series = seriesInfo_(rows, start.series);

  let idx;
  if (row.lastLessonId) {
    const last = rows.findIndex(function (r) { return r.id === row.lastLessonId; });
    idx = last < 0 ? -1 : last + 1;
  } else {
    idx = rows.findIndex(function (r) { return r.id === row.startLessonId; });
  }
  if (idx < 0) return false;
  if (MailApp.getRemainingDailyQuota() < 1) return false;

  const lesson = rows[idx];
  if (!lesson || lesson.series !== series.name) {
    if (series.ongoing) return false; // caught up; new lessons will come as they're added
    sendCompletion_(row, series.name, rows);
    row.status = 'completed';
    row.nextDue = '';
    writeRow_(sh, row);
    return true;
  }

  const n = Number(row.sentCount || 0) + 1;
  const inSeries = rows.filter(function (x) { return x.series === series.name; });
  const pos = inSeries.findIndex(function (x) { return x.id === lesson.id; }) + 1;
  const nextUp = rows[idx + 1] && rows[idx + 1].series === series.name ? rows[idx + 1] : null;
  const tr = translatedLesson_(row.lang, lesson.id, renderedCache);

  if (tr) {
    // The reader's language: the AI translation of the outline, with the email's own words in that language.
    const L = EMAIL_STR_[tr.lang], rtl = tr.lang === 'ar' || tr.lang === 'ug';
    const trNext = nextUp ? translatedLesson_(row.lang, nextUp.id, renderedCache) : null;
    let outro;
    if (nextUp) outro = fmt_(L.next, escapeHtml_(trNext ? trNext.passage : nextUp.passage));
    else if (series.ongoing) outro = escapeHtml_(L.caughtUp);
    else outro = escapeHtml_(L.last);
    const intro = '<p style="margin:0 0 6px;color:#8a6d3b;font-size:13px;letter-spacing:.08em;text-transform:uppercase"><span lang="en" dir="ltr">' + escapeHtml_(series.name) + '</span> · ' + escapeHtml_(fmt_(L.nOfM, pos, inSeries.length)) + '</p>' +
      '<p style="margin:0 0 6px;font-size:22px;color:#1f3a5f">' + escapeHtml_(tr.passage) + '</p>' +
      '<p style="margin:0 0 20px"><a href="' + tr.url + '" style="color:#1f3a5f">' + escapeHtml_(L.open) + '</a> · <a href="' + lessonUrl_(lesson.id) + '" style="color:#6b6358" lang="en">English</a></p>';
    const body = '<div' + (rtl ? ' dir="rtl"' : '') + '>' + intro +
      '<div style="font-family:Georgia,serif;font-size:16px;line-height:1.45">' + emailOutline_(tr.html, rtl) + '</div>' +
      '<p style="margin:20px 0 0;color:#6b6358;font-size:13px">' + escapeHtml_(L.trNote) + '</p>' +
      '<p style="margin:24px 0 0;color:#6b6358;font-size:14px">' + outro + '</p></div>';
    const footer = '<span' + (rtl ? ' dir="rtl"' : '') + '>' + escapeHtml_(row.frequency === 'daily' ? L.daily : L.weekly) + '. ' +
      '<a href="' + CONFIG.SITE_URL + tr.prefix + '/subscribe/" style="color:#6b6358">' + escapeHtml_(L.change) + '</a> · ' +
      '<a href="' + CONFIG.SITE_URL + tr.prefix + '/unsubscribe/?t=' + row.token + '" style="color:#6b6358">' + escapeHtml_(L.unsub) + '</a></span>';
    sendMail_({ to: row.email, subject: SUBJECT_PREFIX_ + tr.passage + (tr.heading && tr.heading !== tr.passage ? ' — ' + tr.heading : ''),
      htmlBody: emailShell_(body, footer, row.lang) });
  } else {
    const r = renderedCache[lesson.id] || (renderedCache[lesson.id] = renderDoc_(lesson.id));
    const subject = SUBJECT_PREFIX_ + lesson.passage + (lesson.heading ? ' — ' + lesson.heading : '');
    const when = row.frequency === 'daily' ? 'tomorrow' : 'next week';

    const intro = '<p style="margin:0 0 6px;color:#8a6d3b;font-size:13px;letter-spacing:.08em;text-transform:uppercase">' + escapeHtml_(series.name) + ' · Lesson ' + pos + ' of ' + inSeries.length + '</p>' +
      '<p style="margin:0 0 20px"><a href="' + lessonUrl_(lesson.id) + '" style="color:#1f3a5f">Read this lesson on ' + CONFIG.SITE_NAME + '</a></p>';
    let outro;
    if (nextUp) outro = 'Next ' + when + ': ' + escapeHtml_(nextUp.passage);
    else if (series.ongoing) outro = 'You’re caught up with the newest lesson in ' + escapeHtml_(series.name) + '. New outlines will come to you as they’re written.';
    else outro = 'That’s the last lesson in ' + escapeHtml_(series.name) + '. ' + (row.frequency === 'daily' ? 'Tomorrow' : 'Next week') + ' you’ll get a note inviting you to choose your next reading plan.';
    outro = '<p style="margin:24px 0 0;color:#6b6358;font-size:14px">' + outro + '</p>';

    sendMail_({ to: row.email, subject: subject,
      htmlBody: emailShell_(intro + '<div style="font-family:Georgia,serif;font-size:16px;line-height:1.45">' + emailOutline_(r.full, false) + '</div>' + outro, planFooter_(row), row.lang) });
  }

  row.lastLessonId = lesson.id;
  row.sentCount = String(n);
  row.nextDue = row.frequency === 'daily' ? addDays_(today_(), 1) : weeklyDayAfter_(today_());
  writeRow_(sh, row);
  return true;
}

function sendCompletion_(row, finishedSeries, rows) {
  const seen = {};
  const series = [];
  rows.forEach(function (r) {
    if (seen[r.series]) { seen[r.series].count++; return; }
    seen[r.series] = { title: r.series, order: Number(r.seriesOrder), count: 1 };
    series.push(seen[r.series]);
  });
  const done = seen[finishedSeries];
  const others = series.filter(function (x) { return x.title !== finishedSeries && x.order < 1000; });
  // Suggest the series that comes next in the library, wrapping around.
  const suggestion = others.find(function (x) { return done && x.order > done.order; }) || others[0];

  const btn = function (href, label) { return '<a href="' + href + '" style="background:#1f3a5f;color:#fff;padding:12px 20px;border-radius:6px;text-decoration:none;display:inline-block">' + label + '</a>'; };
  const M = mail_(row.lang), N = function (t) { return escapeHtml_(M.series(t)); }, sub = CONFIG.SITE_URL + M.prefix + '/subscribe/?start=';
  let html = (M.rtl ? '<div dir="rtl" style="text-align:right">' : '') +
    '<p style="margin:0 0 6px;color:#8a6d3b;font-size:13px;letter-spacing:' + (M.lang === 'en' ? '.08em' : 'normal') + ';text-transform:uppercase">' + escapeHtml_(M.t('fEyebrow')) + '</p>' +
    '<p style="margin:0 0 14px;font-size:22px;color:#1f3a5f">' + escapeHtml_(M.t('fHead', M.series(finishedSeries))) + '</p>' +
    '<p style="margin:0 0 20px">' + escapeHtml_(M.t('fBody', done ? done.count : '')) + '</p>';
  if (suggestion) html += '<p style="margin:0 0 24px">' + btn(sub + slug_(suggestion.title), escapeHtml_(M.t('fStart', M.series(suggestion.title)))) + '</p>';
  html += '<p style="margin:0 0 8px">' + escapeHtml_(M.t('fOr')) + '</p><ul style="margin:0 0 20px;padding-' + (M.rtl ? 'right' : 'left') + ':20px">' +
    others.map(function (x) {
      return '<li style="margin:4px 0"><a href="' + sub + slug_(x.title) + '" style="color:#1f3a5f">' + N(x.title) + '</a> <span style="color:#6b6358">' + escapeHtml_(M.t('fCount', x.count)) + '</span></li>';
    }).join('') + '</ul>' +
    '<p style="margin:0;color:#6b6358;font-size:14px">' + escapeHtml_(M.t('fStop')) + '</p>' + (M.rtl ? '</div>' : '');

  sendMail_({ to: row.email, subject: SUBJECT_PREFIX_ + M.t('fSubject', M.series(finishedSeries)),
    htmlBody: emailShell_(html, escapeHtml_(M.t('fWhy')), row.lang) });
}

function planFooter_(row) {
  return 'You’re getting one outline ' + (row.frequency === 'daily' ? 'a day' : 'a week') + '. ' +
    '<a href="' + CONFIG.SITE_URL + '/subscribe/" style="color:#6b6358">Change your plan</a> · ' +
    '<a href="' + CONFIG.SITE_URL + '/unsubscribe/?t=' + row.token + '" style="color:#6b6358">Unsubscribe</a>';
}

// Email header graphic per site language (email/header-<code>.png, rendered from the site header): [css width, css height, alt]
const EMAIL_HEADERS_ = {"en": [453, 99, "Reading His Word — Bible study tools and Sunday School lessons"], "es": [609, 99, "Leyendo Su Palabra — Herramientas de estudio bíblico y lecciones de escuela dominical"], "fr": [519, 99, "Lire Sa Parole — Outils d’étude biblique et leçons d’école du dimanche"], "de": [481, 99, "Sein Wort lesen — Bibelstudienhilfen und Sonntagsschul-Lektionen"], "zh": [234, 99, "读祂的话语 — 研经工具与主日学课程"], "zh-TW": [235, 99, "讀祂的話語 — 研經工具與主日學課程"], "pt": [562, 99, "Lendo a Sua Palavra — Ferramentas de estudo bíblico e lições da Escola Dominical"], "pt-PT": [562, 99, "Ler a Sua Palavra — Ferramentas de estudo bíblico e lições da Escola Dominical"], "it": [550, 99, "Leggere la Sua Parola — Strumenti di studio biblico e lezioni di scuola domenicale"], "nl": [542, 99, "Zijn Woord lezen — Hulpmiddelen voor bijbelstudie en zondagsschoollessen"], "pl": [520, 99, "Czytając Jego Słowo — Narzędzia do studium Biblii i lekcje szkoły niedzielnej"], "uk": [558, 99, "Читаючи Його Слово — Інструменти для вивчення Біблії та уроки недільної школи"], "ru": [593, 99, "Читая Его Слово — Инструменты для изучения Библии и уроки воскресной школы"], "vi": [513, 99, "Đọc Lời Ngài — Công cụ học Kinh Thánh và bài học Trường Chúa Nhật"], "sw": [535, 99, "Kusoma Neno Lake — Zana za kujifunza Biblia na masomo ya Shule ya Jumapili"], "ht": [459, 99, "Li Pawòl Li — Zouti pou etidye Bib la ak leson Lekòl Dimanch"], "hi": [329, 99, "उसका वचन पढ़ना — बाइबल अध्ययन के साधन और संडे स्कूल के पाठ"], "ta": [623, 99, "அவருடைய வசனத்தை வாசித்தல் — வேதாகம ஆய்வுக் கருவிகளும் ஞாயிறு பள்ளிப் பாடங்களும்"], "te": [374, 99, "ఆయన వాక్యాన్ని చదవడం — బైబిల్ అధ్యయన సాధనాలు, ఆదివారం బడి పాఠాలు"], "ko": [269, 99, "주의 말씀 읽기 — 성경 공부 도구와 주일학교 공과"], "am": [383, 99, "ቃሉን ማንበብ — የመጽሐፍ ቅዱስ ጥናት መሣሪያዎችና የሰንበት ትምህርት ቤት ትምህርቶች"], "yo": [441, 99, "Kíka Ọ̀rọ̀ Rẹ̀ — Irinṣẹ́ ìkẹ́kọ̀ọ́ Bíbélì àti ẹ̀kọ́ Ilé-ẹ̀kọ́ Ọjọ́ Ìsinmi"], "ar": [341, 99, "قراءة كلمته — أدوات لدراسة الكتاب المقدس ودروس مدرسة الأحد"], "tl": [647, 99, "Pagbasa ng Kanyang Salita — Mga kagamitan sa pag-aaral ng Bibliya at mga aralin sa Sunday School"], "ug": [426, 99, "ئۇنىڭ سۆز-كالامىنى ئوقۇش — مۇقەددەس كىتاب ئۆگىنىش قوراللىرى ۋە يەكشەنبە مەكتىپى دەرسلىرى"], "bn": [308, 108, "তাঁর বাক্য পাঠ — বাইবেল অধ্যয়নের সরঞ্জাম ও সানডে স্কুলের পাঠ"], "ha": [595, 99, "Karatun Maganarsa — Kayan nazarin Littafi Mai Tsarki da darussan Makarantar Lahadi"], "ln": [565, 99, "Kotanga Liloba na Ye — Bisaleli ya boyekoli Biblia mpe mateya ya Eteyelo ya Lomingo"], "my": [452, 124, "နှုတ်ကပတ်တော်ကို ဖတ်ရှုခြင်း — ကျမ်းစာလေ့လာရေး ကိရိယာများနှင့် တနင်္ဂနွေကျောင်း သင်ခန်းစာများ"], "uz": [639, 99, "Uning Soʻzini oʻqish — Muqaddas Kitobni oʻrganish vositalari va yakshanba maktabi darslari"], "kk": [645, 99, "Оның Сөзін оқу — Киелі Кітапты зерттеу құралдары және жексенбілік мектеп сабақтары"], "ky": [682, 99, "Анын Сөзүн окуу — Ыйык Китепти изилдөө куралдары жана Жекшемби мектебинин сабактары"], "tg": [641, 99, "Хондани Каломи Ӯ — Абзорҳои омӯзиши Китоби Муқаддас ва дарсҳои мактаби якшанбегӣ"], "tk": [646, 99, "Onuň Sözüni okamak — Mukaddes Kitaby öwreniş gurallary we Ýekşenbe mekdebiniň sapaklary"]};
const SUBJECT_PREFIX_ = '[Reading His Word] ';   // Dick, Dec 6, 2026: every subject starts with this
function normLang_(x) {
  const l = String(x || '').trim();
  const m = { 'pt-BR': 'pt', 'zh-Hans': 'zh', 'zh-CN': 'zh', 'pt-pt': 'pt-PT', 'zh-Hant': 'zh-TW', 'zh-Hant-TW': 'zh-TW', 'zh-tw': 'zh-TW' };
  const c = m[l] || l;
  return EMAIL_HEADERS_[c] ? c : 'en';
}

/** Outline HTML for email: Gmail ignores the site's stylesheet and gives each nested list about 40px of indent,
 *  which squeezes deep outlines into a narrow column on phones. Inline, tighter list spacing fixes that (Dec 18, 2026). */
function emailOutline_(html, rtl) {
  const side = rtl ? 'right' : 'left';
  return String(html)
    .replace(/<(ol|ul)(\s[^>]*)?>/g, '<$1 style="margin:4px 0 6px;padding:0;padding-' + side + ':1.4em">')
    .replace(/<li( class="nomark")?>/g, '<li style="list-style:none">')
    .replace(/<li([^>]*?) style="list-style-type:/g, '<li$1 style="margin:3px 0;list-style-type:')
    .replace(/<p class="center">/g, '<p style="text-align:center;margin:0 0 8px">');
}

function emailShell_(inner, footer, lang) {
  return '<div style="background:#f6f1e7;padding:12px 4px">' +
    '<div style="max-width:640px;margin:0 auto;background:#fffdf8;border:1px solid #e6dccb;border-radius:10px;padding:20px 16px 16px;color:#2b2620;font-family:Georgia,serif">' +
    emailHeader_(lang) +
    inner +
    (footer ? '<hr style="border:none;border-top:1px solid #e6dccb;margin:28px 0 12px"><p style="margin:0;font-size:12px;color:#6b6358;font-family:Arial,sans-serif">' + footer + '</p>' : '') +
    '</div></div>';
}

function emailHeader_(lang) {
  const c = normLang_(lang), h = EMAIL_HEADERS_[c];
  const w = Math.min(h[0], 584), ht = Math.round(h[1] * w / h[0]);
  const home = CONFIG.SITE_URL + (c === 'en' ? '/' : '/' + c.toLowerCase() + '/');
  return '<div style="margin:-20px -16px 18px;background:#1f3a5f;border-radius:10px 10px 0 0;text-align:' + (c === 'ar' || c === 'ug' ? 'right' : 'left') + '">' +
    '<a href="' + home + '" style="display:inline-block;text-decoration:none"><img src="' + CONFIG.SITE_URL + '/email/header-' + c.toLowerCase() + '.png" width="' + w + '" height="' + ht + '" alt="' + escapeHtml_(h[2]) + '" style="display:block;border:0;max-width:100%;height:auto;color:#ffffff;font-family:Georgia,serif;font-size:20px"></a></div>';
}

/* ------------------------------------------------------------------ */
/* Lesson emails in the reader's language (Dec 18, 2026)               */
/* A subscriber who signed up from a translated page gets the AI       */
/* translation of each outline (from the Study Tools' data) when it    */
/* exists; otherwise the English email. Most wording comes from the    */
/* Study Tools' language packs (study/i18n.js).                        */
/* ------------------------------------------------------------------ */

const EMAIL_STR_ = {
 "uz": {
  "nOfM": "{0}-dars (jami {1} ta)",
  "caughtUp": "Bu eng soʻnggi dars. Yangi konspektlar yozilgani sari sizga yuboriladi.",
  "last": "Bu turkumning oxirgi darsi. Tez orada sizga keyingi oʻqish rejasini tanlashga taklif qiluvchi xat keladi.",
  "unsub": "Obunani bekor qilish",
  "open": "Dars sahifasini ochish",
  "next": "Keyingi: {0}",
  "change": "Oʻqish rejangizni oʻzgartirish",
  "daily": "Kuniga bitta dars",
  "weekly": "Haftasiga bitta dars",
  "trNote": "Ingliz tilidan sunʼiy intellekt (AI) yordamida tarjima qilingan; asl nusxa inglizcha konspektdir. Muqaddas Kitobdan iqtiboslar: oʻzbekcha RHW tarjimasi (RHW Uzbek Liberty Version), jamoat mulki."
 },
 "kk": {
  "nOfM": "{0}-сабақ (барлығы {1})",
  "caughtUp": "Бұл — ең соңғы сабақ. Жаңа конспектілер жазылған сайын сізге жіберіліп тұрады.",
  "last": "Бұл — топтаманың соңғы сабағы. Жақында сізге келесі оқу жоспарын таңдауға шақыратын хат келеді.",
  "unsub": "Жазылудан бас тарту",
  "open": "Сабақ бетін ашу",
  "next": "Келесі: {0}",
  "change": "Оқу жоспарыңызды өзгерту",
  "daily": "Күніне бір сабақ",
  "weekly": "Аптасына бір сабақ",
  "trNote": "Ағылшын тілінен AI (жасанды интеллект) көмегімен аударылған; түпнұсқасы — ағылшынша конспект. Киелі Кітаптан алынған дәйексөздер: RHW қазақша «Бостандық» аудармасы (RHW Kazakh Liberty Version), қоғамдық игілік."
 },
 "ky": {
  "nOfM": "{0}-сабак (баары {1})",
  "caughtUp": "Бул – эң акыркы сабак. Жаңы конспектилер жазылган сайын сизге жөнөтүлүп турат.",
  "last": "Бул – сериянын акыркы сабагы. Жакында сизге кийинки окуу планын тандоого чакырган кат келет.",
  "unsub": "Жазылуудан баш тартуу",
  "open": "Сабактын барагын ачуу",
  "next": "Кийинки: {0}",
  "change": "Окуу планын өзгөртүү",
  "daily": "Күнүнө бир сабак",
  "weekly": "Аптасына бир сабак",
  "trNote": "Англис тилинен жасалма интеллект (AI) менен которулган; түпнускасы – англисче конспект. Ыйык Китептен алынган цитаталар: RHW кыргызча «Эркиндик» котормосу (RHW Kyrgyz Liberty Version), коомдук менчик."
 },
 "tg": {
  "nOfM": "Дарси {0} аз {1}",
  "caughtUp": "Ин дарси навтарин аст. Конспектҳои нав баробари навишта шуданашон ба шумо фиристода мешаванд.",
  "last": "Ин дарси охирини силсила аст. Ба наздикӣ ба шумо номае меояд, ки шуморо ба интихоби нақшаи навбатии хониш даъват мекунад.",
  "unsub": "Бекор кардани обуна",
  "open": "Кушодани саҳифаи дарс",
  "next": "Навбатӣ: {0}",
  "change": "Нақшаи хониши худро иваз кунед",
  "daily": "Рӯзе як дарс",
  "weekly": "Ҳафтае як дарс",
  "trNote": "Аз забони англисӣ бо ёрии зеҳни сунъӣ (AI) тарҷума шудааст; асли он конспекти англисӣ мебошад. Иқтибосҳо аз Китоби Муқаддас: Тарҷумаи тоҷикии RHW (RHW Tajik Liberty Version), моликияти ҷамъиятӣ."
 },
 "tk": {
  "nOfM": "Sapak {0} (jemi {1})",
  "caughtUp": "Bu iň soňky sapak. Täze konspektler ýazyldygyça size iberiler.",
  "last": "Bu tapgyryň ahyrky sapagy. Ýakynda size indiki okaýyş meýilnamasyny saýlamaga çagyrýan hat geler.",
  "unsub": "Ýazylmakdan ýüz öwürmek",
  "open": "Sapagyň sahypasyny açmak",
  "next": "Indiki: {0}",
  "change": "Okaýyş meýilnamaňyzy üýtgetmek",
  "daily": "Günde bir sapak",
  "weekly": "Hepdede bir sapak",
  "trNote": "Iňlis dilinden emeli aň (AI) arkaly terjime edildi; asyl nusga iňlisçe konspektdir. Mukaddes Kitapdan sitatalar: RHW türkmençe «Erkinlik» terjimesi (RHW Turkmen Liberty Version), jemgyýetçilik eýeçiligi."
 },
 "pt-PT": {
  "nOfM": "Lição {0} de {1}",
  "caughtUp": "Esta é a lição mais recente. Receberá os novos esboços à medida que forem escritos.",
  "last": "Esta é a última lição da série. Em breve receberá uma mensagem para escolher o seu próximo plano de leitura.",
  "unsub": "Cancelar a subscrição",
  "open": "Abrir a página da lição",
  "next": "Seguinte: {0}",
  "change": "Alterar o seu plano de leitura",
  "daily": "Uma lição por dia",
  "weekly": "Uma lição por semana",
  "trNote": "Traduzido do inglês com IA; o esboço em inglês é o original."
 },
 "es": {
  "nOfM": "Lección {0} de {1}",
  "caughtUp": "Esta es la lección más reciente. Los nuevos bosquejos le llegarán a medida que se escriban.",
  "last": "Esta es la última lección de la serie. Pronto recibirá un mensaje para elegir su próximo plan de lectura.",
  "unsub": "Cancelar la suscripción",
  "open": "Abrir la página de la lección",
  "next": "Siguiente: {0}",
  "change": "Cambiar su plan de lectura",
  "daily": "Una lección al día",
  "weekly": "Una lección a la semana",
  "trNote": "Traducido del inglés con IA; el bosquejo en inglés es el original."
 },
 "fr": {
  "nOfM": "Leçon {0} sur {1}",
  "caughtUp": "C’est la leçon la plus récente. Les nouveaux plans vous parviendront au fur et à mesure de leur rédaction.",
  "last": "C’est la dernière leçon de la série. Vous recevrez bientôt un message pour choisir votre prochain plan de lecture.",
  "unsub": "Se désabonner",
  "open": "Ouvrir la page de la leçon",
  "next": "Suivante : {0}",
  "change": "Modifier votre plan de lecture",
  "daily": "Une leçon par jour",
  "weekly": "Une leçon par semaine",
  "trNote": "Traduit de l’anglais par IA ; le plan anglais est l’original."
 },
 "de": {
  "nOfM": "Lektion {0} von {1}",
  "caughtUp": "Das ist die neueste Lektion. Neue Gliederungen erhalten Sie, sobald sie geschrieben sind.",
  "last": "Das ist die letzte Lektion dieser Reihe. Bald erhalten Sie eine Nachricht, um Ihren nächsten Leseplan zu wählen.",
  "unsub": "Abmelden",
  "open": "Seite der Lektion öffnen",
  "next": "Nächste: {0}",
  "change": "Ihren Leseplan ändern",
  "daily": "Eine Lektion pro Tag",
  "weekly": "Eine Lektion pro Woche",
  "trNote": "Mit KI aus dem Englischen übersetzt; die englische Gliederung ist das Original."
 },
 "it": {
  "nOfM": "Lezione {0} di {1}",
  "caughtUp": "Questa è la lezione più recente. I nuovi schemi le arriveranno man mano che vengono scritti.",
  "last": "Questa è l’ultima lezione della serie. Presto riceverà un messaggio per scegliere il prossimo piano di lettura.",
  "unsub": "Annulla l’iscrizione",
  "open": "Apri la pagina della lezione",
  "next": "Successiva: {0}",
  "change": "Cambia il tuo piano di lettura",
  "daily": "Una lezione al giorno",
  "weekly": "Una lezione alla settimana",
  "trNote": "Tradotto dall’inglese con l’IA; lo schema inglese è l’originale."
 },
 "nl": {
  "nOfM": "Les {0} van {1}",
  "caughtUp": "Dit is de nieuwste les. Nieuwe schetsen ontvangt u zodra ze geschreven zijn.",
  "last": "Dit is de laatste les van deze serie. Binnenkort krijgt u een bericht om uw volgende leesplan te kiezen.",
  "unsub": "Afmelden",
  "open": "De pagina van de les openen",
  "next": "Volgende: {0}",
  "change": "Uw leesrooster wijzigen",
  "daily": "Eén les per dag",
  "weekly": "Eén les per week",
  "trNote": "Met AI uit het Engels vertaald; de Engelse schets is het origineel."
 },
 "pl": {
  "nOfM": "Lekcja {0} z {1}",
  "caughtUp": "To najnowsza lekcja. Nowe konspekty będą przychodzić, gdy tylko powstaną.",
  "last": "To ostatnia lekcja w tej serii. Wkrótce przyjdzie wiadomość z zaproszeniem do wyboru kolejnego planu czytania.",
  "unsub": "Wypisz się",
  "open": "Otwórz stronę lekcji",
  "next": "Następna: {0}",
  "change": "Zmień swój plan czytania",
  "daily": "Jedna lekcja dziennie",
  "weekly": "Jedna lekcja w tygodniu",
  "trNote": "Przetłumaczono z angielskiego przy pomocy AI; oryginałem jest konspekt angielski."
 },
 "uk": {
  "nOfM": "Урок {0} з {1}",
  "caughtUp": "Це найновіший урок. Нові конспекти надходитимуть, щойно їх буде написано.",
  "last": "Це останній урок серії. Незабаром ви отримаєте лист із запрошенням обрати наступний план читання.",
  "unsub": "Відписатися",
  "open": "Відкрити сторінку уроку",
  "next": "Наступний: {0}",
  "change": "Змінити ваш план читання",
  "daily": "Один урок на день",
  "weekly": "Один урок на тиждень",
  "trNote": "Перекладено з англійської за допомогою ШІ; оригінал — англійський конспект."
 },
 "ru": {
  "nOfM": "Урок {0} из {1}",
  "caughtUp": "Это самый новый урок. Новые конспекты будут приходить по мере их написания.",
  "last": "Это последний урок серии. Вскоре вы получите письмо с приглашением выбрать следующий план чтения.",
  "unsub": "Отписаться",
  "open": "Открыть страницу урока",
  "next": "Следующий: {0}",
  "change": "Изменить план чтения",
  "daily": "Один урок в день",
  "weekly": "Один урок в неделю",
  "trNote": "Переведено с английского с помощью ИИ; оригинал — английский конспект."
 },
 "yo": {
  "nOfM": "Ẹ̀kọ́ {0} nínú {1}",
  "caughtUp": "Èyí ni ẹ̀kọ́ tuntun jùlọ. A ó máa fi àwọn ìlapa ẹ̀kọ́ tuntun ránṣẹ́ sí yín bí a ti ń kọ wọ́n.",
  "last": "Èyí ni ẹ̀kọ́ ìkẹyìn nínú ọ̀wọ́ yìí. Láìpẹ́, ẹ ó gba ímeèlì kan tí yóò pè yín láti yan ètò kíkà tí ó kàn.",
  "unsub": "Dáwọ́ ìforúkọsílẹ̀ dúró",
  "open": "Ṣí ojú-ìwé ẹ̀kọ́ náà",
  "next": "Èyí tí ó kàn: {0}",
  "change": "Yí ètò kíkà yín padà",
  "daily": "Ẹ̀kọ́ kan lójoojúmọ́",
  "weekly": "Ẹ̀kọ́ kan lọ́sọ̀ọ̀sẹ̀",
  "trNote": "A fi AI túmọ̀ èyí láti èdè Gẹ̀ẹ́sì; ìlapa ẹ̀kọ́ ní èdè Gẹ̀ẹ́sì ni ojúlówó."
 },
 "ug": {
  "nOfM": "{1} دەرسنىڭ {0}-دەرسى",
  "caughtUp": "بۇ ئەڭ يېڭى دەرس. يېڭى تېزىسلار يېزىلىشىغا ئەگىشىپ سىزگە ئەۋەتىلىدۇ.",
  "last": "بۇ يۈرۈشلۈكنىڭ ئاخىرقى دەرسى. ئۇزاق ئۆتمەي كېيىنكى ئوقۇش پىلانىنى تاللاشقا تەكلىپ قىلىدىغان بىر ئېلخەت تاپشۇرۇۋالىسىز.",
  "unsub": "مۇشتەرىلىكتىن چېكىنىش",
  "open": "دەرس بېتىنى ئېچىش",
  "next": "كېيىنكىسى: {0}",
  "change": "ئوقۇش پىلانىڭىزنى ئۆزگەرتىش",
  "daily": "كۈنىگە بىر دەرس",
  "weekly": "ھەپتىدە بىر دەرس",
  "trNote": "ئىنگلىزچىدىن سۈنئىي ئەقىل (AI) ئارقىلىق تەرجىمە قىلىندى؛ ئەسلى نۇسخىسى ئىنگلىزچە تېزىستۇر."
 },
 "pt": {
  "nOfM": "Lição {0} de {1}",
  "caughtUp": "Esta é a lição mais recente. Os novos esboços chegarão até você à medida que forem escritos.",
  "last": "Esta é a última lição da série. Em breve você receberá uma mensagem para escolher o próximo plano de leitura.",
  "unsub": "Cancelar inscrição",
  "open": "Abrir a página da lição",
  "next": "Próxima: {0}",
  "change": "Mudar seu plano de leitura",
  "daily": "Uma lição por dia",
  "weekly": "Uma lição por semana",
  "trNote": "Traduzido do inglês com IA; o esboço em inglês é o original."
 },
 "sw": {
  "nOfM": "Somo la {0} kati ya {1}",
  "caughtUp": "Hili ndilo somo jipya zaidi. Muhtasari mpya utakufikia kadiri unavyoandikwa.",
  "last": "Hili ndilo somo la mwisho katika mfululizo huu. Hivi karibuni utapokea ujumbe wa kukualika uchague mpango wako ujao wa kusoma.",
  "unsub": "Jiondoe",
  "open": "Fungua ukurasa wa somo",
  "next": "Linalofuata: {0}",
  "change": "Badilisha mpango wako wa kusoma",
  "daily": "Somo moja kwa siku",
  "weekly": "Somo moja kwa wiki",
  "trNote": "Imetafsiriwa kutoka Kiingereza kwa AI; muhtasari wa Kiingereza ndio asili. Nukuu za Biblia: Neno: Biblia Takatifu © Biblica, Inc., CC BY-SA 4.0."
 },
 "ht": {
  "nOfM": "Leson {0} sou {1}",
  "caughtUp": "Sa a se dènye leson an. Nouvo plan yo ap rive jwenn ou kou yo ekri yo.",
  "last": "Sa a se dènye leson nan seri sa a. Talè konsa w ap resevwa yon mesaj pou chwazi pwochen plan lekti ou.",
  "unsub": "Dezabòne",
  "open": "Louvri paj leson an",
  "next": "Apre: {0}",
  "change": "Chanje plan lekti ou",
  "daily": "Yon leson chak jou",
  "weekly": "Yon leson chak semèn",
  "trNote": "Tradui soti nan angle avèk IA; plan an angle a se orijinal la."
 },
 "tl": {
  "nOfM": "Aralin {0} ng {1}",
  "caughtUp": "Ito ang pinakabagong aralin. Ipadadala sa inyo ang mga bagong balangkas habang naisusulat ang mga ito.",
  "last": "Ito ang huling aralin sa seryeng ito. Malapit na kayong makatanggap ng mensaheng nag-aanyaya sa inyong pumili ng susunod ninyong plano sa pagbabasa.",
  "unsub": "Ihinto ang subscription",
  "open": "Buksan ang pahina ng aralin",
  "next": "Susunod: {0}",
  "change": "Palitan ang inyong plano sa pagbabasa",
  "daily": "Isang aralin bawat araw",
  "weekly": "Isang aralin bawat linggo",
  "trNote": "Isinalin mula sa Ingles gamit ang AI; ang balangkas sa Ingles ang orihinal. Mga sipi ng Bibliya: Ang Salita ng Diyos © Biblica, Inc., CC BY-SA 4.0."
 },
 "ha": {
  "nOfM": "Darasi na {0} cikin {1}",
  "caughtUp": "Wannan shi ne darasi mafi sabo. Sababbin tsare-tsaren darussa za su iso gare ku yayin da ake rubuta su.",
  "last": "Wannan shi ne darasi na ƙarshe a wannan jeri. Ba da daɗewa ba za ku karɓi saƙon da zai gayyace ku ku zaɓi tsarin karatunku na gaba.",
  "unsub": "Ku daina karɓar imel",
  "open": "Ku buɗe shafin darasin",
  "next": "Na gaba: {0}",
  "change": "Ku canja tsarin karatunku",
  "daily": "Darasi ɗaya a rana",
  "weekly": "Darasi ɗaya a mako",
  "trNote": "An fassara daga Turanci da taimakon AI; tsarin darasin na Turanci shi ne na ainihi. Ambato daga Littafi Mai Tsarki: Littafi Mai Tsarki, Sabon Rai Don Kowa © Biblica, Inc., CC BY-SA 4.0."
 },
 "ln": {
  "nOfM": "Liteya {0} kati na {1}",
  "caughtUp": "Oyo ezali liteya ya sika koleka. Mateya ya sika ekokomela yo tango ekokomama.",
  "last": "Oyo ezali liteya ya suka ya molongo oyo. Kala mingi te okozwa sango oyo ekobengisa yo opona mwango na yo ya botangi oyo elandi.",
  "unsub": "Tika kozwa ba-email oyo",
  "open": "Fungola lokasa ya liteya",
  "next": "Oyo elandi: {0}",
  "change": "Bongola mwango na yo ya botangi",
  "daily": "Liteya moko mokolo na mokolo",
  "weekly": "Liteya moko poso na poso",
  "trNote": "Ebongolami wuta na Lingelesi na lisungi ya AI; makomi ya Lingelesi nde ya ebandeli. Maloba ya Biblia: Mokanda na Bomoi © Biblica, Inc., CC BY-SA 4.0."
 },
 "bn": {
  "nOfM": "{1}টি পাঠের মধ্যে {0} নম্বর পাঠ",
  "caughtUp": "এটিই সবচেয়ে নতুন পাঠ। নতুন রূপরেখা লেখা হলেই তা আপনার কাছে পৌঁছে যাবে।",
  "last": "এটি এই ধারাবাহিকের শেষ পাঠ। শীঘ্রই আপনি পরের পাঠ-পরিকল্পনা বেছে নেওয়ার আমন্ত্রণ জানিয়ে একটি বার্তা পাবেন।",
  "unsub": "ইমেল পাওয়া বন্ধ করুন",
  "open": "পাঠের পৃষ্ঠাটি খুলুন",
  "next": "এর পরে: {0}",
  "change": "আপনার পাঠ-পরিকল্পনা বদলান",
  "daily": "দিনে একটি পাঠ",
  "weekly": "সপ্তাহে একটি পাঠ",
  "trNote": "AI-এর সাহায্যে ইংরেজি থেকে অনূদিত; ইংরেজি রূপরেখাটিই মূল। বাইবেলের উদ্ধৃতি: ইন্ডিয়ান রিভাইজড ভার্সন (IRV) বাংলা, 2019 © Bridge Connectivity Solutions, CC BY-SA 4.0।"
 },
 "my": {
  "nOfM": "သင်ခန်းစာ {1} ခုအနက် အမှတ် {0}",
  "caughtUp": "ဤသည်မှာ နောက်ဆုံးထွက် သင်ခန်းစာ ဖြစ်သည်။ သင်ခန်းစာ အကျဉ်းချုပ်အသစ်များ ရေးသားပြီးတိုင်း သင့်ထံ ရောက်ရှိလာပါမည်။",
  "last": "ဤသည်မှာ ဤသင်ခန်းစာတွဲ၏ နောက်ဆုံးသင်ခန်းစာ ဖြစ်သည်။ နောက်ထပ် ဖတ်ရှုမှု အစီအစဉ်ကို ရွေးချယ်ရန် ဖိတ်ခေါ်သော စာကို မကြာမီ ရရှိပါမည်။",
  "unsub": "စာရင်းမှ နုတ်ထွက်ရန်",
  "open": "သင်ခန်းစာစာမျက်နှာကို ဖွင့်ရန်",
  "next": "နောက်တစ်ခု: {0}",
  "change": "ဖတ်ရှုမှု အစီအစဉ်ကို ပြောင်းရန်",
  "daily": "တစ်နေ့လျှင် သင်ခန်းစာတစ်ခု",
  "weekly": "တစ်ပတ်လျှင် သင်ခန်းစာတစ်ခု",
  "trNote": "AI အကူအညီဖြင့် အင်္ဂလိပ်ဘာသာမှ ပြန်ဆိုထားသည်; အင်္ဂလိပ်သင်ခန်းစာ အကျဉ်းချုပ်သည် မူရင်း ဖြစ်သည်။ ကျမ်းစာကိုးကားချက်များ: ယုဒသန် မြန်မာကျမ်းစာ (1835)၊ အများပိုင် (public domain)။"
 },
 "am": {
  "nOfM": "ትምህርት {0} ከ{1}",
  "caughtUp": "ይህ የቅርብ ጊዜው ትምህርት ነው። አዳዲስ አስተዋጽኦዎች ሲጻፉ ይደርሱዎታል።",
  "last": "ይህ የዚህ ተከታታይ የመጨረሻው ትምህርት ነው። የሚቀጥለውን የንባብ ዕቅድዎን እንዲመርጡ የሚጋብዝ መልእክት በቅርቡ ይደርስዎታል።",
  "unsub": "ምዝገባውን ይሰርዙ",
  "open": "የትምህርቱን ገጽ ይክፈቱ",
  "next": "ቀጣይ፦ {0}",
  "change": "የንባብ ዕቅድዎን ይቀይሩ",
  "daily": "በቀን አንድ ትምህርት",
  "weekly": "በሳምንት አንድ ትምህርት",
  "trNote": "ከእንግሊዝኛው በሰው ሠራሽ አስተውሎት (AI) የተተረጎመ ነው፤ ዋናው የእንግሊዝኛው አስተዋጽኦ ነው። የመጽሐፍ ቅዱስ ጥቅሶች፦ የአማርኛ ULB (የተሻሻለ)፣ CC BY-SA 4.0 (በDoor43 ULB ላይ የተመሠረተ)።"
 },
 "ar": {
  "nOfM": "الدرس {0} من {1}",
  "caughtUp": "هذا هو أحدث درس. ستصلك المخططات الجديدة فور كتابتها.",
  "last": "هذا هو الدرس الأخير في هذه السلسلة. ستصلك قريبًا رسالة تدعوك إلى اختيار خطة القراءة التالية.",
  "unsub": "إلغاء الاشتراك",
  "open": "فتح صفحة الدرس",
  "next": "التالي: {0}",
  "change": "تغيير خطة القراءة",
  "daily": "درس واحد كل يوم",
  "weekly": "درس واحد كل أسبوع",
  "trNote": "تُرجم من الإنجليزية بالذكاء الاصطناعي؛ المخطط الإنجليزي هو الأصل."
 },
 "hi": {
  "nOfM": "पाठ {0} / {1}",
  "caughtUp": "यह सबसे नया पाठ है। नई रूपरेखाएँ लिखी जाते ही आपको मिलती रहेंगी।",
  "last": "यह इस शृंखला का अंतिम पाठ है। जल्द ही आपको अगली पठन योजना चुनने का निमंत्रण मिलेगा।",
  "unsub": "सदस्यता रद्द करें",
  "open": "पाठ का पेज खोलें",
  "next": "अगला: {0}",
  "change": "अपनी पठन योजना बदलें",
  "daily": "रोज़ एक पाठ",
  "weekly": "हर हफ़्ते एक पाठ",
  "trNote": "AI द्वारा अंग्रेज़ी से अनुवादित; मूल रूपरेखा अंग्रेज़ी में है। बाइबल उद्धरण: इंडियन रिवाइज्ड वर्जन (IRV) © Bridge Connectivity Solutions, CC BY-SA 4.0।"
 },
 "ta": {
  "nOfM": "பாடம் {0} / {1}",
  "caughtUp": "இதுவே மிகப் புதிய பாடம். புதிய குறிப்புரைகள் எழுதப்பட்டவுடன் உங்களுக்கு வந்து சேரும்.",
  "last": "இது இந்தத் தொடரின் கடைசிப் பாடம். உங்கள் அடுத்த வாசிப்புத் திட்டத்தைத் தேர்ந்தெடுக்க அழைக்கும் செய்தி விரைவில் உங்களுக்கு வரும்.",
  "unsub": "சந்தாவை நிறுத்து",
  "open": "பாடப் பக்கத்தைத் திறவுங்கள்",
  "next": "அடுத்தது: {0}",
  "change": "உங்கள் வாசிப்புத் திட்டத்தை மாற்றுங்கள்",
  "daily": "நாளுக்கு ஒரு பாடம்",
  "weekly": "வாரத்திற்கு ஒரு பாடம்",
  "trNote": "AI மூலம் ஆங்கிலத்திலிருந்து மொழிபெயர்க்கப்பட்டது; மூலக் குறிப்புரை ஆங்கிலத்தில் உள்ளது. வேத மேற்கோள்கள்: இண்டியன் ரிவைஸ்டு வெர்ஸன் (IRV) தமிழ் © 2017, 2019 Bridge Connectivity Solutions, CC BY-SA 4.0."
 },
 "te": {
  "nOfM": "పాఠం {0} / {1}",
  "caughtUp": "ఇదే తాజా పాఠం. కొత్త రూపురేఖలు రాసిన వెంటనే మీకు అందుతాయి.",
  "last": "ఇది ఈ శ్రేణిలోని చివరి పాఠం. మీ తదుపరి పఠన ప్రణాళికను ఎంచుకోమని ఆహ్వానించే సందేశం త్వరలో మీకు అందుతుంది.",
  "unsub": "చందా రద్దు చేయండి",
  "open": "పాఠం పేజీ తెరవండి",
  "next": "తరువాత: {0}",
  "change": "మీ పఠన ప్రణాళికను మార్చండి",
  "daily": "రోజుకు ఒక పాఠం",
  "weekly": "వారానికి ఒక పాఠం",
  "trNote": "AI సహాయంతో ఇంగ్లీషు నుండి అనువదించబడింది; ఇంగ్లీషు రూపురేఖే మూలం. లేఖన ఉల్లేఖనాలు: ఇండియన్ రివైజ్డ్ వెర్షన్ (IRV) - తెలుగు © 2017, 2019 Bridge Connectivity Solutions, CC BY-SA 4.0."
 },
 "zh": {
  "nOfM": "第 {0} 课，共 {1} 课",
  "caughtUp": "这是最新的一课。新的大纲写好后会陆续寄给您。",
  "last": "这是本系列的最后一课。不久您会收到一封邮件，邀请您选择下一个读经计划。",
  "unsub": "退订",
  "open": "打开课程页面",
  "next": "下一课：{0}",
  "change": "更改您的读经计划",
  "daily": "每天一课",
  "weekly": "每周一课",
  "trNote": "由人工智能从英文翻译；英文大纲为原文。"
 },
 "zh-TW": {
  "nOfM": "第 {0} 課，共 {1} 課",
  "caughtUp": "這是最新的一課。新的大綱寫好後會陸續寄給您。",
  "last": "這是本系列的最後一課。不久您會收到一封郵件，邀請您選擇下一個讀經計畫。",
  "unsub": "取消訂閱",
  "open": "開啟課程頁面",
  "next": "下一課：{0}",
  "change": "更改您的讀經計畫",
  "daily": "每天一課",
  "weekly": "每週一課",
  "trNote": "由人工智慧從英文翻譯（繁體中文依台灣用語整理）；英文大綱為原文。"
 },
 "ko": {
  "nOfM": "공과 {0}/{1}",
  "caughtUp": "이것이 가장 최근 공과입니다. 새 개요가 작성되는 대로 보내 드리겠습니다.",
  "last": "이 시리즈의 마지막 공과입니다. 곧 다음 읽기 계획을 고르도록 안내하는 메일을 받으실 것입니다.",
  "unsub": "구독 취소",
  "open": "공과 페이지 열기",
  "next": "다음: {0}",
  "change": "읽기 계획 변경",
  "daily": "하루에 공과 하나",
  "weekly": "일주일에 공과 하나",
  "trNote": "영어 원문을 AI로 번역했습니다. 원본은 영어 개요입니다. 성경 인용은 개역한글판(1961)입니다."
 },
 "vi": {
  "nOfM": "Bài {0} trên {1}",
  "caughtUp": "Đây là bài học mới nhất. Các dàn ý mới sẽ được gửi đến bạn ngay khi được viết xong.",
  "last": "Đây là bài học cuối cùng của loạt bài này. Bạn sẽ sớm nhận được thư mời chọn kế hoạch đọc tiếp theo.",
  "unsub": "Hủy đăng ký",
  "open": "Mở trang bài học",
  "next": "Tiếp theo: {0}",
  "change": "Đổi chương trình đọc của bạn",
  "daily": "Mỗi ngày một bài",
  "weekly": "Mỗi tuần một bài",
  "trNote": "Được dịch từ tiếng Anh bằng AI; dàn ý tiếng Anh là bản gốc."
 }
};
// Portugal readers get the Brazilian Portuguese outlines and email wording (Dick, Dec 18, 2026)
EMAIL_STR_['pt-PT'] = EMAIL_STR_['pt-PT'] || EMAIL_STR_['pt'];

function fmt_(s) { const a = arguments; return String(s).replace(/\{(\d)\}/g, function (m, i) { return a[Number(i) + 1]; }); }

function decodeEntities_(s) {
  return String(s).replace(/&#(\d+);/g, function (m, d) { return String.fromCharCode(Number(d)); })
    .replace(/&#x([0-9a-f]+);/gi, function (m, h) { return String.fromCharCode(parseInt(h, 16)); })
    .replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&');
}

/** The translated lesson for a reader's language, or null (English is then sent). Cached for the run. */
function translatedLesson_(lang, id, cache) {
  const c = normLang_(lang);
  if (!EMAIL_STR_[c]) return null;
  const key = 'tr:' + c + ':' + id;
  if (key in cache) return cache[key];
  cache[key] = null;
  try {
    if (!cache._lessonUrls) {
      cache._lessonUrls = {};
      JSON.parse(UrlFetchApp.fetch(CONFIG.SITE_URL + '/search.json').getContentText()).forEach(function (x) { cache._lessonUrls[x.id] = x.u; });
    }
    const u = cache._lessonUrls[id];
    if (!u) return null;
    const res = UrlFetchApp.fetch(CONFIG.SITE_URL + '/study/data/outlines/' + (c === 'pt-PT' ? 'pt' : c) + '/' + u.replace(/^\/|\/$/g, '').replace(/\//g, '~') + '.html', { muteHttpExceptions: true });
    if (res.getResponseCode() !== 200) return null;
    let html = res.getContentText();
    const hm = /<p class="center">([\s\S]*?)<\/p>/.exec(html);
    const heading = hm ? decodeEntities_(hm[1].replace(/<[^>]+>/g, '')).trim() : '';
    html = html.replace(/<article[^>]*>/g, '<div>').replace(/<\/article>/g, '</div>')
      .replace(/<p class="center">/g, '<p style="text-align:center">').replace(/ class="[^"]*"/g, '');
    const prefix = '/' + c.toLowerCase();
    const pageUrl = CONFIG.SITE_URL + prefix + u;
    const page = UrlFetchApp.fetch(pageUrl, { muteHttpExceptions: true });
    const t = page.getResponseCode() === 200 ? /<title>([^<]*)<\/title>/.exec(page.getContentText()) : null;
    const passage = t ? decodeEntities_(t[1]).replace(/\s+—\s+[^—]*$/, '').trim() : '';
    if (!passage) return null;
    cache[key] = { lang: c, html: html, heading: heading, passage: passage, url: pageUrl, prefix: prefix };
  } catch (e) {
    console.error('Translated lesson ' + c + ' ' + id + ': ' + (e && e.message || e));
  }
  return cache[key];
}

function today_() { return Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'yyyy-MM-dd'); }

/* ------------------------------------------------------------------ */
/* Helpers                                                             */
/* ------------------------------------------------------------------ */

function readRows_(sh) {
  const values = sh.getDataRange().getDisplayValues();
  if (values.length < 2) return [];
  const headers = values[0];
  const rows = [];
  for (let i = 1; i < values.length; i++) {
    if (!values[i][0]) continue;
    const o = { _row: i + 1 };
    headers.forEach(function (h, j) { o[h] = values[i][j]; });
    rows.push(o);
  }
  return rows;
}

function appendRow_(sh, obj) {
  const headers = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  sh.appendRow(headers.map(function (h) { return obj[h] || ''; }));
  obj._row = sh.getLastRow();
}

function writeRow_(sh, obj) {
  const headers = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  sh.getRange(obj._row, 1, 1, headers.length).setNumberFormat('@').setValues([headers.map(function (h) { return obj[h] == null ? '' : String(obj[h]); })]);
}

function cachePutBig_(cache, key, str, ttl) {
  const size = 90000;
  const parts = Math.ceil(str.length / size) || 1;
  const map = {};
  for (let i = 0; i < parts; i++) map[key + '_' + i] = str.substr(i * size, size);
  map[key] = String(parts);
  try { cache.putAll(map, ttl); } catch (e) { /* too big to cache; fine */ }
}

function cacheGetBig_(cache, key) {
  const n = Number(cache.get(key) || 0);
  if (!n) return null;
  const keys = [];
  for (let i = 0; i < n; i++) keys.push(key + '_' + i);
  const got = cache.getAll(keys);
  let s = '';
  for (let i = 0; i < n; i++) { if (got[keys[i]] == null) return null; s += got[keys[i]]; }
  return s;
}

function addDays_(ymd, n) {
  const d = new Date(ymd + 'T12:00:00Z');
  d.setUTCDate(d.getUTCDate() + n);
  return Utilities.formatDate(d, 'UTC', 'yyyy-MM-dd');
}

/** Weekly plans go out on CONFIG.WEEKLY_DAY (Sunday). Dates are 'yyyy-MM-dd'. */
function isWeeklyDay_(ymd) { return new Date(ymd + 'T12:00:00Z').getUTCDay() === CONFIG.WEEKLY_DAY; }
function weeklyDayOnOrBefore_(ymd) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(ymd)) return ymd;
  return addDays_(ymd, -((new Date(ymd + 'T12:00:00Z').getUTCDay() - CONFIG.WEEKLY_DAY + 7) % 7));
}
function weeklyDayAfter_(ymd) { return addDays_(weeklyDayOnOrBefore_(ymd), 7); }

function prettyDate_(ymd) {
  if (!ymd) return '';
  return Utilities.formatDate(new Date(ymd + 'T12:00:00Z'), 'UTC', 'MMMM d, yyyy');
}

function lessonUrl_(id) { return CONFIG.SITE_URL + '/l/' + id + '/'; } // redirects to the lesson's page
function slug_(s) { return String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
function escapeHtml_(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/* Manual test helpers (run from the editor) */
function testWeeklyEmailToMe() {
  const lesson = getIndex_().filter(function (r) { return r.date; }).sort(function (a, b) { return a.date < b.date ? -1 : 1; }).pop();
  const r = renderDoc_(lesson.id);
  MailApp.sendEmail({ to: Session.getEffectiveUser().getEmail(), subject: SUBJECT_PREFIX_ + '[Test] This Sunday: ' + lesson.passage, htmlBody: emailShell_(r.full, 'Test email'), name: CONFIG.SITE_NAME });
}
