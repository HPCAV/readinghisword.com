/* phon.js: the interlinear's transliteration in the reader's own script (Dick, Dec 20, 2026; the last nine languages Dec 25).
   Input: the `tr` of a word (Hebrew: a capital letter starts the stressed syllable, ' = aleph/ayin;
   Greek: ē ō long vowels, h = rough breathing, capitals only begin sentences or names).
   Output: a pronunciation guide in the reader's script or spelling. English keeps `tr` as it is.
   RHWPhon.conv(tr, heb, lang) → string; RHWPhon.rtl(lang) → true for right-to-left output. */
(function (root) {
  "use strict";
  var CONS = ["sh", "ch", "kh", "tz", "ts", "th", "ph", "ps", "ng", "gg", "b", "c", "d", "f", "g", "h", "j", "k", "l", "m", "n", "p", "q", "r", "s", "t", "v", "w", "x", "y", "z"];
  var VOW = ["ai", "ei", "oi", "ou", "au", "eu", "ui", "a", "e", "i", "o", "u", "ē", "ō"];

  // Split a transliteration into [{k:"c"|"v"|"x", t, st}] (x = a break: ' or ᾽ or -; st = stressed vowel).
  function tokens(tr, heb) {
    var low = tr.toLowerCase(), out = [], i = 0, stressNext = false;
    var lastCap = -1; if (heb) for (var q = 0; q < tr.length; q++) if (/[A-ZĒŌ]/.test(tr.charAt(q))) lastCap = q;
    while (i < low.length) {
      var ch = tr.charAt(i);
      if (heb && i === lastCap) stressNext = true;
      var hit = null, list = CONS.concat(VOW);
      // Greek: "ng"/"gg" only as written; otherwise longest match first
      for (var n = 0; n < list.length; n++) if (low.substr(i, list[n].length) === list[n]) { hit = list[n]; break; }
      if (hit) {
        // ai, ei, oi ... before another vowel split (e.g. "ui-on"): keep simple, digraph wins
        var isV = VOW.indexOf(hit) >= 0;
        out.push({ k: isV ? "v" : "c", t: hit, st: isV && stressNext });
        if (isV) stressNext = false;
        i += hit.length;
      } else {
        if (ch === "'" || ch === "\u1fbd" || ch === "-" || ch === "\u2019") out.push({ k: "x", t: ch === "-" ? "-" : "'" });
        i++;
      }
    }
    // a glottal mark at the very start or end of a word isn't pronounced
    while (out.length && out[0].k === "x" && out[0].t === "'") out.shift();
    while (out.length && out[out.length - 1].k === "x" && out[out.length - 1].t === "'") out.pop();
    return out;
  }
  // Token fixes for the nine languages of Dec 25, 2026 (and, for one word, Russian).
  var NINE = /^(ha|ln|uz|kk|ky|tg|tk|bn|my)$/;
  function prep(tk, heb, lang) {
    var out = [];
    tk.forEach(function (t, n) {
      var pv = out[out.length - 1], nx = tk[n + 1];
      if (NINE.test(lang)) {
        if (!heb && t.t === "h" && pv && pv.t === "r") return;                                         // Greek rh is r
        if (!heb && t.t === "g" && nx && /^(k|ch|kh|x)$/.test(nx.t)) { out.push({ k: "c", t: "ŋ" }); return; }   // gamma before a k sound is ng
        if (heb && t.t === "h" && !nx && vow(pv) && n > 1) return;                                      // the he that only marks a last vowel (torah) is silent
        if (t.k === "x" && t.t === "'" && nx && nx.t === "-") return;
        if (!heb && t.t === "u") t = { k: "v", t: "u", up: true };                                      // upsilon: ü where the alphabet has it
        if (!heb && t.t === "ui") { out.push({ k: "v", t: "u", up: true }, { k: "v", t: "i", dip: true }); return; }
      }
      // h-u-y in one breath spells an obscenity to Russian readers and their neighbours
      if (/^(ru|uk|uz|kk|ky|tg|tk)$/.test(lang) && heb && pv && pv.t === "u" && out.length > 1 && /^(h|ch|kh)$/.test(out[out.length - 2].t) && t.t === "y") out.push({ k: "x", t: "-" });
      if (/^(ru|uk|uz|kk|ky|tg|tk)$/.test(lang) && heb && t.t === "ui" && pv && /^(h|ch|kh)$/.test(pv.t)) { out.push({ k: "v", t: "u" }, { k: "x", t: "-" }, { k: "v", t: "i", st: t.st }); return; }
      out.push(t);
    });
    return out;
  }
  function vow(t) { return t && t.k === "v"; }
  function con(t) { return t && t.k === "c"; }

  /* ---------- Latin spellings for languages written in Latin letters ---------- */
  var LAT = {
    es: { sh: "sh", ch: "j", kh: "j", h: "j", y: "y", ts: "ts", tz: "ts", ē: "e", ō: "o", acc: true },
    pt: { sh: "x", ch: "kh", kh: "kh", y: "i", ē: "e", ō: "o", acc: true },
    fr: { sh: "ch", ch: "kh", kh: "kh", u: "ou", ou: "ou", ē: "è", ō: "ô", y: "y", e: "é", acc: false },
    it: { sh: "sh", ch: "kh", kh: "kh", y: "i", ē: "e", ō: "o", acc: true },
    de: { sh: "sch", ch: "ch", kh: "ch", y: "j", z: "s", ts: "z", tz: "z", v: "w", ē: "e", ō: "o", acc: false },
    nl: { sh: "sj", ch: "ch", kh: "ch", y: "j", u: "oe", ou: "oe", ē: "ee", ō: "oo", acc: false },
    pl: { sh: "sz", ch: "ch", kh: "ch", y: "j", ts: "c", tz: "c", v: "w", ē: "e", ō: "o", acc: false },
    ht: { sh: "ch", ch: "kh", kh: "kh", u: "ou", ou: "ou", ē: "è", ō: "ò", e: "e", acc: false },
    sw: { ch: "kh", kh: "kh", ē: "e", ō: "o", acc: false },
    yo: { sh: "ṣ", ch: "h", kh: "h", ē: "ẹ", ō: "ọ", acc: false },
    tl: { sh: "sy", ch: "kh", kh: "kh", ē: "e", ō: "o", acc: false },
    vi: { sh: "s", ch: "kh", kh: "kh", ē: "ê", ō: "ô", acc: false },
    // Dec 25, 2026 (Dick): the nine languages that still showed the English spelling
    // Hausa: c is English ch there, so chet and chi are h; ts is a Hausa letter
    ha: { gk: { ch: "k", kh: "k" }, sh_: "’", ch: "h", kh: "h", ph: "f", th: "t", q: "k", c: "k", x: "ks", tz: "ts", gg: "ng", ē: "e", ō: "o", ou: "u", acc: false },
    ln: { gk: { ch: "k", kh: "k" }, sh_: "’", ch: "h", kh: "h", ph: "f", th: "t", q: "k", c: "k", x: "ks", tz: "ts", j: "dz", gg: "ng", ē: "e", ō: "o", ou: "u", acc: false },
    // Uzbek: x is the sound of chet; oʻ is a close o, o an open one (omega); s and h side by side are kept apart from sh
    uz: { sh_: "ʼ", ch: "x", kh: "x", ph: "f", th: "t", w: "v", c: "k", x: "ks", tz: "ts", gg: "ng", o: "oʻ", ē: "e", ō: "o", ou: "u", ai: "ay", ei: "ey", oi: "oʻy", ui: "uy", au: "av", eu: "ev", q: "q", br: "ʼ", acc: false },
    // Turkmen: ý for y, w for v, ş for sh; h is the sound of chet as well
    tk: { sh: "ş", ch: "h", kh: "h", ph: "f", th: "t", v: "w", q: "k", c: "k", x: "ks", tz: "ts", gg: "ng", y: "ý", ē: "e", ō: "o", ou: "u", ai: "aý", ei: "eý", oi: "oý", ui: "uý", au: "aw", eu: "ew", br: "", up: "ü", acc: false }
  };
  LAT["pt-PT"] = LAT.pt;
  var ACUTE = { a: "á", e: "é", i: "í", o: "ó", u: "ú" };
  // a break between two like vowels (ha'aretz)
  function same(tk, n) { var a = tk[n - 1], b = tk[n + 1]; return vow(a) && vow(b) && a.t.charAt(a.t.length - 1) === b.t.charAt(0); }
  function latin(tk, L, heb) {
    var s = "";
    tk.forEach(function (t, n) {
      if (t.k === "x") { if (t.t === "-") s += "-"; else s += L.br === "" ? (same(tk, n) ? "-" : "") : L.br || "’"; return; }
      var x = t.up && L.up ? L.up : !heb && L.gk && L.gk[t.t] || (L[t.t] != null ? L[t.t] : t.t === "ŋ" ? "n" : t.t);
      if (t.dip) x = L.up ? L.y : "i";
      if (L.sh_ && x.charAt(0) === "h" && /s$/.test(s)) s += L.sh_;                      // s + h kept apart from sh
      if (t.k === "v" && t.st && L.acc) x = (ACUTE[x.charAt(0)] || x.charAt(0)) + x.slice(1);
      s += x;
    });
    return s;
  }

  /* ---------- Cyrillic ---------- */
  function cyr(tk, uk) {
    var C = { sh: "ш", ch: "х", kh: "х", tz: "ц", ts: "ц", th: "т", ph: "ф", ps: "пс", ng: "нг", gg: "нг", b: "б", c: "к", d: "д", f: "ф",
      g: uk ? "ґ" : "г", h: uk ? "г" : "х", j: "дж", k: "к", l: "л", m: "м", n: "н", p: "п", q: "к", r: "р", s: "с", t: "т", v: "в", w: "в", x: "кс", y: "й", z: "з" };
    var V = { a: "а", e: "е", i: uk ? "і" : "и", o: "о", u: "у", ē: "е", ō: "о", ai: "ай", ei: "ей", oi: "ой", ou: "у", au: "ав", eu: "ев", ui: uk ? "уї" : "уи" };
    var s = "";
    tk.forEach(function (t, n) {
      if (t.k === "x") { if (t.t === "-") s += "-"; return; }
      var x;
      if (t.k === "c") {
        // y + vowel → я/е/ю/йо
        if (t.t === "y" && vow(tk[n + 1])) { t.yy = 1; return; }
        x = C[t.t];
      } else {
        x = V[t.t];
        if (n && tk[n - 1].yy) x = { a: "я", e: uk ? "є" : "е", i: uk ? "ї" : "и", o: "йо", u: "ю" }[t.t.charAt(0)] + V[t.t].slice(1);
        else if (!uk && x.charAt(0) === "е" && !con(tk[n - 1])) x = "э" + x.slice(1);   // Russian: э where no consonant stands before it (элохим)
        if (t.st) x = x.indexOf("йо") === 0 ? "йо\u0301" + x.slice(2) : x.charAt(0) + "\u0301" + x.slice(1);
      }
      s += x;
    });
    return s;
  }
  // Greek words that would look obscene to a Russian or Ukrainian reader (huios, son; ischuei; ebalen)
  function clean(s) { return s.replace(/ху(?=[йеиоюяэі])/g, "хю").replace(/^еб/, "е\u0301б"); }

  /* ---------- Cyrillic of Kazakh, Kyrgyz and Tajik (Dec 25, 2026) ---------- */
  var CAS = {
    kk: { h: "һ", q: "қ", ng: "ңг", gg: "ңг", "ŋ": "ң", w: "в", up: "ү", au: "ау", eu: "еу", yo: "йо", br: "" },
    ky: { h: "х", q: "к", ng: "ңг", gg: "ңг", "ŋ": "ң", up: "ү", w: "в", j: "ж", au: "ау", eu: "еу", yo: "йо", br: "" },
    tg: { tz: "тс", ts: "тс", "ŋ": "н", h: "ҳ", q: "қ", ng: "нг", gg: "нг", w: "в", j: "ҷ", au: "ав", eu: "ев", yo: "ё", br: "ъ" }
  };
  function cas(tk, lang) {
    var L = CAS[lang];
    var C = { sh: "ш", ch: "х", kh: "х", tz: "ц", ts: "ц", th: "т", ph: "ф", ps: "пс", b: "б", c: "к", d: "д", f: "ф", g: "г", j: "ж", k: "к", l: "л", m: "м", n: "н", p: "п", r: "р", s: "с", t: "т", v: "в", x: "кс", y: "й", z: "з" };
    var V = { a: "а", e: "е", i: "и", o: "о", u: "у", ē: "е", ō: "о", ai: "ай", ei: "ей", oi: "ой", ou: "у", ui: "уй" };
    var s = "";
    tk.forEach(function (t, n) {
      var x, pv = tk[n - 1];
      if (t.k === "x") { s += t.t === "-" ? "-" : L.br || (same(tk, n) ? "-" : ""); return; }
      if (t.k === "c") {
        if (t.t === "y" && vow(tk[n + 1])) { t.yy = 1; return; }
        s += L[t.t] || C[t.t]; return;
      }
      x = t.up && L.up ? L.up : L[t.t] || V[t.t];
      if (t.dip) { s += L.up ? "й" : "и"; return; }
      if (pv && pv.yy) {                                    // y + vowel: я, ю, йо/ё, йи; е or йе
        var ini = x.charAt(0), afterC = con(tk[n - 2]);
        x = ({ "а": "я", "у": "ю", "о": L.yo, "и": "йи", "е": afterC ? "йе" : "е" }[ini] || ini) + x.slice(1);
        if (t.st) x = x.replace(/[яюоёие]/, "$&\u0301");
      } else {
        if (x.charAt(0) === "е" && !con(pv) && !/й$/.test(s)) x = "э" + x.slice(1);   // e with no consonant before it
        if (t.st) x = lang === "tg" && t.t === "i" && n === tk.length - 1 ? "ӣ" : x.charAt(0) + "\u0301" + x.slice(1);
      }
      s += x;
    });
    return lang === "tg" ? s : s.replace(/(^|-)а(\u0301?)м(?=-|$)/g, "$1аа$2м");   // 'am, people: the bare word is coarse in Kazakh and Kyrgyz
  }

  /* ---------- Bengali (Dec 25, 2026): a is always written out, so a bare last consonant has no vowel ---------- */
  var BN = {
    C: { sh: "শ", ch: "খ", kh: "খ", tz: "ৎস", ts: "ৎস", th: "থ", ph: "ফ", ps: "প্স", ng: "ঙ্গ", gg: "ঙ্গ", b: "ব", c: "ক", d: "দ", f: "ফ", g: "গ", h: "হ", j: "জ", k: "ক", l: "ল", m: "ম", n: "ন", p: "প", q: "ক", r: "র", s: "স", t: "ত", v: "ভ", x: "ক্স", z: "জ" },
    I: { a: "আ", e: "এ", i: "ই", o: "ও", u: "উ", ē: "এ", ō: "ও", ai: "আই", ei: "এই", oi: "ওই", ou: "উ", au: "আউ", eu: "এউ", ui: "উই" },
    M: { a: "া", e: "ে", i: "ি", o: "ো", u: "ু", ē: "ে", ō: "ো", ai: "াই", ei: "েই", oi: "োই", ou: "ু", au: "াউ", eu: "েউ", ui: "ুই" }
  };
  // Joined letters a reader knows; any other pair keeps a visible hasanta (ZWNJ), as do ব and ম as second letters, which would fall silent
  var BNJ = /^(র.|[^র]্?র|স্?[তকপথখফলন]|ন্?[তদথন]|ম্?[পবভমফ]|ক্?[তকল]|প্?[তপল]|ল্?[লকপদ]|ব্?[দবলজ]|দ্?দ|ত্?ত|ফ্?ল|গ্?[লগ]|শ্?[লন]|জ্?জ|ঙ্?[কখগ])$/;
  function bn(tk) {
    var s = "", pc = "", joined = false;
    tk.forEach(function (t, n) {
      var nx = tk[n + 1], pv = tk[n - 1];
      if (t.k === "x") { pc = ""; if (t.t === "-") s += "-"; return; }
      if (t.k === "c") {
        if (t.t === "y" || t.t === "w") {
          if (vow(nx)) { s += (t.t === "w" ? "ও" : vow(pv) && !(pv.t === "o" && !con(tk[n - 2])) ? "" : "ই") + "য়"; pc = "য়"; joined = false; }
          else { s += t.t === "w" ? "উ" : vow(pv) && !nx ? "য়" : "ই"; pc = ""; }
          return;
        }
        var c = t.t === "ŋ" ? "ঙ" : BN.C[t.t];
        joined = !!pc;
        if (t.t === "t" && !vow(nx) && !(con(nx) && /^[rt]$/.test(nx.t))) { if (pc && pc !== "ৎ") s += "্" + (/^[কপসনর]$/.test(pc) ? "" : "\u200c") + "ত", pc = "ত"; else s += "ৎ", pc = "ৎ", joined = false; if (nx && con(nx) && pc === "ত") return; return; }
        if (pc && pc !== "ৎ" && c.charAt(0) !== "ৎ") s += "্" + (BNJ.test(pc.slice(-1) + c.charAt(0)) ? "" : "\u200c");
        s += c; pc = c;
        if (c.length > 1) joined = true;
      } else { s += pc && pc !== "ৎ" ? BN.M[t.t] : BN.I[t.t]; pc = ""; joined = false; }
    });
    return s + (pc && pc !== "ৎ" && joined && !/^য়$/.test(pc) ? "্" : "");
  }

  /* ---------- Burmese (Dec 25, 2026): onset + vowel; a consonant that closes a syllable takes the asat; one before any vowel stays bare ---------- */
  var MY = {
    C: { sh: "ရှ", ch: "ခ", kh: "ခ", tz: "ဆ", ts: "ဆ", th: "သ", ph: "ဖ", b: "ဘ", c: "က", d: "ဒ", f: "ဖ", g: "ဂ", h: "ဟ", j: "ဂျ", k: "က", l: "လ", m: "မ", n: "န", p: "ပ", q: "က", r: "ရ", s: "စ", t: "တ", v: "ဗ", w: "ဝ", y: "ယ", z: "ဇ" },
    O: { a: "ာ", e: "ေ", i: "ီ", o: "ို", u: "ူ", ē: "ေ", ō: "ော", ai: "ာအီ", ei: "ေ", oi: "ိုအီ", ou: "ူ", au: "ာအူ", eu: "ေအူ", ui: "ူအီ" }   // open syllable
  };
  // A closed syllable: the vowel spelling depends on the consonant, because Burmese reads -က်, -င်, -စ် and ို + consonant in ways of its own
  // (ခရစ်, ပို့စ်, ဘလော့ဂ် are the models).
  function rime(v, c) {
    var np = /^[nmtp]$/.test(c), D = { ai: ["a", "အိ"], oi: ["o", "အိ"], ui: ["u", "အိ"], au: ["a", "အု"], eu: ["e", "အု"] }[v];
    if (D) return MY.O[D[0]] + D[1] + MY.C[c === "ŋ" ? "n" : c] + "်";
    if (c === "ŋ") return v === "i" ? "င်" : rime(v, "n");
    var fin = MY.C[c] + "်";
    if (v === "a") return (np ? "" : "ာ") + fin;
    if (v === "ei" && np) return "ိ" + fin;                                  // Burmese reads ိန် as "ein"
    if (v === "e" || v === "ē" || v === "ei") return "ဲ" + fin;
    if (v === "i") return (c === "s" ? "" : np ? "ိ" : "ီ") + fin;
    if (v === "o") return (np ? "ု" : "ို့") + fin;
    if (v === "ō") return "ော့" + fin;
    return (np ? "ွ" : "ူ") + fin;
  }
  function my(tk) {
    // two-sound letters first
    var q = [], s = "";
    tk.forEach(function (t) {
      var two = { x: ["k", "s"], ps: ["p", "s"], ng: ["ŋ", "g"], gg: ["ŋ", "g"] }[t.t];
      if (t.k === "c" && two) two.forEach(function (c) { q.push({ k: "c", t: c }); }); else q.push(t);
    });
    function base(t) { return t.t === "ŋ" ? "င" : MY.C[t.t]; }
    for (var n = 0; n < q.length; n++) {
      var t = q[n], nx = q[n + 1];
      if (t.k === "x") { if (t.t === "-") s += "-"; continue; }
      if (t.k === "c" && !vow(nx)) {
        if (vow(q[n - 1]) || (!nx && s)) { if (t.t === "h") continue; s += t.t === "y" ? "အိ" : t.t === "w" ? "အု" : base(t) + "်"; }   // closes the syllable
        else s += base(t);                                                                                                   // spoken with a short, weak vowel
        continue;
      }
      var on = "အ", v = t;
      if (t.k === "c") { on = base(t); v = nx; n++; }
      var a = q[n + 1], b = q[n + 2];
      var closed = con(a) && !vow(b) && !/^[hyw]$/.test(a.t);
      var r = closed ? rime(v.t, a.t) : MY.O[v.t];
      if (closed && v.t === "i" && on === "ယ" && a.t === "s") on = "အ";            // yis-: ယစ် means drunk; cf. အစ္စရေး, Israel
      if (closed && v.t === "i" && on === "အ" && a.t === "m") r = "ီမ်";            // 'im: အိမ် is "house"
      if (closed) n++;
      if (/^[ခဂငဒပဝ]$/.test(on)) r = r.replace("ာ", "ါ");    // the tall form after these letters
      s += on + r;
    }
    return s;
  }

  /* ---------- Indic (Devanagari, Telugu, Tamil) ---------- */
  var INDIC = {
    hi: { C: { sh: "श", ch: "ख़", kh: "ख़", tz: "त्स", ts: "त्स", th: "थ", ph: "फ़", ps: "प्स", ng: "ङ्ग", gg: "ङ्ग", b: "ब", c: "क", d: "द", f: "फ़", g: "ग", h: "ह", j: "ज", k: "क", l: "ल", m: "म", n: "न", p: "प", q: "क़", r: "र", s: "स", t: "त", v: "व", w: "व", x: "क्स", y: "य", z: "ज़" },
      I: { a: "आ", e: "ए", i: "ई", o: "ओ", u: "ऊ", ē: "ए", ō: "ओ", ai: "ऐ", ei: "ए", oi: "ओइ", ou: "ऊ", au: "औ", eu: "एउ", ui: "उइ" },
      M: { a: "ा", e: "े", i: "ी", o: "ो", u: "ू", ē: "े", ō: "ो", ai: "ै", ei: "े", oi: "ोइ", ou: "ू", au: "ौ", eu: "ेउ", ui: "ुइ" }, X: "्" },
    te: { C: { sh: "ష", ch: "ఖ", kh: "ఖ", tz: "త్స", ts: "త్స", th: "థ", ph: "ఫ", ps: "ప్స", ng: "ంగ", gg: "ంగ", b: "బ", c: "క", d: "ద", f: "ఫ", g: "గ", h: "హ", j: "జ", k: "క", l: "ల", m: "మ", n: "న", p: "ప", q: "క", r: "ర", s: "స", t: "త", v: "వ", w: "వ", x: "క్స", y: "య", z: "జ" },
      I: { a: "అ", e: "ఎ", i: "ఇ", o: "ఒ", u: "ఉ", ē: "ఏ", ō: "ఓ", ai: "ఐ", ei: "ఏ", oi: "ఒయి", ou: "ఊ", au: "ఔ", eu: "ఎవు", ui: "ఉయి" },
      M: { a: "", e: "ె", i: "ి", o: "ొ", u: "ు", ē: "ే", ō: "ో", ai: "ై", ei: "ే", oi: "ొయి", ou: "ూ", au: "ౌ", eu: "ెవు", ui: "ుయి" }, X: "్" },
    ta: { C: { sh: "ஷ", ch: "க", kh: "க", tz: "ட்ஸ", ts: "ட்ஸ", th: "த", ph: "ஃப", ps: "ப்ஸ", ng: "ங்க", gg: "ங்க", b: "ப", c: "க", d: "த", f: "ஃப", g: "க", h: "ஹ", j: "ஜ", k: "க", l: "ல", m: "ம", n: "ன", p: "ப", q: "க", r: "ர", s: "ஸ", t: "த", v: "வ", w: "வ", x: "க்ஸ", y: "ய", z: "ஸ" },
      I: { a: "அ", e: "எ", i: "இ", o: "ஒ", u: "உ", ē: "ஏ", ō: "ஓ", ai: "ஐ", ei: "ஏ", oi: "ஒயி", ou: "ஊ", au: "ஔ", eu: "எவு", ui: "உயி" },
      M: { a: "", e: "ெ", i: "ி", o: "ொ", u: "ு", ē: "ே", ō: "ோ", ai: "ை", ei: "ே", oi: "ொயி", ou: "ூ", au: "ௌ", eu: "ெவு", ui: "ுயி" }, X: "்" }
  };
  function indic(tk, S, lang) {
    var s = "", pc = false;
    tk.forEach(function (t, n) {
      if (t.k === "x") { if (pc) s += S.X; pc = false; if (t.t === "-") s += "-"; return; }
      if (t.k === "c") {
        var c = S.C[t.t];
        if (lang === "ta" && t.t === "n" && n === 0) c = "ந";   // Tamil: ந at the start of a word
        if (pc) s += S.X;
        s += c; pc = true;
      } else {
        s += pc ? S.M[t.t] : S.I[t.t]; pc = false;
      }
    });
    if (pc) s += S.X;
    return s;
  }

  /* ---------- Ethiopic (Amharic) ---------- */
  var ETH = { h: 0x1200, l: 0x1208, m: 0x1218, r: 0x1228, s: 0x1230, sh: 0x1238, q: 0x1240, b: 0x1260, v: 0x1268, t: 0x1270, th: 0x1270,
    ch: 0x12B8, kh: 0x12B8, n: 0x1290, k: 0x12A8, c: 0x12A8, w: 0x12C8, z: 0x12D8, y: 0x12E8, d: 0x12F0, j: 0x1300, g: 0x1308,
    tz: 0x1338, ts: 0x1338, p: 0x1350, f: 0x1348, ph: 0x1348, "'": 0x12A0 };
  var EORD = { a: 3, e: 4, ē: 4, i: 2, o: 6, ō: 6, u: 1, ou: 1, ei: 4, ai: 3, oi: 6, au: 3, eu: 4, ui: 1 };
  function eth(tk) {
    var s = "";
    for (var n = 0; n < tk.length; n++) {
      var t = tk[n];
      if (t.k === "x") { if (t.t === "-") s += "-"; continue; }
      if (t.k === "c") {
        var parts = t.t === "x" ? ["k", "s"] : t.t === "ps" ? ["p", "s"] : t.t === "ng" || t.t === "gg" ? ["n", "g"] : [t.t];
        for (var p = 0; p < parts.length; p++) {
          var base = ETH[parts[p]], last = p === parts.length - 1;
          if (last && vow(tk[n + 1])) { var v = tk[n + 1].t; s += String.fromCharCode(base + EORD[v]); if (v === "ai" || v === "oi" || v === "ui") s += "ይ"; if (v === "au") s += "ው"; n++; }
          else s += String.fromCharCode(base + 5);
        }
      } else {
        s += String.fromCharCode(0x12A0 + EORD[t.t]);
        if (t.t === "ai" || t.t === "oi" || t.t === "ui") s += "ይ";
      }
    }
    return s;
  }

  /* ---------- Hangul (Korean loanword style) ---------- */
  var KL = { g: 0, gg: 0, k: 15, c: 15, q: 15, x: 15, n: 2, d: 3, t: 16, th: 16, r: 5, l: 5, m: 6, b: 7, v: 7, w: 11, p: 17, ph: 17, f: 17, ps: 17,
    s: 9, sh: 9, z: 12, j: 12, tz: 14, ts: 14, ch: 18, kh: 18, h: 18, y: 11, ng: 0, "'": 11 };
  var KV = { a: 0, e: 5, ē: 5, i: 20, o: 8, ō: 8, u: 13, ai: 1, ei: 5, oi: 11, ou: 13, au: 8, eu: 13, ui: 16 };
  var KY = { 0: 2, 5: 7, 8: 12, 13: 17, 20: 20, 1: 3 };     // y + vowel
  var KSH = { 0: 2, 5: 7, 8: 12, 13: 17, 20: 20, 1: 3 };    // sh + vowel → 샤 셰 쇼 슈 시
  var KW = { 0: 9, 5: 15, 8: 14, 20: 16, 13: 13 };         // w + vowel → 와 웨 워 위
  var KT = { m: 16, n: 4, ng: 21, l: 8 };                   // finals allowed
  function syl(l, v, t) { return String.fromCharCode(0xAC00 + (l * 21 + v) * 28 + (t || 0)); }
  function addFinal(s, f) { var c = s.charCodeAt(s.length - 1) - 0xAC00; if (s && c >= 0 && c < 11172 && c % 28 === 0) return s.slice(0, -1) + String.fromCharCode(0xAC00 + c + f); return null; }
  function ko(tk) {
    var s = "";
    for (var n = 0; n < tk.length; n++) {
      var t = tk[n];
      if (t.k === "x") { if (t.t === "-") s += "-"; continue; }
      if (t.k === "v") { s += syl(11, KV[t.t]); continue; }
      var nx = tk[n + 1];
      if (vow(nx)) {
        var v = KV[nx.t], l = KL[t.t];
        if (t.t === "y") v = KY[v] != null ? KY[v] : v;
        if (t.t === "sh") v = KSH[v] != null ? KSH[v] : v;
        if (t.t === "w") { l = 11; v = KW[v] != null ? KW[v] : v; }
        if (t.t === "ps") s += "프";
        if (t.t === "x") s += "크", l = 9;
        // r/l between vowels after a vowel: Korean writes ㄹ final + ㄹ (e.g. 엘로힘 uses ㄹㄹ only for l)
        if (t.t === "l" && s) { var f = addFinal(s, 8); if (f) s = f; }
        s += syl(l, v); n++;
      } else {
        // consonant with no vowel after it
        if (KT[t.t] && s) { var f2 = addFinal(s, KT[t.t]); if (f2) { s = f2; continue; } }
        if (t.t === "'" || (t.t === "h" && !nx)) continue;
        if (t.t === "r" && s && !nx) { s += "르"; continue; }
        var l2 = KL[t.t], v2 = t.t === "sh" ? 20 : 18;
        if (t.t === "ps") { s += "프스"; continue; }
        if (t.t === "x") { s += "크스"; continue; }
        if (t.t === "tz" || t.t === "ts") { s += "츠"; continue; }
        s += syl(l2, v2);
      }
    }
    return s;
  }

  /* ---------- Arabic script (Arabic, Uyghur) ---------- */
  function ar(tk) {
    var C = { sh: "ش", ch: "خ", kh: "خ", tz: "تس", ts: "تس", th: "ث", ph: "ف", ps: "بس", ng: "نغ", gg: "نغ", b: "ب", c: "ك", d: "د", f: "ف", g: "غ", h: "ه", j: "ج",
      k: "ك", l: "ل", m: "م", n: "ن", p: "ب", q: "ق", r: "ر", s: "س", t: "ت", v: "ف", w: "و", x: "كس", y: "ي", z: "ز" };
    var V = { a: "ا", e: "ي", i: "ي", o: "و", u: "و", ē: "ي", ō: "و", ai: "اي", ei: "ي", oi: "وي", ou: "و", au: "او", eu: "يو", ui: "وي" };
    var VI = { a: "أ", e: "إي", i: "إي", o: "أو", u: "أو", ē: "إي", ō: "أو", ai: "أي", ei: "إي", oi: "أوي", ou: "أو", au: "أو", eu: "إيو", ui: "أوي" };
    var s = "", prev = null;
    tk.forEach(function (t, n) {
      if (t.k === "x") { if (t.t === "-") s += "-"; prev = null; return; }
      if (t.k === "c") { s += C[t.t]; prev = "c"; return; }
      // short unstressed e and a inside a word: a diacritic, not a letter
      if (prev === "c" && !t.st && n < tk.length - 1 && (t.t === "e" || t.t === "a")) s += t.t === "e" ? "ِ" : "َ";
      else s += prev === "c" ? V[t.t] : VI[t.t];
      prev = "v";
    });
    return s;
  }
  function ug(tk) {
    var C = { sh: "ش", ch: "خ", kh: "خ", tz: "تس", ts: "تس", th: "ت", ph: "ف", ps: "پس", ng: "ڭ", gg: "ڭگ", b: "ب", c: "ك", d: "د", f: "ف", g: "گ", h: "ھ", j: "ج",
      k: "ك", l: "ل", m: "م", n: "ن", p: "پ", q: "ق", r: "ر", s: "س", t: "ت", v: "ۋ", w: "ۋ", x: "كس", y: "ي", z: "ز" };
    var V = { a: "ا", e: "ې", i: "ى", o: "و", u: "ۇ", ē: "ې", ō: "و", ai: "اي", ei: "ېي", oi: "وي", ou: "ۇ", au: "اۋ", eu: "ېۋ", ui: "ۇي" };
    var s = "", prev = null;
    tk.forEach(function (t) {
      if (t.k === "x") { if (t.t === "-") s += "-"; prev = null; return; }
      if (t.k === "c") { s += C[t.t]; prev = "c"; return; }
      s += (prev === "c" ? "" : "ئ") + V[t.t]; prev = "v";
    });
    return s;
  }

  /* ---------- Chinese: pinyin-style syllables (Simplified), zhuyin (Traditional) ---------- */
  var PY_I = { b: "b", p: "p", ph: "f", f: "f", v: "w", w: "w", m: "m", d: "d", t: "t", th: "t", n: "n", l: "l", r: "l", g: "g", gg: "g", k: "k", c: "k", q: "k", x: "k",
    h: "h", ch: "h", kh: "h", s: "s", sh: "sh", z: "z", j: "j", tz: "c", ts: "c", y: "y", ng: "n", ps: "p" };
  var PY_F = { a: "a", e: "ei", ē: "ei", i: "i", o: "o", ō: "o", u: "u", ai: "ai", ei: "ei", oi: "ui", ou: "ou", au: "ao", eu: "you", ui: "ui" };
  // A vowel plus a following n/ng becomes a Mandarin final.
  var PY_N = { a: "an", ei: "en", e: "en", i: "in", o: "ong", u: "un", ai: "an", ou: "ong", au: "ang", ui: "un", eu: "en", oi: "ong" };
  var PY_NG = { a: "ang", ei: "eng", e: "eng", i: "ing", o: "ong", u: "ong", ai: "ang", ou: "ong", au: "ang", ui: "ong", eu: "eng", oi: "ong" };
  function pySyl(ini, fin) {
    if (ini === "s" && fin.charAt(0) === "i" && fin !== "i!") ini = "x";
    if (fin === "i!") fin = "i";
    if (ini === "y") return { a: "ya", ei: "ye", e: "ye", i: "yi", o: "yo", u: "you", ai: "yai", ou: "you", an: "yan", en: "yin", in: "yin", ong: "yong", ang: "yang", eng: "ying", ing: "ying", un: "yun" }[fin] || "y" + fin;
    if (ini === "w") return { a: "wa", ei: "wei", e: "wei", i: "wei", o: "wo", u: "wu", ai: "wai", an: "wan", en: "wen", in: "wen", ong: "weng", ang: "wang", eng: "weng", ing: "weng", un: "wen" }[fin] || "w" + fin;
    if (!ini) return { i: "yi", u: "wu", ui: "wei", in: "yin", ing: "ying", un: "wen", ong: "weng", ou: "ou" }[fin] || fin;
    if (fin === "you") fin = "ou";
    if (fin === "o" && !/^[bpmf]$/.test(ini)) fin = "uo";
    if (fin === "ong" && /^[bpmf]$/.test(ini)) fin = "eng";
    if (fin === "ei" && /^(d|t|z|c|s|sh)$/.test(ini)) fin = "e";
    if (fin === "i" && /^(sh|z|c)$/.test(ini)) fin = "i";
    if (fin === "u" && /^[jqx]$/.test(ini)) fin = "u";
    return ini + fin;
  }
  function pinyinSyls(tk) {
    var out = [];
    function nasal(f, m) { var nn = tk[m]; if (nn && nn.k === "c" && (nn.t === "n" || nn.t === "ng") && !vow(tk[m + 1])) { return [(nn.t === "n" ? PY_N : PY_NG)[f] || f + "n", 1]; } return [f, 0]; }
    for (var n = 0; n < tk.length; n++) {
      var t = tk[n];
      if (t.k === "x") continue;
      if (t.k === "v") { var r = nasal(t.t === "ē" ? "e" : t.t === "ō" ? "o" : t.t, n + 1); out.push(pySyl("", r[1] ? r[0] : PY_F[t.t])); n += r[1]; continue; }
      var ini = PY_I[t.t] || "";
      if (vow(tk[n + 1])) {
        var v = tk[n + 1].t, r2 = nasal(v === "ē" ? "e" : v === "ō" ? "o" : v, n + 2);
        out.push(pySyl(ini, r2[1] ? r2[0] : PY_F[v])); n += 1 + r2[1];
      } else if (t.t !== "'" && !(t.t === "h" && !tk[n + 1])) {
        out.push(/^(s|z|c)$/.test(ini) ? ini + "i" : ini === "sh" ? "shi" : pySyl(ini, ini === "y" ? "i" : "e"));
      }
    }
    return out;
  }
  var ZY_I = { b: "ㄅ", p: "ㄆ", m: "ㄇ", f: "ㄈ", d: "ㄉ", t: "ㄊ", n: "ㄋ", l: "ㄌ", g: "ㄍ", k: "ㄎ", h: "ㄏ", j: "ㄐ", q: "ㄑ", x: "ㄒ", zh: "ㄓ", ch: "ㄔ", sh: "ㄕ", r: "ㄖ", z: "ㄗ", c: "ㄘ", s: "ㄙ" };
  var ZY_F = { a: "ㄚ", o: "ㄛ", e: "ㄜ", ei: "ㄟ", ai: "ㄞ", ao: "ㄠ", ou: "ㄡ", an: "ㄢ", en: "ㄣ", ang: "ㄤ", eng: "ㄥ", i: "ㄧ", u: "ㄨ", uo: "ㄨㄛ", ui: "ㄨㄟ",
    in: "ㄧㄣ", ing: "ㄧㄥ", un: "ㄨㄣ", ong: "ㄨㄥ", uan: "ㄨㄢ", ian: "ㄧㄢ", iu: "ㄧㄡ", ia: "ㄧㄚ", ie: "ㄧㄝ", iao: "ㄧㄠ", ua: "ㄨㄚ", uai: "ㄨㄞ", ue: "ㄩㄝ", iong: "ㄩㄥ", iun: "ㄩㄣ", uen: "ㄨㄣ", ueng: "ㄨㄥ", uang: "ㄨㄤ", iang: "ㄧㄤ", iai: "ㄧㄞ", io: "ㄧㄛ" };
  function zySyl(p) {
    var m = /^(zh|ch|sh|[bpmfdtnlgkhjqxrzcsyw]?)(.*)$/.exec(p), ini = m[1], fin = m[2];
    if (ini === "y") { ini = ""; fin = fin === "i" || fin.charAt(0) === "i" ? fin : "i" + fin; if (fin === "iou") fin = "iu"; }
    if (ini === "w") { ini = ""; fin = fin.charAt(0) === "u" ? fin : "u" + fin; if (fin === "uei") fin = "ui"; }
    if (/^(zh|ch|sh|r|z|c|s)$/.test(ini) && fin === "i") return ZY_I[ini];
    var f = ZY_F[fin];
    if (f == null) f = fin.split("").map(function (c) { return ZY_F[c] || ""; }).join("");
    return (ZY_I[ini] || "") + f;
  }

  /* ---------- dispatch ---------- */
  function conv(tr, heb, lang) {
    if (!tr || !lang || lang === "en") return tr;
    var tk = prep(tokens(tr, heb), heb, lang);
    switch (lang) {
      case "ru": return heb ? cyr(tk, false) : clean(cyr(tk, false));
      case "uk": return heb ? cyr(tk, true) : clean(cyr(tk, true));
      case "hi": case "te": case "ta": return indic(tk, INDIC[lang], lang);
      case "kk": case "ky": case "tg": return cas(tk, lang);
      case "bn": return bn(tk);
      case "my": return my(tk);
      case "am": return eth(tk);
      case "ko": return ko(tk);
      case "ar": return ar(tk);
      case "ug": return ug(tk);
      case "zh": return pinyinSyls(tk).join("·");
      case "zh-TW": return pinyinSyls(tk).map(zySyl).join(" ");
      case "tk": return latin(tk, LAT.tk, heb).replace(/(^|-)am(?=-|$)/g, "$1aam");      // the same in Turkmen and Uzbek
      case "uz": return latin(tk, LAT.uz, heb).replace(/(^|-)am(?=-|$)/g, "$1aʼm");
      default: return LAT[lang] ? latin(tk, LAT[lang], heb) : tr;
    }
  }
  root.RHWPhon = { conv: conv, rtl: function (l) { return l === "ar" || l === "ug"; }, tokens: tokens };
  if (typeof module !== "undefined") module.exports = root.RHWPhon;
})(typeof window !== "undefined" ? window : globalThis);
