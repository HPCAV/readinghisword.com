# The Bible-passage indexes of the nine English-language preachers' sermons in every other interface language
# (Dick, Dec 18, 2026): /study/sermons/<dir>/<id>-en.html ("-en": the sermons themselves are in English; the
# Hindi, Tamil, Telugu and Korean folders already hold translated sermons as <id>.html). Made from the built
# English indexes, not from the sources: the page chrome comes from that language's Matthew Henry page, the
# fixed strings from scripts/preachers-i18n/<code>.json ("idx", "ui"), the introduction is the preacher's blurb,
# book names come from study/i18n.js. Sermon titles stay in English (marked lang="en").
# Usage: python3 scripts/localize_sermon_index.py <dir with the English indexes: index.html, maclaren.html …>
#        <study dir with i18n.js and commentators/<dir>/henry.html> <study dir to write into>
import html, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
EN, STUDY, OUT = sys.argv[1:4]
IDS = ['spurgeon', 'maclaren', 'whitefield', 'wesley', 'moody', 'mcheyne', 'ryle', 'chrysostom', 'augustine']
LANGS = [l['code'] for l in json.load(open(os.path.join(ROOT, 'build', 'langs.json'), encoding='utf-8'))['langs']]
HL = {'pt': 'pt-BR', 'zh': 'zh-Hans', 'zh-TW': 'zh-Hant-TW'}
d = lambda c: c.lower()
en_url = lambda pid: '/study/sermons/' if pid == 'spurgeon' else f'/study/sermons/{pid}.html'
url = lambda c, pid: en_url(pid) if c == 'en' else f'/study/sermons/{d(c)}/{pid}-en.html'

# book names: English (as the indexes print them) → id → each language's name (study/i18n.js)
def js_obj(t, start):
    i = t.index('{', start); depth = 0
    for j in range(i, len(t)):
        depth += {'{': 1, '}': -1}.get(t[j], 0)
        if depth == 0: return t[i:j + 1]
t = open(os.path.join(STUDY, 'i18n.js'), encoding='utf-8').read()
BOOKS = {k: v['books'] for k, v in json.loads(js_obj(t, t.index('/*PACKS*/'))).items() if 'books' in v}
BOOKS.update(json.loads(subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify(eval("(" + process.argv[1] + ")")))', js_obj(t, t.index('var BOOKS = {'))], capture_output=True, text=True, check=True).stdout))
META = json.load(open(os.environ.get('RHW_META') or os.path.join(STUDY, 'data', 'meta.json'), encoding='utf-8'))['books']   # RHW_META: another copy of data/meta.json
SLUG = {b['slug']: b['id'] for b in META}
EN_NAME = {b['name']: b['id'] for b in META}; EN_NAME['Psalm'] = 'Psa'
BOOK_RE = re.compile(r'\b(' + '|'.join(sorted(map(re.escape, EN_NAME), key=len, reverse=True)) + r') (?=\d)')
ABOUT = json.loads(subprocess.run(['node', '--input-type=module', '-e', "import('" + os.path.join(ROOT, 'build', 'i18n.mjs') + "').then(m => process.stdout.write(JSON.stringify(Object.fromEntries(m.LANGS.map(l => [l.code, m.strings(l.code).aboutPreacher])))))"], capture_output=True, text=True, check=True).stdout)

# Russian: Synodal (Septuagint) psalm numbers first, the KJV numbers in brackets when they differ, «Псалом 22:1 (23:1)»,
# as the Russian passage box and Sermons box show them (study/app.js SYN_PSA; rusrc/bible/MAPPING.md). Rows: [Synodal psalm,
# first verse, last verse, KJV psalm, KJV first verse]; psalms not listed are numbered alike; Synodal title verses shift verses.
SYN_PSA = [[3,2,9,3,1],[4,2,9,4,1],[5,2,13,5,1],[6,2,11,6,1],[7,2,18,7,1],[8,2,10,8,1],[9,2,21,9,1],[9,22,39,10,1],[10,1,7,11,1],[11,2,9,12,1],[12,2,6,13,1],[13,1,7,14,1],[14,1,5,15,1],[15,1,11,16,1],[16,1,15,17,1],[17,2,51,18,1],[18,2,15,19,1],[19,2,10,20,1],[20,2,14,21,1],[21,2,32,22,1],[22,1,6,23,1],[23,1,10,24,1],[24,1,22,25,1],[25,1,12,26,1],[26,1,14,27,1],[27,1,9,28,1],[28,1,11,29,1],[29,2,13,30,1],[30,2,25,31,1],[31,1,11,32,1],[32,1,22,33,1],[33,2,23,34,1],[34,1,28,35,1],[35,2,13,36,1],[36,1,40,37,1],[37,2,23,38,1],[38,2,14,39,1],[39,2,18,40,1],[40,2,14,41,1],[41,2,12,42,1],[42,1,5,43,1],[43,2,27,44,1],[44,2,18,45,1],[45,2,12,46,1],[46,2,10,47,1],[47,2,15,48,1],[48,2,21,49,1],[49,1,23,50,1],[50,3,21,51,1],[51,3,11,52,1],[52,2,7,53,1],[53,3,9,54,1],[54,2,24,55,1],[55,2,14,56,1],[56,2,12,57,1],[57,2,12,58,1],[58,2,18,59,1],[59,3,14,60,1],[60,2,9,61,1],[61,2,13,62,1],[62,2,12,63,1],[63,2,11,64,1],[64,2,14,65,1],[65,1,20,66,1],[66,2,8,67,1],[67,2,36,68,1],[68,2,37,69,1],[69,2,6,70,1],[70,1,24,71,1],[71,1,20,72,1],[72,1,28,73,1],[73,1,23,74,1],[74,2,11,75,1],[75,2,13,76,1],[76,2,21,77,1],[77,1,72,78,1],[78,1,13,79,1],[79,2,20,80,1],[80,2,17,81,1],[81,1,8,82,1],[82,2,19,83,1],[83,2,13,84,1],[84,2,14,85,1],[85,1,17,86,1],[86,2,2,87,1],[86,3,7,87,3],[87,2,19,88,1],[88,2,53,89,1],[89,2,6,90,1],[89,7,17,90,7],[90,1,16,91,1],[91,2,16,92,1],[92,1,5,93,1],[93,1,23,94,1],[94,1,11,95,1],[95,1,13,96,1],[96,1,12,97,1],[97,1,9,98,1],[98,1,9,99,1],[99,1,5,100,1],[100,1,8,101,1],[101,2,29,102,1],[102,1,22,103,1],[103,1,35,104,1],[104,1,45,105,1],[105,1,48,106,1],[106,1,43,107,1],[107,2,14,108,1],[108,1,31,109,1],[109,1,7,110,1],[110,1,10,111,1],[111,1,10,112,1],[112,1,9,113,1],[113,1,8,114,1],[113,9,26,115,1],[114,1,9,116,1],[115,1,10,116,10],[116,1,2,117,1],[117,1,29,118,1],[118,1,176,119,1],[119,1,7,120,1],[120,1,8,121,1],[121,1,9,122,1],[122,1,4,123,1],[123,1,8,124,1],[124,1,5,125,1],[125,1,6,126,1],[126,1,5,127,1],[127,1,6,128,1],[128,1,8,129,1],[129,1,8,130,1],[130,1,3,131,1],[131,1,18,132,1],[132,1,3,133,1],[133,1,3,134,1],[134,1,21,135,1],[135,1,26,136,1],[136,1,9,137,1],[137,1,8,138,1],[138,1,24,139,1],[139,2,14,140,1],[140,1,10,141,1],[141,1,7,142,1],[142,1,12,143,1],[143,1,15,144,1],[144,1,21,145,1],[145,1,10,146,1],[146,1,11,147,1],[147,1,9,147,12]]
def kjv_to_syn(c, v):
    rs = [r for r in SYN_PSA if r[3] == c]
    if not rs: return c, v
    if not v: return rs[0][0], 0
    best = rs[0]
    for r in rs:
        if r[4] <= v <= r[4] + r[2] - r[1]: return r[0], r[1] + v - r[4]
        if r[4] <= v: best = r
    return best[0], best[1] if v < best[4] else best[2]
def syn_chap(c):
    cs = list(dict.fromkeys(r[0] for r in SYN_PSA if r[3] == c))
    return (f'{cs[0]}' + (f'–{cs[-1]}' if len(cs) > 1 else '')) if cs else str(c)
def syn_ref(s):
    """"23:1-6" / "23" / "9:19, 21" / "42:1-43:5" (KJV) → "22:1–6 (23:1-6)" … (Synodal, then the KJV in brackets when it differs)"""
    m = re.fullmatch(r'(\d+)(?::(\d+))?(?:-(?:(\d+):)?(\d+))?((?:, ?\d+)*)', s)
    if not m: return s
    c, v1 = int(m.group(1)), int(m.group(2) or 0)
    c2, v2 = (int(m.group(3)), int(m.group(4))) if m.group(3) else (0, int(m.group(4) or 0))
    if not v1:
        syn = syn_chap(c) if not (v2 or c2) else f'{kjv_to_syn(c, 0)[0]}–{kjv_to_syn(v2, 0)[0]}'
    else:
        a = kjv_to_syn(c, v1); syn = f'{a[0]}:{a[1]}'
        if v2:
            z = kjv_to_syn(c2 or c, v2)
            syn += f'–{z[0]}:{z[1]}' if z[0] != a[0] else f'–{z[1]}'
        for x in re.findall(r'\d+', m.group(5) or ''): syn += f', {kjv_to_syn(c, int(x))[1]}'
    return s if syn.replace('–', '-') == s.replace(', ', ',').replace(',', ', ') else f'{syn} ({s})'   # unchanged: as printed

def roman(s):
    v = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}; n = 0
    for a, b in zip(s, s[1:] + ' '): n += -v[a] if b != ' ' and v[a] < v[b] else v[a]
    return n

def chrome(c, pid, title, desc):
    t = open(os.path.join(STUDY, 'commentators', d(c), 'henry.html'), encoding='utf-8').read()
    head, tail = t[:t.index('<main')], t[t.index('</main>'):]
    head = re.sub(r'<title>.*?</title>', lambda m: f'<title>{html.escape(title)} — ' + re.search(r'<title>.*? — (.*?)</title>', t).group(1) + '</title>', head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://readinghisword.com' + url(c, pid), head, count=1)
    head = re.sub(r'/study/commentators/(?:([a-z]{2,3}(?:-[a-z]+)?)/)?henry\.html',
                  lambda m: url(next((x for x in LANGS if d(x) == m.group(1)), 'en') if m.group(1) else 'en', pid), head)
    head = head.replace(' class="active" aria-current="page"', '')
    pre = '/' + d(c)
    head = re.sub(r'<a href="(?:/[a-z]{2,3}(?:-[a-z]+)?)?/sermons/">', f'<a href="{pre}/sermons/" class="active" aria-current="page">', head, count=1)
    css = re.search(r'<link rel="stylesheet" href="/study/sermons/sermons\.css[^"]*">', EN_PAGES[pid]).group(0)
    if c in ('ar', 'ug'):   # the hanging indent of the sermon lists, mirrored for right-to-left
        css += '\n<style>.sermon-index ul.sermons li { padding-left: 0; padding-right: 1.2em; }</style>'
    return head.replace('</head>', css + '\n</head>'), tail

EN_PAGES = {pid: open(os.path.join(EN, 'index.html' if pid == 'spurgeon' else pid + '.html'), encoding='utf-8').read() for pid in IDS}
n = 0
for c in LANGS:
    if c == 'en': continue
    D = json.load(open(os.path.join(HERE, 'preachers-i18n', c + '.json'), encoding='utf-8'))
    X, U, B, P = D['idx'], D.get('ui', {}), BOOKS[c], D['p']
    loc = lambda s: s.replace('{0}', '\u0000')
    for pid in IDS:
        src = EN_PAGES[pid]; p = P[pid]
        main = src[src.index('<main'):src.index('</main>')]
        h1 = X['title'].replace('{0}', p['name'])
        main = re.sub(r'<p class="crumbs" id="top">.*?</p>', f'<p class="crumbs" id="top"><a href="/study/">{U.get("study", X.get("study", ""))}</a> › <a href="/{d(c)}/sermons/">{U.get("sermons", X.get("sermons", ""))}</a></p>', main, count=1, flags=re.S)
        main = re.sub(r'<h1>.*?</h1>', f'<h1>{html.escape(h1)}</h1>', main, count=1)
        # the preacher card: name, dates, "About the preacher" in this language, linked to the bio in it
        main = re.sub(r'href="/study/preachers/[a-z-]+\.html"', f'href="/study/preachers/{d(c)}/{pid}.html"', main, count=1)
        main = re.sub(r'(<b style="color:#1f3a5f">)[^<]*(</b> <small style="color:#8a6d2c">)[^<]*(</small>)', lambda m: m.group(1) + html.escape(p['name']) + m.group(2) + html.escape(p['years']) + m.group(3), main, count=1)
        main = main.replace('About the preacher →', html.escape(ABOUT[c]) + ' →')
        # introduction: the blurb, then a note that the sermons are in English
        main = re.sub(r'(</a>)<p>.*?</p>', lambda m: m.group(1) + f'<p>{p["blurb"]}</p><p>{X["note"]}</p>', main, count=1, flags=re.S)
        main = re.sub(r'<p>Also his sermon <cite>Free Grace</cite>.*?</p>', lambda m: f'<p>{X["freeGrace"]}</p>', main, flags=re.S)
        # book names: anchors in the book list and the section headings
        main = re.sub(r'(<a href="#([a-z0-9-]+)">)([^<]+)(</a>)', lambda m: m.group(1) + (B[SLUG[m.group(2)]] if m.group(2) in SLUG else X['other'] if m.group(2) == 'other' else m.group(3)) + m.group(4), main)
        main = re.sub(r'(<h2 id="([a-z0-9-]+)">)([^<]+)(</h2>)', lambda m: m.group(1) + (B[SLUG[m.group(2)]] if m.group(2) in SLUG else X['other'] if m.group(2) == 'other' else m.group(3)) + m.group(4), main)
        main = re.sub(r'<h3>Chapter (\d+)</h3>', lambda m: '<h3>' + X['chapter'].replace('{0}', m.group(1)) + '</h3>', main)
        main = re.sub(r'<h3>Psalm (\d+)</h3>', lambda m: f'<h3>{X["psalm"]} ' + (syn_ref(m.group(1)) if c == 'ru' else m.group(1)) + '</h3>', main)
        main = main.replace('<p class="top"><a href="#top">↑ Books</a></p>', f'<p class="top"><a href="#top">{X["top"]}</a></p>')
        # the grey reference after each title: book names, chapter:verse, "No.", "Sermon IV"
        def ref(m):
            s = m.group(2)
            if c == 'ru': s = re.sub(r'\bPsalm (\d+(?::\d+)?(?:-(?:\d+:)?\d+)?(?:, ?\d+)*)', lambda k: 'Psalm ' + syn_ref(k.group(1)), s)
            s = BOOK_RE.sub(lambda b: (X['psalm'] if b.group(1) == 'Psalm' else B[EN_NAME[b.group(1)]]) + ' ', s)
            if X.get('sep') == ',': s = re.sub(r'(\d):(\d)', r'\1,\2', s)
            s = re.sub(r'No\. ([\d–a-z]+)', lambda k: X['no'].replace('{0}', k.group(1)), s)
            s = re.sub(r'Sermon ([IVXLC]+)\b', lambda k: X['sermon'].replace('{0}', str(roman(k.group(1))) if c in ('zh', 'zh-TW', 'ko') else k.group(1)), s)
            return m.group(1) + s + m.group(3)
        main = re.sub(r'(<span class="r">)([^<]*)(</span>)', ref, main)
        main = re.sub(r'<span class="r">([^<\d]+)</span>', r'<span class="r" lang="en">\1</span>', main)   # a book's title (Moody, Ryle)
        main = main.replace('<span class="r"><cite>', '<span class="r"><cite lang="en">')
        # sermon titles stay English; their links point at the English pages
        main = re.sub(r'<a href="([a-z]+-[0-9a-z-]+\.html)">', r'<a href="/study/sermons/\1" lang="en">', main)
        main = re.sub(r'<a href="(https://ccel\.org[^"]*)" rel="external">', r'<a href="\1" rel="external" lang="en">', main)
        if c in ('ar', 'ug'): main = re.sub(r'(\d)–(\d)', '\\1\u200e–\u200e\\2', main)
        head, tail = chrome(c, pid, h1, re.sub(r'<[^>]+>', '', p['blurb']))
        os.makedirs(os.path.join(OUT, 'sermons', d(c)), exist_ok=True)
        open(os.path.join(OUT, 'sermons', d(c), pid + '-en.html'), 'w', encoding='utf-8').write(head + main + tail)
        n += 1
print(n, 'localized indexes')
