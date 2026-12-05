#!/usr/bin/env python3
"""Align Strong's Hebrew numbers to pages of Gesenius' Hebrew and Chaldee Lexicon (Tregelles 1857, archive.org OCR).
Method: both are in Hebrew alphabetical order, so Strong's H1..H8674 are aligned to lexicon leaves monotonically
(dynamic programming). Per-(entry, page) evidence = scripture references printed on the page that are verses where
the Strong's word occurs (Hebrew numbering, from STEPBible TAHOT) + IDF-weighted English definition words from
Strong's dictionary found on the page. Writes src/gesenius/align.json. Run: python3 -I scripts/gesenius_align.py"""
import json, re, glob, math, collections
import xml.etree.ElementTree as ET
import numpy as np
SRC = '/home/claude/rhw/src'
pages = json.load(open(SRC + '/gesenius/pages.json', encoding='utf-8'))
FIRST, LAST = 20, 895          # leaves holding the lexicon proper
LEAVES = list(range(FIRST, LAST + 1))
P = len(LEAVES)

# --- occurrences (Hebrew numbering) per Strong's
occ = collections.defaultdict(set)
ref_re = re.compile(r'^([1-3]?[A-Z][a-z]{1,2})\.(\d+)\.(\d+)(?:\((\d+)\.(\d+)\))?#')
for fn in glob.glob(SRC + '/step/Translators Amalgamated OT+NT/TAHOT*.txt'):
    for line in open(fn, encoding='utf-8-sig'):
        m = ref_re.match(line)
        if not m: continue
        p = line.split('\t')
        if len(p) < 5: continue
        b = m.group(1); c, v = (m.group(4), m.group(5)) if m.group(4) else (m.group(2), m.group(3))
        for sm in re.findall(r'H(\d{4})', p[4]):
            if int(sm) < 9000: occ[int(sm)].add((b, int(c), int(v)))

# --- Gesenius book abbreviations -> STEP ids
ABBR = [('gen', 'Gen'), ('ex', 'Exo'), ('lev', 'Lev'), ('num', 'Num'), ('deu', 'Deu'), ('josh', 'Jos'), ('jos', 'Jos'), ('jud', 'Jdg'),
        ('ruth', 'Rut'), ('1sa', '1Sa'), ('2sa', '2Sa'), ('1ki', '1Ki'), ('2ki', '2Ki'), ('1ch', '1Ch'), ('2ch', '2Ch'), ('ezr', 'Ezr'),
        ('neh', 'Neh'), ('est', 'Est'), ('job', 'Job'), ('ps', 'Psa'), ('pro', 'Pro'), ('ecc', 'Ecc'), ('cant', 'Sng'), ('isa', 'Isa'),
        ('jer', 'Jer'), ('lam', 'Lam'), ('eze', 'Ezk'), ('dan', 'Dan'), ('hos', 'Hos'), ('joel', 'Jol'), ('am', 'Amo'), ('obad', 'Oba'),
        ('jon', 'Jon'), ('mic', 'Mic'), ('nah', 'Nam'), ('hab', 'Hab'), ('zeph', 'Zep'), ('hag', 'Hag'), ('zec', 'Zec'), ('mal', 'Mal')]
def book_of(tok):
    t = tok.lower().replace(' ', '').replace('.', '')
    t = t.replace('i', '1', 1) if re.match(r'^i(sa|ki|ch)', t) else t
    for a, b in ABBR:
        if t.startswith(a): return b
    return None
tok_re = re.compile(r'((?:[12I]\s?)?[A-Z][a-z]{1,5})\.?\s?(\d{1,3}):\s?(\d{1,3})|(?<=[;,]\s)(\d{1,3}):\s?(\d{1,3})')
def page_refs(text):
    """list of (line_no, (book, c, v))"""
    out = []
    book = None
    for ln, line in enumerate(text.split('\n')):
        for m in tok_re.finditer(line):
            if m.group(1):
                book = book_of(m.group(1))
                c, v = m.group(2), m.group(3)
            else:
                c, v = m.group(4), m.group(5)
            if book: out.append((ln, (book, int(c), int(v))))
    return out
prefs = [page_refs(pages[l]) for l in LEAVES]
ref_pages = collections.defaultdict(set)
for pi, rs in enumerate(prefs):
    for _, r in rs: ref_pages[r].add(pi)

# --- English definition words from Strong's
NS = '{http://openscriptures.github.com/morphhb/namespace}'
STOP = set('that this with from which they them their there have been were what when where whose into than then also only very such some more most other same used make made being upon unto shall will would could should about after before over under name place person israelite israelites'.split())
defs = {}
for e in ET.parse(SRC + '/hebrewlexicon/repo/HebrewStrong.xml').getroot().iter(NS + 'entry'):
    n = int(e.get('id')[1:])
    words = set()
    for d in e.iter(NS + 'def'):
        for w in re.findall(r'[A-Za-z]{4,}', ''.join(d.itertext())):
            if w.lower() not in STOP: words.add(w.lower())
    defs[n] = words
page_words = [set(w.lower() for w in re.findall(r'[A-Za-z]{4,}', pages[l])) for l in LEAVES]
df = collections.Counter(w for ws in page_words for w in ws)
word_pages = collections.defaultdict(list)
for pi, ws in enumerate(page_words):
    for w in ws: word_pages[w].append(pi)

N = 8674
nverses = 23213
score = np.zeros((N, P), dtype=np.float32)
for i in range(N):
    n = i + 1
    os_ = occ.get(n, set())
    if os_:
        hits = collections.Counter()
        for r in os_:
            for pi in ref_pages.get(r, ()): hits[pi] += 1
        # expected chance hits ~ refs_on_page * |occ| / nverses ; subtract, weight rare words more
        w = 1.0 / (1.0 + math.log10(len(os_)))
        for pi, h in hits.items():
            exp = len(prefs[pi]) * len(os_) / nverses
            score[i, pi] += max(0.0, h - exp - 0.5) * 2.0 * w
    for wd in defs.get(n, ()):
        pl = word_pages.get(wd)
        if not pl or len(pl) > 300: continue
        idf = math.log(P / len(pl))
        for pi in pl: score[i, pi] += 0.25 * idf

# --- monotone DP with a small cost per page advanced
lam = 0.15
back = np.zeros((N, P), dtype=np.int16)
prev = score[0].copy() - lam * np.arange(P)
idx = np.arange(P)
for i in range(1, N):
    t = prev + lam * idx
    pm = np.maximum.accumulate(t)
    # argmax positions of the running max
    is_new = np.concatenate(([True], t[1:] > pm[:-1]))
    am = np.maximum.accumulate(np.where(is_new, idx, 0))
    back[i] = am
    prev = pm - lam * idx + score[i]
path = np.zeros(N, dtype=np.int64)
path[-1] = int(np.argmax(prev))
for i in range(N - 1, 0, -1):
    path[i - 1] = back[i, path[i]]

def snippet(pi, n):
    lines = pages[LEAVES[pi]].split('\n')
    hit = set()
    os_ = occ.get(n, set())
    for ln, r in prefs[pi]:
        if r in os_: hit.add(ln)
    dw = defs.get(n, set())
    for ln, line in enumerate(lines):
        if dw & set(w.lower() for w in re.findall(r'[A-Za-z]{4,}', line)): hit.add(ln)
    if not hit: return None
    a, b = max(0, min(hit) - 6), min(len(lines), max(hit) + 12)
    if b - a > 50:  # matches spread over the page: centre on the densest group
        c = sorted(hit)[len(hit) // 2]; a, b = max(0, c - 20), min(len(lines), c + 30)
    return '\n'.join(lines[a:b])

out, conf = {}, collections.Counter()
for i in range(N):
    pi = int(path[i]); n = i + 1
    sc = float(score[i, pi])
    level = 'high' if sc >= 2.0 else ('medium' if sc >= 0.8 else 'low')
    conf[level] += 1
    e = {'leaf': LEAVES[pi], 'page': LEAVES[pi] - 19, 'score': round(sc, 2), 'conf': level}
    if level != 'high':
        e['alt'] = LEAVES[min(pi + 1, P - 1)]
    sn = snippet(pi, n) if level != 'low' else None
    if sn: e['text'] = sn
    out['H%04d' % n] = e
json.dump(out, open(SRC + '/gesenius/align.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('confidence', dict(conf))
# monotonicity sanity: how many distinct pages used
print('pages used', len(set(path.tolist())), 'of', P)
for n in (98, 1254, 7225, 430, 3068, 8674, 1, 4428):
    e = out['H%04d' % n]; print(n, e['leaf'], e['conf'], e['score'], (e.get('text') or '')[:150].replace('\n', ' | '))
