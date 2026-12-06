"""Shared helpers: our book ids, KJV verse table, OSIS->ours conversion, and a free-text English scripture-reference linker."""
import json, re, unicodedata
DEMO = '/home/claude/rhw/demo'
META = json.load(open(f'{DEMO}/data/meta.json'))['books']
IDS = [b['id'] for b in META]
SLUG = {b['id']: b['slug'] for b in META}
KJV = {b['id']: json.load(open(f'{DEMO}/kjv/{b["id"]}.json')) for b in META}   # {ch: {v: text}}
OSIS = {'Gen':'Gen','Exo':'Exod','Lev':'Lev','Num':'Num','Deu':'Deut','Jos':'Josh','Jdg':'Judg','Rut':'Ruth','1Sa':'1Sam','2Sa':'2Sam','1Ki':'1Kgs','2Ki':'2Kgs','1Ch':'1Chr','2Ch':'2Chr','Ezr':'Ezra','Neh':'Neh','Est':'Esth','Job':'Job','Psa':'Ps','Pro':'Prov','Ecc':'Eccl','Sng':'Song','Isa':'Isa','Jer':'Jer','Lam':'Lam','Ezk':'Ezek','Dan':'Dan','Hos':'Hos','Jol':'Joel','Amo':'Amos','Oba':'Obad','Jon':'Jonah','Mic':'Mic','Nam':'Nah','Hab':'Hab','Zep':'Zeph','Hag':'Hag','Zec':'Zech','Mal':'Mal','Mat':'Matt','Mrk':'Mark','Luk':'Luke','Jhn':'John','Act':'Acts','Rom':'Rom','1Co':'1Cor','2Co':'2Cor','Gal':'Gal','Eph':'Eph','Php':'Phil','Col':'Col','1Th':'1Thess','2Th':'2Thess','1Ti':'1Tim','2Ti':'2Tim','Tit':'Titus','Phm':'Phlm','Heb':'Heb','Jas':'Jas','1Pe':'1Pet','2Pe':'2Pet','1Jn':'1John','2Jn':'2John','3Jn':'3John','Jud':'Jude','Rev':'Rev'}
FROM_OSIS = {v: k for k, v in OSIS.items()}
SINGLE = {'Oba', 'Phm', '2Jn', '3Jn', 'Jud'}

def has(b, c, v=None):
    ch = KJV.get(b, {}).get(str(c))
    return bool(ch) and (v is None or str(v) in ch)

def nverses(b, c):
    return len(KJV[b].get(str(c), {}))

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r"['’]", '', s)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def osis_to_ours(o):
    """'Exod.6.16-Exod.6.20' -> 'Exo.6.16-20'; returns None if any end is not a real verse/chapter."""
    a, _, z = o.partition('-')
    pa = a.split('.')
    b = FROM_OSIS.get(pa[0])
    if not b or len(pa) < 2 or not all(x.isdigit() for x in pa[1:]): return None
    c = int(pa[1]); v = int(pa[2]) if len(pa) > 2 else None
    if not has(b, c, v): return None
    out = f'{b}.{c}' + (f'.{v}' if v else '')
    if z:
        pz = z.split('.')
        if FROM_OSIS.get(pz[0]) != b or not all(x.isdigit() for x in pz[1:]): return out
        if len(pz) == 3:
            c2, v2 = int(pz[1]), int(pz[2])
            if not has(b, c2, v2) or (c2, v2) <= (c, v or 0): return out
            out += f'-{v2}' if c2 == c and v else f'-{c2}.{v2}'
        elif len(pz) == 2 and v is None and has(b, int(pz[1])) and int(pz[1]) > c:
            out += f'-{pz[1]}'
    return out

def expand(r):
    """our ref -> list of (book, ch, v) it covers (chapter refs expand to the whole chapter)."""
    a, _, z = r.partition('-')
    p = a.split('.'); b = p[0]; c = int(p[1]); v = int(p[2]) if len(p) > 2 else None
    if v is None:
        c2 = int(z) if z else c
        return [(b, cc, vv) for cc in range(c, c2 + 1) for vv in range(1, nverses(b, cc) + 1)]
    if not z: return [(b, c, v)]
    q = z.split('.')
    c2, v2 = (int(q[0]), int(q[1])) if len(q) == 2 else (c, int(q[0]))
    out = []
    for cc in range(c, c2 + 1):
        for vv in range(v if cc == c else 1, (v2 if cc == c2 else nverses(b, cc)) + 1): out.append((b, cc, vv))
    return out

# ---- free-text reference linking (Easton style: "Gen. 12:8", "(13:4)", "Rom. 10:14-17", "Ex. 4:14, 27; 7:1", "ver. 12") ----
FORMS = {
 'Gen': 'Gen. Ge. Ge Genesis Gen', 'Exo': 'Ex. Ex Exod. Exodus', 'Lev': 'Lev. Leviticus', 'Num': 'Num. Nu. Numbers', 'Deu': 'Deut. Deuteronomy',
 'Jos': 'Josh. Joshua', 'Jdg': 'Judg. Judges', 'Rut': 'Ruth', '1Sa': '1 Sam.|1 Sam|1 Samuel', '2Sa': '2 Sam.|2 Sam|2 Samuel',
 '1Ki': '1 Kings|1 King|1 Kgs.', '2Ki': '2 Kings|2 King|2 Kgs.', '1Ch': '1 Chr.|1 Ch.|1 Chron.|1 Chr', '2Ch': '2 Chr.|2 Ch.|2 Chron.|2 Chr',
 'Ezr': 'Ezra', 'Neh': 'Neh. Nehemiah', 'Est': 'Esther Esth.', 'Job': 'Job. Job', 'Psa': 'Ps. Ps Psalm Psalms Psa.', 'Pro': 'Prov. Proverbs',
 'Ecc': 'Eccl. Eccles. Ecclesiastes', 'Sng': 'Cant. Song', 'Isa': 'Isa. Isa Isaiah', 'Jer': 'Jer. Jeremiah', 'Lam': 'Lam. Lamentations',
 'Ezk': 'Ezek. Ezek Ezekiel', 'Dan': 'Dan. Dan Daniel', 'Hos': 'Hos. Hosea', 'Jol': 'Joel', 'Amo': 'Amos', 'Oba': 'Obad. Obadiah', 'Jon': 'Jonah',
 'Mic': 'Micah Mic.', 'Nam': 'Nah. Nahum', 'Hab': 'Hab. Habakkuk', 'Zep': 'Zeph. Zephaniah', 'Hag': 'Hag. Haggai', 'Zec': 'Zech. Zechariah', 'Mal': 'Mal. Malachi',
 'Mat': 'Matt. Mat. Matthew', 'Mrk': 'Mark', 'Luk': 'Luke', 'Jhn': 'John. John', 'Act': 'Acts. Acts Act', 'Rom': 'Rom. Romans',
 '1Co': '1 Cor.|1 Corinthians', '2Co': '2 Cor.|2 Corinthians', 'Gal': 'Gal. Gal Galatians', 'Eph': 'Eph. Eph Ephesians', 'Php': 'Phil. Philippians',
 'Col': 'Col. Col Colossians', '1Th': '1 Thess.|1 Thes.|1 Thessalonians', '2Th': '2 Thess.|2 Thes.|2 Thessalonians', '1Ti': '1 Tim.|1 Timothy',
 '2Ti': '2 Tim.|2 Timothy', 'Tit': 'Titus', 'Phm': 'Philemon Philem.', 'Heb': 'Heb. Hebrews', 'Jas': 'James Jas.', '1Pe': '1 Pet.|1 Peter',
 '2Pe': '2 Pet.|2 Peter', '1Jn': '1 John|1 Jn.', '2Jn': '2 John|2 Jn.', '3Jn': '3 John|3 Jn.', 'Jud': 'Jude', 'Rev': 'Rev. Revelation',
 None: '1 Macc.|2 Macc.|Macc.|Ecclus.|Tobit|Tob.|Judith|Wisd.|Baruch|1 Esd.|2 Esd.|Esd.|Sirach|Ant.|Antiq.|Wars|Josephus'}
FORM2ID = {}
for k, v in FORMS.items():
    assert '|' in v or not re.search(r'\d ', v), v
    for f in (v.split('|') if '|' in v else v.split()): FORM2ID[f] = k
_alt = '|'.join(re.escape(f) for f in sorted(FORM2ID, key=len, reverse=True))
NUMREF = r'(\d{1,3})(?:\s*:\s*(\d{1,3}))?(?:\s*[-–]\s*(\d{1,3})(?:\s*:\s*(\d{1,3}))?)?'
RX = re.compile(r'(?<![A-Za-z0-9])(?:(?P<bk>' + _alt + r')\s*' + NUMREF.replace('(\\d', '(?P<x>\\d', 0) + ')', 0)
BOOK_RX = re.compile(r'(?<![A-Za-z0-9])(' + _alt + r')\s*(?=\d)')
FULL = {b['name']: b['id'] for b in META}
FULL.update({'Psalms': 'Psa', 'Song of Solomon': 'Sng', 'Canticles': 'Sng', 'Revelation': 'Rev', 'Ecclesiastes': 'Ecc'})
_full = '|'.join(re.escape(f) for f in sorted(FULL, key=len, reverse=True))
NAMEPAREN_RX = re.compile(r'(?<![A-Za-z0-9])(' + _full + r')(?:[’\']s)?\s*\((?=\s*\d{1,3}:\d)')   # "Luke (22:44)" -> context Luke
def book_from_head(h):
    """'Nehemiah, Book of' / 'Peter, Second Epistle of' / 'Mark, Gospel according to' -> book id (or None)"""
    m = re.match(r'^([A-Z][a-z]+)(?:,\s*(First|Second|Third)?\s*(?:Book|Epistle|Epistles|Gospel)\b|\s*,?\s*Epistle to the|,?\s*Book of)', h)
    if not m: return None
    n = {'First': '1 ', 'Second': '2 ', 'Third': '3 '}.get(m.group(2) or '', '') + m.group(1)
    return FULL.get(n) or FULL.get(n.replace('1 ', '1 ').strip())
BARE_RX = re.compile(r'(?<![\w.:,])(\d{1,3}):(\d{1,3})(?![\d:])')
VER_RX = re.compile(r'\b(vers?\.|verses?)\s*(?=\d)')
NUM_RX = re.compile(NUMREF)
CONT_RX = re.compile(r'(\s*([,;])\s*(?:and\s+|also\s+|comp\.\s+|cf\.\s+)?)' + NUMREF)

def _mk(b, c, v, c2, v2):
    """build ref id from parsed parts; v None = chapter ref. Returns None if invalid."""
    if b in SINGLE and v is None: c, v = 1, c; c2, v2 = (None, c2) if c2 is not None else (None, None)
    if v is None:
        if not has(b, c): return None
        if c2 and c2 > c and has(b, c2): return f'{b}.{c}-{c2}'
        return f'{b}.{c}'
    if not has(b, c, v): return None
    r = f'{b}.{c}.{v}'
    if c2 is not None and v2 is not None:
        if (c2, v2) > (c, v) and has(b, c2, v2): r += f'-{c2}.{v2}' if c2 != c else f'-{v2}'
    elif c2 is not None and c2 > v and has(b, c, c2): r += f'-{c2}'
    return r

def link_text(t, ctx, wrap):
    """Link references in plain text t. ctx: dict with 'b','c' (persists across calls). wrap(ref, label)->html."""
    out = []; i = 0; n = len(t)
    while i < n:
        cands = [m for m in (BOOK_RX.search(t, i), BARE_RX.search(t, i), VER_RX.search(t, i), NAMEPAREN_RX.search(t, i)) if m]
        if not cands: out.append(t[i:]); break
        m = min(cands, key=lambda m: m.start())
        out.append(t[i:m.start()])
        if m.re is NAMEPAREN_RX:
            ctx['b'] = FULL[m.group(1)]; ctx['c'] = None; out.append(m.group(0)); i = m.end(); continue
        if m.re is BOOK_RX:
            ctx['b'] = FORM2ID[m.group(1)]; ctx['c'] = None
            nm = NUM_RX.match(t, m.end())
            a, b2, c2, d2 = nm.group(1), nm.group(2), nm.group(3), nm.group(4)
            label = t[m.start():nm.end()]
            if ctx['b'] is None: out.append(label); i = nm.end(); continue
            c = int(a); v = int(b2) if b2 else None
            if c2 and d2: ref = _mk(ctx['b'], c, v, int(c2), int(d2)) if v else None
            else: ref = _mk(ctx['b'], c, v, int(c2) if c2 else None, None)
            if ref and v is None and ctx['b'] in SINGLE: ref = ref
            out.append(wrap(ref, label) if ref else label)
            ctx['c'] = c if v is not None and ctx['b'] not in SINGLE else (1 if ctx['b'] in SINGLE else None)
            ctx['chmode'] = v is None and ctx['b'] not in SINGLE
            i = nm.end()
        elif m.re is BARE_RX:
            if not ctx.get('b'): out.append(m.group(0)); i = m.end(); continue
            nm = NUM_RX.match(t, m.start())
            a, b2, c2, d2 = nm.group(1), nm.group(2), nm.group(3), nm.group(4)
            c, v = int(a), int(b2)
            ref = _mk(ctx['b'], c, v, int(c2) if c2 else None, int(d2) if d2 else None) if (c2 and d2) else _mk(ctx['b'], c, v, int(c2) if c2 else None, None)
            label = t[m.start():nm.end()]
            out.append(wrap(ref, label) if ref else label); ctx['c'] = c; ctx['chmode'] = False; i = nm.end()
        else:  # ver. N within current chapter
            nm = NUM_RX.match(t, m.end()); label = t[m.end():nm.end()]
            out.append(t[m.start():m.end()])
            if not (ctx.get('b') and ctx.get('c')) or nm.group(2): out.append(label); i = nm.end(); continue
            v = int(nm.group(1)); v2 = int(nm.group(3)) if nm.group(3) else None
            ref = _mk(ctx['b'], ctx['c'], v, v2, None)
            out.append(wrap(ref, label) if ref else label); ctx['chmode'] = False; i = nm.end()
        # continuations: ", 11", "; 21:6", ", 6-8"
        while ctx.get('b'):
            cm = CONT_RX.match(t, i)
            if not cm or BOOK_RX.match(t, cm.start() + len(cm.group(1))): break
            sep, a, b2, c2, d2 = cm.group(2), cm.group(3), cm.group(4), cm.group(5), cm.group(6)
            lead = cm.group(1); label = t[cm.start() + len(lead):cm.end()]
            if b2:  # ch:v
                c, v = int(a), int(b2)
                ref = _mk(ctx['b'], c, v, int(c2), int(d2)) if (c2 and d2) else _mk(ctx['b'], c, v, int(c2) if c2 else None, None)
                ctx['c'] = c; ctx['chmode'] = False
            elif ctx.get('chmode') or sep == ';':
                if ctx['b'] in SINGLE: break
                ref = _mk(ctx['b'], int(a), None, int(c2) if c2 else None, None); ctx['chmode'] = True; ctx['c'] = None
            elif ctx.get('c'):
                ref = _mk(ctx['b'], ctx['c'], int(a), int(c2) if c2 else None, None)
            else: break
            if not ref: break
            out.append(lead + wrap(ref, label)); i = cm.end()
    return ''.join(out)
