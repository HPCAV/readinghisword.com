"""Shared helpers for the synonym books (Trench, Girdlestone): Strong's lemma index, OCR paragraph builder,
roman-numeral scripture linker ("Rom. v. 5", "1 Cor. xiii. 4, 7; xiv. 1", Girdlestone's "Gen. 1. 2")."""
import json, re, glob, unicodedata, difflib, html as H, sys
sys.path.insert(0, '/home/claude/rhw/scripts')
from refparse import has
W = '/home/claude/rhw/demo/data/words'

def norm(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace('ς', 'σ').replace('ϑ', 'θ')
    return re.sub(r'[^α-ωא-תa-z]', '', s)

def lemma_index(prefix):
    idx = {}; info = {}
    for f in sorted(glob.glob(f'{W}/{prefix}*.json')):
        for k, e in json.load(open(f)).items():
            info[k] = e
            for part in re.split(r'[,;/]', e.get('lemma', '')):
                n = norm(part)
                if n: idx.setdefault(n, []).append(k)
    for v in idx.values(): v.sort(key=lambda k: -(info[k].get('stats', {}).get('nt', 0) + info[k].get('stats', {}).get('ot', 0)))
    return idx, info

def lookup(word, idx, keys=None, cutoff=0.84):
    n = norm(word)
    if not n or len(n) < 2: return None, 0
    if n in idx: return idx[n][0], 1.0
    keys = keys or list(idx)
    m = difflib.get_close_matches(n, keys, n=1, cutoff=cutoff)
    if m: return idx[m[0]][0], difflib.SequenceMatcher(None, n, m[0]).ratio()
    return None, 0

# ---- scripture references ----
BOOKS = {
 'Gen': 'Gen', 'Exod': 'Exo', 'Exo': 'Exo', 'Ex': 'Exo', 'Lev': 'Lev', 'Num': 'Num', 'Numb': 'Num', 'Deut': 'Deu', 'Josh': 'Jos', 'Judg': 'Jdg', 'Ruth': 'Rut',
 '1 Sam': '1Sa', '2 Sam': '2Sa', '1 Kin': '1Ki', '2 Kin': '2Ki', '1 Kings': '1Ki', '2 Kings': '2Ki', '1 Kgs': '1Ki', '2 Kgs': '2Ki',
 '1 Chron': '1Ch', '2 Chron': '2Ch', '1 Chr': '1Ch', '2 Chr': '2Ch', 'Ezra': 'Ezr', 'Neh': 'Neh', 'Esth': 'Est', 'Job': 'Job', 'Ps': 'Psa', 'Psa': 'Psa', 'Psalm': 'Psa',
 'Prov': 'Pro', 'Eccles': 'Ecc', 'Eccl': 'Ecc', 'Cant': 'Sng', 'Song': 'Sng', 'Isai': 'Isa', 'Isa': 'Isa', 'Jer': 'Jer', 'Lam': 'Lam', 'Ezek': 'Ezk', 'Dan': 'Dan',
 'Hos': 'Hos', 'Joel': 'Jol', 'Amos': 'Amo', 'Obad': 'Oba', 'Jonah': 'Jon', 'Mic': 'Mic', 'Nah': 'Nam', 'Hab': 'Hab', 'Zeph': 'Zep', 'Hag': 'Hag', 'Zech': 'Zec', 'Mal': 'Mal',
 'Matt': 'Mat', 'Mat': 'Mat', 'Mark': 'Mrk', 'Luke': 'Luk', 'John': 'Jhn', 'Acts': 'Act', 'Rom': 'Rom', '1 Cor': '1Co', '2 Cor': '2Co', 'Gal': 'Gal',
 'Ephes': 'Eph', 'Eph': 'Eph', 'Phil': 'Php', 'Col': 'Col', '1 Thess': '1Th', '2 Thess': '2Th', '1 Tim': '1Ti', '2 Tim': '2Ti', 'Tit': 'Tit', 'Titus': 'Tit',
 'Philem': 'Phm', 'Heb': 'Heb', 'Jam': 'Jas', 'James': 'Jas', '1 Pet': '1Pe', '2 Pet': '2Pe', '1 John': '1Jn', '2 John': '2Jn', '3 John': '3Jn', 'Jude': 'Jud',
 'Rev': 'Rev', 'Apoc': 'Rev'}
SINGLE = {'Oba', 'Phm', '2Jn', '3Jn', 'Jud'}
_bk = '|'.join(sorted(((re.escape(b).replace(r'\ ', r'\s?').replace('1', '[1Il]', 1) if b[0] in '123' else re.escape(b)) for b in BOOKS), key=len, reverse=True))
ROM = r'[ivxlcIVXL1]{1,8}'
NUM = r'\d{1,3}'
CH = r'(?:' + ROM + r'|' + NUM + r')'
REF_RX = re.compile(r'(?<![A-Za-z])(?P<bk>' + _bk + r')\.?\s+(?P<c>' + CH + r')[.,:]\s?(?P<v>' + NUM + r')(?:\s?[-–]\s?(?P<v2>' + NUM + r'))?(?!\d)')
CONT_RX = re.compile(r'(?P<sep>\s?[,;]\s?(?:and\s|cf\.\s)?)(?:(?P<c>' + CH + r')[.:]\s?)?(?P<v>' + NUM + r')(?:\s?[-–]\s?(?P<v2>' + NUM + r'))?(?![\d.]\d)')
RV = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
def roman(s):
    s = s.lower()
    if s.isdigit(): return int(s)
    if not re.fullmatch(r'[ivxlc]+', s): return None
    t = 0
    for a, b in zip(s, s[1:] + ' '):
        v = RV[a]; t += -v if b != ' ' and RV.get(b, 0) > v else v
    return t
def chap_options(tok):
    """OCR-tolerant chapter candidates: literal roman first, then with l/1 read as i."""
 
    out = []
    t2 = ('l' + tok[1:]) if tok[:1] == 'I' else tok
    for cand in (t2.lower(), t2.lower().replace('1', 'i'), tok, tok.replace('1', 'i'), tok.replace('l', 'i').replace('1', 'i'), tok.replace('ll', 'ii').replace('l', 'i')):
        r = roman(cand) if not cand.isdigit() else int(cand)
        if r and r not in out: out.append(r)
    return out
def book_of(s):
    k = re.sub(r'\s+', ' ', s.replace('I ', '1 ').replace('l ', '1 '))
    k = re.sub(r'^([123Il])\s?', lambda m: ('1' if m.group(1) in 'Il' else m.group(1)) + ' ', k) if re.match(r'[123Il]\s?[A-Z]', k) else k
    return BOOKS.get(k)
def mkref(b, cs, v, v2):
    for c in cs:
        if b in SINGLE: c, v = 1, v
        if has(b, c, v):
            r = f'{b}.{c}.{v}'
            if v2 and int(v2) > v and has(b, c, int(v2)): r += f'-{v2}'
            return r, c
    return None, None
stats = {'refs': 0, 'refs_bad': 0}
def link_refs(t):
    """t is already HTML-escaped text; returns text with <a class="ref" data-r=...> links."""
    out = []; i = 0
    for m in REF_RX.finditer(t):
        if m.start() < i: continue
        b = book_of(m.group('bk'))
        if not b: continue
        cs = chap_options(m.group('c')); r, c = mkref(b, cs, int(m.group('v')), m.group('v2')); end = m.end()
        if not r and not m.group('v2') and len(m.group('v')) >= 2:   # verse number with a footnote marker glued on ("13" + "3")
            r, c = mkref(b, cs, int(m.group('v')[:-1]), None); end = m.end() - 1
        if not r: stats['refs_bad'] += 1; continue
        stats['refs'] += 1
        out.append(t[i:m.start()]); out.append(f'<a class="ref" data-r="{r}">{t[m.start():end]}</a>'); i = end
        if end != m.end(): continue
        while True:
            cm = CONT_RX.match(t, i)
            if not cm or REF_RX.match(t, cm.start() + len(cm.group('sep'))) or re.match(r'\s?[A-Z]', t[cm.end():cm.end() + 3]) and REF_RX.match(t, cm.start() + len(cm.group('sep')) ): break
            if re.match(r'\s?(?:[1-3Il]\s?)?[A-Z][a-z]+\.?\s', t[cm.end():cm.end() + 12]) and cm.group('c') is None and re.match(r'[\s,;]*[1-3]$', t[cm.start():cm.end()][-2:]): break
            c2 = chap_options(cm.group('c')) if cm.group('c') else [c]
            r2, cc = mkref(b, c2, int(cm.group('v')), cm.group('v2'))
            if not r2: break
            stats['refs'] += 1; c = cc
            lab = t[cm.start() + len(cm.group('sep')):cm.end()]
            out.append(cm.group('sep') + f'<a class="ref" data-r="{r2}">{lab}</a>'); i = cm.end()
    out.append(t[i:]); return ''.join(out)

# ---- OCR text -> paragraphs ----
def dehyphen(lines):
    """join wrapped lines; drop end-of-line hyphens before a lowercase continuation."""
    s = ''
    for l in lines:
        l = l.strip()
        if not l: continue
        if s.endswith('-') and re.match(r'[a-zͰ-Ͽἀ-῿]', l) and not s.endswith('--'):
            s = s[:-1] + l
        else:
            s = (s + ' ' + l) if s else l
    return re.sub(r'\s+', ' ', s).strip()
