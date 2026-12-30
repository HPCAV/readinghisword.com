#!/usr/bin/env python3
"""Marks up the Study Tools' four stand-alone pages for pages.js, so they show in the reader's language.

    study_pages.py <folder with the live search.html, harmony.html, commentary.html, mcheyne.html> <study folder to write> <stamp>

Adds: the full language menu (build/langs.json), data-p / data-ph / data-pbook marks, pages.js, today's stamps.
The wording is in build/islands/<code>.json; scripts/pages_data.mjs turns it into study/data/pages/<code>.json."""
import sys, os, re, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT, V = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/', sys.argv[3]
LANGS = json.load(open(ROOT + '/build/langs.json'))['langs']
TAGS = {'pt': 'pt-BR', 'zh': 'zh-Hans', 'zh-TW': 'zh-Hant-TW'}
IDS = "Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev".split()
SLUGS = "genesis exodus leviticus numbers deuteronomy joshua judges ruth 1-samuel 2-samuel 1-kings 2-kings 1-chronicles 2-chronicles ezra nehemiah esther job psalms proverbs ecclesiastes song-of-songs isaiah jeremiah lamentations ezekiel daniel hosea joel amos obadiah jonah micah nahum habakkuk zephaniah haggai zechariah malachi matthew mark luke john acts romans 1-corinthians 2-corinthians galatians ephesians philippians colossians 1-thessalonians 2-thessalonians 1-timothy 2-timothy titus philemon hebrews james 1-peter 2-peter 1-john 2-john 3-john jude revelation".split()
ID = dict(zip(SLUGS, IDS))
low = str.lower
en = LANGS[0]
MENU = ('<details class="lang-menu" id="langMenu"><summary aria-label="Language / Idioma" title="Language / Idioma">%s<span class="car" aria-hidden="true">▾</span></summary><div class="lang-pop">' % en['flag'] +
  ''.join('<a href="%s" lang="%s" data-setlang="%s"%s>%s<span>%s</span></a>' % ('/' if l['code'] == 'en' else '/' + low(l['code']) + '/', TAGS.get(l['code'], l['code']), l['code'],
    ' aria-current="true"' if l['code'] == 'en' else '', l['flag'], html.escape(l['name'])) for l in LANGS) + '</div></details>')

def sub(t, a, b, n=1):
    assert t.count(a) >= 1, a[:90]
    return t.replace(a, b) if n == 0 else t.replace(a, b, n)

def common(t, extra_js=''):
    t = re.sub(r'<details class="lang-menu".*?</details>', lambda m: MENU, t, flags=re.S)
    assert t.count('class="lang-menu"') == 1
    t = re.sub(r'<span(?: data-i="brand")?>Reading His Word</span>', '<span data-p="nav.brand">Reading His Word</span>', t, count=1)
    t = re.sub(r'<span class="study-badge"[^>]*>', '<span class="study-badge" data-p="nav.badge">', t)
    t = re.sub(r'<span class="tagline"[^>]*>', '<span class="tagline" data-p="nav.tagline">', t)
    for href, key in (('/', 'home'), ('/study/', 'studyTools'), ('/lessons/', 'lessons'), ('/sermons/', 'sermons'), ('/about/', 'about')):
        t, n = re.subn(r'<a href="%s"((?: class="active" aria-current="page")?)[^>]*>([^<]+)</a>' % re.escape(href),
                       lambda m: '<a href="%s"%s%s data-p="nav.%s">%s</a>' % (href, m[1], '' if key == 'studyTools' else ' data-home="%s"' % href, key, m[2]), t, count=1)
        assert n == 1, key
    t = re.sub(r'<blockquote class="psalm">\s*<p>(.*?)</p>\s*<cite>(.*?)</cite>', r'<blockquote class="psalm">\n      <p data-p="nav.psalm">\1</p>\n      <cite data-p="nav.psalmCite">\2</cite>', t, flags=re.S)
    t = t.replace('<p class="cc0">', '<p class="cc0" data-ph="nav.cc0">')
    t = re.sub(r'style\.css\?v=[^"]+', 'style.css?v=20261226nv1', t)
    return t

def links(t):   # <a href="/study/#/luke/1/1">Luke 1:1–4</a> in tables
    return re.sub(r'<a href="(/study/#/([a-z0-9-]+)/[^"]*)">', lambda m: '<a href="%s" data-pbook="%s">' % (m[1], ID[m[2]]), t)

PJS = '<script src="/study/pages.js?v=%s"></script>\n' % V

t = common(open(SRC + 'search.html').read())
t = sub(t, '<a href="/study/">Bible study</a> › Search</p>\n<h1>Search</h1>', '<a href="/study/" data-p="search.crumb">Bible study</a> › <span data-p="search.title">Search</span></p>\n<h1 data-p="search.title">Search</h1>')
t = re.sub(r'<script src="search\.js[^"]*"></script>', PJS + '<script src="search.js?v=%s"></script>' % V, t)
open(OUT + 'search.html', 'w').write(t)

t = common(open(SRC + 'harmony.html').read())
i = t.index('<main'); j = t.index('</main'); m = t[i:j]
m = sub(m, '<h1>', '<h1 data-p="har.title">'); m = sub(m, '<p class="lede">', '<p class="lede" data-p="har.lead">'); m = sub(m, '<p class="note">Sections', '<p class="note" data-ph="har.note">Sections')
c = [0]
def part(x): c[0] += 1; return '<h2 data-p="har.p%d">' % c[0]
m = re.sub('<h2>', part, m)
d = [0]
def nt(x): d[0] += 1; return '</h2><p class="note" data-p="har.n%d">' % d[0]
m = re.sub(r'</h2><p class="note">', nt, m)
m = m.replace('<th>Section</th>', '<th data-p="har.thSection">Section</th>')
for a, b in (('Matthew', 'Mat'), ('Mark', 'Mrk'), ('Luke', 'Luk'), ('John', 'Jhn')): m = m.replace('<th>%s</th>' % a, '<th data-pbook="%s">%s</th>' % (b, a))
m = re.sub(r'(<tr id="s([^"]+)"><td>[^<]*</td><td>)(.*?)(<br><small>|</td>)', lambda x: '%s<span data-p="har.s%s">%s</span>%s' % (x[1], x[2], x[3], x[4]), m, flags=re.S)
t = t[:i] + links(m) + t[j:]
t = sub(t, '<script>if ("serviceWorker"', PJS + '<script>if ("serviceWorker"')
open(OUT + 'harmony.html', 'w').write(t)

t = common(open(SRC + 'mcheyne.html').read())
i = t.index('<main'); j = t.index('</main'); m = t[i:j]
m = sub(m, '<h1>', '<h1 data-p="mch.title">'); m = sub(m, '<p class="lede">', '<p class="lede" data-p="mch.lead">')
# the note repeated the line above it; it keeps only the link
m = re.sub(r'<p class="note">Robert Murray.*?(<a href="#today" id="todayLink")>(.*?)</a>\.</p>', r'<p class="note">\1 data-p="mch.today">\2</a></p>', m, flags=re.S)
m = m.replace('<th>Day</th>', '<th data-p="mch.day">Day</th>').replace('<th>Family</th>', '<th data-p="mch.family">Family</th>').replace('<th>Secret</th>', '<th data-p="mch.secret">Secret</th>')
M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
m, n = re.subn(r'<td>([A-Z][a-z]{2}) (\d+)</td>', lambda x: '<td data-pday="%d-%s">%s %s</td>' % (M.index(x[1]) + 1, x[2], x[1], x[2]), m); assert n == 365, n
t = t[:i] + links(m) + t[j:]
t = sub(t, '<script>if ("serviceWorker"', PJS + '<script>if ("serviceWorker"')
os.makedirs(OUT + 'plans', exist_ok=True); open(OUT + 'plans/mcheyne.html', 'w').write(t)

t = common(open(SRC + 'commentary.html').read())
t = sub(t, '<a href="./">Bible study</a>', '<a href="./" data-p="comm.crumb">Bible study</a>')
t = re.sub(r'(<a id="caPrev2?"[^>]*)>', r'\1 data-p="comm.prevCh">', t); t = re.sub(r'(<a id="caNext2?"[^>]*)>', r'\1 data-p="comm.nextCh">', t)
t = sub(t, 'id="caPrint">', 'id="caPrint" data-p="comm.print">'); t = sub(t, '<p class="loading">Loading…</p>', '<p class="loading" data-p="comm.loading">Loading…</p>')
t, n = re.subn(r'<script[^>]*src="[^"]*commentary\.js[^"]*"[^>]*></script>', PJS + '<script src="commentary.js?v=%s" defer></script>' % V, t); assert n == 1, n
t = re.sub(r'<script src="i18n\.js[^"]*"[^>]*></script>\n?', '', t)   # pages.js does its work here, in a hundredth of the size
open(OUT + 'commentary.html', 'w').write(t)
print('ok')
