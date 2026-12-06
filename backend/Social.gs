/**
 * ReadingHisWord.com — social posting (X and Facebook). Part of the "ReadingHisWord.com backend"
 * Apps Script project; copy kept in the repo at backend/Social.gs. Public domain (CC0).
 *
 * hourly() in Code.gs calls socialHourly_(). Nothing is posted unless the script property
 * SOCIAL_ON is "1". With SOCIAL_DRY = "1" posts are only written to the "Social" sheet, not sent.
 *
 * What it posts (times are Central, CONFIG.TIMEZONE):
 *   - each new lesson, as soon as it appears on the site (readinghisword.com/search.json)
 *   - two KJV verses a day, at 7 a.m. and 7 p.m., linking to the Study Tools (in canonical order)
 *   - Wednesdays at noon: an older lesson from the library
 *   - Fridays at noon: a Study Tools feature
 *
 * Keys live only in Script Properties (Project Settings › Script properties), never in code or the repo:
 *   X:        X_CLIENT_ID and X_CLIENT_SECRET (OAuth 2.0), then run xStartAuth() / xFinishAuth()
 *             once (see the X section); the script keeps X_REFRESH_TOKEN itself.
 *   Facebook: FB_PAGE_ID and FB_PAGE_TOKEN (a non-expiring Page token). To make one, add FB_APP_ID,
 *             FB_APP_SECRET and a short-lived FB_USER_TOKEN (Graph API Explorer, permissions
 *             pages_manage_posts, pages_read_engagement, pages_show_list), then run fbMakePageToken().
 * A platform with missing keys is skipped. Every post and error is logged to the "Social" sheet.
 */

const SOCIAL = {
  VERSE_HOUR: 7,           // morning verse
  VERSE_PM_HOUR: 19,       // evening verse
  VERSES_PER_DAY_FROM: '2026-12-06', // two verses a day from this date (one a day before)
  WEEKLY_HOUR: 12,         // archive lesson (Wed) and feature (Fri)
  ARCHIVE_DOW: 3,          // 1 = Monday … 7 = Sunday
  FEATURE_DOW: 5,
  MAX_TRIES: 3,            // per post and platform
  X_URL: 'https://api.x.com/2/tweets',
  FB_GRAPH: 'https://graph.facebook.com/v23.0/',
};

/* ------------------------------------------------------------------ */
/* Scheduler                                                           */
/* ------------------------------------------------------------------ */

function socialHourly_() {
  const P = PropertiesService.getScriptProperties();
  if (P.getProperty('SOCIAL_ON') !== '1') return;
  const now = new Date();
  const hour = Number(Utilities.formatDate(now, CONFIG.TIMEZONE, 'H'));
  const dow = Number(Utilities.formatDate(now, CONFIG.TIMEZONE, 'u'));
  const today = today_();
  const log = socialSheet_();
  const state = socialState_(log);

  // 1. New lessons. The first run only records the lessons already on the site.
  const lessons = siteLessons_();
  if (lessons.length) {
    if (!state.seeded) {
      appendRow_(log, { time: new Date(), kind: 'seed', key: 'seed', platform: '-', status: 'ok', detail: lessons.length + ' lessons already on the site' });
      lessons.forEach(function (l) { state.seen[l.id] = true; });
      const sh = log;
      const rows = lessons.map(function (l) { return [new Date(), 'seen', 'lesson:' + l.id, '-', 'ok', '', '']; });
      sh.getRange(sh.getLastRow() + 1, 1, rows.length, rows[0].length).setValues(rows);
    } else {
      lessons.filter(function (l) { return !state.seen[l.id]; }).slice(0, 2).forEach(function (l) {
        appendRow_(log, { time: new Date(), kind: 'seen', key: 'lesson:' + l.id, platform: '-', status: 'ok' });
        state.seen[l.id] = true;
        postEverywhere_(log, state, 'lesson', 'lesson:' + l.id, newLessonText_(l), SITE_(l.u));
      });
    }
  }

  // 2. Two verses a day (morning and evening).
  if (hour >= SOCIAL.VERSE_HOUR) {
    const v = verseFor_(today);
    postEverywhere_(log, state, 'verse', 'verse:' + today, verseText_(v), SITE_(studyLink_(v[0])));
  }
  if (hour >= SOCIAL.VERSE_PM_HOUR) {
    const v = verseFor_(today, 1);
    postEverywhere_(log, state, 'verse', 'verse-pm:' + today, verseText_(v), SITE_(studyLink_(v[0])));
  }

  // 3. Weekly: an older lesson, and a Study Tools feature.
  if (dow === SOCIAL.ARCHIVE_DOW && hour >= SOCIAL.WEEKLY_HOUR && lessons.length) {
    const l = archiveLesson_(lessons, state);
    if (l) postEverywhere_(log, state, 'archive', 'archive:' + today, archiveText_(l), SITE_(l.u), 'archived:' + l.id);
  }
  if (dow === SOCIAL.FEATURE_DOW && hour >= SOCIAL.WEEKLY_HOUR) {
    const f = FEATURES_[weekNumber_(today) % FEATURES_.length];
    postEverywhere_(log, state, 'feature', 'feature:' + today, f[0], SITE_(f[1]));
  }
}

/** Post one item to every configured platform that hasn't had it yet. */
function postEverywhere_(log, state, kind, key, text, link, extraKey) {
  const dry = PropertiesService.getScriptProperties().getProperty('SOCIAL_DRY') === '1';
  ['x', 'facebook'].forEach(function (platform) {
    if (!platformReady_(platform)) return;
    const k = key + '|' + platform;
    if (state.ok[k] || (state.tries[k] || 0) >= SOCIAL.MAX_TRIES) return;
    let status = 'ok', detail = '';
    try {
      if (dry) detail = 'DRY RUN';
      else detail = platform === 'x' ? xPost_(text + '\n' + link) : fbPost_(text, link);
    } catch (e) {
      status = 'error'; detail = String(e && e.message || e).slice(0, 400);
    }
    appendRow_(log, { time: new Date(), kind: kind, key: key, platform: platform, status: status, detail: detail, text: (text + '\n' + link).slice(0, 500) });
    if (status === 'ok') { state.ok[k] = true; if (extraKey) appendRow_(log, { time: new Date(), kind: 'mark', key: extraKey, platform: '-', status: 'ok' }); }
    else state.tries[k] = (state.tries[k] || 0) + 1;
  });
}

function platformReady_(platform) {
  const P = PropertiesService.getScriptProperties();
  if (platform === 'x') return !!(P.getProperty('X_CLIENT_ID') && P.getProperty('X_CLIENT_SECRET') && P.getProperty('X_REFRESH_TOKEN'));
  return !!(P.getProperty('FB_PAGE_ID') && P.getProperty('FB_PAGE_TOKEN'));
}

/* ------------------------------------------------------------------ */
/* Log                                                                 */
/* ------------------------------------------------------------------ */

const SOCIAL_HEADERS_ = ['time', 'kind', 'key', 'platform', 'status', 'detail', 'text'];

function socialSheet_() { return ensureSheet_(getSpreadsheet_(), 'Social', SOCIAL_HEADERS_); }

function socialState_(sh) {
  const st = { seeded: false, seen: {}, ok: {}, tries: {}, archived: {} };
  readRows_(sh).forEach(function (r) {
    if (r.kind === 'seed') st.seeded = true;
    else if (r.kind === 'seen') st.seen[String(r.key).replace(/^lesson:/, '')] = true;
    else if (r.kind === 'mark') st.archived[String(r.key).replace(/^archived:/, '')] = true;
    else if (r.platform && r.platform !== '-') {
      const k = r.key + '|' + r.platform;
      if (r.status === 'ok') st.ok[k] = true; else st.tries[k] = (st.tries[k] || 0) + 1;
    }
  });
  return st;
}

/* ------------------------------------------------------------------ */
/* Content                                                             */
/* ------------------------------------------------------------------ */

function SITE_(path) { return CONFIG.SITE_URL + path; }

/** Lessons as the site shows them (id, url, passage, heading, series, date), from the built site. */
function siteLessons_() {
  try {
    const res = UrlFetchApp.fetch(CONFIG.SITE_URL + '/search.json', { muteHttpExceptions: true });
    if (res.getResponseCode() !== 200) return [];
    return JSON.parse(res.getContentText()).filter(function (l) { return l.id && l.u; });
  } catch (e) { return []; }
}

function lessonTitle_(l) { return l.p + (l.h ? ': ' + l.h : ''); }

function newLessonText_(l) {
  return 'New Sunday School lesson: ' + lessonTitle_(l) + '\n\nA verse-by-verse outline from the ' + l.s +
    ' series. Free to read, print and share (public domain).';
}

function archiveText_(l) {
  const when = l.d ? ' (' + prettyDate_(l.d) + ')' : '';
  return 'From the lesson library: ' + lessonTitle_(l) + when + '\n\nA verse-by-verse Sunday School outline from the ' + l.s + ' series. Free and in the public domain.';
}

/** An older lesson not shared before, oldest series first, spread across the library. */
function archiveLesson_(lessons, state) {
  const dated = lessons.filter(function (l) { return l.d && l.d < addDays_(today_(), -60) && !state.archived[l.id]; });
  if (!dated.length) return null;
  const i = (weekNumber_(today_()) * 37) % dated.length;
  return dated[i];
}

/** slot 0 = morning, 1 = evening. One verse a day until VERSES_PER_DAY_FROM, then two, continuing in order. */
function verseFor_(ymd, slot) {
  const dayOf = function (x) { return Math.floor(new Date(x + 'T12:00:00Z').getTime() / 86400000); };
  const day = dayOf(ymd), start = dayOf(SOCIAL.VERSES_PER_DAY_FROM);
  const i = day < start ? day : start + 2 * (day - start) + (slot || 0);
  return VERSES_[i % VERSES_.length];
}

/** Fits X's 280 characters (a link counts as 23): drops the invitation line if the verse is long. */
function verseText_(v) {
  const q = '“' + v[1] + '” — ' + v[0] + ' (KJV)';
  const full = q + '\n\nRead it in context, with the Hebrew or Greek:';
  return full.length + 24 <= 280 ? full : q;
}

function studyLink_(ref) { return '/study/?ref=' + encodeURIComponent(ref).replace(/%20/g, '+').replace(/%3A/g, ':'); }

function weekNumber_(ymd) { return Math.floor(new Date(ymd + 'T12:00:00Z').getTime() / (7 * 86400000)); }

/* ------------------------------------------------------------------ */
/* X (OAuth 2.0 user context; new X apps can't use OAuth 1.0a)         */
/* ------------------------------------------------------------------ */
/*
 * One-time setup:
 *   1. In console.x.com › the app › User authentication settings: permissions "Read and write",
 *      type "Web App, Automated App or Bot", callback URL https://readinghisword.com/x-callback ,
 *      website https://readinghisword.com . Save, and copy the OAuth 2.0 Client ID and Client Secret.
 *   2. Add script properties X_CLIENT_ID and X_CLIENT_SECRET.
 *   3. Run xStartAuth() and open the link it logs while signed in to X as @ReadingHisWord; click
 *      "Authorize app". X sends you to readinghisword.com/x-callback?...&code=… (a "not found" page
 *      is fine). Copy everything after "code=" into a script property X_AUTH_CODE, then run
 *      xFinishAuth() within 30 seconds or so of approving.
 * The script then keeps the tokens fresh by itself (X_REFRESH_TOKEN, rotated on every refresh).
 */

const X_AUTH_URL = 'https://x.com/i/oauth2/authorize';
const X_TOKEN_URL = 'https://api.x.com/2/oauth2/token';
const X_REDIRECT = 'https://readinghisword.com/x-callback';

function xStartAuth() {
  const P = PropertiesService.getScriptProperties();
  const verifier = (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, '');
  const challenge = Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, verifier, Utilities.Charset.US_ASCII)).replace(/=+$/, '');
  const state = Utilities.getUuid().replace(/-/g, '').slice(0, 16);
  P.setProperty('X_PKCE_VERIFIER', verifier);
  const q = {
    response_type: 'code', client_id: P.getProperty('X_CLIENT_ID'), redirect_uri: X_REDIRECT,
    scope: 'tweet.read tweet.write users.read offline.access', state: state,
    code_challenge: challenge, code_challenge_method: 'S256',
  };
  Logger.log('Open this link while signed in to X as @ReadingHisWord:\n' + X_AUTH_URL + '?' +
    Object.keys(q).map(function (k) { return k + '=' + encodeURIComponent(q[k]); }).join('&'));
}

function xFinishAuth() {
  const P = PropertiesService.getScriptProperties();
  let code = String(P.getProperty('X_AUTH_CODE') || '').trim();
  const m = /[?&]code=([^&#\s]+)/.exec(code); if (m) code = m[1];   // a whole pasted URL works too
  const t = xTokenRequest_({ grant_type: 'authorization_code', code: decodeURIComponent(code), redirect_uri: X_REDIRECT,
    code_verifier: P.getProperty('X_PKCE_VERIFIER') });
  P.deleteProperty('X_AUTH_CODE'); P.deleteProperty('X_PKCE_VERIFIER');
  Logger.log('X connected; token good for ' + t.expires_in + ' seconds and renewed automatically.');
}

function xTokenRequest_(form) {
  const P = PropertiesService.getScriptProperties();
  const basic = Utilities.base64Encode(P.getProperty('X_CLIENT_ID') + ':' + P.getProperty('X_CLIENT_SECRET'));
  const res = UrlFetchApp.fetch(X_TOKEN_URL, { method: 'post', payload: form, headers: { Authorization: 'Basic ' + basic }, muteHttpExceptions: true });
  if (res.getResponseCode() !== 200) throw new Error('X token ' + res.getResponseCode() + ': ' + res.getContentText());
  const t = JSON.parse(res.getContentText());
  P.setProperty('X_USER_TOKEN', t.access_token);
  P.setProperty('X_USER_TOKEN_EXPIRES', String(Date.now() + (Number(t.expires_in) - 120) * 1000));
  if (t.refresh_token) P.setProperty('X_REFRESH_TOKEN', t.refresh_token);
  return t;
}

function xAccessToken_() {
  const P = PropertiesService.getScriptProperties();
  if (P.getProperty('X_USER_TOKEN') && Number(P.getProperty('X_USER_TOKEN_EXPIRES') || 0) > Date.now()) return P.getProperty('X_USER_TOKEN');
  const lock = LockService.getScriptLock(); lock.waitLock(30000);
  try {
    if (P.getProperty('X_USER_TOKEN') && Number(P.getProperty('X_USER_TOKEN_EXPIRES') || 0) > Date.now()) return P.getProperty('X_USER_TOKEN');
    return xTokenRequest_({ grant_type: 'refresh_token', refresh_token: P.getProperty('X_REFRESH_TOKEN') }).access_token;
  } finally { lock.releaseLock(); }
}

function xPost_(text) {
  const res = UrlFetchApp.fetch(SOCIAL.X_URL, {
    method: 'post', contentType: 'application/json', payload: JSON.stringify({ text: text }),
    headers: { Authorization: 'Bearer ' + xAccessToken_() }, muteHttpExceptions: true,
  });
  const code = res.getResponseCode(), body = res.getContentText();
  if (code < 200 || code >= 300) throw new Error('X ' + code + ': ' + body);
  const d = JSON.parse(body);
  return 'https://x.com/ReadingHisWord/status/' + (d.data && d.data.id);
}

/* ------------------------------------------------------------------ */
/* Facebook Page                                                       */
/* ------------------------------------------------------------------ */

function fbPost_(message, link) {
  const P = PropertiesService.getScriptProperties();
  const res = UrlFetchApp.fetch(SOCIAL.FB_GRAPH + P.getProperty('FB_PAGE_ID') + '/feed', {
    method: 'post', payload: { message: message, link: link, access_token: P.getProperty('FB_PAGE_TOKEN') }, muteHttpExceptions: true,
  });
  const code = res.getResponseCode(), body = res.getContentText();
  if (code !== 200) throw new Error('Facebook ' + code + ': ' + body);
  return 'facebook post ' + JSON.parse(body).id;
}

/**
 * One-time: turn a short-lived user token into a non-expiring Page token.
 * Needs script properties FB_APP_ID, FB_APP_SECRET, FB_USER_TOKEN; writes FB_PAGE_ID and FB_PAGE_TOKEN
 * for the Page named "Reading His Word", then deletes FB_USER_TOKEN. Run it from the editor.
 */
function fbMakePageToken() {
  const P = PropertiesService.getScriptProperties();
  const q = function (o) { return Object.keys(o).map(function (k) { return k + '=' + encodeURIComponent(o[k]); }).join('&'); };
  const longUser = JSON.parse(UrlFetchApp.fetch(SOCIAL.FB_GRAPH + 'oauth/access_token?' + q({
    grant_type: 'fb_exchange_token', client_id: P.getProperty('FB_APP_ID'), client_secret: P.getProperty('FB_APP_SECRET'),
    fb_exchange_token: P.getProperty('FB_USER_TOKEN'),
  })).getContentText()).access_token;
  const pages = JSON.parse(UrlFetchApp.fetch(SOCIAL.FB_GRAPH + 'me/accounts?' + q({ access_token: longUser, fields: 'id,name,access_token' })).getContentText()).data || [];
  const page = pages.filter(function (p) { return /reading his word/i.test(p.name); })[0];
  if (!page) throw new Error('No Page named Reading His Word on this account. Pages found: ' + pages.map(function (p) { return p.name; }).join(', '));
  P.setProperty('FB_PAGE_ID', page.id);
  P.setProperty('FB_PAGE_TOKEN', page.access_token);
  P.deleteProperty('FB_USER_TOKEN');
  Logger.log('Saved the Page token for ' + page.name + ' (' + page.id + ').');
}

/* ------------------------------------------------------------------ */
/* Manual tools (run from the editor)                                  */
/* ------------------------------------------------------------------ */

/** Shows today's posts in the log without sending anything. */
function socialPreview() {
  const today = today_();
  [0, 1].forEach(function (slot) {
    const v = verseFor_(today, slot);
    Logger.log((slot ? 'EVENING' : 'MORNING') + ' VERSE:\n' + verseText_(v) + '\n' + SITE_(studyLink_(v[0])));
  });
  const lessons = siteLessons_();
  if (lessons.length) {
    const newest = lessons.filter(function (l) { return l.d; }).sort(function (a, b) { return a.d < b.d ? 1 : -1; })[0];
    Logger.log('NEW LESSON (example):\n' + newLessonText_(newest) + '\n' + SITE_(newest.u));
    const a = archiveLesson_(lessons, socialState_(socialSheet_()));
    if (a) Logger.log('ARCHIVE:\n' + archiveText_(a) + '\n' + SITE_(a.u));
  }
  const f = FEATURES_[weekNumber_(today) % FEATURES_.length];
  Logger.log('FEATURE:\n' + f[0] + '\n' + SITE_(f[1]));
  Logger.log('Ready: X ' + platformReady_('x') + ', Facebook ' + platformReady_('facebook') + '; SOCIAL_ON=' +
    PropertiesService.getScriptProperties().getProperty('SOCIAL_ON'));
}

/** Posts one test message to each configured platform right now (and logs it). */
function socialTestPost() {
  const log = socialSheet_();
  postEverywhere_(log, socialState_(log), 'test', 'test:' + new Date().toISOString(),
    'Reading His Word is now on X and Facebook: free Bible study tools and verse-by-verse Sunday School lessons, all in the public domain.', SITE_('/'));
  Logger.log('Done; see the Social sheet.');
}

/* ------------------------------------------------------------------ */
/* Study Tools features (rotate weekly): [text, link path]             */
/* ------------------------------------------------------------------ */

const FEATURES_ = [
  ['Read up to four Bible translations side by side, verse by verse, with the Hebrew or Greek right underneath. Free, no account needed.', '/study/?ref=John+1'],
  ['Tap any Hebrew or Greek word in the interlinear to see its lexicon entries (Strong’s, BDB, Abbott-Smith, LSJ and more) and every place it appears.', '/study/?ref=Genesis+1'],
  ['Classic commentaries beside the text: Matthew Henry, Gill, Clarke, Jamieson-Fausset-Brown, Keil & Delitzsch, Barnes, Scofield, and Rashi on the Old Testament.', '/study/commentators/'],
  ['Hear it: every Hebrew and Greek headword in the word study has a pronunciation button.', '/study/?ref=Psalm+23'],
  ['Prefer another language? The Study Tools speak English, Spanish, French, German, Chinese, Portuguese, Italian, Dutch, Polish, Ukrainian and Vietnamese, each with its own Bibles.', '/study/'],
  ['Install Reading His Word like an app: reading plans, notes and highlights saved on your device, and offline reading. No app store, no account, nothing to pay.', '/study/#/app/install'],
  ['Every Sunday School outline is public domain: copy it, print it, adapt it for your own class. Each lesson has Print, Copy and Download buttons.', '/lessons/'],
  ['Read a whole series by email, one outline a day or a week, starting wherever you like.', '/subscribe/'],
  ['Cross-references for every verse (Treasury of Scripture Knowledge and OpenBible), one tap away in the Study Tools.', '/study/?ref=Romans+8'],
  ['Studying Kings and Chronicles? The Rulers of Israel chart lines up every king of Israel and Judah, from Saul to the Incarnation.', '/resources/rulers-of-israel/'],
];

/* ------------------------------------------------------------------ */
/* Daily verses (KJV, public domain), in canonical order: [reference, text] */
/* ------------------------------------------------------------------ */

const VERSES_ = [
  ["Genesis 1:1", "In the beginning God created the heaven and the earth."],
  ["Genesis 1:27", "So God created man in his own image, in the image of God created he him; male and female created he them."],
  ["Genesis 2:7", "And the Lord God formed man of the dust of the ground, and breathed into his nostrils the breath of life; and man became a living soul."],
  ["Genesis 12:2", "And I will make of thee a great nation, and I will bless thee, and make thy name great; and thou shalt be a blessing:"],
  ["Genesis 15:6", "And he believed in the Lord; and he counted it to him for righteousness."],
  ["Genesis 18:14", "Is any thing too hard for the Lord? At the time appointed I will return unto thee, according to the time of life, and Sarah shall have a son."],
  ["Genesis 50:20", "But as for you, ye thought evil against me; but God meant it unto good, to bring to pass, as it is this day, to save much people alive."],
  ["Exodus 14:14", "The Lord shall fight for you, and ye shall hold your peace."],
  ["Exodus 15:2", "The Lord is my strength and song, and he is become my salvation: he is my God, and I will prepare him an habitation; my father’s God, and I will exalt him."],
  ["Exodus 20:3", "Thou shalt have no other gods before me."],
  ["Exodus 33:14", "And he said, My presence shall go with thee, and I will give thee rest."],
  ["Exodus 34:6", "And the Lord passed by before him, and proclaimed, The Lord, The Lord God, merciful and gracious, longsuffering, and abundant in goodness and truth,"],
  ["Leviticus 19:18", "Thou shalt not avenge, nor bear any grudge against the children of thy people, but thou shalt love thy neighbour as thyself: I am the Lord."],
  ["Numbers 6:24", "The Lord bless thee, and keep thee:"],
  ["Numbers 6:25", "The Lord make his face shine upon thee, and be gracious unto thee:"],
  ["Numbers 6:26", "The Lord lift up his countenance upon thee, and give thee peace."],
  ["Numbers 23:19", "God is not a man, that he should lie; neither the son of man, that he should repent: hath he said, and shall he not do it? or hath he spoken, and shall he not make it good?"],
  ["Deuteronomy 6:4", "Hear, O Israel: The Lord our God is one Lord:"],
  ["Deuteronomy 6:5", "And thou shalt love the Lord thy God with all thine heart, and with all thy soul, and with all thy might."],
  ["Deuteronomy 7:9", "Know therefore that the Lord thy God, he is God, the faithful God, which keepeth covenant and mercy with them that love him and keep his commandments to a thousand generations;"],
  ["Deuteronomy 31:6", "Be strong and of a good courage, fear not, nor be afraid of them: for the Lord thy God, he it is that doth go with thee; he will not fail thee, nor forsake thee."],
  ["Deuteronomy 31:8", "And the Lord, he it is that doth go before thee; he will be with thee, he will not fail thee, neither forsake thee: fear not, neither be dismayed."],
  ["Deuteronomy 33:27", "The eternal God is thy refuge, and underneath are the everlasting arms: and he shall thrust out the enemy from before thee; and shall say, Destroy them."],
  ["Joshua 1:9", "Have not I commanded thee? Be strong and of a good courage; be not afraid, neither be thou dismayed: for the Lord thy God is with thee whithersoever thou goest."],
  ["1 Samuel 2:2", "There is none holy as the Lord: for there is none beside thee: neither is there any rock like our God."],
  ["1 Samuel 15:22", "And Samuel said, Hath the Lord as great delight in burnt offerings and sacrifices, as in obeying the voice of the Lord? Behold, to obey is better than sacrifice, and to hearken than the fat of rams."],
  ["2 Samuel 22:2", "And he said, The Lord is my rock, and my fortress, and my deliverer;"],
  ["2 Samuel 22:31", "As for God, his way is perfect; the word of the Lord is tried: he is a buckler to all them that trust in him."],
  ["1 Chronicles 16:11", "Seek the Lord and his strength, seek his face continually."],
  ["1 Chronicles 16:34", "O give thanks unto the Lord; for he is good; for his mercy endureth for ever."],
  ["Job 1:21", "And said, Naked came I out of my mother’s womb, and naked shall I return thither: the Lord gave, and the Lord hath taken away; blessed be the name of the Lord."],
  ["Job 19:25", "For I know that my redeemer liveth, and that he shall stand at the latter day upon the earth:"],
  ["Job 23:10", "But he knoweth the way that I take: when he hath tried me, I shall come forth as gold."],
  ["Psalm 1:1", "Blessed is the man that walketh not in the counsel of the ungodly, nor standeth in the way of sinners, nor sitteth in the seat of the scornful."],
  ["Psalm 1:6", "For the Lord knoweth the way of the righteous: but the way of the ungodly shall perish."],
  ["Psalm 4:8", "I will both lay me down in peace, and sleep: for thou, Lord, only makest me dwell in safety."],
  ["Psalm 5:3", "My voice shalt thou hear in the morning, O Lord; in the morning will I direct my prayer unto thee, and will look up."],
  ["Psalm 9:10", "And they that know thy name will put their trust in thee: for thou, Lord, hast not forsaken them that seek thee."],
  ["Psalm 16:8", "I have set the Lord always before me: because he is at my right hand, I shall not be moved."],
  ["Psalm 16:11", "Thou wilt shew me the path of life: in thy presence is fulness of joy; at thy right hand there are pleasures for evermore."],
  ["Psalm 18:2", "The Lord is my rock, and my fortress, and my deliverer; my God, my strength, in whom I will trust; my buckler, and the horn of my salvation, and my high tower."],
  ["Psalm 19:1", "To the chief Musician, A Psalm of David. The heavens declare the glory of God; and the firmament sheweth his handywork."],
  ["Psalm 19:14", "Let the words of my mouth, and the meditation of my heart, be acceptable in thy sight, O Lord, my strength, and my redeemer."],
  ["Psalm 23:1", "A Psalm of David. The Lord is my shepherd; I shall not want."],
  ["Psalm 23:4", "Yea, though I walk through the valley of the shadow of death, I will fear no evil: for thou art with me; thy rod and thy staff they comfort me."],
  ["Psalm 25:4", "Shew me thy ways, O Lord; teach me thy paths."],
  ["Psalm 27:1", "A Psalm of David. The Lord is my light and my salvation; whom shall I fear? the Lord is the strength of my life; of whom shall I be afraid?"],
  ["Psalm 27:14", "Wait on the Lord: be of good courage, and he shall strengthen thine heart: wait, I say, on the Lord."],
  ["Psalm 28:7", "The Lord is my strength and my shield; my heart trusted in him, and I am helped: therefore my heart greatly rejoiceth; and with my song will I praise him."],
  ["Psalm 29:11", "The Lord will give strength unto his people; the Lord will bless his people with peace."],
  ["Psalm 30:5", "For his anger endureth but a moment; in his favour is life: weeping may endure for a night, but joy cometh in the morning."],
  ["Psalm 31:24", "Be of good courage, and he shall strengthen your heart, all ye that hope in the Lord."],
  ["Psalm 32:8", "I will instruct thee and teach thee in the way which thou shalt go: I will guide thee with mine eye."],
  ["Psalm 33:12", "Blessed is the nation whose God is the Lord; and the people whom he hath chosen for his own inheritance."],
  ["Psalm 34:8", "O taste and see that the Lord is good: blessed is the man that trusteth in him."],
  ["Psalm 34:18", "The Lord is nigh unto them that are of a broken heart; and saveth such as be of a contrite spirit."],
  ["Psalm 37:4", "Delight thyself also in the Lord; and he shall give thee the desires of thine heart."],
  ["Psalm 37:5", "Commit thy way unto the Lord; trust also in him; and he shall bring it to pass."],
  ["Psalm 40:1", "To the chief Musician, A Psalm of David. I waited patiently for the Lord; and he inclined unto me, and heard my cry."],
  ["Psalm 42:1", "To the chief Musician, Maschil, for the sons of Korah. As the hart panteth after the water brooks, so panteth my soul after thee, O God."],
  ["Psalm 46:1", "To the chief Musician for the sons of Korah, A Song upon Alamoth. God is our refuge and strength, a very present help in trouble."],
  ["Psalm 46:10", "Be still, and know that I am God: I will be exalted among the heathen, I will be exalted in the earth."],
  ["Psalm 51:10", "Create in me a clean heart, O God; and renew a right spirit within me."],
  ["Psalm 55:22", "Cast thy burden upon the Lord, and he shall sustain thee: he shall never suffer the righteous to be moved."],
  ["Psalm 56:3", "What time I am afraid, I will trust in thee."],
  ["Psalm 62:1", "To the chief Musician, to Jeduthun, A Psalm of David. Truly my soul waiteth upon God: from him cometh my salvation."],
  ["Psalm 73:26", "My flesh and my heart faileth: but God is the strength of my heart, and my portion for ever."],
  ["Psalm 84:11", "For the Lord God is a sun and shield: the Lord will give grace and glory: no good thing will he withhold from them that walk uprightly."],
  ["Psalm 86:5", "For thou, Lord, art good, and ready to forgive; and plenteous in mercy unto all them that call upon thee."],
  ["Psalm 90:12", "So teach us to number our days, that we may apply our hearts unto wisdom."],
  ["Psalm 91:1", "He that dwelleth in the secret place of the most High shall abide under the shadow of the Almighty."],
  ["Psalm 91:2", "I will say of the Lord, He is my refuge and my fortress: my God; in him will I trust."],
  ["Psalm 95:6", "O come, let us worship and bow down: let us kneel before the Lord our maker."],
  ["Psalm 100:4", "Enter into his gates with thanksgiving, and into his courts with praise: be thankful unto him, and bless his name."],
  ["Psalm 100:5", "For the Lord is good; his mercy is everlasting; and his truth endureth to all generations."],
  ["Psalm 103:1", "A Psalm of David. Bless the Lord, O my soul: and all that is within me, bless his holy name."],
  ["Psalm 103:12", "As far as the east is from the west, so far hath he removed our transgressions from us."],
  ["Psalm 107:1", "O give thanks unto the Lord, for he is good: for his mercy endureth for ever."],
  ["Psalm 118:24", "This is the day which the Lord hath made; we will rejoice and be glad in it."],
  ["Psalm 119:11", "Thy word have I hid in mine heart, that I might not sin against thee."],
  ["Psalm 119:18", "Open thou mine eyes, that I may behold wondrous things out of thy law."],
  ["Psalm 119:89", "ל LAMED. For ever, O Lord, thy word is settled in heaven."],
  ["Psalm 119:105", "נ NUN. Thy word is a lamp unto my feet, and a light unto my path."],
  ["Psalm 119:130", "The entrance of thy words giveth light; it giveth understanding unto the simple."],
  ["Psalm 121:1", "A Song of degrees. I will lift up mine eyes unto the hills, from whence cometh my help."],
  ["Psalm 121:2", "My help cometh from the Lord, which made heaven and earth."],
  ["Psalm 127:1", "A Song of degrees for Solomon. Except the Lord build the house, they labour in vain that build it: except the Lord keep the city, the watchman waketh but in vain."],
  ["Psalm 133:1", "A Song of degrees of David. Behold, how good and how pleasant it is for brethren to dwell together in unity!"],
  ["Psalm 136:1", "O give thanks unto the Lord; for he is good: for his mercy endureth for ever."],
  ["Psalm 139:14", "I will praise thee; for I am fearfully and wonderfully made: marvellous are thy works; and that my soul knoweth right well."],
  ["Psalm 139:23", "Search me, O God, and know my heart: try me, and know my thoughts:"],
  ["Psalm 145:18", "The Lord is nigh unto all them that call upon him, to all that call upon him in truth."],
  ["Psalm 147:3", "He healeth the broken in heart, and bindeth up their wounds."],
  ["Psalm 150:6", "Let every thing that hath breath praise the Lord. Praise ye the Lord."],
  ["Proverbs 1:7", "The fear of the Lord is the beginning of knowledge: but fools despise wisdom and instruction."],
  ["Proverbs 3:5", "Trust in the Lord with all thine heart; and lean not unto thine own understanding."],
  ["Proverbs 3:6", "In all thy ways acknowledge him, and he shall direct thy paths."],
  ["Proverbs 4:23", "Keep thy heart with all diligence; for out of it are the issues of life."],
  ["Proverbs 9:10", "The fear of the Lord is the beginning of wisdom: and the knowledge of the holy is understanding."],
  ["Proverbs 15:1", "A soft answer turneth away wrath: but grievous words stir up anger."],
  ["Proverbs 16:3", "Commit thy works unto the Lord, and thy thoughts shall be established."],
  ["Proverbs 16:9", "A man’s heart deviseth his way: but the Lord directeth his steps."],
  ["Proverbs 18:10", "The name of the Lord is a strong tower: the righteous runneth into it, and is safe."],
  ["Proverbs 22:6", "Train up a child in the way he should go: and when he is old, he will not depart from it."],
  ["Proverbs 27:17", "Iron sharpeneth iron; so a man sharpeneth the countenance of his friend."],
  ["Proverbs 30:5", "Every word of God is pure: he is a shield unto them that put their trust in him."],
  ["Ecclesiastes 3:1", "To every thing there is a season, and a time to every purpose under the heaven:"],
  ["Ecclesiastes 12:13", "Let us hear the conclusion of the whole matter: Fear God, and keep his commandments: for this is the whole duty of man."],
  ["Isaiah 6:8", "Also I heard the voice of the Lord, saying, Whom shall I send, and who will go for us? Then said I, Here am I; send me."],
  ["Isaiah 12:2", "Behold, God is my salvation; I will trust, and not be afraid: for the Lord Jehovah is my strength and my song; he also is become my salvation."],
  ["Isaiah 26:3", "Thou wilt keep him in perfect peace, whose mind is stayed on thee: because he trusteth in thee."],
  ["Isaiah 30:15", "For thus saith the Lord God, the Holy One of Israel; In returning and rest shall ye be saved; in quietness and in confidence shall be your strength: and ye would not."],
  ["Isaiah 40:8", "The grass withereth, the flower fadeth: but the word of our God shall stand for ever."],
  ["Isaiah 40:29", "He giveth power to the faint; and to them that have no might he increaseth strength."],
  ["Isaiah 40:31", "But they that wait upon the Lord shall renew their strength; they shall mount up with wings as eagles; they shall run, and not be weary; and they shall walk, and not faint."],
  ["Isaiah 41:10", "Fear thou not; for I am with thee: be not dismayed; for I am thy God: I will strengthen thee; yea, I will help thee; yea, I will uphold thee with the right hand of my righteousness."],
  ["Isaiah 45:22", "Look unto me, and be ye saved, all the ends of the earth: for I am God, and there is none else."],
  ["Isaiah 53:5", "But he was wounded for our transgressions, he was bruised for our iniquities: the chastisement of our peace was upon him; and with his stripes we are healed."],
  ["Isaiah 53:6", "All we like sheep have gone astray; we have turned every one to his own way; and the Lord hath laid on him the iniquity of us all."],
  ["Isaiah 55:6", "Seek ye the Lord while he may be found, call ye upon him while he is near:"],
  ["Isaiah 55:8", "For my thoughts are not your thoughts, neither are your ways my ways, saith the Lord."],
  ["Isaiah 55:11", "So shall my word be that goeth forth out of my mouth: it shall not return unto me void, but it shall accomplish that which I please, and it shall prosper in the thing whereto I sent it."],
  ["Isaiah 64:8", "But now, O Lord, thou art our father; we are the clay, and thou our potter; and we all are the work of thy hand."],
  ["Jeremiah 17:7", "Blessed is the man that trusteth in the Lord, and whose hope the Lord is."],
  ["Jeremiah 29:11", "For I know the thoughts that I think toward you, saith the Lord, thoughts of peace, and not of evil, to give you an expected end."],
  ["Jeremiah 29:13", "And ye shall seek me, and find me, when ye shall search for me with all your heart."],
  ["Jeremiah 31:3", "The Lord hath appeared of old unto me, saying, Yea, I have loved thee with an everlasting love: therefore with lovingkindness have I drawn thee."],
  ["Jeremiah 32:17", "Ah Lord God! behold, thou hast made the heaven and the earth by thy great power and stretched out arm, and there is nothing too hard for thee:"],
  ["Jeremiah 33:3", "Call unto me, and I will answer thee, and shew thee great and mighty things, which thou knowest not."],
  ["Lamentations 3:22", "It is of the Lord’s mercies that we are not consumed, because his compassions fail not."],
  ["Lamentations 3:23", "They are new every morning: great is thy faithfulness."],
  ["Lamentations 3:25", "The Lord is good unto them that wait for him, to the soul that seeketh him."],
  ["Ezekiel 36:26", "A new heart also will I give you, and a new spirit will I put within you: and I will take away the stony heart out of your flesh, and I will give you an heart of flesh."],
  ["Daniel 2:20", "Daniel answered and said, Blessed be the name of God for ever and ever: for wisdom and might are his:"],
  ["Hosea 6:6", "For I desired mercy, and not sacrifice; and the knowledge of God more than burnt offerings."],
  ["Joel 2:13", "And rend your heart, and not your garments, and turn unto the Lord your God: for he is gracious and merciful, slow to anger, and of great kindness, and repenteth him of the evil."],
  ["Micah 6:8", "He hath shewed thee, O man, what is good; and what doth the Lord require of thee, but to do justly, and to love mercy, and to walk humbly with thy God?"],
  ["Micah 7:18", "Who is a God like unto thee, that pardoneth iniquity, and passeth by the transgression of the remnant of his heritage? he retaineth not his anger for ever, because he delighteth in mercy."],
  ["Habakkuk 3:18", "Yet I will rejoice in the Lord, I will joy in the God of my salvation."],
  ["Zephaniah 3:17", "The Lord thy God in the midst of thee is mighty; he will save, he will rejoice over thee with joy; he will rest in his love, he will joy over thee with singing."],
  ["Zechariah 4:6", "Then he answered and spake unto me, saying, This is the word of the Lord unto Zerubbabel, saying, Not by might, nor by power, but by my spirit, saith the Lord of hosts."],
  ["Malachi 3:6", "For I am the Lord, I change not; therefore ye sons of Jacob are not consumed."],
  ["Matthew 4:4", "But he answered and said, It is written, Man shall not live by bread alone, but by every word that proceedeth out of the mouth of God."],
  ["Matthew 5:6", "Blessed are they which do hunger and thirst after righteousness: for they shall be filled."],
  ["Matthew 5:8", "Blessed are the pure in heart: for they shall see God."],
  ["Matthew 5:9", "Blessed are the peacemakers: for they shall be called the children of God."],
  ["Matthew 5:14", "Ye are the light of the world. A city that is set on an hill cannot be hid."],
  ["Matthew 5:16", "Let your light so shine before men, that they may see your good works, and glorify your Father which is in heaven."],
  ["Matthew 5:44", "But I say unto you, Love your enemies, bless them that curse you, do good to them that hate you, and pray for them which despitefully use you, and persecute you;"],
  ["Matthew 6:21", "For where your treasure is, there will your heart be also."],
  ["Matthew 6:33", "But seek ye first the kingdom of God, and his righteousness; and all these things shall be added unto you."],
  ["Matthew 6:34", "Take therefore no thought for the morrow: for the morrow shall take thought for the things of itself. Sufficient unto the day is the evil thereof."],
  ["Matthew 7:7", "Ask, and it shall be given you; seek, and ye shall find; knock, and it shall be opened unto you:"],
  ["Matthew 7:12", "Therefore all things whatsoever ye would that men should do to you, do ye even so to them: for this is the law and the prophets."],
  ["Matthew 11:28", "Come unto me, all ye that labour and are heavy laden, and I will give you rest."],
  ["Matthew 11:29", "Take my yoke upon you, and learn of me; for I am meek and lowly in heart: and ye shall find rest unto your souls."],
  ["Matthew 16:24", "Then said Jesus unto his disciples, If any man will come after me, let him deny himself, and take up his cross, and follow me."],
  ["Matthew 19:26", "But Jesus beheld them, and said unto them, With men this is impossible; but with God all things are possible."],
  ["Matthew 22:37", "Jesus said unto him, Thou shalt love the Lord thy God with all thy heart, and with all thy soul, and with all thy mind."],
  ["Matthew 24:35", "Heaven and earth shall pass away, but my words shall not pass away."],
  ["Matthew 28:19", "Go ye therefore, and teach all nations, baptizing them in the name of the Father, and of the Son, and of the Holy Ghost:"],
  ["Matthew 28:20", "Teaching them to observe all things whatsoever I have commanded you: and, lo, I am with you alway, even unto the end of the world. Amen."],
  ["Mark 8:36", "For what shall it profit a man, if he shall gain the whole world, and lose his own soul?"],
  ["Mark 9:23", "Jesus said unto him, If thou canst believe, all things are possible to him that believeth."],
  ["Mark 10:27", "And Jesus looking upon them saith, With men it is impossible, but not with God: for with God all things are possible."],
  ["Mark 10:45", "For even the Son of man came not to be ministered unto, but to minister, and to give his life a ransom for many."],
  ["Mark 11:24", "Therefore I say unto you, What things soever ye desire, when ye pray, believe that ye receive them, and ye shall have them."],
  ["Mark 16:15", "And he said unto them, Go ye into all the world, and preach the gospel to every creature."],
  ["Luke 1:37", "For with God nothing shall be impossible."],
  ["Luke 2:11", "For unto you is born this day in the city of David a Saviour, which is Christ the Lord."],
  ["Luke 6:31", "And as ye would that men should do to you, do ye also to them likewise."],
  ["Luke 9:23", "And he said to them all, If any man will come after me, let him deny himself, and take up his cross daily, and follow me."],
  ["Luke 11:9", "And I say unto you, Ask, and it shall be given you; seek, and ye shall find; knock, and it shall be opened unto you."],
  ["Luke 19:10", "For the Son of man is come to seek and to save that which was lost."],
  ["John 1:1", "In the beginning was the Word, and the Word was with God, and the Word was God."],
  ["John 1:12", "But as many as received him, to them gave he power to become the sons of God, even to them that believe on his name:"],
  ["John 1:14", "And the Word was made flesh, and dwelt among us, (and we beheld his glory, the glory as of the only begotten of the Father,) full of grace and truth."],
  ["John 3:16", "For God so loved the world, that he gave his only begotten Son, that whosoever believeth in him should not perish, but have everlasting life."],
  ["John 3:17", "For God sent not his Son into the world to condemn the world; but that the world through him might be saved."],
  ["John 3:30", "He must increase, but I must decrease."],
  ["John 6:35", "And Jesus said unto them, I am the bread of life: he that cometh to me shall never hunger; and he that believeth on me shall never thirst."],
  ["John 8:12", "Then spake Jesus again unto them, saying, I am the light of the world: he that followeth me shall not walk in darkness, but shall have the light of life."],
  ["John 8:32", "And ye shall know the truth, and the truth shall make you free."],
  ["John 10:10", "The thief cometh not, but for to steal, and to kill, and to destroy: I am come that they might have life, and that they might have it more abundantly."],
  ["John 10:11", "I am the good shepherd: the good shepherd giveth his life for the sheep."],
  ["John 10:27", "My sheep hear my voice, and I know them, and they follow me:"],
  ["John 11:25", "Jesus said unto her, I am the resurrection, and the life: he that believeth in me, though he were dead, yet shall he live:"],
  ["John 13:34", "A new commandment I give unto you, That ye love one another; as I have loved you, that ye also love one another."],
  ["John 14:1", "Let not your heart be troubled: ye believe in God, believe also in me."],
  ["John 14:6", "Jesus saith unto him, I am the way, the truth, and the life: no man cometh unto the Father, but by me."],
  ["John 14:15", "If ye love me, keep my commandments."],
  ["John 14:27", "Peace I leave with you, my peace I give unto you: not as the world giveth, give I unto you. Let not your heart be troubled, neither let it be afraid."],
  ["John 15:5", "I am the vine, ye are the branches: He that abideth in me, and I in him, the same bringeth forth much fruit: for without me ye can do nothing."],
  ["John 15:13", "Greater love hath no man than this, that a man lay down his life for his friends."],
  ["John 16:33", "These things I have spoken unto you, that in me ye might have peace. In the world ye shall have tribulation: but be of good cheer; I have overcome the world."],
  ["John 17:17", "Sanctify them through thy truth: thy word is truth."],
  ["John 20:31", "But these are written, that ye might believe that Jesus is the Christ, the Son of God; and that believing ye might have life through his name."],
  ["Acts 1:8", "But ye shall receive power, after that the Holy Ghost is come upon you: and ye shall be witnesses unto me both in Jerusalem, and in all Judea, and in Samaria, and unto the uttermost part of the earth."],
  ["Acts 2:38", "Then Peter said unto them, Repent, and be baptized every one of you in the name of Jesus Christ for the remission of sins, and ye shall receive the gift of the Holy Ghost."],
  ["Acts 4:12", "Neither is there salvation in any other: for there is none other name under heaven given among men, whereby we must be saved."],
  ["Acts 16:31", "And they said, Believe on the Lord Jesus Christ, and thou shalt be saved, and thy house."],
  ["Acts 17:11", "These were more noble than those in Thessalonica, in that they received the word with all readiness of mind, and searched the scriptures daily, whether those things were so."],
  ["Acts 20:35", "I have shewed you all things, how that so labouring ye ought to support the weak, and to remember the words of the Lord Jesus, how he said, It is more blessed to give than to receive."],
  ["Romans 1:16", "For I am not ashamed of the gospel of Christ: for it is the power of God unto salvation to every one that believeth; to the Jew first, and also to the Greek."],
  ["Romans 3:23", "For all have sinned, and come short of the glory of God;"],
  ["Romans 5:1", "Therefore being justified by faith, we have peace with God through our Lord Jesus Christ:"],
  ["Romans 5:8", "But God commendeth his love toward us, in that, while we were yet sinners, Christ died for us."],
  ["Romans 6:23", "For the wages of sin is death; but the gift of God is eternal life through Jesus Christ our Lord."],
  ["Romans 8:1", "There is therefore now no condemnation to them which are in Christ Jesus, who walk not after the flesh, but after the Spirit."],
  ["Romans 8:28", "And we know that all things work together for good to them that love God, to them who are the called according to his purpose."],
  ["Romans 8:31", "What shall we then say to these things? If God be for us, who can be against us?"],
  ["Romans 8:37", "Nay, in all these things we are more than conquerors through him that loved us."],
  ["Romans 10:9", "That if thou shalt confess with thy mouth the Lord Jesus, and shalt believe in thine heart that God hath raised him from the dead, thou shalt be saved."],
  ["Romans 10:17", "So then faith cometh by hearing, and hearing by the word of God."],
  ["Romans 12:1", "I beseech you therefore, brethren, by the mercies of God, that ye present your bodies a living sacrifice, holy, acceptable unto God, which is your reasonable service."],
  ["Romans 12:2", "And be not conformed to this world: but be ye transformed by the renewing of your mind, that ye may prove what is that good, and acceptable, and perfect, will of God."],
  ["Romans 12:12", "Rejoicing in hope; patient in tribulation; continuing instant in prayer;"],
  ["Romans 12:21", "Be not overcome of evil, but overcome evil with good."],
  ["Romans 15:13", "Now the God of hope fill you with all joy and peace in believing, that ye may abound in hope, through the power of the Holy Ghost."],
  ["1 Corinthians 1:18", "For the preaching of the cross is to them that perish foolishness; but unto us which are saved it is the power of God."],
  ["1 Corinthians 2:9", "But as it is written, Eye hath not seen, nor ear heard, neither have entered into the heart of man, the things which God hath prepared for them that love him."],
  ["1 Corinthians 6:19", "What? know ye not that your body is the temple of the Holy Ghost which is in you, which ye have of God, and ye are not your own?"],
  ["1 Corinthians 10:31", "Whether therefore ye eat, or drink, or whatsoever ye do, do all to the glory of God."],
  ["1 Corinthians 13:4", "Charity suffereth long, and is kind; charity envieth not; charity vaunteth not itself, is not puffed up,"],
  ["1 Corinthians 13:13", "And now abideth faith, hope, charity, these three; but the greatest of these is charity."],
  ["1 Corinthians 15:57", "But thanks be to God, which giveth us the victory through our Lord Jesus Christ."],
  ["1 Corinthians 15:58", "Therefore, my beloved brethren, be ye stedfast, unmoveable, always abounding in the work of the Lord, forasmuch as ye know that your labour is not in vain in the Lord."],
  ["1 Corinthians 16:13", "Watch ye, stand fast in the faith, quit you like men, be strong."],
  ["2 Corinthians 4:16", "For which cause we faint not; but though our outward man perish, yet the inward man is renewed day by day."],
  ["2 Corinthians 4:18", "While we look not at the things which are seen, but at the things which are not seen: for the things which are seen are temporal; but the things which are not seen are eternal."],
  ["2 Corinthians 5:7", "(For we walk by faith, not by sight:)"],
  ["2 Corinthians 5:17", "Therefore if any man be in Christ, he is a new creature: old things are passed away; behold, all things are become new."],
  ["2 Corinthians 5:21", "For he hath made him to be sin for us, who knew no sin; that we might be made the righteousness of God in him."],
  ["2 Corinthians 9:7", "Every man according as he purposeth in his heart, so let him give; not grudgingly, or of necessity: for God loveth a cheerful giver."],
  ["Galatians 5:1", "Stand fast therefore in the liberty wherewith Christ hath made us free, and be not entangled again with the yoke of bondage."],
  ["Galatians 5:22", "But the fruit of the Spirit is love, joy, peace, longsuffering, gentleness, goodness, faith,"],
  ["Galatians 6:2", "Bear ye one another’s burdens, and so fulfil the law of Christ."],
  ["Galatians 6:9", "And let us not be weary in well doing: for in due season we shall reap, if we faint not."],
  ["Ephesians 1:7", "In whom we have redemption through his blood, the forgiveness of sins, according to the riches of his grace;"],
  ["Ephesians 2:8", "For by grace are ye saved through faith; and that not of yourselves: it is the gift of God:"],
  ["Ephesians 2:10", "For we are his workmanship, created in Christ Jesus unto good works, which God hath before ordained that we should walk in them."],
  ["Ephesians 3:20", "Now unto him that is able to do exceeding abundantly above all that we ask or think, according to the power that worketh in us,"],
  ["Ephesians 4:2", "With all lowliness and meekness, with longsuffering, forbearing one another in love;"],
  ["Ephesians 4:32", "And be ye kind one to another, tenderhearted, forgiving one another, even as God for Christ’s sake hath forgiven you."],
  ["Ephesians 5:2", "And walk in love, as Christ also hath loved us, and hath given himself for us an offering and a sacrifice to God for a sweetsmelling savour."],
  ["Ephesians 6:10", "Finally, my brethren, be strong in the Lord, and in the power of his might."],
  ["Ephesians 6:11", "Put on the whole armour of God, that ye may be able to stand against the wiles of the devil."],
  ["Philippians 1:6", "Being confident of this very thing, that he which hath begun a good work in you will perform it until the day of Jesus Christ:"],
  ["Philippians 1:21", "For to me to live is Christ, and to die is gain."],
  ["Philippians 2:3", "Let nothing be done through strife or vainglory; but in lowliness of mind let each esteem other better than themselves."],
  ["Philippians 3:14", "I press toward the mark for the prize of the high calling of God in Christ Jesus."],
  ["Philippians 4:4", "Rejoice in the Lord alway: and again I say, Rejoice."],
  ["Philippians 4:6", "Be careful for nothing; but in every thing by prayer and supplication with thanksgiving let your requests be made known unto God."],
  ["Philippians 4:7", "And the peace of God, which passeth all understanding, shall keep your hearts and minds through Christ Jesus."],
  ["Philippians 4:13", "I can do all things through Christ which strengtheneth me."],
  ["Philippians 4:19", "But my God shall supply all your need according to his riches in glory by Christ Jesus."],
  ["Colossians 1:17", "And he is before all things, and by him all things consist."],
  ["Colossians 2:6", "As ye have therefore received Christ Jesus the Lord, so walk ye in him:"],
  ["Colossians 3:2", "Set your affection on things above, not on things on the earth."],
  ["Colossians 3:15", "And let the peace of God rule in your hearts, to the which also ye are called in one body; and be ye thankful."],
  ["Colossians 3:17", "And whatsoever ye do in word or deed, do all in the name of the Lord Jesus, giving thanks to God and the Father by him."],
  ["Colossians 3:23", "And whatsoever ye do, do it heartily, as to the Lord, and not unto men;"],
  ["Colossians 4:2", "Continue in prayer, and watch in the same with thanksgiving;"],
  ["1 Thessalonians 5:11", "Wherefore comfort yourselves together, and edify one another, even as also ye do."],
  ["1 Thessalonians 5:16", "Rejoice evermore."],
  ["1 Thessalonians 5:17", "Pray without ceasing."],
  ["1 Thessalonians 5:18", "In every thing give thanks: for this is the will of God in Christ Jesus concerning you."],
  ["2 Thessalonians 3:3", "But the Lord is faithful, who shall stablish you, and keep you from evil."],
  ["1 Timothy 1:15", "This is a faithful saying, and worthy of all acceptation, that Christ Jesus came into the world to save sinners; of whom I am chief."],
  ["1 Timothy 4:12", "Let no man despise thy youth; but be thou an example of the believers, in word, in conversation, in charity, in spirit, in faith, in purity."],
  ["1 Timothy 6:6", "But godliness with contentment is great gain."],
  ["2 Timothy 1:7", "For God hath not given us the spirit of fear; but of power, and of love, and of a sound mind."],
  ["2 Timothy 2:15", "Study to shew thyself approved unto God, a workman that needeth not to be ashamed, rightly dividing the word of truth."],
  ["2 Timothy 3:16", "All scripture is given by inspiration of God, and is profitable for doctrine, for reproof, for correction, for instruction in righteousness:"],
  ["2 Timothy 4:7", "I have fought a good fight, I have finished my course, I have kept the faith:"],
  ["Titus 2:11", "For the grace of God that bringeth salvation hath appeared to all men,"],
  ["Titus 3:5", "Not by works of righteousness which we have done, but according to his mercy he saved us, by the washing of regeneration, and renewing of the Holy Ghost;"],
  ["Hebrews 4:16", "Let us therefore come boldly unto the throne of grace, that we may obtain mercy, and find grace to help in time of need."],
  ["Hebrews 10:23", "Let us hold fast the profession of our faith without wavering; (for he is faithful that promised;)"],
  ["Hebrews 11:1", "Now faith is the substance of things hoped for, the evidence of things not seen."],
  ["Hebrews 11:6", "But without faith it is impossible to please him: for he that cometh to God must believe that he is, and that he is a rewarder of them that diligently seek him."],
  ["Hebrews 12:2", "Looking unto Jesus the author and finisher of our faith; who for the joy that was set before him endured the cross, despising the shame, and is set down at the right hand of the throne of God."],
  ["Hebrews 13:5", "Let your conversation be without covetousness; and be content with such things as ye have: for he hath said, I will never leave thee, nor forsake thee."],
  ["Hebrews 13:8", "Jesus Christ the same yesterday, and to day, and for ever."],
  ["James 1:2", "My brethren, count it all joy when ye fall into divers temptations;"],
  ["James 1:5", "If any of you lack wisdom, let him ask of God, that giveth to all men liberally, and upbraideth not; and it shall be given him."],
  ["James 1:17", "Every good gift and every perfect gift is from above, and cometh down from the Father of lights, with whom is no variableness, neither shadow of turning."],
  ["James 1:22", "But be ye doers of the word, and not hearers only, deceiving your own selves."],
  ["James 4:7", "Submit yourselves therefore to God. Resist the devil, and he will flee from you."],
  ["James 4:8", "Draw nigh to God, and he will draw nigh to you. Cleanse your hands, ye sinners; and purify your hearts, ye double minded."],
  ["James 5:16", "Confess your faults one to another, and pray one for another, that ye may be healed. The effectual fervent prayer of a righteous man availeth much."],
  ["1 Peter 1:3", "Blessed be the God and Father of our Lord Jesus Christ, which according to his abundant mercy hath begotten us again unto a lively hope by the resurrection of Jesus Christ from the dead,"],
  ["1 Peter 2:9", "But ye are a chosen generation, a royal priesthood, an holy nation, a peculiar people; that ye should shew forth the praises of him who hath called you out of darkness into his marvellous light:"],
  ["1 Peter 3:15", "But sanctify the Lord God in your hearts: and be ready always to give an answer to every man that asketh you a reason of the hope that is in you with meekness and fear:"],
  ["1 Peter 5:7", "Casting all your care upon him; for he careth for you."],
  ["1 Peter 5:10", "But the God of all grace, who hath called us unto his eternal glory by Christ Jesus, after that ye have suffered a while, make you perfect, stablish, strengthen, settle you."],
  ["2 Peter 1:3", "According as his divine power hath given unto us all things that pertain unto life and godliness, through the knowledge of him that hath called us to glory and virtue:"],
  ["2 Peter 3:9", "The Lord is not slack concerning his promise, as some men count slackness; but is longsuffering to us-ward, not willing that any should perish, but that all should come to repentance."],
  ["2 Peter 3:18", "But grow in grace, and in the knowledge of our Lord and Saviour Jesus Christ. To him be glory both now and for ever. Amen."],
  ["1 John 1:7", "But if we walk in the light, as he is in the light, we have fellowship one with another, and the blood of Jesus Christ his Son cleanseth us from all sin."],
  ["1 John 1:9", "If we confess our sins, he is faithful and just to forgive us our sins, and to cleanse us from all unrighteousness."],
  ["1 John 3:1", "Behold, what manner of love the Father hath bestowed upon us, that we should be called the sons of God: therefore the world knoweth us not, because it knew him not."],
  ["1 John 3:18", "My little children, let us not love in word, neither in tongue; but in deed and in truth."],
  ["1 John 4:7", "Beloved, let us love one another: for love is of God; and every one that loveth is born of God, and knoweth God."],
  ["1 John 4:8", "He that loveth not knoweth not God; for God is love."],
  ["1 John 4:18", "There is no fear in love; but perfect love casteth out fear: because fear hath torment. He that feareth is not made perfect in love."],
  ["1 John 4:19", "We love him, because he first loved us."],
  ["1 John 5:14", "And this is the confidence that we have in him, that, if we ask any thing according to his will, he heareth us:"],
  ["3 John 4", "I have no greater joy than to hear that my children walk in truth."],
  ["Jude 24", "Now unto him that is able to keep you from falling, and to present you faultless before the presence of his glory with exceeding joy,"],
  ["Revelation 1:8", "I am Alpha and Omega, the beginning and the ending, saith the Lord, which is, and which was, and which is to come, the Almighty."],
  ["Revelation 3:20", "Behold, I stand at the door, and knock: if any man hear my voice, and open the door, I will come in to him, and will sup with him, and he with me."],
  ["Revelation 4:11", "Thou art worthy, O Lord, to receive glory and honour and power: for thou hast created all things, and for thy pleasure they are and were created."],
  ["Revelation 21:4", "And God shall wipe away all tears from their eyes; and there shall be no more death, neither sorrow, nor crying, neither shall there be any more pain: for the former things are passed away."],
  ["Revelation 22:13", "I am Alpha and Omega, the beginning and the end, the first and the last."],
  ["Revelation 22:20", "He which testifieth these things saith, Surely I come quickly. Amen. Even so, come, Lord Jesus."],
];
