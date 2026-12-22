"""The Study Tools top bar, identical to the main site's header (Dick, Dec 17, 2026:
"I do not like how the menu bar at the top changes proportions and position when we go to the
study tools sub-site").

The main site's header (build/build.mjs layout()) is the reference: the same lamp-over-book image,
wordmark and tagline in each language, the same five links and the same no-JavaScript language menu
(<details class="lang-menu">). Study pages add only the small "Study" tag after the wordmark, which
/study/style.css takes out of the flow so it never moves anything.

    from study_header import restyle      # rewrite an existing Study Tools page's <header class="masthead">
    html = restyle(html)

The language data below is copied from the built main site (_site/<lang>/index.html); refresh it
if the main site's header strings change.
"""
import html as _html
import json
import re

DATA = json.loads(r'''{
"langs": [
{
"code": "en",
"html": "en",
"name": "English",
"flag": "<svg viewBox=\"0 0 60 30\" width=\"21\" height=\"14\" preserveAspectRatio=\"xMidYMid slice\" aria-hidden=\"true\"><clipPath id=\"rhwUkA\"><path d=\"M0 0v30h60V0z\"/></clipPath><clipPath id=\"rhwUkB\"><path d=\"M30 15h30v15zv15H0zH0V0zV0h30z\"/></clipPath><g clip-path=\"url(#rhwUkA)\"><path d=\"M0 0v30h60V0z\" fill=\"#012169\"/><path d=\"M0 0l60 30m0-30L0 30\" stroke=\"#fff\" stroke-width=\"6\"/><path d=\"M0 0l60 30m0-30L0 30\" clip-path=\"url(#rhwUkB)\" stroke=\"#C8102E\" stroke-width=\"4\"/><path d=\"M30 0v30M0 15h60\" stroke=\"#fff\" stroke-width=\"10\"/><path d=\"M30 0v30M0 15h60\" stroke=\"#C8102E\" stroke-width=\"6\"/></g></svg>",
"home": "/"
},
{
"code": "es",
"html": "es",
"name": "Español",
"flag": "<svg viewBox=\"0 0 19 13\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"19\" height=\"13\" fill=\"#aa151b\"/><rect y=\"3.25\" width=\"19\" height=\"6.5\" fill=\"#f1bf00\"/></svg>",
"home": "/es/"
},
{
"code": "pt-PT",
"html": "pt-PT",
"name": "Português (Portugal)",
"flag": "<svg viewBox=\"0 0 30 20\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"30\" height=\"20\" fill=\"#da291c\"/><rect width=\"12\" height=\"20\" fill=\"#046a38\"/><circle cx=\"12\" cy=\"10\" r=\"3.6\" fill=\"#ffe900\"/><path d=\"M10.2 8.4h3.6v2.7a1.8 1.8 0 0 1-3.6 0z\" fill=\"#fff\" stroke=\"#da291c\" stroke-width=\".6\"/></svg>",
"home": "/pt-pt/"
},
{
"code": "pt",
"html": "pt-BR",
"name": "Português (Brasil)",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" fill=\"#009c3b\"/><path d=\"M10.5 1.6 19 7l-8.5 5.4L2 7z\" fill=\"#ffdf00\"/><circle cx=\"10.5\" cy=\"7\" r=\"3.1\" fill=\"#002776\"/><path d=\"M7.5 6.3c2-.5 4.2-.2 5.9.9\" stroke=\"#fff\" stroke-width=\".55\" fill=\"none\"/></svg>",
"home": "/pt/"
},
{
"code": "fr",
"html": "fr",
"name": "Français",
"flag": "<svg viewBox=\"0 0 19 13\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"19\" height=\"13\" fill=\"#ce1126\"/><rect width=\"12.67\" height=\"13\" fill=\"#fff\"/><rect width=\"6.33\" height=\"13\" fill=\"#002654\"/></svg>",
"home": "/fr/"
},
{
"code": "it",
"html": "it",
"name": "Italiano",
"flag": "<svg viewBox=\"0 0 3 2\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"3\" height=\"2\" fill=\"#ce2b37\"/><rect width=\"2\" height=\"2\" fill=\"#fff\"/><rect width=\"1\" height=\"2\" fill=\"#009246\"/></svg>",
"home": "/it/"
},
{
"code": "de",
"html": "de",
"name": "Deutsch",
"flag": "<svg viewBox=\"0 0 19 13\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"19\" height=\"13\" fill=\"#000\"/><rect y=\"4.33\" width=\"19\" height=\"4.34\" fill=\"#dd0000\"/><rect y=\"8.67\" width=\"19\" height=\"4.33\" fill=\"#ffce00\"/></svg>",
"home": "/de/"
},
{
"code": "nl",
"html": "nl",
"name": "Nederlands",
"flag": "<svg viewBox=\"0 0 9 6\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"9\" height=\"6\" fill=\"#21468b\"/><rect width=\"9\" height=\"4\" fill=\"#fff\"/><rect width=\"9\" height=\"2\" fill=\"#ae1c28\"/></svg>",
"home": "/nl/"
},
{
"code": "pl",
"html": "pl",
"name": "Polski",
"flag": "<svg viewBox=\"0 0 8 5\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"8\" height=\"5\" fill=\"#dc143c\"/><rect width=\"8\" height=\"2.5\" fill=\"#fff\"/></svg>",
"home": "/pl/"
},
{
"code": "uk",
"html": "uk",
"name": "Українська",
"flag": "<svg viewBox=\"0 0 19 13\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"19\" height=\"13\" fill=\"#ffd700\"/><rect width=\"19\" height=\"6.5\" fill=\"#0057b7\"/></svg>",
"home": "/uk/"
},
{
"code": "ru",
"html": "ru",
"name": "Русский",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fff\"/><path d=\"M0 4.67h21v4.67H0z\" fill=\"#0083D6\"/></svg>",
"home": "/ru/"
},
{
"code": "ht",
"html": "ht",
"name": "Kreyòl ayisyen",
"flag": "<svg viewBox=\"0 0 20 12\" width=\"21\" height=\"14\" preserveAspectRatio=\"none\" aria-hidden=\"true\"><rect width=\"20\" height=\"6\" fill=\"#00209f\"/><rect y=\"6\" width=\"20\" height=\"6\" fill=\"#d21034\"/><rect x=\"7\" y=\"3.6\" width=\"6\" height=\"4.8\" fill=\"#fff\"/><path d=\"M8.2 7.6h3.6l-.4-1.2H8.6z\" fill=\"#016a16\"/><path d=\"M10 4.4v2\" stroke=\"#016a16\" stroke-width=\".5\"/></svg>",
"home": "/ht/"
},
{
"code": "sw",
"html": "sw",
"name": "Kiswahili",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#1a1a1a\"/><text x=\"10.5\" y=\"10.9\" font-size=\"10.55\" text-anchor=\"middle\" fill=\"#fcd116\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"sw\">SW</text></svg>",
"home": null
},
{
"code": "am",
"html": "am",
"name": "አማርኛ",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fcdd09\"/><path d=\"M2 0h17a2 2 0 0 1 2 2v0.4H0V2a2 2 0 0 1 2-2z\" fill=\"#078930\"/><path d=\"M0 11.6h21V12a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z\" fill=\"#da121a\"/><text x=\"10.5\" y=\"9.1\" font-size=\"6.13\" text-anchor=\"middle\" fill=\"#0f47af\" font-family=\"Inter, 'Noto Sans Ethiopic', 'Nyala', 'Ebrima', 'Kefa', sans-serif\" font-weight=\"700\" lang=\"am\">አማርኛ</text></svg>",
"home": "/am/"
},
{
"code": "yo",
"html": "yo",
"name": "Yorùbá",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fff\"/><path d=\"M2 0h3.25v14H2a2 2 0 0 1-2-2V2a2 2 0 0 1 2-2z\" fill=\"#008751\"/><path d=\"M15.75 0H19a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-3.25z\" fill=\"#008751\"/><text x=\"10.5\" y=\"9.55\" font-size=\"7\" text-anchor=\"middle\" fill=\"#008751\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"yo\">YO</text></svg>",
"home": "/yo/"
},
{
"code": "ha",
"html": "ha",
"name": "Hausa",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#e05206\"/><text x=\"10.5\" y=\"10.1\" font-size=\"7.91\" text-anchor=\"middle\" fill=\"#ffffff\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"ha\">HA</text></svg>",
"home": "/ha/"
},
{
"code": "ln",
"html": "ln",
"name": "Lingála",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#007fff\"/><text x=\"10.5\" y=\"10.1\" font-size=\"7.91\" text-anchor=\"middle\" fill=\"#f7d618\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"ln\">LN</text></svg>",
"home": "/ln/"
},
{
"code": "ar",
"html": "ar",
"name": "العربية",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#007a3d\"/><text x=\"10.5\" y=\"9.6\" font-size=\"8.57\" text-anchor=\"middle\" fill=\"#ffffff\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"ar\">عربي</text></svg>",
"home": "/ar/"
},
{
"code": "ug",
"html": "ug",
"name": "ئۇيغۇرچە",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#0099D8\"/><text x=\"10.5\" y=\"9.3\" font-size=\"7.2\" text-anchor=\"middle\" fill=\"#ffffff\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"ug\">ئۇيغۇر</text></svg>",
"home": "/ug/"
},
{
"code": "uz",
"html": "uz",
"name": "Oʻzbekcha",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fff\"/><path d=\"M2 0h17a2 2 0 0 1 2 2v0.4H0V2a2 2 0 0 1 2-2z\" fill=\"#0099b5\"/><path d=\"M0 11.6h21v0.4a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z\" fill=\"#1eb53a\"/><path d=\"M0 2.4h21v0.45H0zM0 11.15h21v0.45H0z\" fill=\"#ce1126\"/><text x=\"10.5\" y=\"9.7\" font-size=\"7.4\" text-anchor=\"middle\" fill=\"#0072a3\" font-family=\"Inter, 'Noto Sans', sans-serif\" font-weight=\"700\" lang=\"uz\">UZ</text></svg>",
"home": "/uz/"
},
{
"code": "kk",
"html": "kk",
"name": "Қазақша",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#00afca\"/><text x=\"10.5\" y=\"9.7\" font-size=\"7.4\" text-anchor=\"middle\" fill=\"#fec50c\" font-family=\"Inter, 'Noto Sans', sans-serif\" font-weight=\"700\" lang=\"kk\">ҚАЗ</text></svg>",
"home": "/kk/"
},
{
"code": "ky",
"html": "ky",
"name": "Кыргызча",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#e8112d\"/><text x=\"10.5\" y=\"9.7\" font-size=\"7.4\" text-anchor=\"middle\" fill=\"#ffef00\" font-family=\"Inter, 'Noto Sans', sans-serif\" font-weight=\"700\" lang=\"ky\">КЫР</text></svg>",
"home": "/ky/"
},
{
"code": "tg",
"html": "tg",
"name": "Тоҷикӣ",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fff\"/><path d=\"M2 0h17a2 2 0 0 1 2 2v0.4H0V2a2 2 0 0 1 2-2z\" fill=\"#cc0000\"/><path d=\"M0 11.6h21v0.4a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z\" fill=\"#006600\"/><text x=\"10.5\" y=\"9.7\" font-size=\"7.1\" text-anchor=\"middle\" fill=\"#cc0000\" font-family=\"Inter, 'Noto Sans', sans-serif\" font-weight=\"700\" lang=\"tg\">ТОҶ</text></svg>",
"home": "/tg/"
},
{
"code": "tk",
"html": "tk",
"name": "Türkmençe",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#00843d\"/><path d=\"M3 0h3.4v14H3z\" fill=\"#ca3745\"/><text x=\"13.4\" y=\"9.9\" font-size=\"7.9\" text-anchor=\"middle\" fill=\"#ffffff\" font-family=\"Inter, 'Noto Sans', sans-serif\" font-weight=\"700\" lang=\"tk\">TK</text></svg>",
"home": "/tk/"
},
{
"code": "hi",
"html": "hi",
"name": "हिन्दी",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fff\"/><path d=\"M2 0h17a2 2 0 0 1 2 2v0.3999999999999999H0V2a2 2 0 0 1 2-2z\" fill=\"#ff9933\"/><path d=\"M0 11.6h21V12a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z\" fill=\"#138808\"/><text x=\"10.5\" y=\"9.3\" font-size=\"7.45\" text-anchor=\"middle\" fill=\"#000080\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"hi\">हिन्दी</text></svg>",
"home": "/hi/"
},
{
"code": "ta",
"html": "ta",
"name": "தமிழ்",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fff\"/><path d=\"M2 0h17a2 2 0 0 1 2 2v0.3999999999999999H0V2a2 2 0 0 1 2-2z\" fill=\"#ff9933\"/><path d=\"M0 11.6h21V12a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z\" fill=\"#138808\"/><text x=\"10.5\" y=\"9.2\" font-size=\"6.23\" text-anchor=\"middle\" fill=\"#000080\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"ta\">தமிழ்</text></svg>",
"home": "/ta/"
},
{
"code": "te",
"html": "te",
"name": "తెలుగు",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#fff\"/><path d=\"M2 0h17a2 2 0 0 1 2 2v0.3999999999999999H0V2a2 2 0 0 1 2-2z\" fill=\"#ff9933\"/><path d=\"M0 11.6h21V12a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z\" fill=\"#138808\"/><text x=\"10.5\" y=\"9.0\" font-size=\"6.43\" text-anchor=\"middle\" fill=\"#000080\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"te\">తెలుగు</text></svg>",
"home": "/te/"
},
{
"code": "bn",
"html": "bn",
"name": "বাংলা",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#006a4e\"/><text x=\"10.5\" y=\"9.4\" font-size=\"7.0\" text-anchor=\"middle\" fill=\"#ffffff\" font-family=\"Inter, 'Noto Sans Bengali', 'Nirmala UI', 'Kohinoor Bangla', 'Bangla Sangam MN', sans-serif\" font-weight=\"700\" lang=\"bn\">বাংলা</text></svg>",
"home": "/bn/"
},
{
"code": "my",
"html": "my",
"name": "မြန်မာ",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#8a1538\"/><text x=\"10.5\" y=\"8.9\" font-size=\"5.8\" text-anchor=\"middle\" fill=\"#fecb00\" font-family=\"Inter, 'Noto Sans Myanmar', 'Myanmar Text', 'Myanmar Sangam MN', Padauk, sans-serif\" font-weight=\"700\" lang=\"my\">မြန်မာ</text></svg>",
"home": "/my/"
},
{
"code": "zh",
"html": "zh-Hans",
"name": "简体中文",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#de2910\"/><text x=\"10.5\" y=\"10.3\" font-size=\"9.21\" text-anchor=\"middle\" fill=\"#ffde00\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"zh-Hans\">中文</text></svg>",
"home": "/zh/"
},
{
"code": "zh-TW",
"html": "zh-Hant-TW",
"name": "繁體中文",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#000095\"/><text x=\"10.5\" y=\"10.3\" font-size=\"9.21\" text-anchor=\"middle\" fill=\"#ffffff\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"zh-Hant\">繁中</text></svg>",
"home": "/zh-tw/"
},
{
"code": "ko",
"html": "ko",
"name": "한국어",
"flag": "<svg viewBox=\"-36 -24 72 48\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect x=\"-36\" y=\"-24\" width=\"72\" height=\"48\" fill=\"#fff\"/><g transform=\"rotate(-56.31)\"><path d=\"M-6-25H6M-6-22H6M-6-19H6M-6 19H6M-6 22H6M-6 25H6\" stroke=\"#000\" stroke-width=\"2\"/><path d=\"M0 17v10\" stroke=\"#fff\"/><circle r=\"12\" fill=\"#cd2e3a\"/><path d=\"M0-12A6 6 0 0 0 0 0A6 6 0 0 1 0 12A12 12 0 0 1 0-12Z\" fill=\"#0047a0\"/></g><g transform=\"rotate(-123.69)\"><path d=\"M-6-25H6M-6-22H6M-6-19H6M-6 19H6M-6 22H6M-6 25H6\" stroke=\"#000\" stroke-width=\"2\"/><path d=\"M0-23.5v3M0 17v3.5M0 23.5v3\" stroke=\"#fff\"/></g></svg>",
"home": "/ko/"
},
{
"code": "vi",
"html": "vi",
"name": "Tiếng Việt",
"flag": "<svg viewBox=\"0 0 30 20\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"30\" height=\"20\" fill=\"#ffcd00\"/><rect y=\"6.67\" width=\"30\" height=\"1.33\" fill=\"#da251d\"/><rect y=\"9.33\" width=\"30\" height=\"1.33\" fill=\"#da251d\"/><rect y=\"12\" width=\"30\" height=\"1.33\" fill=\"#da251d\"/></svg>",
"home": "/vi/"
},
{
"code": "tl",
"html": "tl",
"name": "Tagalog",
"flag": "<svg viewBox=\"0 0 21 14\" width=\"21\" height=\"14\" aria-hidden=\"true\"><rect width=\"21\" height=\"14\" rx=\"2\" fill=\"#0038A8\"/><path d=\"M0 7h21v5a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2z\" fill=\"#CE1126\"/><path d=\"M0 2A2 2 0 0 1 0.64 0.53L8.4 7L0.64 13.47A2 2 0 0 1 0 12z\" fill=\"#fff\"/><text x=\"14.7\" y=\"9.55\" font-size=\"7\" text-anchor=\"middle\" fill=\"#fff\" font-family=\"Inter, 'Noto Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans SC', 'Noto Sans TC', sans-serif\" font-weight=\"700\" lang=\"tl\">TL</text></svg>",
"home": "/tl/"
}
],
"hdr": {
"en": {
"brand": "Reading His Word",
"tagline": "Bible study tools and Sunday School lessons",
"labels": [
"Home",
"Study Tools",
"Lessons",
"Sermons",
"About"
],
"prefix": "",
"aria": "Reading His Word — Home"
},
"am": {
"brand": "ቃሉን ማንበብ",
"tagline": "የመጽሐፍ ቅዱስ ጥናት መሣሪያዎችና የሰንበት ትምህርት ቤት ትምህርቶች",
"labels": [
"መነሻ",
"የጥናት መሣሪያዎች",
"ትምህርቶች",
"ስብከቶች",
"ስለ እኛ"
],
"prefix": "/am",
"aria": "ቃሉን ማንበብ — መነሻ"
},
"ar": {
"brand": "قراءة كلمته",
"tagline": "أدوات لدراسة الكتاب المقدس ودروس مدرسة الأحد",
"labels": [
"الرئيسية",
"أدوات الدراسة",
"الدروس",
"عظات",
"عن الموقع"
],
"prefix": "/ar",
"aria": "قراءة كلمته — الرئيسية"
},
"de": {
"brand": "Sein Wort lesen",
"tagline": "Bibelstudienhilfen und Sonntagsschul-Lektionen",
"labels": [
"Startseite",
"Studienhilfen",
"Lektionen",
"Predigten",
"Über diese Seite"
],
"prefix": "/de",
"aria": "Sein Wort lesen — Startseite"
},
"es": {
"brand": "Leyendo Su Palabra",
"tagline": "Herramientas de estudio bíblico y lecciones de escuela dominical",
"labels": [
"Inicio",
"Herramientas de estudio",
"Lecciones",
"Sermones",
"Acerca de"
],
"prefix": "/es",
"aria": "Leyendo Su Palabra — Inicio"
},
"fr": {
"brand": "Lire Sa Parole",
"tagline": "Outils d’étude biblique et leçons d’école du dimanche",
"labels": [
"Accueil",
"Outils d’étude",
"Leçons",
"Sermons",
"À propos"
],
"prefix": "/fr",
"aria": "Lire Sa Parole — Accueil"
},
"hi": {
"brand": "उसका वचन पढ़ना",
"tagline": "बाइबल अध्ययन के साधन और संडे स्कूल के पाठ",
"labels": [
"मुखपृष्ठ",
"अध्ययन साधन",
"पाठ",
"उपदेश",
"परिचय"
],
"prefix": "/hi",
"aria": "उसका वचन पढ़ना — मुखपृष्ठ"
},
"ht": {
"brand": "Li Pawòl Li",
"tagline": "Zouti pou etidye Bib la ak leson Lekòl Dimanch",
"labels": [
"Akèy",
"Zouti pou etidye",
"Leson",
"Prèch",
"Apwopo"
],
"prefix": "/ht",
"aria": "Li Pawòl Li — Akèy"
},
"it": {
"brand": "Leggere la Sua Parola",
"tagline": "Strumenti di studio biblico e lezioni di scuola domenicale",
"labels": [
"Home",
"Strumenti di studio",
"Lezioni",
"Sermoni",
"Chi siamo"
],
"prefix": "/it",
"aria": "Leggere la Sua Parola — Home"
},
"ko": {
"brand": "주의 말씀 읽기",
"tagline": "성경 공부 도구와 주일학교 공과",
"labels": [
"홈",
"성경 공부 도구",
"공과",
"설교",
"소개"
],
"prefix": "/ko",
"aria": "주의 말씀 읽기 — 홈"
},
"nl": {
"brand": "Zijn Woord lezen",
"tagline": "Hulpmiddelen voor bijbelstudie en zondagsschoollessen",
"labels": [
"Startpagina",
"Studiehulpmiddelen",
"Lessen",
"Preken",
"Over deze site"
],
"prefix": "/nl",
"aria": "Zijn Woord lezen — Startpagina"
},
"pl": {
"brand": "Czytając Jego Słowo",
"tagline": "Narzędzia do studium Biblii i lekcje szkoły niedzielnej",
"labels": [
"Strona główna",
"Narzędzia do studium",
"Lekcje",
"Kazania",
"O stronie"
],
"prefix": "/pl",
"aria": "Czytając Jego Słowo — Strona główna"
},
"pt-PT": {
"brand": "Ler a Sua Palavra",
"tagline": "Ferramentas de estudo bíblico e lições da Escola Dominical",
"labels": [
"Início",
"Ferramentas de estudo",
"Lições",
"Sermões",
"Sobre"
],
"prefix": "/pt-pt",
"aria": "Ler a Sua Palavra — Início"
},
"pt": {
"brand": "Lendo a Sua Palavra",
"tagline": "Ferramentas de estudo bíblico e lições da Escola Dominical",
"labels": [
"Início",
"Ferramentas de estudo",
"Lições",
"Sermões",
"Sobre"
],
"prefix": "/pt",
"aria": "Lendo a Sua Palavra — Início"
},
"ru": {
"brand": "Читая Его Слово",
"tagline": "Инструменты для изучения Библии и уроки воскресной школы",
"labels": [
"Главная",
"Изучение Библии",
"Уроки",
"Проповеди",
"О сайте"
],
"prefix": "/ru",
"aria": "Читая Его Слово — Главная"
},
"ta": {
"brand": "அவருடைய வசனத்தை வாசித்தல்",
"tagline": "வேதாகம ஆய்வுக் கருவிகளும் ஞாயிறு பள்ளிப் பாடங்களும்",
"labels": [
"முகப்பு",
"ஆய்வுக் கருவிகள்",
"பாடங்கள்",
"பிரசங்கங்கள்",
"அறிமுகம்"
],
"prefix": "/ta",
"aria": "அவருடைய வசனத்தை வாசித்தல் — முகப்பு"
},
"te": {
"brand": "ఆయన వాక్యాన్ని చదవడం",
"tagline": "బైబిల్ అధ్యయన సాధనాలు, ఆదివారం బడి పాఠాలు",
"labels": [
"హోమ్",
"అధ్యయన సాధనాలు",
"పాఠాలు",
"ప్రసంగాలు",
"మా గురించి"
],
"prefix": "/te",
"aria": "ఆయన వాక్యాన్ని చదవడం — హోమ్"
},
"tl": {
"brand": "Pagbasa ng Kanyang Salita",
"tagline": "Mga kagamitan sa pag-aaral ng Bibliya at mga aralin sa Sunday School",
"labels": [
"Home",
"Mga Kagamitan sa Pag-aaral",
"Mga Aralin",
"Mga Sermon",
"Tungkol sa Amin"
],
"prefix": "/tl",
"aria": "Pagbasa ng Kanyang Salita — Home"
},
"uk": {
"brand": "Читаючи Його Слово",
"tagline": "Інструменти для вивчення Біблії та уроки недільної школи",
"labels": [
"Головна",
"Інструменти для вивчення",
"Уроки",
"Проповіді",
"Про сайт"
],
"prefix": "/uk",
"aria": "Читаючи Його Слово — Головна"
},
"vi": {
"brand": "Đọc Lời Ngài",
"tagline": "Công cụ học Kinh Thánh và bài học Trường Chúa Nhật",
"labels": [
"Trang chủ",
"Công cụ học Kinh Thánh",
"Bài học",
"Bài giảng",
"Giới thiệu"
],
"prefix": "/vi",
"aria": "Đọc Lời Ngài — Trang chủ"
},
"yo": {
"brand": "Kíka Ọ̀rọ̀ Rẹ̀",
"tagline": "Irinṣẹ́ ìkẹ́kọ̀ọ́ Bíbélì àti ẹ̀kọ́ Ilé-ẹ̀kọ́ Ọjọ́ Ìsinmi",
"labels": [
"Ojú-ìwé àkọ́kọ́",
"Irinṣẹ́ Ìkẹ́kọ̀ọ́ Bíbélì",
"Àwọn Ẹ̀kọ́",
"Ìwàásù",
"Nípa Wa"
],
"prefix": "/yo",
"aria": "Kíka Ọ̀rọ̀ Rẹ̀ — Ojú-ìwé àkọ́kọ́"
},
"zh-TW": {
"brand": "讀祂的話語",
"tagline": "研經工具與主日學課程",
"labels": [
"首頁",
"研經工具",
"課程",
"講道",
"關於本站"
],
"prefix": "/zh-tw",
"aria": "讀祂的話語 — 首頁"
},
"zh": {
"brand": "读祂的话语",
"tagline": "研经工具与主日学课程",
"labels": [
"首页",
"研经工具",
"课程",
"讲道",
"关于本站"
],
"prefix": "/zh",
"aria": "读祂的话语 — 首页"
},
"sw": {
"brand": "Kusoma Neno Lake",
"tagline": "Vifaa vya kujifunza Biblia na masomo ya Shule ya Jumapili",
"labels": [
"Nyumbani",
"Zana za Kujifunza Biblia",
"Masomo",
"Mahubiri",
"Kuhusu"
],
"prefix": "",
"aria": "Kusoma Neno Lake — Nyumbani"
},
"ug": {
"brand": "ئۇنىڭ سۆز-كالامىنى ئوقۇش",
"tagline": "مۇقەددەس كىتاب ئۆگىنىش قوراللىرى ۋە يەكشەنبە مەكتىپى دەرسلىرى",
"labels": [
"باش بەت",
"ئۆگىنىش قوراللىرى",
"دەرسلەر",
"ۋەزلەر",
"بىز ھەققىدە"
],
"prefix": "/ug",
"aria": "ئۇنىڭ سۆز-كالامىنى ئوقۇش — باش بەت"
},
"ha": {
"brand": "Karatun Maganarsa",
"tagline": "Kayan nazarin Littafi Mai Tsarki da darussan Makarantar Lahadi",
"labels": [
"Gida",
"Kayan Nazari",
"Darussa",
"Wa’azozi",
"Game da mu"
],
"prefix": "/ha",
"aria": "Karatun Maganarsa — Gida"
},
"ln": {
"brand": "Kotanga Liloba na Ye",
"tagline": "Bisaleli ya boyekoli Biblia mpe mateya ya Eteyelo ya Lomingo",
"labels": [
"Lokasa ya liboso",
"Bisaleli ya Boyekoli",
"Mateya",
"Masakoli",
"Mpo na biso"
],
"prefix": "/ln",
"aria": "Kotanga Liloba na Ye — Lokasa ya liboso"
},
"bn": {
"brand": "তাঁর বাক্য পাঠ",
"tagline": "বাইবেল অধ্যয়নের সরঞ্জাম ও সানডে স্কুলের পাঠ",
"labels": [
"হোম",
"বাইবেল অধ্যয়ন সরঞ্জাম",
"পাঠ",
"উপদেশ",
"আমাদের সম্পর্কে"
],
"prefix": "/bn",
"aria": "তাঁর বাক্য পাঠ — হোম"
},
"my": {
"brand": "နှုတ်ကပတ်တော်ကို ဖတ်ရှုခြင်း",
"tagline": "ကျမ်းစာလေ့လာရေး ကိရိယာများနှင့် တနင်္ဂနွေကျောင်း သင်ခန်းစာများ",
"labels": [
"ပင်မစာမျက်နှာ",
"ကျမ်းစာလေ့လာရေး ကိရိယာများ",
"သင်ခန်းစာများ",
"တရားဒေသနာများ",
"ကျွန်ုပ်တို့အကြောင်း"
],
"prefix": "/my",
"aria": "နှုတ်ကပတ်တော်ကို ဖတ်ရှုခြင်း — ပင်မစာမျက်နှာ"
},
"uz": {
"brand": "Uning Soʻzini oʻqish",
"tagline": "Muqaddas Kitobni oʻrganish vositalari va yakshanba maktabi darslari",
"labels": [
"Bosh sahifa",
"Oʻrganish vositalari",
"Darslar",
"Vaʼzlar",
"Sayt haqida"
],
"prefix": "/uz",
"aria": "Uning Soʻzini oʻqish — Bosh sahifa"
},
"kk": {
"brand": "Оның Сөзін оқу",
"tagline": "Киелі Кітапты зерттеу құралдары және жексенбілік мектеп сабақтары",
"labels": [
"Басты бет",
"Зерттеу құралдары",
"Сабақтар",
"Уағыздар",
"Сайт туралы"
],
"prefix": "/kk",
"aria": "Оның Сөзін оқу — Басты бет"
},
"ky": {
"brand": "Анын Сөзүн окуу",
"tagline": "Ыйык Китепти изилдөө куралдары жана Жекшемби мектебинин сабактары",
"labels": [
"Башкы бет",
"Изилдөө куралдары",
"Сабактар",
"Насааттар",
"Биз жөнүндө"
],
"prefix": "/ky",
"aria": "Анын Сөзүн окуу — Башкы бет"
},
"tg": {
"brand": "Хондани Каломи Ӯ",
"tagline": "Абзорҳои омӯзиши Китоби Муқаддас ва дарсҳои мактаби якшанбегӣ",
"labels": [
"Саҳифаи асосӣ",
"Абзорҳои омӯзиш",
"Дарсҳо",
"Мавъизаҳо",
"Дар бораи мо"
],
"prefix": "/tg",
"aria": "Хондани Каломи Ӯ — Саҳифаи асосӣ"
},
"tk": {
"brand": "Onuň Sözüni okamak",
"tagline": "Mukaddes Kitaby öwreniş gurallary we Ýekşenbe mekdebiniň sapaklary",
"labels": [
"Baş sahypa",
"Öwreniş gurallary",
"Sapaklar",
"Wagyzlar",
"Saýt hakda"
],
"prefix": "/tk",
"aria": "Onuň Sözüni okamak — Baş sahypa"
}
}
}''')
LANGS = DATA["langs"]
HDR = DATA["hdr"]
NAV_KEYS = ["home", "studyTools", "lessons", "sermons", "about"]
NAV_PATHS = ["/", "/study/", "/lessons/", "/sermons/", "/about/"]


def code_of(html_lang):
    """<html lang> value → the Study Tools language code."""
    l = (html_lang or "en").lower()
    if l in ("pt-pt",): return "pt-PT"
    if l.startswith("zh-hant") or l in ("zh-tw", "zh-hk"): return "zh-TW"
    if l.startswith("zh"): return "zh"
    if l.startswith("pt"): return "pt"
    base = l.split("-")[0]
    return base if base in HDR else "en"


def lang_menu(cur, hrefs=None, menu_id=None):
    """The main site's language menu. hrefs maps a language code to its page; languages without one
    go to that language's home page on the main site (as the main site does), or are left out when
    the main site has no such language."""
    hrefs = hrefs or {}
    curl = next((l for l in LANGS if l["code"] == cur), LANGS[0])
    items = []
    for l in LANGS:
        href = hrefs.get(l["code"]) or l["home"]
        if not href: continue
        items.append('<a href="%s" lang="%s" hreflang="%s" data-setlang="%s"%s>%s<span>%s</span></a>' % (
            _html.escape(href), l["html"], l["html"], l["code"], ' aria-current="true"' if l["code"] == cur else "", l["flag"], _html.escape(l["name"])))
    return ('<details class="lang-menu"%s><summary aria-label="Language / Idioma: %s" title="Language / Idioma">%s<span class="car" aria-hidden="true">▾</span></summary>'
            '<div class="lang-pop">%s</div></details>') % (' id="%s"' % menu_id if menu_id else "", _html.escape(curl["name"]), curl["flag"], "".join(items))


def header_inner(cur="en", active="studyTools", badge="Study", hrefs=None, js=False, brand_href="/study/",
                 brand_aria=None, nav_aria=None, badge_key=True):
    """The inner bar (<div class="wrap masthead-inner">…</div>). js=True adds the data-i hooks that
    /study/i18n.js uses to translate the bar and its language menu in place."""
    h = HDR.get(cur) or HDR["en"]
    e = _html.escape
    pre = h["prefix"]
    links = []
    for key, path, label in zip(NAV_KEYS, NAV_PATHS, h["labels"]):
        # every language has its own /sermons/ page, even one without its own home page yet (Swahili)
        href = path if path == "/study/" else ("/" + cur.lower() if key == "sermons" and not pre and cur != "en" else pre) + path
        attrs = ' class="active" aria-current="page"' if key == active else ""
        if js: attrs += ' data-i="%s"%s' % (key, ' data-i-href="%s"' % path if path != "/study/" else "")
        links.append('<a href="%s"%s>%s</a>' % (href, attrs, e(label)))
    di = (lambda k: ' data-i="%s"' % k) if js else (lambda k: "")
    aria = brand_aria or "%s — %s" % (h["brand"], badge)
    return (
        '<div class="wrap masthead-inner">\n'
        '    <a class="brand" href="%s" aria-label="%s"%s>\n'
        '      <img class="brand-mark" src="/favicon.svg" alt="" width="38" height="38">\n'
        '      <span class="brand-text"><span class="wordmark"><span%s>%s</span><span class="study-badge"%s>%s</span></span><span class="tagline"%s>%s</span></span>\n'
        '    </a>\n'
        '    <nav class="sitenav" aria-label="%s"%s>\n'
        '      %s\n'
        '      %s\n'
        '    </nav>\n'
        '  </div>') % (
        brand_href, e(aria), ' data-i-aria="brandAria"' if js else "",
        di("brand"), e(h["brand"]), di("badge") if badge_key else "", e(badge), di("tagline"), e(h["tagline"]),
        e(nav_aria or h["brand"]), ' data-i-aria="brand"' if js else "",
        "\n      ".join(links), lang_menu(cur, hrefs, "langMenu" if js else None))


_HEAD = re.compile(r'<header class="masthead">\s*<div class="wrap masthead-inner">.*?(?=\s*(?:<!-- \[PWA\]|<nav class="appnav"|</header>))', re.S)


def restyle(page):
    """Rewrite an old-style Study Tools page's bar into the main site's bar. Keeps the page's
    language, active link, "Study" tag, brand link and (for pages translated by i18n.js) its hooks.
    A page that lists its other languages in <p class="bio-langs"> gets those pages in its menu."""
    m = _HEAD.search(page)
    if not m: return page
    old = m.group(0)
    lang = re.search(r'<html[^>]*\blang="([^"]+)"', page)
    cur = code_of(lang.group(1) if lang else "en")
    js = 'data-i="brand"' in old or 'id="langMenu"' in old
    b = re.search(r'<span class="study-badge"[^>]*>(.*?)</span>', old)
    badge = _html.unescape(b.group(1)) if b else "Study"
    act = re.search(r'<a href="([^"]+)"[^>]*class="active"', old)
    active = None
    if act:
        p = act.group(1)
        p = re.sub(r'^/[a-z]{2}(?:-[a-z]{2})?(?=/)', "", p) if not p.startswith("/study/") else p
        active = dict(zip(NAV_PATHS, NAV_KEYS)).get(p)
    bh = re.search(r'<a class="brand" href="([^"]+)"', old)
    ba = re.search(r'<a class="brand"[^>]*aria-label="([^"]+)"', old)
    na = re.search(r'<nav class="sitenav" aria-label="([^"]+)"', old)
    hrefs = {}
    bl = re.search(r'<p class="bio-langs">(.*?)</p>', page, re.S)
    if bl:
        for href, l in re.findall(r'<a href="([^"]+)" lang="([^"]+)"', bl.group(1)):
            hrefs[code_of(l) if l not in ("pt-PT", "zh-TW") else l] = href
        here = re.search(r'<link rel="canonical" href="https://readinghisword\.com([^"]+)"', page)
        if here and cur not in hrefs: hrefs[cur] = here.group(1)
    new = '<header class="masthead">\n  ' + header_inner(
        cur, active, badge, hrefs or None, js, bh.group(1) if bh else "/study/",
        _html.unescape(ba.group(1)) if ba else None, _html.unescape(na.group(1)) if na else None)
    return page[:m.start()] + new + page[m.end():]
