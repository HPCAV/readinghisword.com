#!/usr/bin/env python3
"""The language menu on the Study Tools' static pages (commentator and preacher bios, translated sermons).

    study_menus.py <folder with commentators/, preachers/, sermons/ as downloaded from the live site> <output folder>

Every page gets the main site's full menu (build/langs.json), and each entry opens THE SAME PAGE in that language.
Where a language lacks it: that language's own list, never another preacher's or commentator's page.
Also: the "read in …" row and hreflang links on bios, a link from each English list to the sermons in the reader's
language, and the old bar on hi/ta/te/ko pages. Run it after adding a language or publishing sermons (Dec 30, 2026)."""
import sys, os, re, json, html, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import study_header
SRC, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
LANGS = json.load(open(os.path.join(ROOT, 'build', 'langs.json')))['langs']
TAGS = {'pt': 'pt-BR', 'zh': 'zh-Hans', 'zh-TW': 'zh-Hant-TW'}          # hreflang
EN = set(open(os.path.join(ROOT, 'scripts', 'study_menus_english.txt')).read().split())   # English sermon pages that exist
CSS = 'style.css?v=20261226nv1'
FILES = {os.path.relpath(f, SRC) for f in glob.glob(SRC + '**/*.html', recursive=True)}
low = lambda c: c.lower()
page = lambda s, c, n: f'{s}/{n}' if c == 'en' else f'{s}/{low(c)}/{n}'

def url(s, c, n):
    """Where language c's menu entry goes from page n of section s."""
    p = '' if c == 'en' else '/' + low(c)
    q = page(s, c, n)
    web = lambda x: '/study/' + re.sub(r'(^|/)index\.html$', r'\1', x)
    if s == 'commentators': return web(q) if q in FILES else f'/study/commentators/' + ('' if c == 'en' else low(c) + '/')
    if s == 'preachers':
        if c == 'en': return web(q)
        if q in FILES: return web(q)
        if c == 'pt-PT' and page(s, 'pt', n) in FILES: return web(page(s, 'pt', n))
        return p + '/sermons/'
    b = n[:-5]
    if c == 'en':
        if b.endswith('-en'): b = b[:-3]
        for x in (b, b.rsplit('-', 1)[0]):   # the sermon, or the preacher's English list
            if x in EN: return f'/study/sermons/{x}.html'
        return '/sermons/'
    if b == 'index': return p + '/sermons/'
    for d in (c, 'pt') if c == 'pt-PT' else (c,):
        if page(s, d, n) in FILES: return web(page(s, d, n))
    if b.endswith('-en') or page(s, c, 'index.html') not in FILES: return p + '/sermons/'
    return web(page(s, c, 'index.html'))

def menu(cur, s, n):
    cl = next(l for l in LANGS if l['code'] == cur)
    a = ''.join('<a href="%s" lang="%s" hreflang="%s" data-setlang="%s"%s>%s<span>%s</span></a>' % (
        url(s, l['code'], n), TAGS.get(l['code'], l['code']), TAGS.get(l['code'], l['code']), l['code'],
        ' aria-current="true"' if l['code'] == cur else '', l['flag'], html.escape(l['name'])) for l in LANGS)
    return (f'<details class="lang-menu"><summary aria-label="Language / Idioma: {html.escape(cl["name"])}" title="Language / Idioma">{cl["flag"]}'
            f'<span class="car" aria-hidden="true">▾</span></summary><div class="lang-pop">{a}</div></details>')

H1 = {}
def h1(f):
    if f not in H1: H1[f] = re.search(r'<h1[^>]*>(.*?)</h1>', open(SRC + f).read(), re.S).group(1)
    return H1[f]

def fix(f):
    t = open(SRC + f).read(); p = f.split('/'); s, n = p[0], p[-1]
    cur = 'en' if len(p) < 3 else next(l['code'] for l in LANGS if low(l['code']) == p[1])
    if '<details class="lang-menu"' not in t: t = study_header.restyle(t)
    M = menu(cur, s, n)
    t, k = re.subn(r'<details class="lang-menu"[^>]*>.*?</details>', lambda m: M, t, count=1, flags=re.S)
    assert k == 1, f
    t = re.sub(r'(?<=[/"])style\.css\?v=\w+', CSS, t)
    if cur == 'sw': t = t.replace('Vifaa vya kujifunza Biblia na masomo ya Shule ya Jumapili', 'Zana za kujifunza Biblia na masomo ya Shule ya Jumapili')
    if s in ('commentators', 'preachers'):
        have = [l for l in LANGS if page(s, l['code'], n) in FILES or l['code'] == 'en']
        if '<p class="bio-langs">' in t:
            row = ' · '.join(f'<a href="{url(s, l["code"], n)}" lang="{TAGS.get(l["code"], l["code"])}">{html.escape(l["name"])}</a>' for l in have)
            t = re.sub(r'<p class="bio-langs">.*?</p>', lambda m: f'<p class="bio-langs">{row}</p>', t, count=1, flags=re.S)
        alts = re.findall(r'[ \t]*<link rel="alternate" hreflang="[^"]*" href="https://readinghisword\.com/study/[^>]*>\n?', t)
        if len(alts) > 5:
            i = t.index(alts[0])
            for a in alts: t = t.replace(a, '', 1)
            nl = '\n' if alts[0].endswith('\n') else ''; ind = re.match(r'[ \t]*', alts[0]).group(0)
            t = t[:i] + ''.join(f'{ind}<link rel="alternate" hreflang="{TAGS.get(l["code"], l["code"])}" href="https://readinghisword.com{url(s, l["code"], n)}">{nl}' for l in have) + t[i:]
    if s == 'preachers' and cur != 'en':
        tr = f'sermons/{p[1]}/{n}'
        if tr in FILES and f'"/study/{tr}"' not in t:
            x = f'<dd><a href="/study/sermons/{p[1]}/{n[:-5]}-en.html">'
            if x in t: t = t.replace(x, f'<dd><a href="/study/{tr}">{h1(tr)}</a> · ' + x[4:], 1)
            else: print('no row for the translated sermons:', f)
    if s == 'sermons' and n.endswith('-en.html') and cur != 'en':
        d = 'pt' if cur == 'pt-PT' else low(cur); tr = f'sermons/{d}/{n[:-8]}.html'
        if tr in FILES and f'"/study/{tr}"' not in t:
            m = re.search(r'<a class="sermon-preacher".*?</a>', t, re.S) or re.search(r'</h1>', t)
            t = t[:m.end()] + f'<p><a href="/study/{tr}">{h1(tr)}</a></p>' + t[m.end():]
    return t

if __name__ == '__main__':
    ch = 0
    for f in sorted(FILES):
        t = fix(f)
        if t != open(SRC + f).read():
            os.makedirs(os.path.dirname(OUT + f), exist_ok=True); open(OUT + f, 'w').write(t); ch += 1
    print(len(FILES), 'pages read,', ch, 'changed')
