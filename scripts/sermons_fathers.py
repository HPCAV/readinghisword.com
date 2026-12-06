# Builds homilies of the church fathers for the Study Tools, in the 1880s English translations of
# A Select Library of the Nicene and Post-Nicene Fathers, First Series (ed. Philip Schaff).
#   Base text: archive.org scans of the Christian Literature Company printings (djvu.xml OCR, two columns per page).
#   Witnesses, used only to outvote scanning errors in the base (as for M'Cheyne and Ryle, sermons_classic2.py / sermons_ryle.py):
#     - a second scan of the same plates (Scribner's reissue), and
#     - the CCEL transcription of the same volume (never used as the text itself).
#   The translators' and editors' footnotes (and their Greek) are left out; footnote marks in the text are removed.
# All inputs are untrusted data:  python3 -I scripts/sermons_fathers.py [work ...]
# Writes demo/sermons/chrysostom-<nnnn>.html, demo/sermons/chrysostom.html, demo/data/sermons2/chrysostom/<book>.json,
# and /home/claude/sermons2/work/fathers-report.json.
import sys, os, re, json, html, pickle, statistics, collections, difflib, shutil
sys.path.insert(0, '/home/claude/rhw/scripts')
import sermons as S
import sermons_maclaren as M
import sermons_ocr as O
import sermons_classic2 as C

SRC = '/home/claude/sermons2/src/fathers'
WORK = '/home/claude/sermons2/work'
CACHE = WORK + '/fathers'
OUTP = '/home/claude/rhw/demo/sermons'
OUTD = '/home/claude/rhw/demo/data/sermons2'
esc = C.esc

NPNF = '<cite>A Select Library of the Nicene and Post-Nicene Fathers of the Christian Church</cite>, First Series'
VOLS = {
 10: dict(base='selectlibraryofn10auguuoft', other='aselectlibrary10unknuoft', ccel='npnf110', year='1888',
          imprint='New York: The Christian Literature Company, 1888', copy='University of Toronto (Robarts Library) copy',
          other_desc='Charles Scribner’s Sons reissue of 1908'),
 6: dict(base='aselectlibrary06unknuoft', other='sermononmounthar0000augu', ccel='npnf106', year='1888',
          imprint='New York: The Christian Literature Company, 1888', copy='Trinity College, University of Toronto copy',
          other_desc='Internet Archive’s scan of the School of Theology at Claremont copy'),
 11: dict(base='selectlibraryofn11auguuoft', other='nicenepostnicene0011unse_g8q1', ccel='npnf111', year='1889',
          imprint='New York: The Christian Literature Company, 1889', copy='University of Toronto (Robarts Library) copy',
          other_desc='Internet Archive’s own scan of another copy of the 1889 printing'),
 14: dict(base='aselectlibrary14unknuoft', other='selectlibraryofn14auguuoft', ccel='npnf114', year='1890',
          imprint='New York: The Christian Literature Company, 1890; copyright 1889', copy='Trinity College, University of Toronto copy',
          other_desc='later Charles Scribner’s Sons reissue'),
}
WORKS = [
 dict(key='matt', vol=10, bk='Mat', n=90, num0=0, part=0, on='St. Matthew', abbr=r'Matt?h?',
      title='Homilies on the Gospel of St. Matthew', vtitle='Homilies on St. Matthew',
      tr='translated by Sir George Prevost, revised with notes by M. B. Riddle'),
 dict(key='john', vol=14, bk='Jhn', n=88, num0=1000, part=0, on='St. John', abbr=r'J[o0]hn',
      title='Homilies on the Gospel of St. John', vtitle='Homilies on St. John',
      tr='in the Oxford translation (edited by Charles Marriott), edited with additional notes by Philip Schaff'),
 dict(key='acts', vol=11, seg='ccel', bk='Act', n=55, num0=3000, part=0, on='the Acts', abbr=r'Acts',
      title='Homilies on the Acts of the Apostles', vtitle='Homilies on the Acts',
      tr='translated by J. Walker, J. Sheppard and H. Browne, revised with notes by George B. Stevens'),
 dict(key='rom', vol=11, seg='ccel', bk='Rom', n=32, num0=4000, part=1, on='Romans', abbr=r'R[o0]m',
      title='Homilies on the Epistle to the Romans', vtitle='Homilies on Romans',
      tr='translated by J. B. Morris and W. H. Simcox, revised with notes by George B. Stevens'),
 dict(key='heb', vol=14, bk='Heb', n=34, num0=2000, part=1, on='Hebrews', abbr=r'H[ce]b',
      title='Homilies on the Epistle to the Hebrews', vtitle='Homilies on Hebrews',
      tr='in the Oxford translation (edited by John Barrow), revised with notes by Frederic Gardiner'),
]
WORKS.append(dict(key='aug', vol=6, author='augustine', kind='sermon', word='Sermon', bk=None, n=97, num0=0, part=0, on='', abbr=r'(?:Matt|Mark|Luke|John)',
                  title='Sermons on Selected Lessons of the New Testament', vtitle='Sermons on Selected Lessons of the New Testament',
                  tr='translated by R. G. MacMullen, edited by Philip Schaff'))
BYK = {w['key']: w for w in WORKS}
# Headings the printing itself gets wrong (checked against the quotation printed under them).
REFFIX = {('matt', 8): (2, 11, 11),     # printed "Matt. II. 2."; the text quoted is Matt. ii. 11
          ('acts', 54): (28, 2, 3),     # heading lost in the scan; contents "xxviii. 2, 3", which is the text quoted
          ('acts', 55): (28, 17, 20),
          ('rom', 18): (10, 14, 15)}    # heading lost in both scans and not in CCEL; the text quoted is x. 14, 15   # heading lost in the scan; the text quoted is xxviii. 17-20

# ---------------------------------------------------------------- scans
def load(name):
    pk = f'{CACHE}/{name}.pkl'
    if os.path.exists(pk): return pickle.load(open(pk, 'rb'))
    xml = open(f'{SRC}/{name}.xml', encoding='utf-8', errors='replace').read()
    pages = []
    for obj in re.finditer(r'<OBJECT\b(.*?)</OBJECT>', xml, re.S):
        b = obj.group(1)
        W = int(re.search(r'width="(\d+)"', b).group(1)); H = int(re.search(r'height="(\d+)"', b).group(1))
        paras = []
        for p in re.finditer(r'<PARAGRAPH>(.*?)</PARAGRAPH>', b, re.S):
            lines = []
            for ln in re.finditer(r'<LINE>(.*?)</LINE>', p.group(1), re.S):
                ws = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)(?:,\d+)?"[^>]*>(.*?)</WORD>', ln.group(1), re.S)
                ws = [(int(a), int(d), int(c), int(bb), html.unescape(w).strip()) for a, bb, c, d, w in ws]
                ws = [w for w in ws if w[4]]
                if ws: lines.append(ws)
            if lines: paras.append(lines)
        pages.append(dict(W=W, H=H, paras=paras))
    pickle.dump(pages, open(pk, 'wb'))
    return pages

def norm_word(w):
    for a, b in O.LIG.items(): w = w.replace(a, b)
    return w

def pct(a, q):
    a = sorted(a); return a[min(len(a) - 1, max(0, int(q * len(a))))] if a else 0

def page_lines(pi, page, full_quotes=True, hb_global=None):
    """One scan page -> lines in reading order without running heads and footnotes.
    line: dict(pg, kind='full'|'col', x1, x2, y1, h, words, par)."""
    raw = []
    for pa in page['paras']:
        for ws in pa:
            bx = []
            for x1, y1, x2, y2, t in ws:
                if ' ' in t:   # a WORD holding several words is boxed round its last word only
                    last = t.split()[-1]; cw = (x2 - x1) / max(1, len(last)); x1 = int(x2 - cw * len(t))
                bx.append((max(0, x1), y1, x2, y2, t))
            raw.append((bx, [(a, b_, c, d, t) for a, b_, c, d, t in ws]))
    allx = [w[0] for _, bx in raw for w in bx] or [0]; allr = [w[2] for _, bx in raw for w in bx] or [1]
    left = pct(allx, 0.03); right = pct(allr, 0.97); mid = (left + right) / 2
    L = []
    for bx, bxr in raw:
        parts = [sorted(bx, key=lambda w: w[0])]
        for ws in parts:
            raw_ = [r for r in bxr if any(r[2] == w[2] and r[1] == w[1] for w in ws)]
            words = [norm_word(x) for w in ws for x in w[4].split()]
            words = [w for w in words if w]
            if not words: continue
            hs = sorted(w[3] - w[1] for w in ws if len(re.sub(r'\W', '', w[4])) >= 2) or sorted(w[3] - w[1] for w in ws)
            L.append(dict(pg=pi, x1=max(min(w[0] for w in ws), min(r[0] for r in raw_) - 400 if raw_ else 0), x2=max(w[2] for w in ws),
                          y1=min(w[1] for w in ws), y2=max(w[3] for w in ws), h=hs[int(0.7 * (len(hs) - 1))], words=words,
                          rx1=min(r[0] for r in raw_) if raw_ else min(w[0] for w in ws), bx=ws))
    real = [l for l in L if len(re.sub(r'[^A-Za-z0-9]', '', ''.join(l['words']))) >= 3]
    if len(real) < 3: return []
    top = min(l['y1'] for l in real)
    L = [l for l in L if l['y1'] >= top + 70]                 # running head (title, "[Homily IV.", page number) and specks
    if not L: return []
    for l in L:
        l['kind'] = 'full' if (l['rx1'] < mid - 100 and l['x2'] > mid + 100) else 'col'
        l['side'] = 0 if (l['rx1'] + l['x2']) / 2 < mid else 1
    # full-width lines belong only to the head of a homily (heading, text, quotation); any other line across the
    # gutter is two column lines read as one, or a misplaced box: split it at the gutter
    Ls = sorted(L, key=lambda l: l['y1']); hbq = statistics.median([l['y2'] - l['y1'] for l in Ls]) or 40
    groups, cur = [], []
    for l in Ls:
        if l['kind'] == 'full':
            if cur and l['y1'] - cur[-1]['y1'] > (7 if HEAD.match(text_of(cur[-1])) or len(cur[-1]['words']) <= 5 else 4) * hbq: groups.append(cur); cur = []
            cur.append(l)
    if cur: groups.append(cur)
    extra = []
    clen = [len(text_of(l)) for l in L if l['kind'] == 'col' and l['x2'] - l['x1'] > 600]
    mlen = statistics.median(clen) if len(clen) >= 5 else 46
    def split_line(l, how):
        ws = sorted(l['bx'], key=lambda w: w[0])
        lft = [w for w in ws if (w[0] + w[2]) / 2 < mid]; rgt = [w for w in ws if (w[0] + w[2]) / 2 >= mid]
        if how == 'gap':
            if not (lft and rgt and lft[-1][2] < mid + 60 and rgt[0][0] > mid - 60 and len(lft) > 1 and len(rgt) > 1): return False
            parts = (lft, rgt)
        else:   # boxes spread evenly over both columns: split at the middle of the characters
            words = [x for w in ws for x in w[4].split()]
            tot = len(' '.join(words)); best = None
            for k in range(1, len(words)):
                d = abs(len(' '.join(words[:k])) - tot / 2)
                if best is None or d < best[0]: best = (d, k)
            if not best: return False
            k = best[1]
            parts = ([(l['x1'], l['y1'], int(mid) - 30, l['y2'], ' '.join(words[:k]))], [(int(mid) + 30, l['y1'], l['x2'], l['y2'], ' '.join(words[k:]))])
            l['merged'] = True
        for side, part in ((0, parts[0]), (1, parts[1])):
            words = [norm_word(x) for w in part for x in w[4].split()]
            extra.append(dict(l, x1=min(w[0] for w in part), rx1=min(w[0] for w in part), x2=max(w[2] for w in part), words=[w for w in words if w],
                              kind='col', side=side, bx=part, par=False))
        l['drop'] = True
        return True
    for g in groups:
        hi = next((k for k, l in enumerate(g) if HEAD.match(text_of(l))), None)
        if hi is None and any(re.match(r'^\W*(HOMILIES|THE HOMILIES|INDEX|CONTENTS)', text_of(l)) for l in g): continue
        if hi is not None:
            # lines above the heading (the end of the previous homily) and below the quotation are column text
            todo = g[:hi]
            k = hi + 1
            while k < len(g) and len(g[k]['words']) <= 5 and not re.match(r'^\W*["“‘\']', text_of(g[k])): k += 1
            while k < len(g) and full_quotes:
                t = text_of(g[k]); k += 1
                if CLOSEQ.search(t) and not re.match(r'^\W*["“]\W*$', t): break
            todo += g[k:]
        else: todo = g
        for l in todo:
            if split_line(l, 'gap'): continue
            if len(text_of(l)) > 1.5 * mlen: split_line(l, 'chars'); continue
            l['kind'] = 'col'; c = statistics.median([(w[0] + w[2]) / 2 for w in l['bx']]); l['side'] = 0 if c < mid else 1
            if l['side'] == 1: l['x1'] = max(l['x1'], int(mid) - 40)
    L = [l for l in L if not l.get('drop')] + extra
    colh = [l['h'] for l in L if l['kind'] == 'col'] or [l['h'] for l in L]
    hb = statistics.median(colh)
    if hb_global and hb < 0.85 * hb_global: hb = hb_global       # a page set mostly in the small type of the notes
    for side in (0, 1):   # footnotes: the block of small type at the foot of each column
        cl = sorted([l for l in L if l['kind'] == 'col' and l['side'] == side], key=lambda l: l['y1'])
        sm = [l['h'] < 0.8 * hb or bool(re.search(r'\[R\.|R\.\]|[—-]\s?R\.\]?$', text_of(l))) for l in cl]
        start = len(cl); lo = 0
        for k_, l in enumerate(cl):       # a heading and its title in small type are not notes
            if len(l['words']) <= 3 and (HEAD.match(text_of(l)) or SHEAD.match(text_of(l)) or re.search(r'\bBEN\.\s*\]', text_of(l))):
                lo = next((j + 1 for j in range(k_ + 1, len(cl)) if SEC1B.match(text_of(cl[j]))), len(cl))
        for i in range(lo, len(cl)):
            if not sm[i]: continue
            rest = sm[i:]
            if sum(rest) >= 0.5 * len(rest) and (statistics.median([l['h'] for l in cl[i:]]) < 0.84 * hb or sum(rest) >= 0.75 * len(rest)): start = i; break
        # a stray mark or a rule just above the notes
        while start < len(cl) and start > 0 and len(re.sub(r'[^A-Za-z]', '', ''.join(cl[start - 1]['words']))) < 3: start -= 1
        for l in cl[start:]: l['foot'] = True
        # signature marks and specks at the foot of a column with no notes
        if start == len(cl):
            k = len(cl) - 1
            while k >= 0 and len(re.sub(r'[^A-Za-z]', '', ''.join(cl[k]['words']))) < 3: cl[k]['foot'] = True; k -= 1
    L = [l for l in L if not l.get('foot')]
    # paragraph starts (column lines): indented against the neighbouring lines of the same column
    for side in (0, 1):
        cl = sorted([l for l in L if l['kind'] == 'col' and l['side'] == side], key=lambda l: l['y1'])
        for k, l in enumerate(cl):
            nb = [x['x1'] for x in cl[max(0, k - 6):k] + cl[k + 1:k + 7]]
            m = statistics.median(nb) if nb else l['x1']
            l['par'] = l['x1'] - m > 0.55 * hb
    # reading order: bands of two columns between full-width lines
    out, band = [], []
    def flush():
        for side in (0, 1): out.extend(sorted([l for l in band if l['side'] == side], key=lambda l: l['y1']))
        band.clear()
    for l in sorted(L, key=lambda l: l['y1']):
        if l['kind'] == 'full': flush(); l['par'] = True; out.append(l)
        else: band.append(l)
    flush()
    for l in out: l['hb'] = hb
    return out

CLOSEQ = re.compile(r'["”\'’]\s*(?:etc\.|&c\.|and what follows\.)?[\W\d]{0,5}$')
HEAD = re.compile(r'^\W{0,3}H\s*[O0Q]\s*[MN]\s*[I1l!T]\s*[LI1]\s*[Y¥VT]\W{0,2}\s*([IVXLCl1]{1,8})\W{0,3}$')
SHEAD = re.compile(r'^\W{0,3}S\s*[EKF]\s*[RK]\s*[MN]\s*[O0Q]\s*N\W{0,2}\s*([IVXLCl1]{1,8})\W{0,3}$')
SEC1B = re.compile(r'^\W{0,2}[1iIlj!]\s*\.\s+\S')
ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
def rom(s):
    s = s.lower().replace('1', 'i'); n = 0
    for i, ch in enumerate(s):
        v = ROMAN.get(ch, 0); n += -v if i + 1 < len(s) and ROMAN.get(s[i + 1], 0) > v else v
    return n

def text_of(l): return ' '.join(l['words'])

# ---------------------------------------------------------------- CCEL witness
def ccel_tokens(name, word='Homily'):
    """CCEL plain text -> list of (part, tokens, heads); footnote blocks and footnote marks removed.
    part = 0, 1, ... each time the homily numbering restarts at I."""
    lines = open(f'{SRC}/ccel_{name}.txt', encoding='utf-8', errors='replace').read().split('\n')
    parts = []; on = False; para = True; refs = {}
    cur = None
    for ln in lines:
        m = re.match(r'^\s*' + word + r' ([IVXLC]+)\.?\s*(?:\[\d+\])?\s*$', ln)
        if m:
            n = rom(m.group(1))
            if n == 1: cur = dict(toks=[], heads={}); parts.append(cur)
            if cur is None: continue
            on = True; para = True; cur['heads'][n] = dict(at=len(cur['toks']), ref=None); last = n; continue
        if re.match(r'^\s*_{20,}', ln): on = False; continue
        if not on or cur is None: continue
        s = re.sub(r'\[\d+\]', '', ln).strip()
        if not s: para = True; continue
        h = cur['heads'][last]
        if word == 'Sermon' and len(cur['toks']) == h['at'] and 'ben' not in h and re.match(r'^\[[LXVICDM]+\. Ben', s):
            h['ben'] = s.strip('[]').split('.')[0]; continue
        if word == 'Sermon' and not h.get('tdone'):
            if re.match(r'^\d+\.\s', s): h['tdone'] = True; h['body_at'] = len(cur['toks'])
            else: h['title'] = (h.get('title', '') + ' ' + s).strip()
        if h['ref'] is None and word == 'Homily' and len(cur['toks']) == h['at'] and re.match(r'^[A-Z][a-z]{1,5}\.?\s+[IVXLCivxlc]+\.', s):
            h['ref'] = s; continue
        for w in s.split():
            cur['toks'].append(dict(t=norm_word(w).replace('--', '—'), par=para)); para = False
    return parts

# ---------------------------------------------------------------- references
REF = re.compile(r'([A-Z][A-Za-z0-9]{1,7})\.?,?\s*([IVXLCivxlc1l]{1,7})[.,:]?\s*([\dIilgGSOo][\dIilgGSOo,\s\-–—]*)')
def parse_ref(s, W):
    """'Matt. I. 22, 23.' (as read) -> (c, v1, v2) or None."""
    if not s: return None
    s = re.sub(r'(?<=\s)(\d) (\d)(?=\W|$)', r'\1\2', s.replace('—', '-').replace('–', '-'))
    s = re.sub(r'(?<=\.\s)n(?=\.|$)', '11', s)
    m = REF.search(s)
    if not m or not re.match(W['abbr'], m.group(1), re.I): return None
    c = rom(m.group(2).replace('l', 'i').replace('L', 'l') if not re.fullmatch(r'[IVXLC]+', m.group(2)) else m.group(2))
    vs = m.group(3).translate(str.maketrans('IilgGSOo', '111995' + '00'))
    nums = [int(x) for x in re.findall(r'\d+', vs)]
    if not nums or not c: return None
    v1 = nums[0]; v2 = max(nums) if '-' in vs or len(nums) > 1 else v1
    if v2 < v1 or v2 - v1 > 40: v2 = v1
    return (c, v1, v2)

# ---------------------------------------------------------------- reading one work
def work_lines(name, W, info):
    P = load(name)
    lines = []
    fq = W['vol'] not in (11, 14)
    hbs = [x[0]['hb'] for x in (page_lines(pi, P[pi], fq) for pi in range(0, len(P), 5)) if x]
    hg = statistics.median(hbs) if hbs else None
    for pi, p in enumerate(P): lines.extend(page_lines(pi, p, fq, hg))
    # headings "HOMILY IV." (full-width, short)
    heads = []
    for i, l in enumerate(lines):
        if (l['kind'] != 'full' and W.get('kind') != 'sermon') or len(l['words']) > 3: continue
        m = (SHEAD if W.get('kind') == 'sermon' else HEAD).match(text_of(l))
        if m:
            r = m.group(1).replace('l', 'I').replace('1', 'I')
            if len(r) > 1 and r.endswith('L') and S.roman(rom(r)).upper() != r: r = r[:-1] + 'I'      # 'XXXII.' read as 'XXXIL'
            heads.append((i, rom(r)))
    return P, lines, heads

def pick_heads(heads, W, lines):
    """Assign the detected headings to homily numbers, in order, for every work in the volume; return this work's.
    A heading whose numeral was misread is taken as the next expected one when the reading is close to it."""
    works = [w for w in WORKS if w['vol'] == W['vol']]
    wi = 0; exp = 1; got = {w['key']: {} for w in works}
    def close(a, b): return difflib.SequenceMatcher(None, a, b).ratio() >= 0.6
    for i, n in heads:
        if wi >= len(works): break
        w = works[wi]
        if exp > w['n']:
            if n == 1 or (n and close(S.roman(n).upper(), 'I') and n < 5): wi += 1; exp = 1
            else: continue
            if wi >= len(works): break
            w = works[wi]
        read = S.roman(n).upper() if n else ''
        if exp <= n <= min(w['n'], exp + 3): got[w['key']][n] = i; exp = n + 1
        elif close(read, S.roman(exp).upper()): got[w['key']][exp] = i; exp += 1
    return got[W['key']]

_BI = None
def ccel_bigrams():
    global _BI
    if _BI is None:
        _BI = set(); 
        for vi in VOLS.values():
            ws = [O.key(w) for w in open(f'{SRC}/ccel_{vi["ccel"]}.txt', encoding='utf-8', errors='replace').read().split()]
            _BI.update(a + ' ' + b for a, b in zip(ws, ws[1:]))
    return _BI
def tokens_for(lines, idxs, V):
    sub = [dict(words=list(lines[i]['words']), li=i) for i in idxs]
    # a word broken at the line end whose hyphen the scanner lost ('de' / 'scribe')
    BI = ccel_bigrams(); F = freq()
    for x, y in zip(sub, sub[1:]):
        if not x['words'] or not y['words'] or y['li'] != x['li'] + 1: continue
        a, b = x['words'][-1], y['words'][0]
        if not re.fullmatch(r'[A-Za-z]+', a) or not re.match(r'^[a-z]+[\W]*$', b): continue
        ka, kb = O.key(a), O.key(b)
        if F[ka + kb] >= 1 and (ka + kb) in V and (ka + ' ' + kb) not in BI:
            x['words'][-1] = a + b; y['words'] = y['words'][1:]
    toks = O.tokens_from_lines(sub, V)
    for t in toks:
        l = lines[idxs[t['li']]]; t['li'] = idxs[t['li']]
    first = set()
    for t in toks:
        if t['li'] not in first: first.add(t['li']); t['par'] = lines[t['li']].get('par', False)
        else: t['par'] = False
        t['small'] = lines[t['li']]['h'] < 0.85 * lines[t['li']].get('hb', 99)
        # a footnote number printed against the word ('things,4', 'of1', 'saith,12”')
        m = re.fullmatch(r'(.*[A-Za-z][.,;:?!”’"\')\]]*)(\d{1,2})([”"’\']?[.,;:]?)', t['t'])
        if m and not re.fullmatch(r'\d+(st|nd|rd|th|d)', t['t']): t['t'] = m.group(1) + m.group(3)
    return toks

SEC1 = re.compile(r'^\W{0,2}\[\s*[1iIl!]\s*[.,]?\s*\]')
def split_homily(lines, a, b, W):
    """Lines a..b (after the heading) -> (ref line idxs, quote line idxs, body line idxs)."""
    if W.get('kind') == 'sermon':      # Augustine: '[LII. Ben.]', then the title in small capitals, then '1.'
        skip, title = [], []
        i = a
        while i < b and len(skip) < 4 and (SHEAD.match(text_of(lines[i])) or (len(lines[i]['words']) <= 3 and re.search(r'RM[O0]N|SERM', text_of(lines[i]))) or re.search(r'\bBEN\b|^\W*\[?\s*[LXVIC]{1,8}\W*$', text_of(lines[i]), re.I) or len(re.sub(r'[^A-Za-z]', '', text_of(lines[i]))) <= 2):
            skip.append(i); i += 1
        def caps(t):
            letters = [c for c in t if c.isalpha()]
            return letters and sum(c.isupper() for c in letters) >= 0.7 * len(letters)
        j = i                               # the title is set in small capitals
        while j < min(b, i + 20) and caps(text_of(lines[j])) and not SEC1B.match(text_of(lines[j])): j += 1
        title = list(range(i, j)); i = j
        return skip, title, list(range(i, b))
    ref, quote = [], []
    i = a
    while i < b and len(ref) < 4:
        l = lines[i]; t = text_of(l)
        if len(re.sub(r'[^A-Za-z0-9]', '', t)) <= 2 and len(l['words']) <= 2: ref.append(i); i += 1; continue   # a speck
        if len(l['words']) <= 5 and l['pg'] == lines[a]['pg'] and not re.match(r'^\W*["“‘\']', t) and not SEC1.match(t) and \
                (re.search(W['abbr'], t, re.I) or re.match(r'^\W*[A-Z][A-Za-z.]{2,9}\s+[ivxlcIVXLC1l]{1,6}\.', t) or re.fullmatch(r'[\W\dIVXLCivxlc.,;\s\-–—Iilg]+', t)):
            ref.append(i); i += 1; continue
        break
    closed = False
    while i < b and lines[i]['kind'] == 'full':
        quote.append(i); t = text_of(lines[i]); i += 1
        if CLOSEQ.search(t) and not re.match(r'^\W*["“]\W*$', t): closed = True; break     # the closing quotation mark
    if not quote:                 # vol. XIV: the text is set in the column, and the homily begins at "[1.]"
        for j in range(i, min(b, i + 25)):
            if SEC1.match(text_of(lines[j])):
                cand = list(range(i, j))
                if cand and re.search(r'[a-z]', ' '.join(text_of(lines[x]) for x in cand)): quote = cand
                i = j; break
        if not quote and i < b and re.match(r'^\W{0,2}["“*]', text_of(lines[i])):
            for j in range(i, min(b, i + 20)):
                if CLOSEQ.search(text_of(lines[j])): quote = list(range(i, j + 1)); i = j + 1; break
    if quote and not closed:      # the quotation's last, short line sits in the column below
        for j in range(i, min(b, i + 2)):
            if CLOSEQ.search(text_of(lines[j])):
                quote.extend(range(i, j + 1)); i = j + 1; break
    body = list(range(i, b))
    return ref, quote, body

# ---------------------------------------------------------------- voting
def locate(ak, ok, idx, n=4):
    """(start, end) in ok of the stretch matching ak: each end estimated from unique 4-grams near that end."""
    def ends(rng, tail):
        vals = []
        for i in rng:
            g = tuple(ak[i:i + n])
            if len(g) == n and all(g) and len(idx.get(g, ())) == 1:
                vals.append(idx[g][0] + ((len(ak) - i) if tail else -i))
            if len(vals) >= 40: break
        if len(vals) < 2: return None
        best = max(vals, key=lambda o: sum(1 for x in vals if abs(x - o) <= 25))
        if sum(1 for x in vals if abs(x - best) <= 25) < 2: return None
        return int(statistics.median([x for x in vals if abs(x - best) <= 25]))
    L = len(ak)
    a = ends(range(0, min(L, 1500)), False); b = ends(range(L - n, max(-1, L - 1500), -1), True)
    if a is None or b is None or b <= a: return None
    return max(0, a - 40), min(len(ok), b + 40)

MARK = "'^*°`’‘¹²³"
def strip_mark(t, c):
    """Remove a footnote mark the scanner read as part of the word (e.g. 'Communion,'' or 'life.^'), when the
    transcription has the same word without it."""
    if c is None: return t
    pre, core, suf = O.edges(t); cp, cc, cs = O.edges(c)
    if O.key(core) != O.key(cc) or suf == cs: return t
    q = lambda s: s.replace('’', "'").replace('‘', "'").replace('”', '"').replace('“', '"')
    if q(suf).startswith(q(cs)) and all(ch in MARK or ch.isdigit() for ch in suf[len(cs):]): return pre + core + suf[:len(cs)]
    if re.fullmatch(r'[\d' + re.escape(MARK) + r']+', suf) and not cs: return pre + core
    if re.fullmatch(r'[.,;:?!]?[\d' + re.escape(MARK) + r']+', suf) and cs[:1] == suf[:1] and len(cs) == 1: return pre + core + cs
    return t

def correct(A, Bt, Bidx, Ct, Cidx, V, log):
    """A: base tokens of one homily. Returns list of (token text, par) after voting."""
    ak = [O.key(t['t']) for t in A]
    others = []; maps = {}
    for nm, toks, idx in (('B', Bt, Bidx), ('C', Ct, Cidx)):
        sp = locate(ak, [O.key(t['t']) for t in toks], idx)
        if not sp: maps[nm] = None; continue
        seg = toks[sp[0]:sp[1]]
        mp, spans = O.align(ak, [O.key(t['t']) for t in seg])
        others.append((seg, mp, spans)); maps[nm] = (seg, mp, sp)
    out, vlog = O.vote(A, others, V)
    log['voted'] += len(vlog)
    # Greek or other words the scanner could not read, where the transcription has them
    res = [[w, A[i]['par'], i, A[i].get('q', False)] for i, w in enumerate(out)]
    if maps.get('C'):
        seg, mp, sp = maps['C']
        for r in res:
            j = mp[r[2]]
            if j is None or not r[0]: continue
            c = seg[j]['t']
            r[0] = strip_mark(r[0], c)
        # words printed in small capitals (titles, the first words of a sermon): the transcription's capitalisation
        for r in res:
            j = mp[r[2]]
            if j is None or not r[0]: continue
            pre, core, suf = O.edges(r[0]); cp, cc, cs = O.edges(seg[j]['t'])
            if (len(core) >= 2 or A[r[2]].get('q')) and core.isupper() and O.key(core) == O.key(cc) and not cc.isupper(): r[0] = pre + cc + suf
        # the heading text (a title in small capitals): where the second scan reads a word as the transcription does, take it
        if maps.get('B'):
            bseg_, bmp_, _ = maps['B']
            for r in res:
                j = mp[r[2]]; jb = bmp_[r[2]]
                if not r[0] or not A[r[2]].get('q') or j is None or jb is None: continue
                kc = O.key(seg[j]['t']); kb = O.key(bseg_[jb]['t'])
                if kb == kc and O.key(r[0]) != kc:
                    pre, core, suf = O.edges(r[0]); _, cc, _ = O.edges(seg[j]['t']); r[0] = pre + cc + suf; log['title_fix'] += 1
        # quotation marks: the transcription's, where the second scan reads them so too or the base has a jumble ('’”’See')
        QQ = '’\'"”“‘*`'
        bm = maps.get('B')
        for r in res:
            j = mp[r[2]]
            if j is None or not r[0]: continue
            c = seg[j]['t']; pre, core, suf = O.edges(r[0]); cp, cc, cs = O.edges(c)
            if O.key(core) != O.key(cc): continue
            bt_ = None
            if bm and bm[1][r[2]] is not None: bt_ = bm[0][bm[1][r[2]]]['t']
            bp, _, bs = O.edges(bt_) if bt_ else ('', '', '')
            nq = lambda x: x.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")
            def fixq(a, b_, c_):
                if a == c_ or not a or not all(ch in QQ for ch in a) or not c_ or not all(ch in QQ + '(' for ch in c_): return a
                if (bt_ and nq(b_) == nq(c_)) or (len(a) >= 2 and len(set(nq(a))) > 1) or '*' in a or '`' in a or (nq(a) == "''" and nq(c_) == '"'):
                    log['quotes'] += 1; return c_
                return a
            pre = fixq(pre, bp, cp)
            if suf and cs:
                m1 = re.match(r'^(.*?)([' + re.escape(QQ) + r']+)$', suf); m2 = re.match(r'^(.*?)([' + re.escape(QQ) + r']+)$', cs)
                m3 = re.match(r'^(.*?)([' + re.escape(QQ) + r']+)$', bs) if bs else None
                if m1 and m2 and m1.group(1).rstrip(QQ) == m2.group(1).rstrip(QQ):
                    suf = m1.group(1) + fixq(m1.group(2), m3.group(2) if m3 else '', m2.group(2))
            r[0] = pre + core + suf
        # stray marks with no counterpart, and Greek the scanner garbled (from notes set among the lines)
        for r in res:
            if not r[0] or mp[r[2]] is not None: continue
            if re.fullmatch(r'[\d' + re.escape(MARK) + r'"=•■«»|\\_~<>{}€\-.,;:]{1,4}', r[0]) and not re.fullmatch(r'\d{2,3}\.?|[—-]', r[0]):
                log['marks'] += 1; r[0] = ''
            elif re.search(r'[<>{}\\|€«»=]|\w[(/)]\w|[a-z]\d[a-z]|[A-Za-z][^\x00-\x7f’‘“”—–éèêëïöüàâçæœ]', r[0]):
                log['garbled'] += 1; r[0] = ''
        # notes printed in small type, or in brackets, set among the lines, with no counterpart in the transcription
        k = 0
        while k < len(res):
            r = res[k]
            if r[0] and mp[r[2]] is None and r[0].startswith('['):
                e_ = next((x for x in range(k, min(len(res), k + 30)) if res[x][0].rstrip('.,;:').endswith(']')), None)
                if e_ is not None and all(mp[res[x][2]] is None for x in range(k, e_ + 1)):
                    for x in range(k, e_ + 1): res[x][0] = ''
                    log['brackets'] += e_ + 1 - k; k = e_ + 1; continue
            k += 1
        for k, r in enumerate(res):
            if r[0] and mp[r[2]] is None and A[r[2]].get('small') and not A[r[2]].get('q') and (
                    (k > 0 and mp[res[k - 1][2]] is None and A[res[k - 1][2]].get('small')) or
                    (k + 1 < len(res) and mp[res[k + 1][2]] is None and A[res[k + 1][2]].get('small'))):
                r[0] = ''; log['small'] += 1
        for r in res:   # marks the scanner attached to a word ('=^injures', 'thereof,*')
            if r[0]:
                r[0] = re.sub(r'^[=•■«»^*|]+(?=[\w“"‘])', '', r[0])
                r[0] = re.sub(r'(?<=[\w.,;:?!”’"\'])[=•■«»^*|]+$', '', r[0])
        # stretches the base scan misread badly (lines skipped, columns run together, footnotes let through):
        # where the second scan of the same plates reads the stretch as the transcription does, take the second scan's
        # reading (itself voted against the transcription); where neither scan has a counterpart in the transcription and
        # the stretch looks like a footnote, drop it.
        ck = [O.key(t['t']) for t in seg]
        sm = difflib.SequenceMatcher(None, ak, ck, autojunk=False)
        c2b = {}
        if maps.get('B'):
            bseg = maps['B'][0]
            bk = [O.key(t['t']) for t in bseg]
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, bk, ck, autojunk=False).get_opcodes():
                if op == 'equal':
                    for k in range(i2 - i1): c2b[j1 + k] = i1 + k
        def sim(x, y):
            if not x and not y: return 1.0
            return difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()
        subs = []
        al = [i for i in range(len(A)) if mp[i] is not None]
        first_al, last_al = (al[0], al[-1]) if al else (0, len(A))
        ops_ = sm.get_opcodes()
        for oi, (op, i1, i2, j1, j2) in enumerate(ops_):
            if op == 'equal' or max(i2 - i1, j2 - j1) < 3: continue
            if i1 <= first_al or i2 > last_al: continue    # the located stretch of the witnesses runs past the homily's ends
            # only between two runs the base and the transcription share
            if not (oi > 0 and ops_[oi - 1][0] == 'equal' and ops_[oi - 1][2] - ops_[oi - 1][1] >= 4 and
                    oi + 1 < len(ops_) and ops_[oi + 1][0] == 'equal' and ops_[oi + 1][2] - ops_[oi + 1][1] >= 4): continue
            b1 = c2b.get(j1 - 1, None); b2 = c2b.get(j2, None)
            done = False
            if b1 is not None and b2 is not None and b2 >= b1 + 1:
                breg = bseg[b1 + 1:b2]
                rb = sim([O.key(t['t']) for t in breg], ck[j1:j2]); ra = sim(ak[i1:i2], ck[j1:j2])
                if rb >= 0.75 and rb > ra + 0.15:
                    bt = [dict(t) for t in breg]
                    mp2, sp2 = O.align([O.key(t['t']) for t in bt], ck[j1:j2])
                    w2, _ = O.vote(bt, [(seg[j1:j2], mp2, sp2)], V)
                    w2 = [strip_mark(w, seg[j1 + mp2[k]]['t'] if mp2[k] is not None else None) for k, w in enumerate(w2)]
                    par0 = A[i1]['par'] if i1 < len(A) else False
                    q0 = all(A[k].get('q', False) for k in range(i1, i2)) if i1 < i2 else (A[i1 - 1].get('q', False) and i1 < len(A) and A[i1].get('q', False))
                    subs.append((i1, i2, [[w, (par0 if k == 0 else bool(bt[k].get('par'))), -1, q0] for k, w in enumerate(w2) if w]))
                    log['from_second_scan'] += len(bt); done = True
            if not done and op in ('delete', 'replace') and (i2 - i1) - (j2 - j1) >= 3:
                span = ' '.join(A[k]['t'] for k in range(i1, i2))
                if op == 'delete':
                    chunks = []                       # judge each printed line of the stretch by itself
                    for k in range(i1, i2):
                        if chunks and A[k]['li'] == A[chunks[-1][-1]]['li']: chunks[-1].append(k)
                        else: chunks.append([k])
                    gone = []
                    for ch in chunks:
                        t_ = ' '.join(A[k]['t'] for k in ch)
                        ks = [O.key(A[k]['t']) for k in ch if O.key(A[k]['t'])]
                        bad = sum(1 for x in ks if x not in V and not x.isdigit())
                        garb = sum(1 for k in ch if re.search(r'[<>{}\\|€«»]|\w[(/)]\w|[a-z]\d[a-z]', A[k]['t']))
                        small = sum(1 for k in ch if A[k].get('small')) > 0.5 * len(ch)
                        note = (re.search(r'[\[\]]|\bR\.\s*[Vv]\b|[—-]\s*R\.|\b(?:Comp|Cf|Vid|Gr|Lit|al)\.\s', t_)
                                or re.search(r'(?:^|\s)(?:[1-3I]\s)?[A-Z][a-z]{1,5}\.?\s+[ivxlcIVXLC]{1,6}\.\s*\d', t_)
                                or garb >= max(1, 0.2 * len(ch)) or bad > 0.6 * max(1, len(ks)) or (small and (bad > 0.25 * max(1, len(ks)) or re.match(r'^\W*\d', t_))))
                        if note: gone.extend(ch)
                    if gone:
                        g = set(gone)
                        for k in range(i1, i2):
                            if k in g: subs.append((k, k + 1, []))
                        log['dropped'] += len(g); log['extra'].append('DROP ' + ' '.join(A[k]['t'] for k in gone)[:150])
                    if len(gone) < i2 - i1: log['extra'].append(' '.join(A[k]['t'] for k in range(i1, i2) if k not in set(gone))[:160])
                else: log['extra'].append(span[:160])
        for i1, i2, new in sorted(subs, key=lambda x: -x[0]):
            at = [k for k, r in enumerate(res) if i1 <= r[2] < i2]
            if at: res[at[0]:at[-1] + 1] = new
            else:
                k0 = next((k for k, r in enumerate(res) if r[2] >= i2), len(res)); res[k0:k0] = new
    ws = spell([r[0] for r in res], V, log)
    for r, w in zip(res, ws): r[0] = w
    if maps.get('C'):
        fk = [O.key(r[0]) for r in res if r[0] and O.key(r[0])]
        ck2 = [x for x in (O.key(t['t']) for t in maps['C'][0]) if x]
        sm_ = difflib.SequenceMatcher(None, fk, ck2, autojunk=False)
        m_ = sum(b.size for b in sm_.get_matching_blocks())
        big = sorted([o for o in sm_.get_opcodes() if o[0] != 'equal'], key=lambda o: -max(o[2] - o[1], o[4] - o[3]))[:4]
        for op, i1, i2, j1, j2 in big:
            if max(i2 - i1, j2 - j1) >= 6: log['extra'].append(f'DIFF {op} A:{" ".join(fk[i1:i2])[:140]} | C:{" ".join(ck2[j1:j2])[:140]}')
        log['cover_pm'] = int(1000 * m_ / max(1, len(fk)))          # share of the text found in order in the transcription
    return [(w, p, q) for w, p, _, q in res if w]

_F = None
def freq():
    global _F
    if _F is None:
        c = collections.Counter()
        for vi in VOLS.values():
            t = open(f'{SRC}/ccel_{vi["ccel"]}.txt', encoding='utf-8', errors='replace').read()
            c.update(w.lower() for w in re.findall(r'[A-Za-z]+', t))
        _F = c
    return _F
PAIRS = [(a, b) for p in O.CONF for a, b in (tuple(p), tuple(p)[::-1])] + [('rn', 'm'), ('m', 'rn'), ('li', 'h'), ('tl', 'd'), ('ii', 'n'), ('n', 'ii'),
         ('ii', 'h'), ('tli', 'th'), ('tii', 'th'), ('wli', 'wh'), ('c', 'e'), ('e', 'c'), ('1', 'l'), ('1', 'i'), ('I', 'l'), ('fi', 'h'), ('ri', 'n')]
def candidates(k, V):
    out = set()
    for a, b in PAIRS:
        st = 0
        while True:
            i = k.find(a, st)
            if i < 0: break
            w = k[:i] + b + k[i + len(a):]
            if w in V: out.add(w)
            else:                                   # two confusions in one word ('tliiiks')
                for a2, b2 in PAIRS:
                    j = w.find(a2)
                    if j >= 0 and (w[:j] + b2 + w[j + len(a2):]) in V and len(k) >= 5: out.add(w[:j] + b2 + w[j + len(a2):])
            st = i + 1
    for i in range(len(k)):                      # a letter the scanner invented
        w = k[:i] + k[i + 1:]
        if w in V and len(w) >= 3: out.add(w)
    return out
def spell(words, V, log):
    F = freq(); out = list(words)
    for i in range(len(out) - 1):           # a word the scanner split ('sinn er')
        a, b = out[i], out[i + 1]
        if not a or not b or re.search(r'[.,;:?!—-]$', a): continue
        ka, kb = O.key(a), O.key(b)
        if ka and kb and (ka not in V or kb not in V) and ka + kb in V and len(ka + kb) >= 5:
            out[i] = a + b.lstrip(); out[i + 1] = ''; log['spell'] += 1
    for i, t in enumerate(out):
        if not t: continue
        pre, core, suf = O.edges(t)
        if not core or not re.fullmatch(r"[A-Za-z1]{2,}(?:['’][a-z]+)?", core): continue
        k = core.lower().replace("'", '').replace('’', '')
        if k in V or any(p and p in V for p in [k.split('-')[0]] if False): continue
        if core[:1].isupper() and not core.isupper() and F[k] > 0: continue
        cs = sorted(candidates(core.lower() if "'" not in core and '’' not in core else k, V), key=lambda w: -F[w])
        if not cs or F[cs[0]] < 2 or (len(cs) > 1 and F[cs[1]] * 4 > F[cs[0]]): continue
        new = cs[0]
        if "'" in core or '’' in core: continue
        if core.isupper() and len(core) > 1: new = new.upper()
        elif core[:1].isupper(): new = new[:1].upper() + new[1:]
        out[i] = pre + new + suf; log['spell'] += 1
    return out

GREEK_DROPPED = [0]
def rejoin(res, V):
    """A word broken at a line end whose second half came after a dropped note ('unencum-' ... 'bered')."""
    out = []
    for r in res:
        w = r[0]
        if out and out[-1][0].endswith('-') and not out[-1][0].endswith('--') and len(out[-1][0]) > 2 and re.match(r'^[a-z]', w):
            j = O.fix_hyphen(out[-1][0], w, V)
            if O.key(j) in V or '-' in j: out[-1] = (j, out[-1][1], out[-1][2]); continue
        out.append(tuple(r))
    def fx(w):
        w = re.sub(r'^13(?=[a-z]{2})', 'B', w)
        w = re.sub(r'^\[[iIl!]\.?\]$', '[1.]', w)
        w = re.sub(r'(?<=[a-z])\|\)(?=[a-z])', 'p', w); w = re.sub(r'^\(\)(?=[a-z])', 'o', w)
        w = re.sub(r'^[*•■^]+[’\'](?=[A-Za-z])', '"', w)
        return w
    out = [(fx(w), p, q) for w, p, q in out]
    # Greek words in brackets that the scanner read as Latin letters ('(xpocracia)'): left out
    def greekish(w):
        k = O.key(w); return bool(k) and k not in V and not k.isdigit() and not re.fullmatch(r'[ivxlc]+', k)
    k = 0; res = []
    while k < len(out):
        w = out[k][0]
        if w.startswith('('):
            e_ = next((x for x in range(k, min(len(out), k + 4)) if ')' in out[x][0]), None)
            if e_ is not None and all(greekish(out[x][0].strip('(),;:.')) for x in range(k, e_ + 1)):
                tail = re.sub(r'^.*\)', '', out[e_][0])
                if tail and res: res[-1] = (res[-1][0] + tail, res[-1][1], res[-1][2])
                GREEK_DROPPED[0] += 1; k = e_ + 1; continue
        res.append(out[k]); k += 1
    ws = O.repair([w for w, p, q in res], V)
    out2 = []
    for w in ws:      # words the scanner ran together, with or without quotation marks between ('them.’”And', 'Forsince')
        w = re.sub(r'([.,;:?!][’”\'"]+)(?=[A-Z][a-z])', r'\1 ', w)
        w = re.sub(r'\bC(?:z|e|ze|ce|œ)s(ar)', r'Cæs\1', w)
        pre, core, suf = O.edges(w)
        if ' ' not in w and core.isalpha() and len(core) >= 5 and O.key(core) not in V:
            k_ = core.lower()
            opts = [j for j in range(2, len(k_) - 1) if k_[:j] in V and k_[j:] in V and (k_[:j] in O.COMMON or k_[j:] in O.COMMON)]
            if len(opts) == 1: j = opts[0]; w = pre + core[:j] + ' ' + core[j:] + suf
        out2.append(w)
    ws = out2
    res = [(re.sub(r'\((v|ver|ch)\.(?=\d)', r'(\1. ', w), p, q) for w, (_, p, q) in zip(ws, res)]
    return res

# ---------------------------------------------------------------- text tidying
def tidy(s):
    s = re.sub(r'\s+([.,;:?!])(?=[\s"\']|$)', r'\1', s)
    s = re.sub(r'(?<=\w)\s*--\s*(?=\w)', '—', s)
    s = C.smart(s)
    s = re.sub(r'”{2,}', '”', s); s = re.sub(r'“{2,}', '“', s); s = re.sub(r'’’', '”', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def body_paras(toks):
    paras = []
    for w, p in toks:
        if p or not paras: paras.append([w])
        else: paras[-1].append(w)
    out = []
    for ws in paras:
        s = tidy(' '.join(ws))
        if not s: continue
        if out and re.match(r'^[a-z]', s) and not re.search(r'[.!?:”’)]$', out[-1]): out[-1] += ' ' + s   # a false paragraph break
        else: out.append(s)
    return out

def smallcaps_start(s):
    """The first words of a homily are printed in small capitals ('I HEAR many say')."""
    ws = s.split(' ')
    k0 = 1 if ws and re.fullmatch(r'\[\d+\.\]|\d+\.', ws[0]) else 0
    for k in range(k0, min(k0 + 3, len(ws))):
        core = re.sub(r'[^A-Za-z]', '', ws[k])
        if len(core) >= 2 and core.isupper() and core not in ('II', 'III'):
            ws[k] = ws[k][0] + ws[k][1:].lower() if k == k0 else ws[k].lower()
        else: break
    return ' '.join(ws)

def pick_title(a, b, c, V):
    """A sermon's title, set in small capitals, as read in two scans: the reading closer to the transcription is the base;
    a base word is replaced by the transcription's only where the other scan agrees with it, or the base word is not a word."""
    c = re.sub(r'([,;:.])(["“])', r'\1 \2', c)
    A, B, Cw = a.split(), b.split(), c.split()
    ka, kb, kc = ([O.key(x) for x in L] for L in (A, B, Cw))
    ra = difflib.SequenceMatcher(None, ka, kc, autojunk=False).ratio(); rb = difflib.SequenceMatcher(None, kb, kc, autojunk=False).ratio()
    base, kbase, oth, koth = (A, ka, B, kb) if ra >= rb else (B, kb, A, ka)
    so = set(k for k in koth if k)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, kbase, kc, autojunk=False).get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1):
                pre, core, suf = O.edges(base[i1 + k]); _, cc, _ = O.edges(Cw[j1 + k])
                out.append(pre + (cc if core.isupper() or core.lower() == cc.lower() else core) + suf)
        elif op == 'replace' and (''.join(kbase[i1:i2]) == ''.join(kc[j1:j2]) or
                                  all((x not in V) or (x not in so) for x in kbase[i1:i2] if x) and all(y in so for y in kc[j1:j2] if y)):
            out.extend(Cw[j1:j2])
        elif op == 'replace' and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                x, y = kbase[i1 + k], kc[j1 + k]
                out.append(Cw[j1 + k] if (y in so or x not in V or not x) else base[i1 + k])
        elif op == 'delete':
            out.extend(w for w, x in zip(base[i1:i2], kbase[i1:i2]) if x and x in V and x in so)
        elif op == 'insert':                # words the base lost: only where the other scan has (nearly) all of them
            if sum(1 for j in range(j1, j2) if kc[j] in so) >= 0.8 * (j2 - j1): out.extend(Cw[j1:j2])
        else:
            out.extend(base[i1:i2])
    return ' '.join(out)

def ccel_heads(lines, CP, V):
    """Where the scan's OCR lost the large 'HOMILY II.' headings (vol. XI): find each homily's opening words, as the
    transcription gives them, in the scan's text; the short lines just above (the reference) begin the homily.
    Returns n -> index of the line before the homily's first line."""
    toks = tokens_for(lines, list(range(len(lines))), V)
    keys = [O.key(t['t']) for t in toks]; idx = O.ngram_index(keys)
    ck = [O.key(t['t']) for t in CP['toks']]
    got = {}; last = -1
    for n in sorted(CP['heads']):
        sermon = 'body_at' in CP['heads'][n]
        at = CP['heads'][n].get('body_at', CP['heads'][n]['at']); offs = []
        for r in range(0, 60):
            g = tuple(ck[at + r:at + r + 4])
            if len(g) == 4 and all(g) and len(idx.get(g, ())) == 1: offs.append(idx[g][0] - r)
        if len(offs) < 2: continue
        best = max(offs, key=lambda o: sum(1 for x in offs if abs(x - o) <= 3))
        st = max(0, min(len(toks) - 1, best))
        li = toks[st]['li']
        if li <= last: continue
        j = li - 1
        if sermon:     # back over the title in small capitals, the Benedictine number and the heading
            def caps(t):
                L_ = [c for c in t if c.isalpha()]; return L_ and sum(c.isupper() for c in L_) >= 0.7 * len(L_)
            while j > last and li - j <= 22 and (caps(text_of(lines[j])) or len(lines[j]['words']) <= 3) and \
                    not re.search(r'\b(?:Amen|God)\.?$', text_of(lines[j])): j -= 1
        else:
            while j > last and li - j <= 4 and len(lines[j]['words']) <= 5 and lines[j]['pg'] == lines[li]['pg'] and \
                    not re.search(r'\bAmen\.', text_of(lines[j])): j -= 1
        got[n] = j; last = li
    return got

# ---------------------------------------------------------------- build
def build_work(W, V, rep):
    vi = VOLS[W['vol']]
    P, lines, heads = work_lines(vi['base'], W, vi)
    PB, linesB, headsB = work_lines(vi['other'], W, vi)
    parts = ccel_tokens(vi['ccel'], W.get('word', 'Homily'))
    CP = parts[W['part']]
    if W.get('seg') == 'ccel':
        got = ccel_heads(lines, CP, V); gotB = ccel_heads(linesB, CP, V)
    else:
        got = pick_heads(heads, W, lines); gotB = pick_heads(headsB, W, linesB)
        for g_, L_ in ((got, lines), (gotB, linesB)):      # headings the scanner could not read: find the opening words instead
            miss = [n for n in range(1, W['n'] + 1) if n not in g_]
            if miss:
                alt = ccel_heads(L_, CP, V)
                for n in miss:
                    if n in alt:
                        prv = max([g_[x] for x in g_ if x < n], default=-1); nxt_ = min([g_[x] for x in g_ if x > n], default=10 ** 9)
                        if prv < alt[n] + 1 < nxt_: g_[n] = alt[n] + 1
    Ct = CP['toks']; Cidx = O.ngram_index([O.key(t['t']) for t in Ct])
    # second scan as one stream (body lines of the work)
    b0 = min(gotB.values()) if gotB else 0
    b1 = len(linesB)
    Bt = tokens_for(linesB, list(range(b0, b1)), V); Bidx = O.ngram_index([O.key(t['t']) for t in Bt])
    # page numbers: scan page -> printed page (from contents entries "Homily IV. ... 20")
    off = page_offset(P, lines, got, W)
    missing = [n for n in range(1, W['n'] + 1) if n not in got]
    wrep = dict(heads_found=len(got), missing=missing, homilies=[])
    order = sorted(got.items())
    # the end of the work: the next run of headings, or an "INDEX" page
    endline = len(lines)
    nxt = [i for i, n in heads if i > order[-1][1] and n == 1]
    if nxt: endline = nxt[0] - 1
    for k, (n, hi) in enumerate(order):
        e = (order[k + 1][1] + (1 if W.get('seg') == 'ccel' else 0)) if k + 1 < len(order) else endline
        if k + 1 == len(order):   # the last piece: stop at the transcription's last words, else at its closing "Amen." (the indexes follow)
            endk = [x for x in (O.key(t['t']) for t in Ct[-12:]) if x][-4:]
            kl = [(O.key(t['t']), t['li']) for t in tokens_for(lines, list(range(hi + 1, e)), V) if O.key(t['t'])]
            ks_ = [x for x, _ in kl]
            hit = next((m for m in range(len(ks_) - 3) if ks_[m:m + 4] == endk), None)
            if hit is not None: e = kl[hit + 3][1] + 1
            want = len(Ct) - CP['heads'][n]['at'] if n in CP['heads'] else 3000
            cnt = 0
            for j in range(hi + 1, e):
                cnt += len(lines[j]['words'])
                if cnt > 0.6 * want and re.search(r'\bAmen\.', text_of(lines[j])): e = j + 1; break
                if cnt > 1.15 * want + 200: e = j + 1; break
        ref_i, quote_i, body_i = split_homily(lines, hi + 1, e, W)
        log = collections.Counter(); log['extra'] = []
        A = tokens_for(lines, quote_i + body_i, V)
        qs = set(quote_i)
        for t in A: t['q'] = t['li'] in qs
        res = correct(A, Bt, Bidx, Ct, Cidx, V, log)
        g0 = GREEK_DROPPED[0]; res = rejoin(res, V); greek = GREEK_DROPPED[0] > g0
        if greek: log['greek_dropped'] += GREEK_DROPPED[0] - g0
        qt = [w for w, p, q in res if q]
        bt = [(w, p) for w, p, q in res if not q]
        # notes set after the closing doxology
        am = [k for k, (w, p) in enumerate(bt) if re.search(r'\bAmen\.', w)]
        if am and len(bt) - am[-1] - 1 < 150 and am[-1] > 0.5 * len(bt):
            if len(bt) - am[-1] - 1: log['extra'].append('TAIL ' + ' '.join(w for w, p in bt[am[-1] + 1:])[:150])
            bt = bt[:am[-1] + 1]
        quote = tidy(' '.join(qt)) if qt else ''
        if W.get('kind') == 'sermon' and n in gotB and CP['heads'].get(n, {}).get('title'):
            _, tB, _ = split_homily(linesB, gotB[n] + 1, min(len(linesB), gotB[n] + 25), W)
            quote = tidy(pick_title(' '.join(qt), ' '.join(text_of(linesB[i]) for i in tB), CP['heads'][n]['title'], V))
        if W.get('kind') == 'sermon':
            quote = re.sub(r'(\b[ivxlc]+\.,?\s)I\b', r'\g<1>1', quote); quote = re.sub(r'\bChap\. in\.', 'Chap. iii.', quote)
            quote = re.sub(r'^\[[^\]]*\]\s*', '', quote); quote = re.sub(r'^\[\S+\s+\S+\s+(?=O[nf]\b|Again|The\b)', '', quote)
        if W.get('kind') == 'sermon':      # the sermon begins at its first numbered paragraph
            k1 = next((k for k in range(min(len(bt), 60)) if re.fullmatch(r'[1ijl]\.', bt[k][0])), None)
            if k1 is not None:
                if k1: log['extra'].append('HEADLEFT ' + ' '.join(w for w, p in bt[:k1])[:150])
                bt = [('1.', True)] + bt[k1 + 1:]
        body = body_paras(bt)
        if body: body[0] = smallcaps_start(body[0])
        printed = ' '.join(text_of(lines[i]) for i in ref_i)
        printedB = ''
        if n in gotB:
            hb_ = gotB[n]; rB, _, _ = split_homily(linesB, hb_ + 1, min(len(linesB), hb_ + 8), W)
            printedB = ' '.join(text_of(linesB[i]) for i in rB)
        wrep['homilies'].append(dict(n=n, line=hi, page=lines[hi]['pg'], printed=printed, ccel_ref=CP['heads'].get(n, {}).get('ref'),
                                     words=sum(len(p.split()) for p in body) + len(quote.split()), log={k: v for k, v in log.items() if k != 'extra'},
                                     extra=log['extra'][:6]))
        yield dict(n=n, quote=quote, body=body, printed=printed, printedB=printedB, greek=greek, pg=lines[hi]['pg'], page=(lines[hi]['pg'] - off) if off is not None else None,
                   ccel_ref=CP['heads'].get(n, {}).get('ref'), refB=None, log=log)
    rep[W['key']] = wrep

def page_offset(P, lines, got, W):
    """Most common (scan page - printed page) from page numbers in the running heads."""
    c = collections.Counter()
    for pi, p in enumerate(P):
        for pa in p['paras'][:3]:
            for ws in pa[:1]:
                for w in ws:
                    if re.fullmatch(r'\d{1,3}', w[4]) and w[1] < 400: c[pi - int(w[4])] += 1
    return c.most_common(1)[0][0] if c else None

def resolve_refs(W, items, contents):
    """Each homily's text: the heading as read in the base scan, in the second scan and in the table of contents, by majority;
    the CCEL transcription only breaks a tie (its headings sometimes differ from the printing). Must run in order through the book."""
    out = {}; chosen = []
    for it in items:
        scan = [parse_ref(it['printed'], W), parse_ref(it.get('printedB', ''), W), parse_ref(contents.get(it['n'], ''), W)]
        cc = parse_ref(it['ccel_ref'] or '', W)
        c = collections.Counter(x for x in scan if x)
        best = None
        if c:
            best, k = c.most_common(1)[0]
            if k == 1:
                st = collections.Counter((x[0], x[1]) for x in scan + [cc] if x)
                (c0, v0), k2 = st.most_common(1)[0]
                if k2 >= 2: best = (c0, v0, max(x[2] for x in scan + [cc] if x and (x[0], x[1]) == (c0, v0)))
                elif cc: best = cc
        elif cc: best = cc
        chosen.append([it['n'], best, scan + [cc]])
    # a reading out of order with its neighbours: take another candidate that fits
    for k, (n, best, cands) in enumerate(chosen):
        prev = next((x[1] for x in reversed(chosen[:k]) if x[1]), (0, 0, 0))
        nxt = next((x[1] for x in chosen[k + 1:] if x[1]), (999, 999, 999))
        if best and not (prev[:2] <= best[:2] <= nxt[:2]):
            alt = [x for x in cands if x and prev[:2] <= x[:2] <= nxt[:2]]
            chosen[k][1] = alt[0] if alt else best
    for n, best, cands in chosen: out[n] = (best, cands)
    return out

def contents_refs(lines, W):
    """'Homily XIX. — Matt. vi. i. — Take heed ...' lines in the table of contents (before the first homily)."""
    d = {}
    for l in lines:
        t = text_of(l)
        m = re.match(r'^\W*[HI1f][o0f]\s*[mn][\w.]{1,4}\W*\s*([IVXLCl1]{1,8})\W+\s*(.*)$', t, re.I)
        if m and re.search(W['abbr'], m.group(2)[:12], re.I):
            n = rom(m.group(1))
            if n not in d: d[n] = m.group(2)[:40]
    return d

# ---------------------------------------------------------------- render
SRCLINE = ('Text: John Chrysostom (c. 347–407), Homily {rn} on {on_full}, {tr}, in ' + NPNF + ', vol. {vrom}, ed. Philip Schaff ({imprint}){pg}. '
           'The translation is in the public domain. Read from the scan of that printing at the Internet Archive '
           '(<a href="https://archive.org/details/{base}">{base}</a>, {copy}); scanning errors were corrected by comparing a second scan of the same plates '
           '(the {other_desc}, <a href="https://archive.org/details/{other}">{other}</a>) and the transcription of the volume by the Christian Classics '
           'Ethereal Library, keeping the wording, spelling and punctuation of the {year} printing. The text was machine-read from the scan and may '
           'contain small errors. The translators’ and editors’ footnotes are omitted{greek}.')

def render(s, prev, nxt):
    W = s['work']; vi = VOLS[W['vol']]
    refs_txt = S.refs_label(s['refs']) if s['refs'] else ''
    meta = f'<p class="sermon-meta"><b>John Chrysostom</b> · Homily {s["rn"]} · <cite>{esc(W["title"])}</cite></p>'
    text = ''
    if s['quote'] or refs_txt:
        text = '<blockquote class="sermon-text">' + (f'<p>{esc(s["quote"])}</p>' if s['quote'] else '') + \
               (f'<span class="ref">{esc(refs_txt)}</span>' if refs_txt else '') + '</blockquote>'
    links = ''
    if s['span']:
        r = s['span'][0]
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{S.ref_hash(x)}">{esc(S.ref_label(x))}</a>' for x in s['span']) + \
                (f' <span class="r">(the homily expounds {esc(S.refs_label(s["span"]))})</span>' if s['span'] != s['refs'] else '') + '</p>'
    body = ''.join(f'<p>{esc(p)}</p>' for p in s['body'])
    pager = '<nav class="pager" aria-label="Homilies">' + (f'<a href="{prev["id"]}.html" rel="prev">← {esc(prev["dtitle"])}</a>' if prev else '<span></span>') + \
            '<a href="chrysostom.html">All of Chrysostom</a>' + (f'<a href="{nxt["id"]}.html" rel="next">{esc(nxt["dtitle"])} →</a>' if nxt else '<span></span>') + '</nav>'
    src = SRCLINE.format(rn=s['rn'], on_full=f'<cite>{esc(W["title"][len("Homilies on "):])}</cite>', tr=W['tr'], vrom=S.roman(W['vol']).upper(),
                         imprint=vi['imprint'], pg=f', p. {s["page"]}' if s.get('page') else '', base=vi['base'], copy=vi['copy'],
                         other=vi['other'], other_desc=vi['other_desc'], year=vi['year'],
                         greek=', and so are a few Greek words in brackets that the scan could not read' if s.get('greek') else '')
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/chrysostom.html">Chrysostom’s Homilies</a></p>'
            f'<h1>{esc(s["dtitle"])}</h1>{meta}{text}{links}<div class="sermon-body">{body}</div>'
            f'<p class="sermon-source">{src}</p>{pager}')
    desc = f'John Chrysostom, Homily {s["rn"]} on {W["on"]}' + (f', on {S.refs_label(s["span"])}' if s['span'] else '') + ' (Nicene and Post-Nicene Fathers).'
    return S.page(f'{s["dtitle"]} (Chrysostom)', desc, f'/study/sermons/{s["id"]}.html', main)

def write_index(a, allS, about, A=None):
    A = A or dict(render=render, by='John Chrysostom', short='Chrysostom’s Homilies', unit='homilies',
                  intro='listed by the passage each one expounds. Chrysostom preached through each book in order, so a homily is listed from the '
                        'verses at its head to the verse where the next homily begins. Each homily also appears in the Study Tools beside its passage.',
                  desc='John Chrysostom’s homilies on the Bible in the Nicene and Post-Nicene Fathers translation, indexed by Bible passage.')
    for f in os.listdir(OUTP):
        if f.startswith(a + '-') or f == a + '.html': os.remove(f'{OUTP}/{f}')
    dd = f'{OUTD}/{a}'
    if os.path.isdir(dd): shutil.rmtree(dd)
    os.makedirs(dd)
    index = {}
    for k, s in enumerate(allS):
        open(f'{OUTP}/{s["id"]}.html', 'w', encoding='utf-8').write(A['render'](s, allS[k - 1] if k else None, allS[k + 1] if k + 1 < len(allS) else None))
        per = {}
        for r in s['span'] or s['iref']:
            bid, c1, v1, c2, v2 = r
            for c in range(c1, c2 + 1):
                if not v1: x, z = 0, 0
                else:
                    x = v1 if c == c1 else 1
                    z = (v2 or v1) if c == c2 else S.nverses(bid, c)
                per.setdefault((bid, c), []).append((x, z, r))
        for (bid, c), lst in per.items():
            whole = any(x == 0 for x, z, r in lst)
            e = dict(id=s['id'], title=s['dtitle'], ref=S.refs_label([r for _, _, r in lst]) if not whole else S.BY_ID[bid]['name'] + ' ' + str(c),
                     v1=0 if whole else min(x for x, z, r in lst), v2=0 if whole else max(z for x, z, r in lst),
                     vol=s['work']['title'], no='', by=A['by'])
            index.setdefault(S.BY_ID[bid]['slug'], {}).setdefault(str(c), []).append(e)
    for slug, chs in index.items():
        for c in chs: chs[c].sort(key=lambda e: (e['v1'], e['v2'], e['id']))
        json.dump(dict(sorted(chs.items(), key=lambda kv: int(kv[0]))), open(f'{dd}/{slug}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    secs, nav = [], []
    for b in S.BOOKS:
        chs = index.get(b['slug'])
        if not chs: continue
        n = len({e['id'] for c in chs.values() for e in c})
        nav.append(f'<li><a href="#{b["slug"]}">{b["name"]}</a> <span class="r">{n}</span></li>')
        part = [f'<h2 id="{b["slug"]}">{b["name"]}</h2>']
        for c in sorted(chs, key=int):
            part.append(f'<h3>{"Psalm" if b["id"] == "Psa" else "Chapter"} {c}</h3><ul class="sermons">' + ''.join(
                f'<li><a href="{e["id"]}.html">{esc(e["title"])}</a> <span class="r">{esc(e["ref"])}</span></li>' for e in chs[c]) + '</ul>')
        part.append('<p class="top"><a href="#top">↑ Books</a></p>')
        secs.append(''.join(part))
    unref = [x for x in allS if not (x['span'] or x['iref'])]
    if unref:
        secs.append(f'<h2 id="other">Other {A["unit"]}</h2><ul class="sermons">' + ''.join(
            f'<li><a href="{x["id"]}.html">{esc(x["dtitle"])}</a></li>' for x in unref) + '</ul>')
        nav.append(f'<li><a href="#other">Other</a> <span class="r">{len(unref)}</span></li>')
    main_html = (f'<div class="sermon-index"><p class="crumbs" id="top"><a href="/study/">Bible study</a></p><h1>{A["short"]}</h1>'
                 f'<p>{len(allS)} {A["unit"]} {about}, {A["intro"]}</p>'
                 f'<ul class="book-list">{"".join(nav)}</ul>{"".join(secs)}</div>')
    open(f'{OUTP}/{a}.html', 'w', encoding='utf-8').write(S.page(A['short'], A['desc'], f'/study/sermons/{a}.html', main_html)
                                                        .replace('bio-page sermon-page', 'bio-page sermon-page sermon-index-page'))
    return index

BOOKRE = [('Mat', r'Matt(?:hew)?'), ('Mrk', r'Mark'), ('Luk', r'Luke'), ('Jhn', r'John'), ('Gal', r'Gal(?:atians)?'), ('Rom', r'Rom(?:ans)?')]
AUGREF = re.compile(r'\b(?P<book>' + '|'.join(f'(?:{v})' for _, v in BOOKRE) + r')\b|(?:Chap\.?\s*)?\b(?P<c>[ivxlcIVXLC]{1,6})\b\.?,?(?:\s*(?:ver\.?\s*)?(?P<v>\d{1,3})(?P<more>(?:\s*(?:[-–]|to|and|,)\s*\d{1,3})*))?')
def aug_refs(title):
    """'Of the words of St. Matthew's Gospel, Chap. iii. 13, ...' -> [(bid, c, v1, c, v2), ...]; a chapter alone -> the whole chapter."""
    out = []; bid = None
    for m in AUGREF.finditer(title):
        if m.group('book'):
            bid = next(k for k, v in BOOKRE if re.fullmatch(v, m.group('book'))); continue
        if not bid or not m.group('c'): continue
        rc = m.group('c')
        if rc in ('I',) and not m.group('v'): continue                  # the pronoun 'I'
        c = rom(rc.lower())
        if not (0 < c <= S.BY_ID[bid]['chapters']): continue
        if not m.group('v'):
            out.append((bid, c, 0, c, 0)); bid_used = True; continue
        v1 = int(m.group('v')); vs = [(v1, v1)]
        for sep, n in re.findall(r'\s*([-–]|to|and|,)\s*(\d{1,3})', m.group('more') or ''):
            n = int(n)
            if sep in '-–to' and sep != ',' and n > vs[-1][0]: vs[-1] = (vs[-1][0], n)
            elif n > vs[-1][1]: vs.append((n, n))
        for x, y in vs:
            if x <= S.nverses(bid, c): out.append((bid, c, x, c, min(y, S.nverses(bid, c))))
        bid = bid if True else None
    seen = []; [seen.append(r) for r in out if r not in seen]
    return seen

AUGSRC = ('Text: Augustine (354–430), Sermon {rn} [{ben} in the Benedictine edition], in <cite>Sermons on Selected Lessons of the New Testament</cite>, '
          'translated by R. G. MacMullen, edited by Philip Schaff, in ' + NPNF + ', vol. VI (New York: The Christian Literature Company, 1888){pg}. '
          'The translation is in the public domain. Read from the scan of that printing at the Internet Archive '
          '(<a href="https://archive.org/details/{base}">{base}</a>, {copy}); scanning errors were corrected by comparing a second scan of the same printing '
          '(the {other_desc}, <a href="https://archive.org/details/{other}">{other}</a>) and the transcription of the volume by the Christian Classics '
          'Ethereal Library, keeping the wording, spelling and punctuation of the 1888 printing. The text was machine-read from the scan and may '
          'contain small errors. The translator’s and editor’s footnotes are omitted{greek}.')
def render_aug(s, prev, nxt):
    W = s['work']; vi = VOLS[W['vol']]
    refs_txt = S.refs_label(s['refs']) if s['refs'] else ''
    meta = f'<p class="sermon-meta"><b>Augustine</b> · Sermon {s["rn"]} · <cite>{esc(W["title"])}</cite></p>'
    text = '<blockquote class="sermon-text">' + (f'<p>{esc(s["quote"])}</p>' if s['quote'] else '') + \
           (f'<span class="ref">{esc(refs_txt)}</span>' if refs_txt else '') + '</blockquote>' if (s['quote'] or refs_txt) else ''
    links = ''
    if s['refs']:
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{S.ref_hash(x)}">{esc(S.ref_label(x))}</a>' for x in s['refs']) + '</p>'
    body = ''.join(f'<p>{esc(p)}</p>' for p in s['body'])
    pager = '<nav class="pager" aria-label="Sermons">' + (f'<a href="{prev["id"]}.html" rel="prev">← {esc(prev["dtitle"])}</a>' if prev else '<span></span>') + \
            '<a href="augustine.html">All of Augustine</a>' + (f'<a href="{nxt["id"]}.html" rel="next">{esc(nxt["dtitle"])} →</a>' if nxt else '<span></span>') + '</nav>'
    src = AUGSRC.format(rn=s['rn'], ben=esc(s.get('ben') or '—'), pg=f', p. {s["page"]}' if s.get('page') else '', base=vi['base'], copy=vi['copy'],
                        other=vi['other'], other_desc=vi['other_desc'],
                        greek=', and so are a few Greek words in brackets that the scan could not read' if s.get('greek') else '')
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/augustine.html">Augustine’s Sermons</a></p>'
            f'<h1>{esc(s["dtitle"])}</h1>{meta}{text}{links}<div class="sermon-body">{body}</div>'
            f'<p class="sermon-source">{src}</p>{pager}')
    desc = f'Augustine, Sermon {s["rn"]}' + (f', on {refs_txt}' if refs_txt else '') + ' (Nicene and Post-Nicene Fathers).'
    return S.page(f'{s["dtitle"]} (Augustine)', desc, f'/study/sermons/{s["id"]}.html', main)

def spans(W, items):
    """Each homily's range: from its heading text to the verse before the next homily's heading."""
    bid = W['bk']; last_ch = S.BY_ID[bid]['chapters']
    starts = [(it['n'], it['ref']) for it in items]
    out = {}
    for k, (n, r) in enumerate(starts):
        if not r: out[n] = None; continue
        c, v1, v2 = r
        nx = next((x for _, x in starts[k + 1:] if x), None)
        if nx is None: ec, ev = last_ch, S.nverses(bid, last_ch)
        elif (nx[0], nx[1]) <= (c, v2): ec, ev = c, v2
        elif nx[1] == 1: ec, ev = nx[0] - 1, S.nverses(bid, nx[0] - 1)
        else: ec, ev = nx[0], nx[1] - 1
        if (ec, ev) < (c, v2): ec, ev = c, v2
        out[n] = (bid, c, v1, ec, ev)
    return out

def nonwords(paras, V):
    n = bad = 0; ex = collections.Counter()
    for p in paras:
        for w in p.split():
            k = O.key(w.replace('æ', 'ae').replace('Æ', 'Ae'))
            if not k or k.isdigit(): continue
            n += 1
            parts = [O.key(x) for x in re.split(r'[-—–]', w) if O.key(x)]
            if k not in V and not re.fullmatch(r'[ivxlc]+', k) and not (len(parts) > 1 and all(x in V for x in parts)): bad += 1; ex[w] += 1
    return n, bad, ex

def main():
    os.makedirs(CACHE, exist_ok=True)
    V = set(O.build_vocab())
    for vi in VOLS.values():
        t = open(f'{SRC}/ccel_{vi["ccel"]}.txt', encoding='utf-8', errors='replace').read()
        V |= {O.key(w) for w in re.findall(r"[A-Za-z]+", t)}
    which = sys.argv[1:] or [w['key'] for w in WORKS]
    rep = {}
    allS = []
    old = {}
    if os.path.exists(f'{WORK}/fathers-items.pkl'): old = pickle.load(open(f'{WORK}/fathers-items.pkl', 'rb'))
    for W in WORKS:
        if W.get('author') == 'augustine':
            if W['key'] in which: build_augustine(W, V, rep, old)
            elif 'rep_' + W['key'] in old: rep[W['key']] = old['rep_' + W['key']]
            continue
        if W['key'] not in which:
            if W['key'] in old: allS.extend(old[W['key']]); rep[W['key']] = old.get('rep_' + W['key'])
            continue
        vi = VOLS[W['vol']]
        items = list(build_work(W, V, rep))
        _, lines, _ = work_lines(vi['base'], W, vi)
        P = load(vi['base'])
        cl = []
        for pi in range(0, 40): cl.extend(page_lines(pi, P[pi]))
        contents = contents_refs(cl, W) if W['part'] == 0 else contents_refs_part(P, W)
        R = resolve_refs(W, items, contents)
        for it in items: it['ref'] = REFFIX.get((W['key'], it['n']), R[it['n']][0]); it['cands'] = R[it['n']][1]
        sp = spans(W, items)
        work = []
        for it in items:
            r = it['ref']
            refs = [(W['bk'], r[0], r[1], r[0], r[2])] if r else []
            span = [sp[it['n']]] if sp.get(it['n']) else []
            iref = [] if r else [(W['bk'], 1, 0, 1, 0)]          # an introductory homily: listed with the first chapter
            rn = S.roman(it['n']).upper()
            work.append(dict(id=f'chrysostom-{W["num0"] + it["n"]:04d}', work=W, n=it['n'], rn=rn, dtitle=f'Homily {rn} on {W["on"]}',
                             quote=it['quote'], body=it['body'], refs=refs, span=span, iref=iref, page=it['page'], cands=it['cands'],
                             words=sum(len(p.split()) for p in it['body']), greek=it.get('greek', False)))
        old[W['key']] = work; old['rep_' + W['key']] = rep[W['key']]
        allS.extend(work)
    pickle.dump(old, open(f'{WORK}/fathers-items.pkl', 'wb'))
    allS.sort(key=lambda s: s['id'])
    augS = old.get('aug', [])
    if allS: write_index('chrysostom', allS, 'by John Chrysostom (c. 347–407), Archbishop of Constantinople, in the English translation of the '
                '<cite>Nicene and Post-Nicene Fathers</cite>, First Series (1888–1890)')
    # report
    summ = {}
    for W in WORKS:
        ws = [s for s in allS + augS if s['work']['key'] == W['key']]
        if not ws: continue
        n = bad = 0; ex = collections.Counter()
        for s in ws:
            a, b, e = nonwords(s['body'] + [s['quote']], V); n += a; bad += b; ex.update(e)
        summ[W['key']] = dict(homilies=len(ws), words=n, nonwords_per_1000=round(1000 * bad / max(1, n), 2), top_nonwords=ex.most_common(40),
                              no_ref=[s['n'] for s in ws if not s['refs']],
                              ref_disagree=[(s['n'], [x for x in s['cands']]) for s in ws if len({x for x in s['cands'] if x}) > 1][:40])
    rep['summary'] = summ
    json.dump(rep, open(f'{WORK}/fathers-report.json', 'w'), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ('top_nonwords', 'ref_disagree')} for k, v in summ.items()}, indent=0))

# Sermons whose title the parser cannot read fully, or whose printed reference is wrong (checked against the words quoted):
AUGFIX = {1: [('Mat', 1, 1, 1, 17), ('Luk', 3, 23, 3, 38)],                 # the genealogies in Matthew and Luke
          12: [('Mat', 8, 8, 8, 8), ('1Co', 8, 10, 8, 10)],
          19: [('Mat', 11, 28, 11, 28)],                                      # printed "xix. 28"; the words are Matt. xi. 28
          33: [('Mat', 18, 21, 18, 21)],                                      # printed "xvii. 21"; the words are Matt. xviii. 21
          46: [('Mrk', 8, 34, 8, 34), ('1Jn', 2, 15, 2, 15)],
          58: [('Luk', 12, 35, 12, 35), ('Psa', 34, 12, 34, 12)],
          60: [('Luk', 13, 6, 13, 6), ('Psa', 9, 19, 9, 19)],
          77: [('Jhn', 5, 25, 5, 25), ('1Co', 2, 9, 2, 9)],
          87: [('Jhn', 10, 0, 10, 0)]}                                       # "The tenth chapter of the Gospel of John"
def build_augustine(W, V, rep, old):
    vi = VOLS[W['vol']]
    items = list(build_work(W, V, rep))
    CP = ccel_tokens(vi['ccel'], 'Sermon')[0]
    out = []
    for it in items:
        h = CP['heads'].get(it['n'], {})
        refs = AUGFIX.get(it['n'], aug_refs(h.get('title', '')))
        rn = S.roman(it['n']).upper()
        title = re.sub(r'\s+', ' ', it['quote']).strip()
        out.append(dict(id=f'augustine-{it["n"]:04d}', work=W, n=it['n'], rn=rn, dtitle=f'Sermon {rn}', ben=h.get('ben'),
                        quote=title, body=it['body'], refs=refs, span=refs, iref=[], page=it['page'], cands=[],
                        words=sum(len(p.split()) for p in it['body']), greek=it.get('greek', False), ctitle=h.get('title', '')))
    old['aug'] = out; old['rep_aug'] = rep[W['key']]
    write_index('augustine', out, 'by Augustine (354–430), Bishop of Hippo, from his <cite>Sermons on Selected Lessons of the New Testament</cite> in the English '
                'translation of the <cite>Nicene and Post-Nicene Fathers</cite>, First Series (1888)',
                dict(render=render_aug, by='Augustine', short='Augustine’s Sermons', unit='sermons',
                     intro='listed by the passage each one preaches on. A sermon on more than one passage is listed under each. '
                           'Each sermon also appears in the Study Tools beside its passage.',
                     desc='Augustine’s Sermons on Selected Lessons of the New Testament (Nicene and Post-Nicene Fathers), indexed by Bible passage.'))

def contents_refs_part(P, W):
    """Contents table of a second work in the same volume (e.g. Hebrews in vol. XIV): its own contents pages."""
    d = {}
    for pi in range(len(P)):
        ls = page_lines(pi, P[pi])
        t = ' '.join(text_of(l) for l in ls[:4])
        if 'CONTENTS' in t.upper() and re.search(W['abbr'], ' '.join(text_of(l) for l in ls)):
            for k, v in contents_refs(ls, W).items(): d.setdefault(k, v)
    return d

if __name__ == '__main__':
    main()
