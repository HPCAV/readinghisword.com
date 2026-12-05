# Builds demo/data/dick-index.json: which lessons have a section on each chapter ("genesis/39": [lesson urls]).
# Mirrors segmentOutline() in app.js. Reads lesson pages fetched from readinghisword.com into /home/claude/lessons.
# No outline text is stored, only the URLs.
import json, re, glob, html, datetime
from bs4 import BeautifulSoup

LES = '/home/claude/lessons'
DEMO = '/home/claude/rhw/demo'
meta = json.load(open(f'{DEMO}/data/meta.json'))
BOOKS = meta['books']
norm = lambda x: re.sub(r'[^a-z0-9]', '', (x or '').lower())
def find_book(tok):
    n = norm(tok)
    if len(n) < 2: return None
    hit = None
    for b in BOOKS:
        bn = norm(b['name'])
        if bn == n: return b
        if bn.startswith(n) and (not hit or len(bn) < len(norm(hit['name']))): hit = b
    if not hit and n == 'songofsolomon': hit = next(b for b in BOOKS if b['id'] == 'Sng')
    return hit
def parse_passage(p):
    out, book = [], None
    for part in re.split(r'\s*(?:,|&|;)\s*', p or ''):
        m = re.match(r'^((?:[1-3]\s*)?[A-Za-z][A-Za-z .]*?)?\s*(?:(\d+)(?::(\d+))?(?:\s*[–—-]\s*(\d+)(?::(\d+))?)?)?(?:\s+etc\.?)?\s*$', part.strip())
        if not m: continue
        if m[1]:
            b = find_book(m[1])
            if not b: continue
            book = b
        if not book: continue
        c1 = int(m[2]) if m[2] else (1 if book['chapters'] == 1 and m[1] else 0)
        if not c1: continue
        out.append((book, c1))
    return out
PRE = re.compile(r'^\s*(last\s+(time|week|weeks|few\s+weeks)|this\s+week|key\s+verses?)\b', re.I)
REF = re.compile(r'(?:\b((?:[1-3]\s*)?[A-Z][a-z]+(?:\s+of\s+[A-Z][a-z]+)?)\.?\s+)?(\d+):(\d+)(?:\s*[–—-]\s*(?:(\d+):)?(\d+))?')
def heading_ref(t, book, c):
    for m in REF.finditer(t):
        b = find_book(m[1]) if m[1] else None
        if m[1] and not b and not re.match(r'^(Read|See|Cf|Compare|Also)$', m[1], re.I): continue
        b = b or book
        if not b: continue
        c1 = int(m[2]); v1 = int(m[3]); c2 = int(m[4]) if m[4] else c1
        if not m[4] and m[5] and int(m[5]) < v1: c2 = int(m[5])
        return b, c1, c2
    m = re.search(r'\bRead\s+((?:[1-3]\s*)?[A-Z][a-z]+)\s+(\d+)(?:\s*[–—-]\s*(\d+))?(?![\d:])', t)
    if m and find_book(m[1]): return find_book(m[1]), int(m[2]), int(m[3] or m[2])
    return None
def own_text(li):
    return ' '.join(x.get_text(' ') if hasattr(x, 'get_text') else str(x) for x in li.children if not (getattr(x, 'name', None) in ('ol', 'ul')))

lessons = json.load(open(f'{LES}/search.json'))
index = {}
for l in lessons:
    fn = f"{LES}/{l['u'].replace('/', '_')}.html"
    try: soup = BeautifulSoup(open(fn).read(), 'lxml')
    except FileNotFoundError: continue
    art = soup.select_one('article.outline')
    if not art: continue
    pr = parse_passage(l['p'])
    book, c = (pr[0] if pr else (None, 1))
    prev = None
    def add(header, full):
        global book, c, prev
        r = heading_ref(header, book, c)
        if r: b, c1, c2 = r
        elif re.search(r'\bvv?\.\s*\d', full) and book: b, c1, c2 = book, c, c
        elif prev: b, c1, c2 = prev[0], prev[1], prev[1]
        elif book: b, c1, c2 = book, c, c
        else: return
        book, c, prev = b, c2, (b, c1)
        for ch in range(c1, c2 + 1):
            index.setdefault(f"{b['slug']}/{ch}", [])
            if l['u'] not in index[f"{b['slug']}/{ch}"]: index[f"{b['slug']}/{ch}"].append(l['u'])
    for el in art.find_all(recursive=False):
        if el.name == 'p':
            if 'center' in (el.get('class') or []) or not el.get_text().strip() or PRE.match(el.get_text()): continue
            add(el.get_text(' '), el.get_text(' '))
        elif el.name in ('ol', 'ul'):
            for li in el.find_all('li', recursive=False):
                h = own_text(li)
                if PRE.match(h): continue
                add(h, li.get_text(' '))
        elif el.get_text().strip():
            add(el.get_text(' '), el.get_text(' '))
index['_built'] = max(l['d'] for l in lessons)
json.dump(index, open(f'{DEMO}/data/dick-index.json', 'w'), separators=(',', ':'))
print('chapters', len(index) - 1, 'built', index['_built'])
