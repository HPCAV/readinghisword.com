/* Reading His Word: Scripture references in Dick Clark's outlines, linked, with the verse text in a pop-up.
 * Public domain (CC0). No dependencies. Used by the Study Tools (study/app.js) and by the lesson pages of the
 * main site, which load a copy of this file as /refpop.js (build/build.mjs copies it there).
 *
 *   RHWPop.scanner(cfg)   -> scan(text): [{ start, end, text, r }]   finds "See 1 John 3:20", "Judges 12:5–6; 13:1",
 *                            "Jude 5", "Genesis 22–23". Only references that spell out a book name count; a bare
 *                            "(v. 5)" never does, and neither does one inside the lesson's own passage (cfg.exclude).
 *                            r is "1Jn.3.20", "Jdg.12.5-Jdg.12.6" or "Gen.22-Gen.23". Works in Node too (the build).
 *   RHWPop.linkify(el, cfg, mk)  wraps each reference found in el's text in the link mk(hit) returns.
 *   RHWPop.init(opt)      hover (or focus, or a first tap on a phone) over any a[data-r] shows the verses.
 *
 * cfg: { names: [[name, id], ...] (defaults to English), sep: ":" (German uses ","), cjk: false,
 *        exclude: [{ id, c1, v1, c2, v2 }] (v1 = 0: from the start of c1; v2 = 0: to the end of c2) }
 */
(function (root) {
  "use strict";

  // id, English name, chapters (the Study Tools' book ids)
  var BOOKS = "Gen Genesis 50|Exo Exodus 40|Lev Leviticus 27|Num Numbers 36|Deu Deuteronomy 34|Jos Joshua 24|Jdg Judges 21|Rut Ruth 4|1Sa 1_Samuel 31|2Sa 2_Samuel 24|1Ki 1_Kings 22|2Ki 2_Kings 25|1Ch 1_Chronicles 29|2Ch 2_Chronicles 36|Ezr Ezra 10|Neh Nehemiah 13|Est Esther 10|Job Job 42|Psa Psalms 150|Pro Proverbs 31|Ecc Ecclesiastes 12|Sng Song_of_Solomon 8|Isa Isaiah 66|Jer Jeremiah 52|Lam Lamentations 5|Ezk Ezekiel 48|Dan Daniel 12|Hos Hosea 14|Jol Joel 3|Amo Amos 9|Oba Obadiah 1|Jon Jonah 4|Mic Micah 7|Nam Nahum 3|Hab Habakkuk 3|Zep Zephaniah 3|Hag Haggai 2|Zec Zechariah 14|Mal Malachi 4|Mat Matthew 28|Mrk Mark 16|Luk Luke 24|Jhn John 21|Act Acts 28|Rom Romans 16|1Co 1_Corinthians 16|2Co 2_Corinthians 13|Gal Galatians 6|Eph Ephesians 6|Php Philippians 4|Col Colossians 4|1Th 1_Thessalonians 5|2Th 2_Thessalonians 3|1Ti 1_Timothy 6|2Ti 2_Timothy 4|Tit Titus 3|Phm Philemon 1|Heb Hebrews 13|Jas James 5|1Pe 1_Peter 5|2Pe 2_Peter 3|1Jn 1_John 5|2Jn 2_John 1|3Jn 3_John 1|Jud Jude 1|Rev Revelation 22"
    .split("|").map(function (s) { var p = s.split(" "); return { id: p[0], name: p[1].replace(/_/g, " "), ch: +p[2] }; });
  var CH = {}, EN = {};
  BOOKS.forEach(function (b) { CH[b.id] = b.ch; EN[b.id] = b.name; });
  // Dick spells out book names; these are the abbreviations that turn up anyway, none of them an English word
  var EN_ABBR = "Gen:Gen Exod:Exo Lev:Lev Num:Num Deut:Deu Josh:Jos Judg:Jdg 1_Sam:1Sa 2_Sam:2Sa 1_Sa:1Sa 2_Sa:2Sa 1_Kgs:1Ki 2_Kgs:2Ki 1_Ki:1Ki 2_Ki:2Ki " +
    "1_Chr:1Ch 2_Chr:2Ch 1_Chron:1Ch 2_Chron:2Ch Neh:Neh Esth:Est Ps:Psa Prov:Pro Eccl:Ecc Isa:Isa Jer:Jer Lam:Lam Ezek:Ezk Eze:Ezk Dan:Dan " +
    "Hos:Hos Obad:Oba Mic:Mic Hab:Hab Zeph:Zep Hag:Hag Zech:Zec Mal:Mal Matt:Mat Rom:Rom 1_Cor:1Co 2_Cor:2Co Gal:Gal Eph:Eph Phil:Php " +
    "Col:Col 1_Thess:1Th 2_Thess:2Th 1_Tim:1Ti 2_Tim:2Ti Heb:Heb Jas:Jas 1_Pet:1Pe 2_Pet:2Pe Rev:Rev";
  var EN_NAMES = BOOKS.map(function (b) { return [b.name, b.id]; }).concat([["Psalm", "Psa"], ["Song of Songs", "Sng"]],
    EN_ABBR.split(" ").map(function (x) { var p = x.split(":"); return [p[0].replace(/_/g, " "), p[1]]; }));

  /* The translated outlines also use inflected and short forms the Study Tools' book list doesn't have. A "!" marks a
     short form that counts only with a verse ("Gn 3:15", not "Gn 3"). Found by scanning all 348 translated outlines. */
  var ALSO = {
    es: "Gén:Gen! Gn:Gen! Éx:Exo! Ex:Exo! Lv:Lev! Núm:Num! Nm:Num! Dt:Deu! Jue:Jdg! 1_Sam:1Sa! 2_Sam:2Sa! 1_S:1Sa! 2_S:2Sa! 1_R:1Ki! 2_R:2Ki! " +
      "1_Cr:1Ch! 2_Cr:2Ch! Sal:Psa! Pr:Pro! Is:Isa! Jer:Jer! Ez:Ezk! Mt:Mat! Mc:Mrk! Lc:Luk! Jn:Jhn! Ro:Rom! Rom:Rom! Heb:Heb! Ap:Rev! Salmo:Psa",
    pt: "Gn:Gen! Êx:Exo! Ex:Exo! Lv:Lev! Nm:Num! Dt:Deu! Js:Jos! Jz:Jdg! 1_Sm:1Sa! 2_Sm:2Sa! 1_Sam:1Sa! 2_Sam:2Sa! 1_Rs:1Ki! 2_Rs:2Ki! 1_Cr:1Ch! 2_Cr:2Ch! " +
      "Sl:Psa! Pv:Pro! Is:Isa! Jr:Jer! Ez:Ezk! Mt:Mat! Mc:Mrk! Lc:Luk! Jo:Jhn! Rm:Rom! Hb:Heb! Ap:Rev! Salmo:Psa",
    zh: "创:Gen! 出:Exo! 利:Lev! 民:Num! 申:Deu! 书:Jos! 士:Jdg! 撒上:1Sa! 撒下:2Sa! 王上:1Ki! 王下:2Ki! 代上:1Ch! 代下:2Ch! 诗:Psa! 箴:Pro! 赛:Isa! " +
      "耶:Jer! 结:Ezk! 但:Dan! 太:Mat! 可:Mrk! 路:Luk! 约:Jhn! 罗:Rom! 来:Heb! 启:Rev! 诗篇:Psa",
    "zh-TW": "創:Gen! 出:Exo! 利:Lev! 民:Num! 申:Deu! 書:Jos! 士:Jdg! 撒上:1Sa! 撒下:2Sa! 王上:1Ki! 王下:2Ki! 代上:1Ch! 代下:2Ch! 詩:Psa! 箴:Pro! 賽:Isa! " +
      "耶:Jer! 結:Ezk! 但:Dan! 太:Mat! 可:Mrk! 路:Luk! 約:Jhn! 羅:Rom! 來:Heb! 啟:Rev! 詩篇:Psa",
    hi: "उत्प:Gen! निर्ग:Exo! लैव्य:Lev! गिन:Num! व्यव:Deu! 1_शमू:1Sa! 2_शमू:2Sa! 1_राजा:1Ki! 2_राजा:2Ki! 1_इति:1Ch! 2_इति:2Ch! भजन:Psa! यशा:Isa! यिर्म:Jer!",
    ar: "المزمور:Psa مزمور:Psa تك:Gen! خر:Exo! تث:Deu! 1_أخ:1Ch! 2_أخ:2Ch! 1_مل:1Ki! 2_مل:2Ki! إر:Jer!",
    uk: "Івана:Jhn 1_Івана:1Jn 2_Івана:2Jn 3_Івана:3Jn Матвія:Mat Марка:Mrk Луки:Luk Римлян:Rom Євреїв:Heb Ісаї:Isa Єремії:Jer Ефесян:Eph Галатів:Gal " +
      "Колоссян:Col Филип'ян:Php Филип’ян:Php 1_Коринтян:1Co 2_Коринтян:2Co 1_Тимофію:1Ti 2_Тимофію:2Ti 1_Солунян:1Th 2_Солунян:2Th 1_Петра:1Pe 2_Петра:2Pe " +
      "Якова:Jas Юди:Jud Тита:Tit Филимона:Phm Об'явлення:Rev Об’явлення:Rev Амоса:Amo Йоіла:Jol Йова:Job Осії:Hos Малахії:Mal Михея:Mic Єзекіїля:Ezk " +
      "Екклезіяста:Ecc Авакума:Hab Даниїла:Dan Огія:Hag Захарії:Zec Софонії:Zep Наума:Nam Овдія:Oba Йони:Jon Неемії:Neh Ездри:Ezr Приповістей:Pro " +
      "Псалма:Psa Псалом:Psa Псалмі:Psa Повторення_Закону:Deu Повторенні_Закону:Deu Ісуса_Навина:Jos 1_царів:1Ki 2_царів:2Ki 1_хроніки:1Ch 2_хроніки:2Ch " +
      "1_Самуїла:1Sa 2_Самуїла:2Sa Бут:Gen! Вих:Exo! Чис:Num! Повт:Deu! 1_Хр:1Ch! 2_Хр:2Ch! 1_Цар:1Ki! 2_Цар:2Ki! 1_Сам:1Sa! 2_Сам:2Sa!",
    pl: "Rdz:Gen! Wj:Exo! Kpł:Lev! Lb:Num! Pwt:Deu! Joz:Jos! Sdz:Jdg! Rt:Rut! 1_Sm:1Sa! 2_Sm:2Sa! 1_Krl:1Ki! 2_Krl:2Ki! 1_Krn:1Ch! 2_Krn:2Ch! Ps:Psa! Prz:Pro! " +
      "Iz:Isa! Jr:Jer! Ez:Ezk! Dn:Dan! Mt:Mat! Mk:Mrk! Łk:Luk! J:Jhn! Rz:Rom! Hbr:Heb! Ap:Rev! Psalm:Psa Psalmu:Psa Psalmie:Psa " +
      "Pieśń_nad_Pieśniami:Sng Pieśni_nad_Pieśniami:Sng Ewangelii_Jana:Jhn Ewangelia_Jana:Jhn Dziejach_Apostolskich:Act"
  };
  (function () {   // Polish: "Księga / Księgę / Księdze / Księgi Rodzaju", "1 Księga Królewska", "1 List do Koryntian"…
    var K = ["Księga", "Księgę", "Księdze", "Księgi"], out = [];
    ("Rodzaju:Gen Wyjścia:Exo Liczb:Num Powtórzonego_Prawa:Deu Jozuego:Jos Sędziów:Jdg Rut:Rut Hioba:Job Psalmów:Psa Przysłów:Pro Koheleta:Ecc " +
     "Izajasza:Isa Jeremiasza:Jer Lamentacji:Lam Ezechiela:Ezk Daniela:Dan Ozeasza:Hos Joela:Jol Amosa:Amo Abdiasza:Oba Jonasza:Jon Micheasza:Mic " +
     "Nahuma:Nam Habakuka:Hab Sofoniasza:Zep Aggeusza:Hag Zachariasza:Zec Malachiasza:Mal Estery:Est Ezdrasza:Ezr Nehemiasza:Neh " +
     "Kapłańska:Lev Kapłańską:Lev Kapłańskiej:Lev").split(" ").forEach(function (x) {
      K.forEach(function (k) { out.push(k + "_" + x); });
    });
    [["Samuela", "Sa"], ["Kronik", "Ch"], ["Królewska", "Ki"], ["Królewską", "Ki"], ["Królewskiej", "Ki"]].forEach(function (x) {
      K.forEach(function (k) { out.push("1_" + k + "_" + x[0] + ":1" + x[1], "2_" + k + "_" + x[0] + ":2" + x[1]); });
    });
    var L = ["List", "Liście", "Listu"];
    "Rzymian:Rom Galacjan:Gal Efezjan:Eph Filipian:Php Kolosan:Col Hebrajczyków:Heb Tytusa:Tit Filemona:Phm Jakuba:Jas Judy:Jud".split(" ").forEach(function (x) {
      L.forEach(function (l) { out.push(l + "_do_" + x, l + "_" + x); });
    });
    [["Koryntian", "Co", 2], ["Tesaloniczan", "Th", 2], ["Tymoteusza", "Ti", 2], ["Piotra", "Pe", 2], ["Jana", "Jn", 3]].forEach(function (x) {
      for (var i = 1; i <= x[2]; i++) L.forEach(function (l) { out.push(i + "_" + l + "_do_" + x[0] + ":" + i + x[1], i + "_" + l + "_" + x[0] + ":" + i + x[1]); });
    });
    ALSO.pl += " " + out.join(" ");
  })();
  /* The commentaries abbreviate book names in several house styles: e-Sword/SWORD ("Rom 8:1", "Sa1 3:4", "Joh 3:16":
     Henry, JFB, Keil & Delitzsch), Clarke ("1Kgs 2:3"), Barnes ("Mt 5:3", "Jn 3:16"), the Treasury of Scripture Knowledge
     style ("Ge 1:1", "Mr 2:3", "1Jo 1:9": People's NT, Family Bible Notes, Geneva, Spurgeon) and Roman numerals
     ("I Sam. 2:3": Rashi, Luther). These short forms count only with a verse ("Mar 3" stays plain). "Jud" is left out:
     it means Judges in some and Jude in others. Dick, Dec 9-10, 2026. */
  var COMM_ABBR = ("Gen Exo Lev Num Deu Jos Jdg Rut Sa1:1Sa Sa2:2Sa Kg1:1Ki Kg2:2Ki Ch1:1Ch Ch2:2Ch Ezr Neh Est Job Psa Pro Ecc Sol:Sng " +
    "Isa Jer Lam Eze:Ezk Dan Hos Joe:Jol Amo Oba Jon Mic Nah:Nam Hab Zep Hag Zac:Zec Mal Mat Mar:Mrk Luk Joh:Jhn Act Rom Co1:1Co Co2:2Co " +
    "Gal Eph Phi:Php Col Th1:1Th Th2:2Th Ti1:1Ti Ti2:2Ti Tit Plm:Phm Heb Jam:Jas Pe1:1Pe Pe2:2Pe Jo1:1Jn Jo2:2Jn Jo3:3Jn Jde:Jud Rev " +
    // Clarke, Barnes, Burkitt
    "Exod:Exo Deut:Deu Josh:Jos Judg:Jdg Ruth:Rut 1Sam:1Sa 2Sam:2Sa 1Kgs:1Ki 2Kgs:2Ki 1Chr:1Ch 2Chr:2Ch Esth:Est Prov:Pro Eccl:Ecc " +
    "Song:Sng Ezek:Ezk Obad:Oba Zeph:Zep Zech:Zec Matt:Mat Mt:Mat Mk:Mrk Lk:Luk Jn:Jhn Acts:Act 1Cor:1Co 2Cor:2Co Phil:Php " +
    "1Thess:1Th 2Thess:2Th 1Thes:1Th 2Thes:2Th 1Tim:1Ti 2Tim:2Ti 1Timm:1Ti Phlm:Phm 1Pet:1Pe 2Pet:2Pe 1John:1Jn 2John:2Jn 3John:3Jn " +
    "Jas Php Ex:Exo Nu:Num Jhn 1Jn 2Jn 3Jn " +
    // the Treasury of Scripture Knowledge style
    "Ge:Gen Le:Lev De:Deu Ru:Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ne:Neh Es:Est Ps:Psa Pr:Pro Ec:Ecc So:Sng La:Lam Da:Dan Ho:Hos " +
    "Am:Amo Ob:Oba Na:Nam Zec Mr:Mrk Lu:Luk Ac:Act Ro:Rom 1Co 2Co Ga:Gal 1Th 2Th 1Ti 2Ti Phm He:Heb 1Pe 2Pe 1Jo:1Jn 2Jo:2Jn " +
    "3Jo:3Jn Re:Rev").split(" ").concat(
    // Roman numerals: "I Sam. 2:3", "II Kings 4:1"
    ["I Sam:1Sa", "II Sam:2Sa", "I Samuel:1Sa", "II Samuel:2Sa", "I Kings:1Ki", "II Kings:2Ki", "I Chron:1Ch", "II Chron:2Ch",
     "I Chronicles:1Ch", "II Chronicles:2Ch", "I Cor:1Co", "II Cor:2Co", "I Corinthians:1Co", "II Corinthians:2Co", "I Thess:1Th",
     "II Thess:2Th", "I Tim:1Ti", "II Tim:2Ti", "I Pet:1Pe", "II Pet:2Pe", "I Peter:1Pe", "II Peter:2Pe", "I John:1Jn", "II John:2Jn",
     "III John:3Jn", "I Jn:1Jn", "1 Jn:1Jn", "I Thes:1Th", "1 Ti:1Ti", "2 Ti:2Ti", "Is:Isa", "Eccles:Ecc", "Canticles:Sng"]);
  function commNames() {
    return EN_NAMES.concat(COMM_ABBR.map(function (x) { var p = x.split(":"); return [p[0], p[1] || p[0], true]; }));
  }
  /* "Jud" (Dick, Dec 10, 2026). Every English commentator who writes "Jud" means Judges by it and writes Jude out in full
     (Barnes, Geneva, Spurgeon's Treasury of David, People's NT, Family Bible Notes), with one exception: in Barnes's notes
     on Jude itself, "Jud 1:9" is Jude. So "Jud" is Judges, except in a commentary on Jude. Clarke never uses it for
     either book (he writes Jdg and Jde); his one "Jud." is Josephus. "Bell. Jud." and "Antiq. Jud." (Josephus's Jewish
     War and Antiquities) are never Scripture. */
  var JOSEPHUS = /(?:Bell|Antiq?|Ant)\.?[\s\u00a0]*$/;
  function commScanner(cid, book) {
    var names = commNames();
    if (cid !== "clarke") names = names.concat([["Jud", book === "Jud" ? "Jud" : "Jdg", true]]);
    var scan = scanner({ names: names, lang: "en" });
    return function (text) {
      var out = [], drop = false;
      scan(text).forEach(function (h) {
        if (/^\d/.test(h.text)) { if (!drop) out.push(h); return; }      // a list item goes with the reference before it
        drop = /^Jud\b/.test(h.text) && JOSEPHUS.test(text.slice(Math.max(0, h.start - 12), h.start));
        if (!drop) out.push(h);
      });
      return out;
    };
  }
  // the names to look for in an outline in this language: the Study Tools' book names, then the forms above
  function namesFor(lang, books, psalm) {
    var out = [];
    Object.keys(books || {}).forEach(function (id) { out.push([books[id], id]); });
    if (psalm) out.push([psalm, "Psa"]);
    if (!lang || lang === "en") out = out.concat(EN_NAMES);
    String(ALSO[lang] || "").split(" ").forEach(function (x) {
      var i = x.lastIndexOf(":"); if (i < 1) return;
      var id = x.slice(i + 1);
      out.push([x.slice(0, i).replace(/_/g, " "), id.replace(/!$/, ""), /!$/.test(id)]);
    });
    return out;
  }

  var W = "(?:[\\s\\u00a0]|&nbsp;|&#160;)";          // a space, also as it appears in HTML source
  var DASH = W + "*[-\\u2010-\\u2015\\u2212]" + W + "*";
  var LIST = W + "*[;,\\uFF0C\\u3001\\uFF1B\\u060C\\u061B]" + W + "*";   // ; , and their Chinese and Arabic forms
  function escRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

  function scanner(cfg) {
    cfg = cfg || {};
    var names = (cfg.names || EN_NAMES).filter(function (n) { return n[0] && CH[n[1]]; });
    var byName = {}, strict = {};
    names.forEach(function (n) { var k = n[0].replace(/\s+/g, " "); if (!byName[k]) { byName[k] = n[1]; strict[k] = !!n[2]; } });
    var alt = Object.keys(byName).sort(function (a, b) { return b.length - a.length; })
      .map(function (n) { return escRe(n).replace(/ /g, W + "+"); }).join("|");
    var SEP = cfg.sep === "," ? "," : "[:\\uFF1A]";
    var NUM = "(\\d{1,3})";
    var SUF = "[a-d]?(?![\\d\\p{L}]" + (cfg.sep === "," ? "" : "|,\\d{3}") + ")";   // "12b"; not "3rd" or "1,005"
    var NL = "[^\\p{L}\\p{M}\\p{N}]";
    // Arabic joins "and" (و) and "in, by" (ب) to the next word: "ولوقا 6:17"
    var LEAD = cfg.cjk ? "" : cfg.lang === "ar" ? "(?<=^|" + NL + "|(?:^|" + NL + ")[\\u0648\\u0628])" : "(?<=^|" + NL + ")";
    // name, chapter[:verse][–[chapter:]verse]
    var head = new RegExp(LEAD + "(" + alt + ")\\.?" + W + "*" + NUM + "(?:" + SEP + NUM + ")?" + SUF +
      "(?:" + DASH + NUM + "(?:" + SEP + NUM + ")?" + SUF + ")?", "gu");
    var nameAt = new RegExp("(?:" + alt + ")", "uy");
    var more = new RegExp(LIST + NUM + "(?:" + SEP + NUM + ")?" + SUF + "(?:" + DASH + NUM + "(?:" + SEP + NUM + ")?" + SUF + ")?", "uy");
    var exclude = cfg.exclude || [];

    function excluded(id, c1, v1, c2, v2) {
      var a = c1 * 1000 + (v1 || 0), z = c2 * 1000 + (v2 || 999);
      return exclude.some(function (x) {
        return x.id === id && a >= x.c1 * 1000 + (x.v1 || 0) && z <= x.c2 * 1000 + (x.v2 || 999);
      });
    }
    // numbers -> {c1, v1, c2, v2}; a, b: first chapter/verse; c, d: after the dash
    function range(id, a, b, c, d, ctxC) {
      var one = CH[id] === 1;
      var c1, v1, c2, v2;
      if (ctxC && !b) { c1 = ctxC; v1 = a; }                 // ", 18" after "John 3:16"
      else if (one && !b) { c1 = 1; v1 = a; }                 // "Jude 5"
      else { c1 = a; v1 = b || 0; }
      if (c == null) { c2 = c1; v2 = v1; }
      else if (d != null) { c2 = c; v2 = d; }
      else if (v1) { c2 = c1; v2 = c; }                        // "12:5–6"
      else { c2 = c; v2 = 0; }                                 // "22–23"
      if (c1 < 1 || c1 > CH[id] || c2 < c1 || c2 > CH[id] || (c2 === c1 && v2 && v2 < v1) || v1 > 176 || v2 > 176) return null;
      return { c1: c1, v1: v1, c2: c2, v2: v2 };
    }
    function code(id, g) {
      var a = id + "." + g.c1 + (g.v1 ? "." + g.v1 : "");
      if (g.c2 === g.c1 && g.v2 === g.v1) return a;
      return a + "-" + id + "." + g.c2 + (g.v2 ? "." + g.v2 : "");
    }
    function num(x) { return x == null ? null : +x; }

    return function scan(text) {
      var out = [], m;
      head.lastIndex = 0;
      while ((m = head.exec(text))) {
        var nk = m[1].replace(/(?:[\s\u00a0]|&nbsp;|&#160;)+/g, " "), id = byName[nk];
        if (!id || (strict[nk] && m[3] == null)) continue;
        if (m[3] == null && m[4] == null) {                       // "On the Job 1 Kings 4": the number begins the next book
          nameAt.lastIndex = m.index + m[0].lastIndexOf(m[2]);
          if (nameAt.test(text)) { head.lastIndex = m.index + m[0].lastIndexOf(m[2]); continue; }
        }
        var g = range(id, +m[2], num(m[3]), num(m[4]), num(m[5]));
        if (!g) continue;
        if (!excluded(id, g.c1, g.v1, g.c2, g.v2)) out.push({ start: m.index, end: m.index + m[0].length, text: m[0], r: code(id, g) });
        var pos = m.index + m[0].length, last = g;
        for (;;) {
          more.lastIndex = pos;
          var k = more.exec(text);
          if (!k) break;
          var numStart = pos + k[0].search(/\d/);
          nameAt.lastIndex = numStart;
          if (nameAt.test(text)) break;                           // "…, 1 John 3:20": a new reference, not a list item
          if (!k[2] && (!last.v1 || cfg.sep === ",")) break;      // a bare number continues only a verse list
          var h = range(id, +k[1], num(k[2]), num(k[3]), num(k[4]), k[2] ? 0 : last.c2);
          if (!h) break;
          if (!excluded(id, h.c1, h.v1, h.c2, h.v2)) out.push({ start: numStart, end: pos + k[0].length, text: text.slice(numStart, pos + k[0].length), r: code(id, h) });
          pos += k[0].length; last = h;
        }
        head.lastIndex = pos;
      }
      return out;
    };
  }

  /* ---------- the browser part ---------- */
  var SKIP = /^(A|SCRIPT|STYLE|CODE|BUTTON|TEXTAREA|H1)$/;
  function linkify(el, cfg, mk) {
    var scan = typeof cfg === "function" ? cfg : scanner(cfg);
    var doc = el.ownerDocument, walker = doc.createTreeWalker(el, 4), nodes = [], n;
    while ((n = walker.nextNode())) {
      var p = n.parentNode, skip = false;
      for (; p && p !== el; p = p.parentNode) if (SKIP.test(p.nodeName) || (p.classList && p.classList.contains("comm-ref"))) { skip = true; break; }
      if (!skip && /\d/.test(n.nodeValue)) nodes.push(n);
    }
    nodes.forEach(function (t) {
      var hits = scan(t.nodeValue);
      if (!hits.length) return;
      var s = t.nodeValue, at = 0, frag = doc.createDocumentFragment();
      hits.forEach(function (h) {
        if (h.start > at) frag.appendChild(doc.createTextNode(s.slice(at, h.start)));
        var a = mk(h); a.textContent = h.text; frag.appendChild(a); at = h.end;
      });
      if (at < s.length) frag.appendChild(doc.createTextNode(s.slice(at)));
      t.parentNode.replaceChild(frag, t);
    });
  }

  /* Links that came with a commentary's own text (Spurgeon's Treasury of David has them) get the same Josephus check:
     "Bell. Jud 6:5, 1" is unlinked, together with its list item. */
  function commFix(el) {
    var drop = false;
    Array.prototype.forEach.call(el.querySelectorAll("a[data-r]"), function (a) {
      var prev = a.previousSibling, before = prev && prev.nodeType === 3 ? prev.nodeValue : "";
      if (/^Jud\b/.test(a.textContent)) drop = JOSEPHUS.test(before.slice(-12));
      else if (!(/^\d/.test(a.textContent) && /^[\s,;\u00a0]*$/.test(before))) drop = false;
      if (drop) a.parentNode.replaceChild(el.ownerDocument.createTextNode(a.textContent), a);
    });
  }

  function parseR(r) {
    var p = String(r || "").split("-"), a = p[0].split("."), b = (p[1] || p[0]).split(".");
    var g = { id: a[0], c1: +a[1] || 0, v1: +a[2] || 0, c2: +b[1] || +a[1] || 0, v2: +b[2] || 0 };
    if (!p[1]) g.v2 = g.v1;
    return g.c1 ? g : null;
  }

  var CSS = ".refpop{position:absolute;z-index:1000;max-width:min(360px,calc(100vw - 24px));background:#fffdf8;color:#2a2a2a;" +
    "border:1px solid #d4a94e;border-top:3px solid #1f3a5f;border-radius:8px;box-shadow:0 8px 24px rgba(31,58,95,.22);padding:10px 14px 9px;" +
    "font:15px/1.5 'Source Serif 4',Georgia,serif;text-align:start}" +
    ".refpop h5{margin:0 0 4px;font:600 12px/1.3 Inter,system-ui,sans-serif;letter-spacing:.03em;text-transform:uppercase;color:#1f3a5f}" +
    ".refpop .rp-t{max-height:min(40vh,280px);overflow:auto}.refpop p{margin:0 0 4px}.refpop sup{font:600 10px Inter,system-ui,sans-serif;color:#8a6d2c;margin-inline-end:3px}" +
    ".refpop p small{display:block;font-size:.82em;opacity:.8}.refpop .rp-more{color:#666;font-style:italic}.refpop .rp-go{display:inline-block;margin-top:4px;font:500 13px Inter,system-ui,sans-serif;color:#1f3a5f}" +
    "a.xref{color:inherit;text-decoration:underline;text-decoration-style:dotted;text-decoration-color:#d4a94e;text-underline-offset:2px}" +
    "a.xref:hover,a.xref:focus{color:#1f3a5f;text-decoration-style:solid}" +
    "@media (prefers-color-scheme:dark){.refpop.rp-auto{background:#1c2430;color:#e8e3d8;border-color:#8a6d2c}.refpop.rp-auto h5,.refpop.rp-auto .rp-go{color:#d4a94e}}" +
    "@media print{.refpop{display:none!important}a.xref{text-decoration:none}}";

  /* opt: { sel: "a[data-r]", base: "/study/", bible: function () { return { dir: "kjv", label: "KJV" } },
            label: function (g) { return "1 John 3:20"; }, href: function (g, a) { return url; },
            text: { open: "Open in Study Tools", more: "…", err: "The text could not be loaded." }, dark: false } */
  function init(opt) {
    if (typeof document === "undefined" || init.done) return;
    init.done = true;
    opt = opt || {};
    var sel = opt.sel || "a[data-r]", base = opt.base || "/study/", txt = opt.text || {};
    var st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
    var pop = document.createElement("div");
    pop.className = "refpop" + (opt.dark ? " rp-auto" : ""); pop.id = "refpop"; pop.setAttribute("role", "tooltip"); pop.hidden = true;
    document.body.appendChild(pop);
    var cache = {}, cur = null, showT = 0, hideT = 0, lastTouch = 0, seq = 0;

    function get(dir, g) {
      var lim = g.v1 ? 0 : 6;   // a whole chapter: its first verses
      var k = dir + "|" + g.id + "|" + g.c1 + "|" + g.v1 + "|" + g.c2 + "|" + g.v2;
      if (cache[k]) return cache[k];
      var q = base + "passage.php?t=" + dir + "&b=" + encodeURIComponent(g.id) + "&c=" + g.c1 + "&v=" + (g.v1 || 1) +
        "&c2=" + (lim ? g.c1 : g.c2) + "&v2=" + (lim || g.v2);
      cache[k] = fetch(q).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).catch(function () {
        // no PHP (a local preview): the whole book file
        return fetch(base + dir + "/" + g.id + ".json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (bk) {
          var vs = [];
          for (var c = g.c1; c <= (lim ? g.c1 : g.c2); c++) {
            var ch = bk[String(c)] || {};
            Object.keys(ch).map(Number).sort(function (a, b) { return a - b; }).forEach(function (v) {
              if (c === g.c1 && v < (g.v1 || 1)) return;
              if (c === (lim ? g.c1 : g.c2) && (lim || g.v2) && v > (lim || g.v2)) return;
              if (vs.length < 40) vs.push({ c: c, v: v, t: ch[v] });
            });
          }
          if (!vs.length) throw new Error("none");
          return { verses: vs, more: false };
        });
      }).then(function (d) { if (lim) d.more = true; return d; });
      cache[k].catch(function () { delete cache[k]; });
      return cache[k];
    }
    // footnotes of our own Bibles (<dir>/notes.json)
    function notes(dir) {
      if (!/^[a-z]{2,3}lv$/.test(dir)) return Promise.resolve({});
      if (!cache["n|" + dir]) cache["n|" + dir] = fetch(base + dir + "/notes.json").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; });
      return cache["n|" + dir];
    }
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    function place(a) {
      var r = a.getBoundingClientRect(), pw = pop.offsetWidth, ph = pop.offsetHeight;
      var x = Math.max(8, Math.min(r.left + window.scrollX, window.scrollX + document.documentElement.clientWidth - pw - 8));
      var y = r.top - ph - 8 >= 0 ? r.top + window.scrollY - ph - 6 : r.bottom + window.scrollY + 6;
      pop.style.left = x + "px"; pop.style.top = y + "px";
    }
    function show(a) {
      clearTimeout(hideT);
      if (cur === a && !pop.hidden) return;
      var g = parseR(a.getAttribute("data-r")); if (!g) return;
      var b = opt.bible ? opt.bible() : { dir: "kjv", label: "KJV" };
      if (!b || !b.dir) return;
      if (cur) cur.removeAttribute("aria-describedby");
      cur = a; a.setAttribute("aria-describedby", "refpop");
      var labOf = function (x) { return (opt.label ? opt.label(g) : a.textContent) + (x.label ? " (" + x.label + ")" : ""); }, lab = labOf(b);
      var go = opt.href ? opt.href(g, a) : a.getAttribute("href");
      var foot = go ? '<a class="rp-go" href="' + esc(go) + '">' + esc(txt.open || "Open in Study Tools") + " →</a>" : "";
      pop.innerHTML = "<h5>" + esc(lab) + '</h5><div class="rp-t"><p class="rp-more">…</p></div>' + foot;
      pop.hidden = false; place(a);
      var my = ++seq;
      // a Bible may lack the book (a New Testament only): then the next one the page offers (b.next) is tried
      var tries = [b].concat(b.next || []), used = b, load = function (i) {
        return get(tries[i].dir, g).then(function (d) { used = tries[i]; return notes(used.dir).then(function (n) { d.nb = n[g.id] || {}; return d; }); }, function (e) { if (i + 1 < tries.length) return load(i + 1); throw e; });
      };
      load(0).then(function (d) {
        if (my !== seq) return;
        if (used !== b) pop.querySelector("h5").textContent = labOf(used);
        var multiC = d.verses[0].c !== d.verses[d.verses.length - 1].c;
        pop.querySelector(".rp-t").innerHTML = d.verses.map(function (x) {
          return "<p><sup>" + (multiC ? x.c + ":" : "") + x.v + "</sup>" + esc(x.t) + (d.nb[x.c + ":" + x.v] ? "<sup>*</sup><small>* " + esc(d.nb[x.c + ":" + x.v]) + "</small>" : "") + "</p>";
        }).join("") + (d.more ? '<p class="rp-more">' + esc(txt.more || "…") + "</p>" : "");
        place(a);
      }, function () {
        if (my !== seq) return;
        pop.querySelector(".rp-t").innerHTML = '<p class="rp-more">' + esc(txt.err || "The text could not be loaded.") + "</p>";
      });
    }
    function hide() { seq++; pop.hidden = true; if (cur) cur.removeAttribute("aria-describedby"); cur = null; }
    function hideSoon() { clearTimeout(showT); clearTimeout(hideT); hideT = setTimeout(hide, 220); }
    function target(e) { var t = e.target; return t && t.closest ? t.closest(sel) : null; }

    document.addEventListener("pointerdown", function (e) { if (e.pointerType === "touch" || e.pointerType === "pen") lastTouch = Date.now(); }, true);
    document.addEventListener("touchstart", function () { lastTouch = Date.now(); }, { capture: true, passive: true });
    document.addEventListener("mouseover", function (e) {
      if (Date.now() - lastTouch < 800) return;
      var a = target(e);
      if (a) { clearTimeout(hideT); clearTimeout(showT); showT = setTimeout(function () { show(a); }, 250); }
      else if (pop.contains(e.target)) clearTimeout(hideT);
    });
    document.addEventListener("mouseout", function (e) {
      if (Date.now() - lastTouch < 800) return;
      if (target(e) || pop.contains(e.target)) hideSoon();
    });
    // a phone has no hover: the first tap shows the verses, a second tap (or "Open") follows the link
    document.addEventListener("click", function (e) {
      var a = target(e);
      if (a && Date.now() - lastTouch < 800 && cur !== a) { e.preventDefault(); e.stopImmediatePropagation(); show(a); return; }
      if (!a && !pop.contains(e.target) && !pop.hidden) hide();
      if (pop.contains(e.target) && e.target.closest(".rp-go")) setTimeout(hide, 0);
    }, true);
    document.addEventListener("focusin", function (e) { if (Date.now() - lastTouch < 800) return; var a = target(e); if (a) show(a); else if (!pop.contains(e.target)) hideSoon(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !pop.hidden) hide(); });
    window.addEventListener("resize", function () { if (!pop.hidden) hide(); });
  }

  var api = { scanner: scanner, names: namesFor, commNames: commNames, commScanner: commScanner, commFix: commFix, linkify: linkify, init: init, parse: parseR, books: BOOKS, en: EN };
  if (typeof module === "object" && module.exports) module.exports = api; else root.RHWPop = api;
})(typeof self !== "undefined" ? self : this);
