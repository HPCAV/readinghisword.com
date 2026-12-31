#!/usr/bin/env python3
"""Build readinghisword.com demo data (Gospel of John) into /home/claude/rhw/out/.
Run: python3 -I /home/claude/rhw/scripts/build.py"""
import json, re, os, glob, html, collections, zipfile
import xml.etree.ElementTree as ET

SRC = '/home/claude/rhw/src'
OUT = '/home/claude/rhw/out'
STEP = SRC + '/step'
os.makedirs(OUT + '/words', exist_ok=True)

# ---------------------------------------------------------------- books
# step, osis, tsk abbrev, name
BOOKS = [l.split('|') for l in """Gen|Gen|Ge|Genesis
Exo|Exod|Ex|Exodus
Lev|Lev|Le|Leviticus
Num|Num|Nu|Numbers
Deu|Deut|De|Deuteronomy
Jos|Josh|Jos|Joshua
Jdg|Judg|Jud|Judges
Rut|Ruth|Ru|Ruth
1Sa|1Sam|1Sa|1 Samuel
2Sa|2Sam|2Sa|2 Samuel
1Ki|1Kgs|1Ki|1 Kings
2Ki|2Kgs|2Ki|2 Kings
1Ch|1Chr|1Ch|1 Chronicles
2Ch|2Chr|2Ch|2 Chronicles
Ezr|Ezra|Ezr|Ezra
Neh|Neh|Ne|Nehemiah
Est|Esth|Es|Esther
Job|Job|Job|Job
Psa|Ps|Ps|Psalm
Pro|Prov|Pr|Proverbs
Ecc|Eccl|Ec|Ecclesiastes
Sng|Song|So|Song of Songs
Isa|Isa|Isa|Isaiah
Jer|Jer|Jer|Jeremiah
Lam|Lam|La|Lamentations
Ezk|Ezek|Eze|Ezekiel
Dan|Dan|Da|Daniel
Hos|Hos|Ho|Hosea
Jol|Joel|Joe|Joel
Amo|Amos|Am|Amos
Oba|Obad|Ob|Obadiah
Jon|Jonah|Jon|Jonah
Mic|Mic|Mic|Micah
Nam|Nah|Na|Nahum
Hab|Hab|Hab|Habakkuk
Zep|Zeph|Zep|Zephaniah
Hag|Hag|Hag|Haggai
Zec|Zech|Zec|Zechariah
Mal|Mal|Mal|Malachi
Mat|Matt|Mt|Matthew
Mrk|Mark|Mr|Mark
Luk|Luke|Lu|Luke
Jhn|John|Joh|John
Act|Acts|Ac|Acts
Rom|Rom|Ro|Romans
1Co|1Cor|1Co|1 Corinthians
2Co|2Cor|2Co|2 Corinthians
Gal|Gal|Ga|Galatians
Eph|Eph|Eph|Ephesians
Php|Phil|Php|Philippians
Col|Col|Col|Colossians
1Th|1Thess|1Th|1 Thessalonians
2Th|2Thess|2Th|2 Thessalonians
1Ti|1Tim|1Ti|1 Timothy
2Ti|2Tim|2Ti|2 Timothy
Tit|Titus|Tit|Titus
Phm|Phlm|Phm|Philemon
Heb|Heb|Heb|Hebrews
Jas|Jas|Jas|James
1Pe|1Pet|1Pe|1 Peter
2Pe|2Pet|2Pe|2 Peter
1Jn|1John|1Jo|1 John
2Jn|2John|2Jo|2 John
3Jn|3John|3Jo|3 John
Jud|Jude|Jude|Jude
Rev|Rev|Re|Revelation""".split('\n')]
OSIS2STEP = {b[1]: b[0] for b in BOOKS}
TSK2STEP = {b[2]: b[0] for b in BOOKS}
NAME = {b[0]: b[3] for b in BOOKS}
BOOKORDER = {b[0]: i for i, b in enumerate(BOOKS)}
ALL_STEP = [b[0] for b in BOOKS]
OT_STEP = ALL_STEP[:39]
NT_STEP = ALL_STEP[-27:]
USFM = dict(zip(ALL_STEP, ('GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL '
                            'MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV').split()))
VPL = dict(zip(('GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SOL ISA JER LAM EZE DAN HOS JOE AMO OBA JON MIC NAH HAB ZEP HAG ZEC MAL '
                'MAT MAR LUK JOH ACT ROM 1CO 2CO GAL EPH PHI COL 1TH 2TH 1TI 2TI TIT PHM HEB JAM 1PE 2PE 1JO 2JO 3JO JUD REV').split(), ALL_STEP))
SCROLLNAME = dict(zip(['Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy', 'Joshua', 'Judges', 'Ruth', 'I Samuel', 'II Samuel', 'I Kings', 'II Kings', 'I Chronicles', 'II Chronicles', 'Ezra', 'Nehemiah', 'Esther', 'Job', 'Psalms', 'Proverbs', 'Ecclesiastes', 'Song of Solomon', 'Isaiah', 'Jeremiah', 'Lamentations', 'Ezekiel', 'Daniel', 'Hosea', 'Joel', 'Amos', 'Obadiah', 'Jonah', 'Micah', 'Nahum', 'Habakkuk', 'Zephaniah', 'Haggai', 'Zechariah', 'Malachi',
                       'Matthew', 'Mark', 'Luke', 'John', 'Acts', 'Romans', 'I Corinthians', 'II Corinthians', 'Galatians', 'Ephesians', 'Philippians', 'Colossians', 'I Thessalonians', 'II Thessalonians', 'I Timothy', 'II Timothy', 'Titus', 'Philemon', 'Hebrews', 'James', 'I Peter', 'II Peter', 'I John', 'II John', 'III John', 'Jude', 'Revelation of John'], ALL_STEP))
BOOKNAME = dict(NAME); BOOKNAME['Psa'] = 'Psalms'   # display name of the book (NAME['Psa'] = 'Psalm' for references)
SLUG = {b: BOOKNAME[b].lower().replace(' ', '-') for b in ALL_STEP}
# RashiCommentary.com file names
RASHINAME = {'1Sa': 'I_Samuel', '2Sa': 'II_Samuel', '1Ki': 'I_Kings', '2Ki': 'II_Kings', '1Ch': 'I_Chronicles', '2Ch': 'II_Chronicles',
             'Psa': 'Psalms', 'Sng': 'Song_of_Songs'}


def disp(step_ref):
    """'Rom.5.8' or 'Rom.5.8-Rom.5.10' -> 'Romans 5:8' / 'Romans 5:8-10'"""
    parts = step_ref.split('-')
    b, c, v = parts[0].split('.')
    s = f'{NAME[b]} {c}:{v}'
    if len(parts) > 1:
        b2, c2, v2 = parts[1].split('.')
        s += f'–{v2}' if (b2, c2) == (b, c) else (f'–{c2}:{v2}' if b2 == b else f' – {NAME[b2]} {c2}:{v2}')
    return s

# ---------------------------------------------------------------- morphology
TEGMC = {}
for line in open(glob.glob(STEP + '/Morphology codes/TEGMC*')[0], encoding='utf-8-sig'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 2 and p[1].startswith('Function='):
        vals = []
        for kv in p[1].split(';'):
            if '=' not in kv: continue
            k, v = kv.strip().split('=', 1)
            v = v.strip()
            if k == 'Person': v = v + ' person'
            vals.append(v)
        TEGMC[p[0].strip()] = ', '.join(vals)


def morph_desc(m):
    if m in TEGMC: return TEGMC[m]
    mm = m
    while '-' in mm:
        mm = mm.rsplit('-', 1)[0]
        if mm in TEGMC: return TEGMC[mm]
    return ''

# ---------------------------------------------------------------- TAGNT
def norm_s(ds):
    m = re.match(r'G(\d+)', ds)
    return 'G%04d' % int(m.group(1)) if m else ds

tokens = []  # dicts
tagnt_files = sorted(glob.glob(STEP + '/Translators Amalgamated OT+NT/TAGNT*.txt'))
ref_re = re.compile(r'^([1-3]?[A-Z][a-z]{1,2})\.(\d+)\.(\d+)')
for fn in tagnt_files:
    for line in open(fn, encoding='utf-8-sig'):
        if not line or line[0] == '#' or '#' not in line.split('\t')[0]: continue
        p = line.rstrip('\n').split('\t')
        if len(p) < 6: continue
        m = ref_re.match(p[0])
        if not m: continue
        book, ch, vs = m.group(1), int(m.group(2)), int(m.group(3))
        gm = re.match(r'^(.*?)\s*\(([^)]*)\)\s*$', p[1])
        g, tr = (gm.group(1), gm.group(2)) if gm else (p[1].strip(), '')
        g = g.replace('¶', '').strip()
        ds, _, morph = p[3].partition('=')
        lemma = p[4].rsplit('=', 1)[0].strip() if '=' in p[4] else p[4].strip()
        eds_raw = p[5]
        toks = [re.match(r'[A-Za-z0-9]+', t).group(0) for t in eds_raw.split('+') if re.match(r'[A-Za-z0-9]+', t)]
        ed = [e for e in ('SBL', 'TR', 'Byz') if e in toks]
        tokens.append(dict(book=book, ch=ch, v=vs, g=g, tr=tr, gl=p[2].strip(), ds=ds.strip(), s=norm_s(ds.strip()),
                           m=morph.strip(), lemma=lemma, ed=ed))
print('TAGNT tokens', len(tokens))

# ---------------------------------------------------------------- TAHOT (Hebrew OT)
TEHMC = {}
for line in open(glob.glob(STEP + '/Morphology codes/TEHMC*')[0], encoding='utf-8-sig'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 2 and p[1].startswith('Function='):
        d = re.sub(r'\s*\(hence[^)]*\)', '', p[1])
        vals = []
        for kv in d.split(';'):
            if '=' not in kv: continue
            k, v = kv.strip().split('=', 1)
            v = v.strip()
            if k == 'Person': v = v + ' person'
            if v and v not in vals: vals.append(v)
        TEHMC[p[0].strip()] = ', '.join(vals)

def heb_morph_desc(m):
    if not m: return ''
    lang = m[0]
    segs = m[1:].split('/')
    out = []
    for sg in segs:
        if not sg: continue
        d = TEHMC.get(lang + sg, '')
        if d: out.append(d)
    return ' + '.join(out)

HEB_ACCENTS = re.compile('[֑-ֽ֯׀׃ׅׄ׳״]')
def heb_plain(g):
    """strip cantillation/punctuation for forms & occurrences (keep vowel points)"""
    g = HEB_ACCENTS.sub('', g).replace('־', '').replace('׃', '').strip()
    return g.strip(' -[]()')

heb2eng = {}      # (book, hebC, hebV) -> (book, engC, engV)
ot_tokens = []
tahot_ref = re.compile(r'^([1-3]?[A-Z][a-z]{1,2})\.(\d+)\.(\d+)(?:\((\d+)\.(\d+)\))?#\S*?=(\S+)')
for fn in sorted(glob.glob(STEP + '/Translators Amalgamated OT+NT/TAHOT*.txt')):
    for line in open(fn, encoding='utf-8-sig'):
        if not line or line[0] == '#': continue
        p = line.rstrip('\n').split('\t')
        if len(p) < 6: continue
        m = tahot_ref.match(p[0].strip())
        if not m or '#' not in p[0]: continue
        book, ch, vs = m.group(1), int(m.group(2)), int(m.group(3))
        hc, hv = (int(m.group(4)), int(m.group(5))) if m.group(4) else (ch, vs)
        title = vs == 0
        if vs == 0: vs = 1   # Psalm titles (v.0) belong to KJV verse 1
        heb2eng.setdefault((book, hc, hv), (book, ch, vs))
        g = p[1].replace('/', '').replace('\\', '').strip()
        tr = p[2].replace('/', '').replace('.', '').strip()
        gl_segs = [x.strip() for x in p[3].split('/')]
        ds_segs = p[4].split('/')
        root_i = next((i for i, x in enumerate(ds_segs) if '{' in x), None)
        dsm = re.search(r'\{(H\d+[A-Za-z]?)\}', p[4]) or re.search(r'(H\d+[A-Za-z]?)', p[4])
        if not dsm: continue
        ds = dsm.group(1)
        s = 'H%04d' % int(re.match(r'H(\d+)', ds).group(1))
        lm = re.search(r'\{' + re.escape(ds) + r'=([^=}]*)=', p[11] if len(p) > 11 else '')
        lemma = lm.group(1) if lm else ''
        rgl = gl_segs[root_i] if root_i is not None and len(gl_segs) == len(ds_segs) else ' '.join(gl_segs)
        typ = m.group(6)
        ot_tokens.append(dict(book=book, ch=ch, v=vs, g=g, tr=tr, gl=' '.join(x for x in gl_segs if x), rgl=rgl.strip(), ds=ds, s=s,
                              m=p[5].strip(), lemma=lemma, title=title, x=typ.startswith('X')))
print('TAHOT tokens', len(ot_tokens))

# ---------------------------------------------------------------- translations
def load_scroll(name):
    d = json.load(open(f'{SRC}/bdb/formats/json/{name}.json', encoding='utf-8'))
    r = {}
    for bk in d['books']:
        sb = SCROLLNAME.get(bk['name'])
        if not sb: continue
        for c in bk['chapters']:
            for v in c['verses']:
                t = re.sub(r'\s+', ' ', v['text']).strip()
                if name == 'Darby': t = re.sub(r'([a-z])God\b', r'\1 God', t)
                if name == 'YLT': t = t.replace('`', '‘')
                r[(sb, c['chapter'], v['verse'])] = t
    return r

TRANS = [('KJV', 'King James Version (1769)', 'KJV'), ('BSB', 'Berean Standard Bible', 'BSB'),
         ('ASV', 'American Standard Version (1901)', 'ASV'), ('YLT', "Young's Literal Translation (1898)", 'YLT'),
         ('Darby', 'Darby Translation (1890)', 'Darby'), ('Geneva', 'Geneva Bible (1599)', 'Geneva1599'),
         ('DRC', 'Douay-Rheims Challoner (traditional Vulgate numbering in brackets where it differs)', 'DRC')]
texts = {}
meta_trans = []
for tid, name, fn in TRANS:
    texts[tid] = load_scroll(fn)
    meta_trans.append({'id': tid, 'name': name, 'license': 'Public domain'})
    if tid == 'DRC': meta_trans[-1]['note'] = "The Douay-Rheims follows the traditional Vulgate numbering (for example, its Psalm 22 is Psalm 23 here, and it counts psalm titles as verses). It is lined up here with the other translations and the interlinear; its own chapter and verse numbers appear in brackets where they differ. Verses found only in the Vulgate, such as Daniel 3:24-90, appear in brackets beside the nearest verse."
# WEB from eBible VPL
web = {}
for line in open(SRC + '/ebible/eng-web_vpl.txt', encoding='utf-8-sig'):
    m = re.match(r'^(\w{3}) (\d+):(\d+) (.*)$', line.rstrip('\n'))
    if m and m.group(1) in VPL: web[(VPL[m.group(1)], int(m.group(2)), int(m.group(3)))] = m.group(4).strip()
texts['WEB'] = web
# DRC follows the Vulgate's traditional chapter/verse numbering (Psalms numbered as in the Septuagint,
# titles counted as verses, Joel 2-3, Malachi 3-4, etc.). Realign it to KJV verses by text similarity,
# book by book, keeping the Douay-Rheims's own numbers in brackets wherever they differ.
_STOP = set('the and of to in that for unto his him he them they shall be with not all is it was which their thee thou thy my me i a an as are by from have hath upon this said will who there but so were when then into before our we you your ye her she what out on at had or no do also let one shalt'.split())
def _toks(t):
    return set(w[:6] for w in re.findall(r"[a-z]+", t.lower()) if len(w) > 2 and w not in _STOP)
def _sim(a, b):
    if not a or not b: return 0.0
    return len(a & b) / ((len(a) * len(b)) ** 0.5)
def realign_drc(drc, kjv):
    out = {}
    books = sorted(set(b for (b, c, v) in kjv))
    for bk in books:
        K = sorted(k for k in kjv if k[0] == bk)
        D = sorted(k for k in drc if k[0] == bk)
        if not D: continue
        if [(c, v) for (_, c, v) in K] == [(c, v) for (_, c, v) in D]:
            # same numbering; still verify the text lines up
            ok = sum(_sim(_toks(drc[d]), _toks(kjv[k])) for d, k in zip(D, K)) / len(K)
            if ok > 0.12:
                for d in D: out[d] = drc[d]
                continue
        kt = [_toks(kjv[k]) for k in K]; dt = [_toks(drc[d]) for d in D]
        n, m = len(D), len(K); W = max(60, abs(n - m) + 40)
        NEG = -1e9; pD, pK, bonus = 0.12, 0.12, 0.03
        dp = [dict() for _ in range(n + 1)]; bp = [dict() for _ in range(n + 1)]
        dp[0][0] = 0.0
        def band(i): c = i * m / n; return max(0, int(c) - W), min(m, int(c) + W)
        for i in range(n + 1):
            lo, hi = band(i)
            row = dp[i]
            for j in range(lo, hi + 1):
                if j not in row: continue
                v0 = row[j]
                if j < m:  # skip KJV j
                    if row.get(j + 1, NEG) < v0 - pK: row[j + 1] = v0 - pK; bp[i][j + 1] = 'K'
                if i < n:
                    nxt = dp[i + 1]
                    if j < m:
                        sc = v0 + _sim(dt[i], kt[j]) + bonus
                        if nxt.get(j + 1, NEG) < sc: nxt[j + 1] = sc; bp[i + 1][j + 1] = 'M'
                    if j > 0:
                        sc = v0 + _sim(dt[i], kt[j - 1])
                        if nxt.get(j, NEG) < sc: nxt[j] = sc; bp[i + 1][j] = 'E'
                    sc = v0 - pD
                    if nxt.get(j, NEG) < sc: nxt[j] = sc; bp[i + 1][j] = 'D'
        i, j, assign = n, m, [None] * n
        if m not in dp[n]: j = max(dp[n], key=dp[n].get)
        while i > 0 or j > 0:
            mv = bp[i].get(j)
            if mv == 'M': assign[i - 1] = j - 1; i -= 1; j -= 1
            elif mv == 'E': assign[i - 1] = j - 1; i -= 1
            elif mv == 'D': i -= 1
            elif mv == 'K': j -= 1
            else: break
        # attach unassigned DRC verses (e.g. Psalm titles, Daniel 3:24-90) to a neighbour in the same DRC chapter
        for x in range(n):
            if assign[x] is not None: continue
            nx = next((y for y in range(x + 1, n) if assign[y] is not None), None)
            pv = next((y for y in range(x - 1, -1, -1) if assign[y] is not None), None)
            if nx is not None and D[nx][1] == D[x][1]: assign[x] = assign[nx]
            elif pv is not None and D[pv][1] == D[x][1]: assign[x] = assign[pv]
        parts = collections.defaultdict(list)
        for x, a in enumerate(assign):
            if a is None: continue
            d, k = D[x], K[a]
            t = drc[d]
            if (d[1], d[2]) != (k[1], k[2]): t = f'[{d[1]}:{d[2]}] ' + t
            parts[k].append(t)
        for k, ts in parts.items(): out[k] = ' '.join(ts)
    return out
texts['DRC'] = realign_drc(texts['DRC'], texts['KJV'])
meta_trans.insert(2, {'id': 'WEB', 'name': 'World English Bible', 'license': 'Public domain'})
def chap_counts(t):
    c = collections.Counter((b, ch) for (b, ch, v) in t); return c
kjv_cc = chap_counts(texts['KJV'])
for k in list(texts):
    if k in ('KJV', 'DRC'): continue
    cc = chap_counts(texts[k])
    bad = [bc for bc in cc if bc in kjv_cc and abs(cc[bc] - kjv_cc[bc]) > 1]
    if bad: print('versification differs, dropping chapters', k, bad)
    for (b, ch, v) in list(texts[k]):
        if (b, ch) in bad: del texts[k][(b, ch, v)]
for k, v in texts.items(): print('trans', k, len(v))

# ---------------------------------------------------------------- cross refs
ob = collections.defaultdict(list)
for line in open(SRC + '/dl/cross_references.txt', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) < 3: continue
    if p[0].split('.')[0] not in OSIS2STEP or OSIS2STEP[p[0].split('.')[0]] not in USFM: continue
    try: votes = int(p[2])
    except ValueError: continue
    if votes <= 0: continue
    def conv(r):
        out = []
        for x in r.split('-'):
            b, c, v = x.split('.')
            out.append(f'{OSIS2STEP[b]}.{c}.{v}')
        return '-'.join(out)
    bb, c, v = p[0].split('.')
    try: ob[(OSIS2STEP[bb], int(c), int(v))].append((conv(p[1]), votes))
    except Exception: pass

seg_re = re.compile(r'^(?:([1-3]?[A-Z][a-z]*) )?(?:(\d+):)?(\d+(?:-\d+(?::\d+)?)?(?:,-?\d+(?:-\d+)?)*)$')

def parse_tsk_line(line, ch, bk='Jhn'):
    """Returns list of refs, or None if the line is not a reference line (keyword/prose)."""
    segs = [s.strip() for s in line.split(';') if s.strip()]
    res, book, cc = [], bk, ch
    for i, s in enumerate(segs):
        m = seg_re.match(s)
        if not m or (m.group(1) and m.group(1) not in TSK2STEP):
            if i == 0: return None
            continue  # skip an odd segment, keep the rest
        if m.group(1): book = TSK2STEP[m.group(1)]
        if m.group(2): cc = int(m.group(2))
        for vr in m.group(3).split(','):
            vr = vr.lstrip('-')
            a, _, b2 = vr.partition('-')
            if b2 and ':' in b2:
                c2, v2 = b2.split(':')
                r = f'{book}.{cc}.{a}-{book}.{c2}.{v2}'
                cc = int(c2)
            else:
                r = f'{book}.{cc}.{a}' + (f'-{book}.{cc}.{b2}' if b2 else '')
            res.append(r)
    return res

def tsk_refs(text, ch, bk='Jhn'):
    out, kw = [], ''
    for line in text.split('\n'):
        line = line.strip().rstrip('.')
        if not line: continue
        refs = parse_tsk_line(line, ch, bk)
        if refs is None:
            if len(line) <= 60 and not line.startswith('*'): kw = line
            continue
        for r in refs:
            if r.split('.')[0] in NAME: out.append((r, kw))
    return out

# ---------------------------------------------------------------- commentaries
COMMS = [('henry', 'Matthew Henry', 'matthew-henry'), ('jfb', 'Jamieson-Fausset-Brown', 'jamieson-fausset-brown'),
         ('clarke', 'Adam Clarke', 'adam-clarke'), ('gill', 'John Gill', 'john-gill'), ('barnes', 'Albert Barnes', 'barnes'),
         ('kd', 'Keil & Delitzsch', 'keil-delitzsch'), ('scofield', 'Scofield Reference Notes', 'scofield'),
         # Dec 5, 2026: the first additions beyond the original set, and the first non-English ones besides Rashi
         ('calvin', 'John Calvin', 'john-calvin'), ('rieger', 'Rieger (Deutsch)', 'rieger'),
         ('kant', 'Kanttekeningen (Nederlands)', 'dutkant'),
         ('burkitt', 'William Burkitt', 'burkitt'), ('catena', 'Catena Aurea (Aquinas)', 'catena'),
         # Dec 5, 2026 (late): more public-domain commentaries from the Free Use Bible API
         ('geneva', 'Geneva Bible Notes (1599)', 'geneva'), ('lightfoot', 'John Lightfoot', 'lightfoot'),
         ('luther', 'Martin Luther (selected passages)', 'luther'), ('family', 'Family Bible Notes', 'family'),
         ('pnt', "People's New Testament (B. W. Johnson)", 'pnt'), ('tfg', 'The Fourfold Gospel (McGarvey & Pendleton)', 'tfg'),
         ('tod', 'Treasury of David (Spurgeon)', 'tod')]
COMM_LANG = {'rieger': 'de', 'kant': 'nl'}
RANGE_COMMS = {'henry', 'calvin', 'rieger', 'burkitt', 'catena'}   # notes that cover a run of verses: show "on 3:1-6" 
COMM_SCOPE = {'tod': 'ot', 'barnes': 'nt', 'kd': 'ot', 'rashi': 'ot', 'burkitt': 'nt', 'catena': 'nt', 'lightfoot': 'nt', 'family': 'nt', 'pnt': 'nt', 'tfg': 'nt'}
# link text for each commentator's biography page (demo/commentators/<id>.html, hand-written)
COMM_AUTHOR = {'henry': 'Matthew Henry', 'jfb': 'Jamieson, Fausset & Brown', 'clarke': 'Adam Clarke', 'gill': 'John Gill',
               'barnes': 'Albert Barnes', 'kd': 'Keil & Delitzsch', 'scofield': 'C. I. Scofield', 'rashi': 'Rashi',
               'calvin': 'John Calvin', 'rieger': 'Carl Heinrich Rieger', 'kant': 'the Statenvertaling translators',
               'burkitt': 'William Burkitt', 'catena': 'Thomas Aquinas', 'geneva': 'the Geneva Bible translators',
               'lightfoot': 'John Lightfoot', 'luther': 'Martin Luther', 'family': 'Justin Edwards',
               'pnt': 'B. W. Johnson', 'tfg': 'J. W. McGarvey and Philip Y. Pendleton', 'tod': 'C. H. Spurgeon'}
def testament(bk): return 'ot' if bk in OT_STEP else 'nt'

def to_html(parts):
    txt = '\n'.join(x if isinstance(x, str) else (x.get('text') or '') for x in parts)
    paras = [p.strip() for p in re.split(r'\n+', txt) if p.strip()]
    return ''.join('<p>' + html.escape(p, quote=False) + '</p>' for p in paras)

REF_LINE = re.compile(r'^(?:(?:[1-3]?[A-Z][a-z]*\s+)?\d+\.\d+[\d,.\-]*\s*)+$')
def kant_refs(line, bk, ch):
    """'Joh 9.22 12.42 19.38' (Online Bible abbreviations, as in the TSK) -> links"""
    out, book = [], bk
    for tok in re.findall(r'(?:[1-3]?[A-Z][a-z]*\s+)?\d+\.[\d,.\-]+', line):
        m = re.match(r'(?:([1-3]?[A-Z][a-z]*)\s+)?(\d+)\.([\d,\-]+)', tok.strip())
        if not m: continue
        if m.group(1):
            if m.group(1) not in TSK2STEP: continue
            book = TSK2STEP[m.group(1)]
        refs = parse_tsk_line(f'{m.group(2)}:{m.group(3).rstrip(",-")}', int(m.group(2)), book) or []
        if refs: out.append(f'<a class="ref" data-r="{refs[0]}">{html.escape(tok.strip())}</a>')
    return ' '.join(out)

def kant_html(s, bk, ch):
    lines = [l.strip() for l in s.split('\n') if l.strip()]
    if not lines: return ''
    refs = ''
    if len(lines) > 1 and REF_LINE.match(lines[-1]): refs = kant_refs(lines.pop(), bk, ch)
    head, body = lines[0], lines[1:]
    m = re.match(r'^(\d+\)\s*[^:]*?)(:\s*(.*))?$', head)
    lemma = m.group(1) if m else head
    if m and m.group(3): body = [m.group(3)] + body
    return (f'<p><strong>{html.escape(lemma, quote=False)}</strong> ' + html.escape(' '.join(body), quote=False) +
            (f' <span class="kt-refs">{refs}</span>' if refs else '') + '</p>')

def calvin_html(parts):
    t = '\n'.join(x if isinstance(x, str) else (x.get('text') or '') for x in parts)
    ps = [p.strip() for p in re.split(r'\n\s*\n', t) if p.strip()]
    if ps and re.match(r'^[1-3]?\s?[A-Z][A-Za-z ]+ \d+:\d+(-\d+)?$', ps[0]):
        head = ''   # the app already labels the note with its range
        # Skip the quoted Bible text (English, and in the NT the Latin too): it is on screen already. The quotation is a
        # run of paragraphs led by verse numbers; the comment starts where the numbering goes back down (or, for a
        # single verse, at the last paragraph led by that number).
        ps = ps[1:]
        lead = []
        for p_ in ps:
            m = re.match(r'^(\d+)\.\s', p_)
            if not m: break
            lead.append(int(m.group(1)))
        cut = 0
        for k in range(1, len(lead)):
            if lead[k] < max(lead[:k]): cut = k; break
        else:
            if len(lead) >= 2 and len(set(lead)) == 1: cut = len(lead) - 1
            elif len(lead) == len(ps) and len(lead) >= 2: cut = len(lead) - 1
        if cut == 0 and lead and len(re.findall(r'(?:^|\s)\d+\.\s', ps[0])) >= 2: cut = 1   # a multi-verse quotation in one paragraph
        ps = ps[cut:]
        return head + ''.join('<p>' + html.escape(' '.join(p.split()), quote=False) + '</p>' for p in ps)
    return to_html(parts)

FATHERS = ('Chrysostom|Augustine|Theophylact|Bede|Jerome|Origen|Ambrose|Gregory|Greg|Hilary|Remigius|Cyril|Rabanus|Raban|'
           'Alcuin|Gloss|Basil|Anselm|Eusebius|Athanasius|Chrysologus|Haymo|Cyprian|Maximus|Isidore|Epiphanius|Idem|Titus|Leo|'
           'John of Damascus|Damascene|Dionysius|Gennadius|Severianus|Victor|Hesychius|Nemesius|Ammonius|Apollinaris|Didymus|'
           'Ephrem|Euthymius|Hippolytus|Irenaeus|Justin|Tertullian|Isaac|Vigil|Joan|Monach|Pass|Pseudo|Bede')
CATENA_LABEL = re.compile(r'(^|(?<=[.?!;:,"\'’”)\]]))\s*((?:Pseudo-?)?(?:' + FATHERS + r')\.?(?: (?:of [A-Z][a-z]+|Nyss\.?|Ordinaria|Anselm|Tapsens\.|Egypt\.|Antioch\.|Hom\.[^:()]{0,30}))?(?: \([^()]{1,60}\))?):\s')
def catena_html(parts):
    t = '\n'.join(x if isinstance(x, str) else (x.get('text') or '') for x in parts)
    ps = [p.strip() for p in t.split('\n') if p.strip()]
    if ps and re.match(r'^Ver\. \d', ps[0]): ps = ps[1:]   # the quoted verses: already on screen
    out = []
    for p_ in ps:
        for seg in re.split(r'(?=\x00)', CATENA_LABEL.sub(lambda m: '\x00' + m.group(2) + '\x01', p_)):
            seg = seg.strip('\x00 ')
            if not seg: continue
            if '\x01' in seg:
                who, rest = seg.split('\x01', 1)
                out.append('<p><strong>' + html.escape(who, quote=False) + ':</strong> ' + html.escape(rest.strip(), quote=False) + '</p>')
            else: out.append('<p>' + html.escape(seg, quote=False) + '</p>')
    return ''.join(out)

_prev_last = {}
GENEVA_STOP = set('thou thee ye it he she they and the of upon unto to a an in was were is be his her their that which with for by on at from as or not shall will'.split())
def geneva_html(parts):
    """Geneva notes: line 1 is the (KJV-worded) verse with {a} markers; the rest are '(a) note' entries.
    Show each note under the words it explains."""
    t = html.unescape('\n'.join(c for c in parts if isinstance(c, str)))
    first, _, rest = t.partition('\n')
    if not re.search(r'\{\w+\}', first): rest, first = t, ''
    keys = {}
    for m in re.finditer(r'\{(\w+)\}\s*([^{,;:.!?]*)', first):
        ws = re.sub(r'[\[\]]', '', m.group(2)).split()[:3]
        while len(ws) > 1 and ws[-1].lower() in GENEVA_STOP: ws.pop()
        keys[m.group(1)] = ' '.join(ws)
    out, pre = [], []
    for chunk in re.split(r'(?=\(\w{1,2}\)\s)', rest):
        chunk = chunk.strip()
        if not chunk: continue
        m = re.match(r'\((\w{1,2})\)\s+(.*)', chunk, re.S)
        if m:
            k = keys.get(m.group(1), '')
            out.append('<p>' + (f'<strong>{html.escape(k)}</strong> — ' if k else '') + html.escape(m.group(2).strip(), quote=False) + '</p>')
        else:
            pre.append('<p>' + html.escape(chunk, quote=False) + '</p>')
    return ''.join(pre + out)
def tfg_html(parts):
    t = html.unescape('\n'.join(c for c in parts if isinstance(c, str)))
    t = re.sub(r'#[^|#]{1,80}\|\s*', '', t)
    t = re.sub(r'\s*\(TFG \d+\)', '', t)
    return ''.join('<p>' + html.escape(p.strip(), quote=False) + '</p>' for p in t.split('\n') if p.strip())
def load_comm(dirname, bk, ch):
    if dirname == 'tod':
        # Spurgeon, Treasury of David (CrossWire TDavid, public domain): built by scripts/tod_build.py into demo/data/tod
        if bk != 'Psa': return [], ''
        try: d = json.load(open(f'/home/claude/rhw/demo/data/tod/{ch}.json', encoding='utf-8'))
        except Exception: return [], ''
        H = {'verses': 'Exposition', 'explanatory': 'Explanatory Notes and Quaint Sayings', 'hints': 'Hints to the Village Preacher'}
        vs = sorted({int(v) for k in H for v in d.get(k, {}) if v != '0'})
        items = []
        for v in vs:
            h = ''.join(f'<h4 class="tod-h">{H[k]}</h4>' + d[k][str(v)] for k in H if d.get(k, {}).get(str(v)))
            items.append((v, h))
        intro = d.get('intro', '') + ''.join(f'<h4 class="tod-h">{H[k]}</h4>' + d[k]['0'] for k in H if d.get(k, {}).get('0'))
        return items, intro
    fn = f'{SRC}/helloao/{testament(bk)}/{dirname}/{USFM[bk]}/{ch}.json'
    try: d = json.load(open(fn, encoding='utf-8'))['chapter']
    except Exception: return [], ''
    raw = [x for x in d['content'] if x.get('type') == 'verse']
    if dirname == 'dutkant':
        # The module repeats the previous chapter's last note at verse 1 of some chapters; drop it.
        prev = _prev_last.get((bk, ch - 1))
        if raw and prev is not None and raw[0]['content'] == prev: raw = raw[1:]
        if raw: _prev_last[(bk, ch)] = raw[-1]['content']
        merged = collections.OrderedDict()
        for x in raw:
            v = x['number']
            if bk == 'Psa': _, _, v = heb2eng.get((bk, ch, v), (bk, ch, v))   # States Translation counts psalm titles as verses
            h = ''.join(kant_html(c, bk, ch) for c in x['content'] if isinstance(c, str))
            merged[v] = merged.get(v, '') + h
        items = [(v, f'<div lang="nl">{h}</div>') for v, h in merged.items() if h]
        return items, ''
    if dirname == 'rieger':
        items = []
        for x in raw:
            t = html.unescape('\n'.join(c if isinstance(c, str) else '' for c in x['content']))
            ps = [html.escape(p.strip(), quote=False) for p in t.split('\n') if p.strip()]
            if not ps: continue
            if ps[0].startswith('Text:'): ps[0] = '<strong>' + ps[0] + '</strong>'
            items.append((x['number'], '<div lang="de">' + ''.join('<p>' + p + '</p>' for p in ps) + '</div>'))
        return items, ''
    if dirname == 'john-calvin':
        return [(x['number'], calvin_html(x['content'])) for x in raw], ''
    if dirname == 'catena':
        return [(x['number'], catena_html(x['content'])) for x in raw], ''
    if dirname == 'geneva':
        return [(x['number'], geneva_html(x['content'])) for x in raw if geneva_html(x['content'])], ''
    if dirname == 'tfg':
        return [(x['number'], tfg_html(x['content'])) for x in raw if tfg_html(x['content'])], ''
    items = [(x['number'], to_html(x['content'])) for x in raw]
    if dirname == 'scofield':
        import re as _re
        items = [(n, _re.sub(r'^<p>(.*?)</p>', r'<p><strong>\1</strong></p>', h, count=1)) for n, h in items]
    intro = d.get('introduction')
    # Barnes' chapter-1 "introductions" are stray notes from another chapter ("Verse 33. ..."); drop them
    if dirname == 'barnes' and intro and re.match(r'\s*Verse \d', intro if isinstance(intro, str) else ''): intro = None
    return items, (to_html([intro]) if intro else '')

def tsk_chapter(bk, ch):
    try: d = json.load(open(f'{SRC}/helloao/{testament(bk)}/tsk/{USFM[bk]}/{ch}.json', encoding='utf-8'))['chapter']
    except Exception: return {}
    return {x['number']: tsk_refs('\n'.join(c if isinstance(c, str) else '' for c in x['content']), ch, bk)
            for x in d['content'] if x.get('type') == 'verse'}

# ---------------------------------------------------------------- Rashi (RashiCommentary.com, CC0; Hebrew verse numbers)
def rashi_chapter(bk):
    """returns {(c, v): html} in KJV numbering for one book"""
    name = RASHINAME.get(bk, BOOKNAME[bk])
    out = collections.defaultdict(list)
    for fn in glob.glob(f'{SRC}/rashi/{name}.*.json'):
        try: d = json.load(open(fn, encoding='utf-8'))
        except Exception: continue
        hc = int(d['c'])
        for x in d['verses']:
            rh, ren = x.get('rh') or [], x.get('re') or []
            if not rh: continue
            hv = int(x['v'])
            _, c, v = heb2eng.get((bk, hc, hv), (bk, hc, hv))
            for i, h in enumerate(rh):
                out[(c, v)].append((hv, i, f'<p lang="he" dir="rtl">{h}</p>' + (f'<p>{ren[i]}</p>' if i < len(ren) and ren[i] else '')))
    return {k: '<div class="rashi">' + ''.join(h for _, _, h in sorted(v)) + '</div>' for k, v in out.items()}

# ---------------------------------------------------------------- build chapters
vtokens = collections.defaultdict(list)
for t in tokens: vtokens[(t['book'], t['ch'], t['v'])].append(t)
for t in ot_tokens: vtokens[(t['book'], t['ch'], t['v'])].append(t)
versification = []
books_meta = []

total_verses = 0
problems = []
for bk in ALL_STEP:
  nch = max(c for (b, c, v) in texts['KJV'] if b == bk)
  ot = bk in OT_STEP
  books_meta.append({'id': bk, 'slug': SLUG[bk], 'name': BOOKNAME[bk], 'chapters': nch, 't': 'ot' if ot else 'nt'})
  rashi = rashi_chapter(bk) if ot else {}
  bcomms = [c for c in COMMS if COMM_SCOPE.get(c[0], testament(bk)) == testament(bk)]
  os.makedirs(f'{OUT}/{SLUG[bk]}', exist_ok=True)
  for ch in range(1, nch + 1):
      kv = set(v for (b, c, v) in texts['KJV'] if b == bk and c == ch)
      tv = set(v for (b, c, v) in vtokens if b == bk and c == ch)
      if kv != tv: versification.append(f'{bk} {ch}: KJV-only {sorted(kv - tv)} interlinear-only {sorted(tv - kv)}')
      vnums = sorted(kv | tv)
      comm = {}
      intro = {}
      for cid, _, dn in bcomms:
          items, it = load_comm(dn, bk, ch)
          if it: intro[cid] = it
          comm[cid] = items
      tsk = tsk_chapter(bk, ch)
      verses = []
      for v in vnums:
          total_verses += 1
          vt = {k: texts[k][(bk, ch, v)] for k in ['KJV', 'BSB', 'WEB', 'ASV', 'YLT', 'Darby', 'Geneva', 'DRC'] if (bk, ch, v) in texts[k]}
          words = []
          for t in vtokens.get((bk, ch, v), []):
              if ot:
                  w = {'g': t['g'], 'tr': t['tr'], 'gl': t['gl'], 's': t['s'], 'm': t['m'], 'md': heb_morph_desc(t['m']), 'lemma': t['lemma']}
                  if t['title']: w['ti'] = 1
              else:
                  w = {'g': t['g'], 'tr': t['tr'], 'gl': t['gl'], 's': t['s'], 'm': t['m'], 'md': morph_desc(t['m']),
                   'lemma': t['lemma'], 'ed': t['ed']}
              if t['ds'] != t['s']: w['sx'] = t['ds']
              words.append(w)
          if not words: problems.append(f'no words {bk} {ch}:{v}')
          # xrefs
          obl = sorted(ob.get((bk, ch, v), []), key=lambda x: -x[1])[:15]
          obd = {r.split('-')[0]: (r, n) for r, n in obl}
          tl = tsk.get(v, [])
          xs, seen = [], set()
          for r, kw in tl:
              key = r.split('-')[0]
              if key in seen: continue
              seen.add(key)
              e = {'r': r, 't': disp(r), 'src': 'TSK'}
              if kw: e['kw'] = kw
              if key in obd: e['src'] = 'TSK|OpenBible'; e['votes'] = obd[key][1]
              xs.append(e)
          both = [e for e in xs if 'votes' in e]
          both.sort(key=lambda e: -e['votes'])
          obonly = [{'r': r, 't': disp(r), 'src': 'OpenBible', 'votes': n} for r, n in obl if r.split('-')[0] not in seen]
          xref = both + obonly + [e for e in xs if 'votes' not in e]
          cm, cr = {}, {}
          if (ch, v) in rashi: cm['rashi'] = rashi[(ch, v)]
          for cid, _, _ in bcomms:
              items = comm[cid]
              for i, (n, h) in enumerate(items):
                  if n == v and h:
                      cm[cid] = h
                      if cid in RANGE_COMMS:
                          end = (items[i + 1][0] - 1) if i + 1 < len(items) else vnums[-1]
                          if end > v: cr[cid] = f'{ch}:{v}-{end}'
          ve = {'v': v, 'texts': vt, 'words': words, 'xref': xref, 'comm': cm}
          if cr: ve['commRange'] = cr
          verses.append(ve)
      out = {'chapter': ch, 'intro': intro, 'verses': verses}
      if ot: out['lang'] = 'he'
      json.dump(out, open(f'{OUT}/{SLUG[bk]}/{ch}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('verses', total_verses, 'problems', problems[:20], len(problems))
print('versification differences', len(versification)); open('/tmp/versification.txt', 'w').write('\n'.join(versification))

# ---------------------------------------------------------------- lexicons
def load_step_lex(pattern):
    d = collections.defaultdict(list)
    for fn in sorted(glob.glob(pattern)):
        for line in open(fn, encoding='utf-8-sig'):
            p = line.rstrip('\n').split('\t')
            if len(p) < 8 or not re.match(r'^[GH]\d{4}', p[0]): continue
            d[p[0][:5]].append(p)
    return d

TBESG = load_step_lex(STEP + '/Lexicons/TBESG*')
TFLSJ = load_step_lex(STEP + '/Lexicons/TFLSJ*')
TBESH = load_step_lex(STEP + '/Lexicons/TBESH*')

def pick(entries, ds):
    if not entries: return None
    if ds[-1:].isdigit():  # plain Strong's: prefer the unqualified entry
        for e in entries:
            if e[1].partition('=')[2].strip() == '': return e
    for e in entries:
        if e[1].split('=')[0].strip() == ds: return e
    for e in entries:
        if e[0][:5] == e[1].split('=')[0].strip(): return e
    return entries[0]

def clean_step_html(h):
    h = re.sub(r"<ref='([^']*)'>(.*?)</ref>", lambda m: f'<a class="ref" data-r="{html.escape(m.group(1))}">{m.group(2)}</a>', h)
    h = re.sub(r'<a href="javascript:void\(0\)" title="([^"]*)">(.*?)</a>', r'<span class="lsjref" title="\1">\2</span>', h)
    h = re.sub(r'</?Level\d>', '', h)
    h = h.replace('__', '')
    h = re.sub(r'<BR ?/?>', '<br>', h, flags=re.I)
    h = re.sub(r'<br />', '<br>', h)
    h = re.sub(r'\b_([^_<>]+)_', r'<i>\1</i>', h)
    return h.strip()

# Strong's XML
strongs = {}
sx = ET.parse(SRC + '/strongs/greek/StrongsGreekDictionaryXML_1.4/strongsgreek.xml').getroot()
derived_from = collections.defaultdict(set)
for e in sx.iter('entry'):
    num = 'G%04d' % int(e.get('strongs'))
    parts = []
    gk = e.findall('greek')
    forms = ', '.join(f'<b>{g.get("unicode")}</b> <i>{g.get("translit")}</i>' for g in gk)
    pr = e.find('pronunciation')
    if forms: parts.append(forms + (f' ({pr.get("strongs")})' if pr is not None else ''))
    def txt(el):
        if el is None: return ''
        s = html.escape(el.text or '', quote=False)
        for c in el:
            if c.tag == 'strongsref':
                L = 'H' if c.get('language') == 'HEBREW' else 'G'   # "of Hebrew origin (H175)": 313 of these went to Greek words until Dec 31, 2026
                s += f'<a class="sref" data-s="{L}{int(c.get("strongs")):04d}">{L}{int(c.get("strongs"))}</a>'
            elif c.tag == 'greek':
                s += f'<b>{c.get("unicode")}</b>'
            else:
                s += html.escape(''.join(c.itertext()), quote=False)
            s += html.escape(c.tail or '', quote=False)
        return re.sub(r'\s+', ' ', s).strip()
    der = e.find('strongs_derivation')
    if der is not None:
        parts.append('<p><i>Derivation:</i> ' + txt(der) + '</p>')
        for r in der.iter('strongsref'):
            if r.get('language') == 'GREEK': derived_from[num].add('G%04d' % int(r.get('strongs')))
    df = e.find('strongs_def')
    if df is not None: parts.append('<p><i>Definition:</i> ' + txt(df) + '</p>')
    kj = e.find('kjv_def')
    if kj is not None: parts.append('<p><i>KJV:</i> ' + txt(kj).lstrip(':-') + '</p>')
    strongs[num] = '<p>' + parts[0] + '</p>' + ''.join(parts[1:]) if parts else ''
children = collections.defaultdict(set)
for k, ps in derived_from.items():
    for p_ in ps: children[p_].add(k)

# Abbott-Smith TEI
NS = '{http://www.crosswire.org/2013/TEIOSIS/namespace}'
ab_root = ET.parse(SRC + '/abbott/abbott-smith.tei.xml').getroot()
abbott, ab_lxx, ab_deriv, lemma2s = {}, {}, {}, {}

def tei_html(el, top=False):
    tag = el.tag.replace(NS, '')
    inner = html.escape(el.text or '', quote=False)
    for c in el:
        inner += tei_html(c)
        inner += html.escape(c.tail or '', quote=False)
    if tag == 'note' and el.get('type') == 'occurrencesNT': return ''
    if tag == 'orth': return f'<b>{inner}</b>'
    if tag == 'gloss': return f'<strong>{inner}</strong>'
    if tag in ('emph', 'pos'): return f'<em>{inner}</em>'
    if tag == 'foreign':
        lang = (el.get('{http://www.w3.org/XML/1998/namespace}lang') or '')
        return f'<span lang="{lang}">{inner}</span>'
    if tag == 'ref': return f'<a class="ref" data-r="{html.escape(el.get("osisRef") or "")}">{inner}</a>'
    if tag == 'hi' and el.get('rend') == 'superscript': return f'<sup>{inner}</sup>'
    if tag == 'sense':
        n = el.get('n')
        return f'<div class="sense">' + (f'<b>{n}</b> ' if n else '') + inner + '</div>'
    if tag in ('form', 'etym'): return f'<p>{inner}</p>'
    return inner

for e in ab_root.iter(NS + 'entry'):
    n = e.get('n') or ''
    if '|' not in n: continue
    lem, s = n.split('|', 1)
    for s1 in re.findall(r'G\d+', s):
        sid = 'G%04d' % int(s1[1:])
        lemma2s.setdefault(lem, sid)
        abbott[sid] = re.sub(r'\s+', ' ', tei_html(e)).strip()
        lx = []
        for seg in e.iter(NS + 'seg'):
            if seg.get('type') == 'septuagint':
                for f in seg.iter(NS + 'foreign'):
                    if f.get('n') and f.get('n').startswith('H'):
                        lx.append((f.get('n'), ''.join(f.itertext()).strip()))
            if seg.get('type') == 'derivation':
                ab_deriv[sid] = [''.join(f.itertext()).strip() for f in seg.iter(NS + 'foreign')]
        if lx: ab_lxx[sid] = lx
print('abbott entries', len(abbott))
# Thayer's Greek Definitions (the abridged Thayer keyed to Strong's numbers, as in most free Bible software),
# formatting by Timothy S. Morton (Bible Analyzer) via the MySword module thayer.dct.mybible (Dick, Dec 5, 2026).
# We keep the numbered definitions and the "Origin" line; the Greek, transliteration and pronunciation are shown
# elsewhere in the word panel, and the TDNT (Kittel) page references are left out.
import sqlite3
thayer = {}
_th = SRC + '/thayer/thayer.db'
if os.path.exists(_th):
    for word, data in sqlite3.connect(_th).execute("select word, data from dictionary where word like 'G%'"):
        m = re.match(r'G(\d+)$', word.strip())
        if not m: continue
        sid = 'G%04d' % int(m.group(1))
        body = re.search(r'<strong>Thayer Definition</strong>:</p>(.*?)(<p>Origin:|<p>TDNT|<p>Part|$)', data, re.S)
        orig = re.search(r'<p>Origin:(.*?)</p>', data, re.S)
        pos = re.search(r'<p>Part\(s\) of speech:(.*?)</p>', data, re.S)
        h = (body.group(1) if body else '')
        h = re.sub(r"<ol type='a'>", '<ol type="a">', h)
        def link(mm): return '<a class="sref" data-s="G%04d">G%d</a>' % (int(mm.group(1)), int(mm.group(1)))
        o = re.sub(r"<a class='dict' href='#dG(\d+)'>G\d+</a>", link, orig.group(1)) if orig else ''
        o = re.sub(r"<a [^>]*>(.*?)</a>", lambda mm: mm.group(0) if 'sref' in mm.group(0) else mm.group(1), o)
        out = h + (('<p><i>Origin:</i> ' + o.strip() + '</p>') if o.strip() else '') + (('<p><i>Part of speech:</i> ' + pos.group(1).strip() + '</p>') if pos else '')
        if out.strip(): thayer[sid] = out
print('thayer entries', len(thayer))


# ---------------------------------------------------------------- word stats
john_s = set(t['s'] for t in tokens if t['s'].startswith('G'))
by_s = collections.defaultdict(list)
for t in tokens:
    if t['s'] in john_s: by_s[t['s']].append(t)
# most common dStrong in John
john_ds = collections.defaultdict(collections.Counter)
for t in tokens:
    john_ds[t['s']][t['ds']] += 1

def norm_gloss(g):
    g = re.sub(r'[<>\[\]]', '', g).lower()
    g = re.sub(r'[^\w\s\'-]', '', g)
    return re.sub(r'\s+', ' ', g).strip()

def strip_punct(g):
    return re.sub(r'[^\wͰ-Ͽἀ-῿ʼ᾽᾿’῾]+$', '', re.sub(r'^[^\wͰ-Ͽἀ-῿]+', '', g)).replace('ʼ', '᾽')

def tbesg_short(s):
    e = pick(TBESG.get(s, []), john_ds[s].most_common(1)[0][0] if john_ds[s] else s)
    return e

def hebrew_info(h):
    key = 'H%04d' % int(re.match(r'H(\d+)', h).group(1))
    e = pick(TBESH.get(key, []), key)
    return key, e

# Septuagint renderings (scripts/lxx_align.py -> out/lxx.json): Open Scriptures LXX lemmas (CC BY 4.0)
# aligned by computer with the Hebrew. A historical witness, not Scripture (Dick, Dec 5, 2026).
LXXR = {}
if os.path.exists(OUT + '/lxx.json'):
    LXXR = json.load(open(OUT + '/lxx.json', encoding='utf-8'))
    for _rows in LXXR.values():
        for _r in _rows: _r[3] = list(dict.fromkeys(_r[3]))
LXXG = collections.defaultdict(list)   # Greek Strong's -> [[H, hebrew lemma, gloss, count, refs]]
for _h, _rows in LXXR.items():
    _e = pick(TBESH.get(_h, []), _h)
    for _lem, _g, _n, _refs in _rows:
        if _g: LXXG[_g].append([_h, _e[3] if _e else '', _e[6] if _e else '', _n, _refs])
for _g in LXXG: LXXG[_g] = sorted(LXXG[_g], key=lambda r: -r[3])[:12]
print('lxx renderings', len(LXXR), 'greek words with Hebrew', len(LXXG))
buckets = collections.defaultdict(dict)
for s in sorted(john_s):
    occs = by_s[s]
    sbl = [t for t in occs if 'SBL' in t['ed']]
    ds = john_ds[s].most_common(1)[0][0]
    tb = pick(TBESG.get(s, []), ds)
    lemma = tb[3] if tb else occs[0]['lemma']
    tr = tb[4] if tb else occs[0]['tr']
    gloss = tb[6] if tb else ''
    lex = {}
    if tb:
        lex['tbesg'] = f'<p><b>{tb[3]}</b> <i>{tb[4]}</i> ({tb[5]}) — {html.escape(tb[6])}</p>' + clean_step_html(tb[7])
    if s in strongs: lex['strongs'] = strongs[s]
    if s in abbott: lex['abbott'] = abbott[s]
    if s in thayer: lex['thayer'] = thayer[s]
    lj = pick(TFLSJ.get(s, []), ds)
    if lj and lj[7].strip(): lex['lsj'] = clean_step_html(lj[7])
    rend = collections.Counter(norm_gloss(t['gl']) for t in sbl if norm_gloss(t['gl']))
    bybook = collections.Counter(t['book'] for t in sbl)
    forms = collections.Counter(strip_punct(t['g']).lower() for t in sbl)
    stats = {'nt': len(sbl),
             'renderings': [[k, n] for k, n in rend.most_common(40)],
             'byBook': sorted([[k, n] for k, n in bybook.items()], key=lambda x: BOOKORDER[x[0]])}
    occ = [[f"{t['book']}.{t['ch']}.{t['v']}", strip_punct(t['g']), t['m'], t['gl']] for t in sbl]
    # family
    fam_ids = []
    for x in sorted(derived_from.get(s, ())) + sorted(children.get(s, ())):
        if x != s and x not in fam_ids: fam_ids.append(x)
    for lem in ab_deriv.get(s, []):
        x = lemma2s.get(lem)
        if x and x != s and x not in fam_ids: fam_ids.append(x)
    family = []
    for x in fam_ids[:30]:
        e = pick(TBESG.get(x, []), x)
        family.append({'s': x, 'lemma': e[3] if e else '', 'gloss': e[6] if e else ''})
    lxx = []
    for h, heb in ab_lxx.get(s, []):
        try: key, e = hebrew_info(h)
        except Exception: continue
        lxx.append({'h': key, 'lemma': heb or (e[3] if e else ''), 'gloss': e[6] if e else ''})
    buckets[s[1:3]][s] = {'s': s, 'lemma': lemma, 'tr': tr, 'gloss': gloss, 'lex': lex, 'stats': stats,
                          'occ': occ, 'forms': [[k, n] for k, n in forms.most_common()], 'family': family,
                          'lxx': lxx, 'sameWordXref': []}
    if s in LXXG: buckets[s[1:3]][s]['lxxh'] = LXXG[s]
for f in glob.glob(OUT + '/words/*.json'): os.remove(f)
for b, d in buckets.items():
    json.dump(d, open(f'{OUT}/words/G{b}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('lemmas', len(john_s), 'buckets', len(buckets))

# ---------------------------------------------------------------- Hebrew word study
HLEX = SRC + '/hebrewlexicon/repo'
HNS = '{http://openscriptures.github.com/morphhb/namespace}'

def hx_html(el, mode):
    """render Open Scriptures lexicon XML (Strong's / BDB) to simple HTML"""
    tag = el.tag.replace(HNS, '')
    inner = html.escape(el.text or '', quote=False)
    for c in el:
        inner += hx_html(c, mode)
        inner += html.escape(c.tail or '', quote=False)
    if tag == 'w':
        src = el.get('src') or ''
        if mode == 'strongs' and src.startswith('H'):
            return f'<a class="sref" data-s="H{int(src[1:]):04d}">{inner or src}</a>'
        if not inner: return ''
        return f'<b lang="he" class="hebrew">{inner}</b>'
    if tag == 'def': return f'<strong>{inner}</strong>'
    if tag in ('pos', 'asp', 'em', 'stem'): return f'<em>{inner}</em>'
    if tag == 'ref':
        r = el.get('r') or ''
        try:
            b, c, v = r.split('.')[:3]
            return f'<a class="ref" data-r="{OSIS2STEP[b]}.{c}.{v}">{inner}</a>'
        except Exception: return inner
    if tag == 'sense':
        n = el.get('n')
        return '<div class="sense">' + (f'<b>{n}</b> ' if n else '') + inner + '</div>'
    if tag in ('status', 'page', 'note'): return ''
    if tag == 'foreign': return f'<span class="foreign">{inner}</span>'
    return inner

h_strongs, h_derived, h_children = {}, collections.defaultdict(list), collections.defaultdict(list)
for e in ET.parse(HLEX + '/HebrewStrong.xml').getroot().iter(HNS + 'entry'):
    num = 'H%04d' % int(e.get('id')[1:])
    w = e.find(HNS + 'w')
    parts = []
    if w is not None:
        parts.append(f'<p><b lang="he" class="hebrew">{html.escape(w.text or "")}</b> <i>{html.escape(w.get("xlit") or "")}</i>'
                     + (f' ({html.escape(w.get("pron"))})' if w.get('pron') else '') + (f' <em>{html.escape(w.get("pos"))}</em>' if w.get('pos') else '') + '</p>')
    for tag, lab in (('source', 'Derivation'), ('meaning', 'Definition'), ('usage', 'KJV'), ('note', 'Note')):
        x = e.find(HNS + tag)
        if x is not None:
            parts.append(f'<p><i>{lab}:</i> ' + re.sub(r'\s+', ' ', hx_html(x, 'strongs')).strip() + '</p>')
            if tag == 'source':
                for r in x.iter(HNS + 'w'):
                    src = r.get('src') or ''
                    if re.match(r'^H\d+$', src):
                        h_derived[num].append('H%04d' % int(src[1:]))
    h_strongs[num] = ''.join(parts)
for k, ps in h_derived.items():
    for p_ in ps: h_children[p_].append(k)

# BDB via LexicalIndex
bdb_entries = {}
for e in ET.parse(HLEX + '/BrownDriverBriggs.xml').getroot().iter(HNS + 'entry'):
    st = e.find(HNS + 'status')
    pg = st.get('p') if st is not None else ''
    bdb_entries[e.get('id')] = (re.sub(r'\s+', ' ', hx_html(e, 'bdb')).strip(), pg)
s2bdb = collections.defaultdict(list)
for e in ET.parse(HLEX + '/LexicalIndex.xml').getroot().iter(HNS + 'entry'):
    for x in e.iter(HNS + 'xref'):
        st, b = x.get('strong') or '', x.get('bdb')
        if st.isdigit() and b and b in bdb_entries:
            k = 'H%04d' % int(st)
            if b not in s2bdb[k]: s2bdb[k].append(b)
def bdb_html(s):
    out = []
    for b in s2bdb.get(s, [])[:4]:
        h, pg = bdb_entries[b]
        if not h: continue
        out.append(f'<div class="bdb-entry">{h}' + (f' <small class="muted">[BDB p. {pg}]</small>' if pg else '') + '</div>')
    return ''.join(out)

# Gesenius (page-level alignment, see scripts/gesenius_align.py)
try: GES = json.load(open(SRC + '/gesenius/align.json', encoding='utf-8'))
except Exception: GES = {}
GES_PAGES = json.load(open(SRC + '/gesenius/pages.json', encoding='utf-8')) if GES else []
# proofread transcriptions (scripts/gesenius_join.py); these replace the OCR page wherever an entry exists
try: GES_TX = json.load(open(SRC + '/gesenius/entries.json', encoding='utf-8'))
except Exception: GES_TX = {'entries': [], 'by_strongs': {}}
def gesenius_tx_html(s):
    idx = GES_TX['by_strongs'].get(s)
    if not idx: return ''
    # a "see ..." stub in a transcribed letter must not replace the real entry in a letter not yet transcribed
    done = {int(f[5:8]) for f in GES_TX.get('leaves', [])}
    a = GES.get(s)
    if a and a['leaf'] not in done:
        idx = [i for i in idx if GES_TX['entries'][i]['match'] == 'exact']
        if not idx: return ''
    out = []
    for i in idx[:3]:
        e = GES_TX['entries'][i]
        pages = sorted({l - 19 for l in e['leaves']})
        pg = f'p. {pages[0]}' if len(pages) == 1 else f'pp. {pages[0]}–{pages[-1]}'
        url = f'https://archive.org/details/hebrewchaldeelex00geseuoft/page/n{e["leaf"]}/mode/1up'
        note = ' <span class="muted">(entry likely corresponds; see the scan)</span>' if e['match'] != 'exact' else ''
        out.append(f'<div class="ges-entry">{e["html"]}<p class="ges-src">Gesenius, <i>Hebrew and Chaldee Lexicon</i> (Tregelles, 1857), {pg}. '
                   f'<a href="{url}">Page scan</a>.{note}</p></div>')
    return ''.join(out)
# page scans for letters not yet transcribed: scripts/gesenius_cols.py + gesenius_windows.py; images made by study/gscan/make.php
try:
    GES_WIN = json.load(open(SRC + '/gesenius/scanwin.json', encoding='utf-8'))
    GES_COLS = json.load(open(SRC + '/gesenius/cols.json', encoding='utf-8'))
except Exception: GES_WIN, GES_COLS = {}, {}
def gesenius_scan_html(s):
    w = GES_WIN.get(s)
    if not w: return ''
    leaf = w['leaf']; c = GES_COLS[str(leaf)]
    top, bot = c['L'][1], c['L'][3]
    col, y = w['segs'][0][0], w['segs'][0][1]
    hh = {k: (c[k][3] - c[k][1]) * 720 / (c[k][2] - c[k][0]) for k in 'LR'}
    f = ((hh['L'] if col == 'R' else 0) + (y - top) * 720 / (c[col][2] - c[col][0])) / (hh['L'] + hh['R'])
    imgs = ''
    for k in 'LR':
        x0, y0, x1, y1 = c[k]
        imgs += (f'<img src="gscan/n{leaf}{k}.webp" width="720" height="{round((y1 - y0) * 720 / (x1 - x0))}" '
                 f'alt="Gesenius, p. {leaf - 19}, {"left" if k == "L" else "right"} column" decoding="async">')
    arch = 'https://archive.org/details/hebrewchaldeelex00geseuoft/page/n{}/mode/1up'
    links = f'<a href="{arch.format(leaf)}">Full page</a>'
    if w.get('prev'): links += f' · <a href="{arch.format(leaf - 1)}">Previous page</a> (the entry may begin there)'
    return (f'<p class="ocr-note"><b>Page scan of Gesenius\' Hebrew and Chaldee Lexicon (Tregelles, 1857), p. {leaf - 19}.</b> '
            f'This letter is not transcribed yet. The scan opens near where this word\'s entry should be; scroll the page to find it. {links}</p>'
            f'<div class="ges-scan" data-f="{f:.4f}" tabindex="0" role="region" aria-label="Gesenius page {leaf - 19}">{imgs}</div>')
def gesenius_html(s):
    tx = gesenius_tx_html(s)
    if tx: return tx
    sc = gesenius_scan_html(s)
    if sc: return sc
    a = GES.get(s)
    if not a: return ''
    leaf = a['leaf']
    url = f'https://archive.org/details/hebrewchaldeelex00geseuoft/page/n{leaf}/mode/1up'
    head = (f'<p class="ocr-note"><b>Unproofed OCR of Gesenius\' Hebrew and Chaldee Lexicon (Tregelles, 1857), p. {a["page"]}</b> — '
            f'Hebrew may be garbled; <a href="{url}">see the page scan</a>.')
    if a.get('alt') is not None:
        head += f' The match to this page is uncertain; the entry may be on the <a href="https://archive.org/details/hebrewchaldeelex00geseuoft/page/n{a["alt"]}/mode/1up">neighbouring page</a>.'
    head += '</p>'
    txt = a.get('text') or GES_PAGES[leaf]
    return head + '<pre class="ocr">' + html.escape(txt, quote=False) + '</pre>'

ot_by_s = collections.defaultdict(list)
ot_ds = collections.defaultdict(collections.Counter)
for t in ot_tokens:
    ot_by_s[t['s']].append(t); ot_ds[t['s']][t['ds']] += 1
# Septuagint bridge: reverse of Abbott-Smith's "in LXX chiefly for"
heb_lxx = collections.defaultdict(list)
for gs, lst in ab_lxx.items():
    for h, _ in lst:
        try: hk = 'H%04d' % int(re.match(r'H(\d+)', h).group(1))
        except Exception: continue
        if gs not in heb_lxx[hk]: heb_lxx[hk].append(gs)
hbuckets = collections.defaultdict(dict)
for s in sorted(ot_by_s):
    occs = ot_by_s[s]
    ds = ot_ds[s].most_common(1)[0][0]
    tb = pick(TBESH.get(s, []), ds)
    lemma = tb[3] if tb else occs[0]['lemma']
    tr = tb[4] if tb else ''
    gloss = tb[6] if tb else ''
    lex = {}
    if tb: lex['tbesh'] = f'<p><b lang="he" class="hebrew">{tb[3]}</b> <i>{tb[4]}</i> ({tb[5]}) — {html.escape(tb[6])}</p>' + clean_step_html(tb[7])
    if s in h_strongs: lex['strongs'] = h_strongs[s]
    bh = bdb_html(s)
    if bh: lex['bdb'] = bh
    gh = gesenius_html(s)
    if gh: lex['gesenius'] = gh
    rend = collections.Counter(norm_gloss(t['rgl']) for t in occs if norm_gloss(t['rgl']))
    bybook = collections.Counter(t['book'] for t in occs)
    forms = collections.Counter(heb_plain(t['g']) for t in occs)
    stats = {'ot': len(occs), 'renderings': [[k, n] for k, n in rend.most_common(40)],
             'byBook': sorted([[k, n] for k, n in bybook.items()], key=lambda x: BOOKORDER[x[0]])}
    occ = [[f"{t['book']}.{t['ch']}.{t['v']}", heb_plain(t['g']), t['m'], t['gl']] for t in occs]
    fam_ids = []
    for x in h_derived.get(s, []) + h_children.get(s, []):
        if x != s and x not in fam_ids: fam_ids.append(x)
    family = []
    for x in fam_ids[:30]:
        e = pick(TBESH.get(x, []), x)
        family.append({'s': x, 'lemma': e[3] if e else '', 'gloss': e[6] if e else ''})
    lxx = []
    for gs in heb_lxx.get(s, [])[:20]:
        e = pick(TBESG.get(gs, []), gs)
        lxx.append({'s': gs, 'lemma': e[3] if e else '', 'gloss': e[6] if e else ''})
    hbuckets[s[1:3]][s] = {'s': s, 'lemma': lemma, 'tr': tr, 'gloss': gloss, 'lex': lex, 'stats': stats, 'occ': occ,
                           'forms': [[k, n] for k, n in forms.most_common()], 'family': family, 'lxx': lxx, 'sameWordXref': []}
    if s in LXXR:
        hbuckets[s[1:3]][s]['lxxr'] = [[_l, _g, (pick(TBESG.get(_g, []), _g) or [''] * 7)[6] if _g else '', _n, _r] for _l, _g, _n, _r in LXXR[s]]
for b, d in hbuckets.items():
    json.dump(d, open(f'{OUT}/words/H{b}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('hebrew lemmas', sum(len(d) for d in hbuckets.values()), 'buckets', len(hbuckets), 'gesenius', sum(1 for d in hbuckets.values() for x in d.values() if 'gesenius' in x['lex']))

# ---------------------------------------------------------------- meta
meta = {
    'books': books_meta,
    'translations': meta_trans,
    'commentaries': [dict({'id': c, 'name': n, 'license': 'Public domain', 'author': COMM_AUTHOR[c], 'bio': f'commentators/{c}.html'},
                          **({'scope': COMM_SCOPE[c]} if c in COMM_SCOPE else {}), **({'lang': COMM_LANG[c]} if c in COMM_LANG else {})) for c, n, _ in COMMS]
                    + [{'id': 'rashi', 'name': 'Rashi', 'license': 'Public domain (CC0)',
                        'scope': 'ot', 'rtl': True, 'author': COMM_AUTHOR['rashi'], 'bio': 'commentators/rashi.html'}],
    'lexicons': [
        {'id': 'tbesg', 'name': 'STEPBible Translators Brief Lexicon of Extended Strongs for Greek (TBESG)', 'license': 'CC BY 4.0'},
        {'id': 'strongs', 'name': "Strong's Greek Dictionary (1890; Open Scriptures XML)", 'license': 'Public domain'},
        {'id': 'abbott', 'name': 'Abbott-Smith, A Manual Greek Lexicon of the New Testament (1922)', 'license': 'Public domain'},
        {'id': 'thayer', 'name': "Thayer's Greek Definitions (abridged from Thayer's Greek-English Lexicon, 1889)", 'license': 'Public domain'},
        {'id': 'lsj', 'name': 'Liddell-Scott-Jones (STEPBible TFLSJ formatting)', 'license': 'CC BY 4.0 (formatting); LSJ text public domain'}],
    'hebrewLexicons': [
        {'id': 'tbesh', 'name': 'STEPBible Translators Brief Lexicon of Extended Strongs for Hebrew (TBESH)', 'license': 'CC BY 4.0'},
        {'id': 'strongs', 'name': "Strong's Hebrew and Chaldee Dictionary (1890; Open Scriptures XML)", 'license': 'Public domain'},
        {'id': 'bdb', 'name': 'Brown-Driver-Briggs Hebrew Lexicon (abridged, Open Scriptures)', 'license': 'CC BY 4.0 (markup); BDB text public domain'},
        {'id': 'gesenius', 'name': "Gesenius' Hebrew and Chaldee Lexicon (Tregelles, 1857)", 'license': 'Public domain'}],
    'greekTexts': [{'id': 'SBL', 'name': 'SBLGNT / MGNT'}, {'id': 'TR', 'name': 'Textus Receptus (Scrivener 1894)'},
                   {'id': 'Byz', 'name': 'Byzantine (Robinson-Pierpont 2005)'}],
    'xrefSources': [{'id': 'TSK', 'name': 'Treasury of Scripture Knowledge', 'license': 'Public domain'},
                    {'id': 'OpenBible', 'name': 'OpenBible.info Cross References', 'license': 'CC BY'}],
    'credits': [
        'Hebrew text, interlinear glosses, morphology and Hebrew brief lexicon: STEPBible TAHOT, TBESH and TEHMC, data created by <a href="https://www.STEPBible.org">www.STEPBible.org</a> based on work at Tyndale House Cambridge (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>). The Hebrew text derives from the Westminster Leningrad Codex (public domain).',
        "Rashi's commentary, Hebrew text and new English translation from <a href=\"https://rashicommentary.com\">RashiCommentary.com</a>, dedicated to the public domain (CC0).",
        'Keil &amp; Delitzsch, <i>Biblical Commentary on the Old Testament</i> (public domain), via the <a href="https://bible.helloao.org">Free Use Bible API</a>.',
        "Strong's Hebrew Dictionary and Brown-Driver-Briggs (abridged) from the <a href=\"https://github.com/openscriptures/HebrewLexicon\">Open Scriptures Hebrew Lexicon</a> (BDB and Strong's texts public domain; markup CC BY 4.0).",
        'Gesenius, <i>Hebrew and Chaldee Lexicon to the Old Testament Scriptures</i>, tr. S. P. Tregelles (1857), public domain; transcribed from the <a href="https://archive.org/details/hebrewchaldeelex00geseuoft">Internet Archive scan</a> (University of Toronto copy). Letters not yet transcribed show the page scan.',
        'Greek text, interlinear glosses, morphology and brief lexicon: Data created by <a href="https://www.STEPBible.org">www.STEPBible.org</a> based on work at Tyndale House Cambridge (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>). Source: <a href="https://STEPBible.github.io/STEPBible-Data">STEPBible.github.io/STEPBible-Data</a> (TAGNT, TBESG, TBESH, TFLSJ, TEGMC). Reformatted for this site; content otherwise unchanged.',
        "Septuagint renderings: Greek lemmas from the <a href=\"https://github.com/openscriptures/GreekResources\">Open Scriptures Septuagint Project</a> (CC BY 4.0), matched by computer with the Hebrew text (STEPBible TAHOT). The Septuagint is shown as a historical witness, not as Scripture; apocryphal books are left out.",
        "Thayer's Greek Definitions (abridged from J. H. Thayer, <i>A Greek-English Lexicon of the New Testament</i>, 1889; public domain), formatting by Timothy S. Morton (<a href=\"https://www.bibleanalyzer.com\">Bible Analyzer</a>) as distributed by <a href=\"https://mysword.info\">MySword</a>.",
        'SBLGNT text © 2010 Society of Biblical Literature and Logos Bible Software (<a href="https://sblgnt.com">sblgnt.com</a>), <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Edition markers derived from STEPBible TAGNT.',
        'Cross references from <a href="https://www.openbible.info/labs/cross-references/">OpenBible.info</a> (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY</a>).',
        'Treasury of Scripture Knowledge (public domain), via the CrossWire TSK module as published by the <a href="https://bible.helloao.org">Free Use Bible API (bible.helloao.org)</a>.',
        'Commentaries of Matthew Henry, Jamieson-Fausset-Brown, Adam Clarke, John Gill and Albert Barnes and the Scofield Reference Notes (1917 edition) are in the public domain; texts obtained from the <a href="https://bible.helloao.org">Free Use Bible API</a> (sourced from CrossWire/public-domain editions).',
        'Geneva Bible notes (1560/1599), John Lightfoot, <i>Horae Hebraicae et Talmudicae</i>, Martin Luther (selected passages), the American Tract Society\'s <i>Family Bible Notes</i>, B. W. Johnson, <i>The People\'s New Testament</i> (1891), and J. W. McGarvey and P. Y. Pendleton, <i>The Fourfold Gospel</i> (1914): public domain (CrossWire modules), via the <a href="https://bible.helloao.org">Free Use Bible API</a>.',
        'C. H. Spurgeon, <i>The Treasury of David</i> (1869–1885), public domain (CrossWire TDavid module).',
        'Name and place identifications for the dictionary links: STEPBible TIPNR (CC BY 4.0). Easton\'s Bible Dictionary (1897), Smith\'s Bible Dictionary (1863), the International Standard Bible Encyclopedia (1915) and Nave\'s Topical Bible: public domain (CrossWire modules).',
        'John Calvin, <i>Commentaries</i> (Calvin Translation Society English translation, public domain, via <a href="https://www.ccel.org/ccel/calvin/commentaries.html">CCEL</a>); Carl Heinrich Rieger, <i>Betrachtungen über das Neue Testament</i> (1833) and <i>Kurze Betrachtungen über die Psalmen und die zwölf kleinen Propheten</i> (1835), public domain (CrossWire Rieger module); the <i>Kanttekeningen</i> (annotations) of the Statenvertaling (1637), public domain (CrossWire DutKant module); all via the <a href="https://bible.helloao.org">Free Use Bible API</a>.',
        'Abbott-Smith, <i>A Manual Greek Lexicon of the New Testament</i> (1922), public domain; TEI markup by the <a href="https://github.com/translatable-exegetical-tools/Abbott-Smith">Abbott-Smith project</a>, released into the public domain.',
        "Strong's Greek Dictionary (public domain), XML by Ulrik Sandborg-Petersen and <a href=\"https://github.com/openscriptures/strongs\">Open Scriptures</a>.",
        'KJV, ASV, YLT, Darby, Geneva 1599 and Douay-Rheims texts (public domain) via <a href="https://github.com/scrollmapper/bible_databases">scrollmapper/bible_databases</a>.',
        'Berean Standard Bible: dedicated to the public domain by <a href="https://berean.bible">BereanBible.com</a>.',
        'World English Bible: public domain, from <a href="https://ebible.org/web/">eBible.org</a>.',
    ]}
json.dump(meta, open(OUT + '/meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done')
