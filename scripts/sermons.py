# Builds Spurgeon's sermons (New Park Street Pulpit + Metropolitan Tabernacle Pulpit, vols 1-63)
# from the CCEL ThML files in /home/claude/sermons/src/thml (s01.xml .. s63.xml).
#
#   python3 -I scripts/sermons.py [--out DIR]
#
# Writes DIR/sermons/<id>.html, DIR/sermons/index.html, DIR/sermons/sermons.css and
# DIR/data/sermons/<book-slug>.json. DIR defaults to a staging folder (/home/claude/sermons/out);
# pass --out /home/claude/rhw/demo to publish into the site tree.
# Also writes /home/claude/sermons/work/report.json (counts, unparsed refs, modernization metrics).
import sys, os, re, json, html, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study_header import restyle   # the main site's top bar (Dec 18, 2026)
from html.parser import HTMLParser

SRC = '/home/claude/sermons/src/thml'
WORK = '/home/claude/sermons/work'
META = '/home/claude/rhw/demo/data/meta.json'
OUT = '/home/claude/sermons/out'
if '--out' in sys.argv: OUT = sys.argv[sys.argv.index('--out') + 1]
CSSV = '20261218ui1'

BOOKS = json.load(open(META))['books']
BY_ID = {b['id']: b for b in BOOKS}
ORDER = {b['id']: i for i, b in enumerate(BOOKS)}

# ---------- book names ----------
CCEL = {'Gen':'Gen','Exod':'Exo','Lev':'Lev','Num':'Num','Deut':'Deu','Josh':'Jos','Judg':'Jdg','Ruth':'Rut',
 '1Sam':'1Sa','2Sam':'2Sa','1Kgs':'1Ki','2Kgs':'2Ki','1Chr':'1Ch','2Chr':'2Ch','Ezra':'Ezr','Neh':'Neh','Esth':'Est',
 'Job':'Job','Ps':'Psa','Prov':'Pro','Eccl':'Ecc','Song':'Sng','Isa':'Isa','Jer':'Jer','Lam':'Lam','Ezek':'Ezk',
 'Dan':'Dan','Hos':'Hos','Joel':'Jol','Amos':'Amo','Obad':'Oba','Jonah':'Jon','Mic':'Mic','Nah':'Nam','Hab':'Hab',
 'Zeph':'Zep','Hag':'Hag','Zech':'Zec','Mal':'Mal','Matt':'Mat','Mark':'Mrk','Luke':'Luk','John':'Jhn','Acts':'Act',
 'Rom':'Rom','1Cor':'1Co','2Cor':'2Co','Gal':'Gal','Eph':'Eph','Phil':'Php','Col':'Col','1Thess':'1Th','2Thess':'2Th',
 '1Tim':'1Ti','2Tim':'2Ti','Titus':'Tit','Phlm':'Phm','Heb':'Heb','Jas':'Jas','1Pet':'1Pe','2Pet':'2Pe','1John':'1Jn',
 '2John':'2Jn','3John':'3Jn','Jude':'Jud','Rev':'Rev'}
ALIAS = {}
def _al(bid, *names):
    for n in names: ALIAS[re.sub(r'[\s.]', '', n.lower())] = bid
for b in BOOKS: _al(b['id'], b['name'], b['id'], b['slug'].replace('-', ''))
for k, v in CCEL.items(): _al(v, k)
_al('Psa', 'Psalm', 'Psalms', 'Ps', 'Psa', 'Psal'); _al('Sng', 'Song of Solomon', 'Canticles', 'Song of Songs', 'Solomon\'s Song', 'Song')
_al('Ecc', 'Ecclesiastes', 'Eccles', 'Eccl', 'Ecc'); _al('Rev', 'Revelation', 'Revelations', 'Rev', 'Apocalypse')
_al('Pro', 'Proverbs', 'Prov', 'Pr'); _al('Deu', 'Deut', 'Dt'); _al('Exo', 'Exod', 'Ex'); _al('Isa', 'Isaiah', 'Is', 'Esaias')
_al('Jer', 'Jeremiah', 'Jer'); _al('Ezk', 'Ezekiel', 'Ezek'); _al('Mat', 'Matthew', 'Matt', 'Mt'); _al('Mrk', 'Mark', 'Mk')
_al('Luk', 'Luke', 'Lk'); _al('Jhn', 'John', 'Jn', 'Joh'); _al('Act', 'Acts', 'Acts of the Apostles'); _al('Php', 'Philippians', 'Phil')
_al('Phm', 'Philemon', 'Philem'); _al('Heb', 'Hebrews'); _al('Jas', 'James', 'Jas'); _al('Jud', 'Jude'); _al('Zec', 'Zechariah', 'Zech')
_al('Zep', 'Zephaniah', 'Zeph'); _al('Hag', 'Haggai'); _al('Hab', 'Habakkuk'); _al('Nam', 'Nahum'); _al('Oba', 'Obadiah', 'Obad')
_al('Jol', 'Joel'); _al('Amo', 'Amos'); _al('Hos', 'Hosea'); _al('Lam', 'Lamentations'); _al('Neh', 'Nehemiah'); _al('Est', 'Esther')
_al('Ezr', 'Ezra'); _al('Jdg', 'Judges', 'Judg'); _al('Jos', 'Joshua', 'Josh'); _al('Rut', 'Ruth'); _al('Gen', 'Genesis', 'Gen', 'Gn')
_al('Lev', 'Leviticus', 'Lev'); _al('Num', 'Numbers', 'Num'); _al('Rom', 'Romans', 'Rom'); _al('Gal', 'Galatians', 'Gal')
_al('Eph', 'Ephesians', 'Eph'); _al('Col', 'Colossians', 'Col'); _al('Tit', 'Titus'); _al('Mal', 'Malachi', 'Mal'); _al('Mic', 'Micah', 'Mic')
_al('Jon', 'Jonah'); _al('Dan', 'Daniel', 'Dan'); _al('Job', 'Job')
for n, pre in ((1, ('1', 'I', 'First', '1st')), (2, ('2', 'II', 'Second', '2nd')), (3, ('3', 'III', 'Third', '3rd'))):
    for base, bid in (('Samuel', 'Sa'), ('Sam', 'Sa'), ('Kings', 'Ki'), ('Kgs', 'Ki'), ('Chronicles', 'Ch'), ('Chron', 'Ch'), ('Chr', 'Ch'),
                      ('Corinthians', 'Co'), ('Cor', 'Co'), ('Thessalonians', 'Th'), ('Thess', 'Th'), ('Timothy', 'Ti'), ('Tim', 'Ti'),
                      ('Peter', 'Pe'), ('Pet', 'Pe'), ('John', 'Jn'), ('Jn', 'Jn')):
        bid2 = f'{n}{bid}'
        if bid2 in BY_ID:
            for p in pre: _al(bid2, f'{p} {base}')

NAMES_RE = '|'.join(sorted({re.escape(k) for k in ALIAS}, key=len, reverse=True))

import difflib
def book_of(s):
    k = re.sub(r'[\s.]', '', s.lower())
    if k in ALIAS: return ALIAS[k]
    if len(k) >= 5:
        m = difflib.get_close_matches(k, [a for a in ALIAS if len(a) >= 5], n=1, cutoff=0.84)
        if m: return ALIAS[m[0]]
    return None

# "Psalm 46:8-9", "1 Corinthians 2:9, 10", "John 3:16; Romans 5:1", "Isaiah 53:5,6", "Matthew 5:3-6:2", "Job 26 and 13"
REF_RE = re.compile(r'((?:[123]|I{1,3}|First|Second|Third)?\s*[A-Z][a-z]+(?:\s+of\s+(?:Solomon|Songs|the\s+Apostles))?)\.?,?\s*(\d+)(?::\s*(\d+))?((?:\s*(?:[-–—]|,|and|to)\s*\d+(?::\d+)?)*)')
def parse_refs(s):
    """Parse a free-text reference string into [(bid, c1, v1, c2, v2)]."""
    out = []; last_b = None
    s = s.replace('–', '-').replace('—', '-')
    for part in re.split(r';', s):
        part = part.strip().rstrip('.')
        m = REF_RE.search(part)
        if m:
            bid = book_of(m.group(1)) or book_of(m.group(1).split()[-1])
            if not bid: continue
            last_b = bid
            c = int(m.group(2)); v = int(m.group(3)) if m.group(3) else 0
            tail = m.group(4) or ''
        elif last_b and re.match(r'^\d+(:\d+)?', part):  # "; 5:1" continues same book
            mm = re.match(r'^(\d+)(?::(\d+))?(.*)', part); bid = last_b
            c = int(mm.group(1)); v = int(mm.group(2)) if mm.group(2) else 0; tail = mm.group(3)
        else: continue
        segs = [(c, v, c, v)]
        for sep, n in re.findall(r'\s*([-–—]|,|and|to)\s*(\d+(?::\d+)?)', tail):
            pc, pv, qc, qv = segs[-1]
            if sep in (',', 'and'):
                if ':' in n: nc, nv = map(int, n.split(':'))
                elif v: nc, nv = qc, int(n)
                else: nc, nv = int(n), 0
                segs.append((nc, nv, nc, nv))
            else:
                if ':' in n: qc, qv = map(int, n.split(':'))
                elif v: qv = int(n)
                else: qc = int(n)
                segs[-1] = (pc, pv, qc, qv)
        for c1_, v1_, c2_, v2_ in segs:
            if bid in BY_ID and 1 <= c1_ <= BY_ID[bid]['chapters'] and c2_ >= c1_:
                out.append((bid, c1_, v1_, min(c2_, BY_ID[bid]['chapters']), v2_))
    return out

def parse_ccel(p):
    out = []
    for seg in p.split(';'):
        f = seg.split('|')
        if len(f) < 6 or f[1] not in CCEL: continue
        bid = CCEL[f[1]]
        try: c1, v1, c2, v2 = (int(x or 0) for x in f[2:6])
        except ValueError: continue
        if not c1: continue
        if not c2: c2, v2 = c1, (v2 or v1)
        if c1 > BY_ID[bid]['chapters']: continue
        if not v1 and out and out[-1][0] == bid and out[-1][2] and c1 > out[-1][4]:
            # "Revelation 4:4,10,11" mis-parsed by CCEL as chapters 10 and 11: treat as verses
            pc = out[-1][3]; out.append((bid, pc, c1, pc, c2 if c2 != c1 else c1)); continue
        out.append((bid, c1, v1, min(c2, BY_ID[bid]['chapters']), v2))
    return out

def merge_refs(refs):
    # join consecutive verses of the same chapter (e.g. "Gen 49:23;Gen 49:24" -> 49:23-24)
    out = []
    for r in refs:
        if out and out[-1][0] == r[0] and out[-1][3] == r[1] == r[3] and out[-1][4] and r[2] and r[2] in (out[-1][4], out[-1][4] + 1):
            p = out[-1]; out[-1] = (p[0], p[1], p[2], r[3], max(p[4], r[4])); continue
        if r not in out: out.append(r)
    return out

def ref_label(r):
    bid, c1, v1, c2, v2 = r; name = BY_ID[bid]['name']
    if name == 'Psalms': name = 'Psalm'
    if not v1: return f'{name} {c1}' + (f'-{c2}' if c2 != c1 else '')
    s = f'{name} {c1}:{v1}'
    if c2 != c1: s += f'-{c2}:{v2}'
    elif v2 and v2 != v1: s += f'-{v2}'
    return s

def refs_label(refs):
    """Compact label: Jeremiah 3:12, 14, 22; John 3:16; 5:24."""
    out = []; pb = pc = None
    for r in refs:
        bid, c1, v1, c2, v2 = r
        full = ref_label(r)
        if bid == pb and v1 and c1 == c2 and c1 == pc:
            out[-1] += ', ' + (f'{v1}-{v2}' if v2 and v2 != v1 else f'{v1}')
        elif bid == pb and v1:
            out[-1] += '; ' + full.split(' ', 1 if not full[0].isdigit() else 2)[-1].split(' ')[-1]
        else: out.append(full)
        pb, pc = bid, c2
    return '; '.join(out)

def ref_hash(r):
    bid, c1, v1, c2, v2 = r; slug = BY_ID[bid]['slug']
    if not v1: return f'#/{slug}/{c1}'
    if (c2, v2) == (c1, v1) or not v2: return f'#/{slug}/{c1}/{v1}'
    return f'#/{slug}/{c1}/{v1}-' + (f'{c2}:' if c2 != c1 else '') + f'{v2}'

# ---------- ThML -> clean HTML ----------
DROP_P = re.compile(r'WILL USE THIS SERMON TO BRING|Ages Software|Adapted from The C\.? ?H|PLEASE PRAY THAT THE|spurgeongems\.org\s*$|^\s*www\.spurgeongems|Read/download the entire sermon', re.I)
INLINE_JUNK = [
    re.compile(r'\s*\[[^\[\]]{0,200}?spurgeongems[^\[\]]{0,200}?\]', re.I),            # [... read at www.spurgeongems.org]
    re.compile(r'\s*-*\s*Read/download the entire sermon[^.\]]*\.(?:org)?\s*\.?\]?', re.I),
    re.compile(r'\s*(?:Sermon\s*#\s*\d+\s*)?Volume\s+\d+\s+www\.spurgeongems\.org\s+\d+\s*', re.I),
    re.compile(r'\s*\[(?:See\s+)?Sermons?\s*#\s*\d+[^\[\]]{0,160}\]', re.I),            # [Sermon #713, Volume 12] editorial cross-refs
    re.compile(r'\s*\((?:See\s+)?Sermons?\s*#\s*\d+[^()]{0,80}\)', re.I),
]
def _norm(s): return re.sub(r'[^a-z0-9]', '', html.unescape(re.sub('<[^>]+>', '', s)).lower())
GEMS_TAIL = re.compile(r'\S*\s*\d+\s+www\.spurgeongems\.org\s+\d+\s*', re.I)
def clean_blocks(blocks, title, no):
    """Remove PDF running heads ("12 Title Sermon #123", "Sermon #123 Title 13") and re-join paragraphs they split."""
    nt = _norm(title)
    hits = 0
    def strip_heads(h):
        nonlocal hits
        if no is None: return h
        pat = re.compile(r'Sermon\s*#\s*%d\b' % no)
        while True:
            m = pat.search(h)
            if not m: return h
            a, b = m.start(), m.end()
            # title before (optionally preceded by a page number)
            pre = h[max(0, a - 160):a]
            cut_a = a
            for k in range(len(pre)):
                if _norm(pre[k:]) == nt or (nt and _norm(pre[k:]).endswith(nt) and re.fullmatch(r'\s*\d{1,3}\s*', pre[k:k + len(pre[k:]) - len(pre[k:].lstrip())] or ' ') is not None and False):
                    cut_a = a - (len(pre) - k); break
            if cut_a == a:
                # try title after: "Sermon #N Title 13"
                post = h[b:b + 180]
                for k in range(len(post), 0, -1):
                    seg = post[:k]
                    if _norm(re.sub(r'\s+\d{1,3}\s*$', '', seg)) == nt:
                        b = b + k; break
            else:
                mm = re.search(r'(?:^|\s)(\d{1,3})\s*$', h[:cut_a])
                if mm: cut_a = mm.start(1)
            mm = re.match(r'\s*\d{1,3}(?=\s|$)', h[b:])
            if mm and cut_a == a: b += mm.end()
            h = (h[:cut_a].rstrip() + ' ' + h[b:].lstrip()).strip(); hits += 1
    out = []
    for k, h in blocks:
        h = GEMS_TAIL.sub(' ', h)
        h = strip_heads(h).strip()
        if not re.sub(r'<[^>]+>|\s|\d', '', h): continue
        out.append([k, h])
    # join a bracketed note split across paragraphs, then drop digitizer notes
    j = []
    for k, h in out:
        if j and j[-1][0] == k == 'p' and j[-1][1].count('[') > j[-1][1].count(']') and ']' in h[:300] and h.find(']') < (h.find('[') if '[' in h else 10**6):
            j[-1][1] += ' ' + h; continue
        j.append([k, h])
    out = []
    for k, h in j:
        h = re.sub(r'\s*\[[^\[\]]*(?:spurgeongems|Sermon\s*#|Sermons?\s+No\.?\s*\d|Volume\s+\d|read/download)[^\[\]]*\]', '', h, flags=re.I)
        h = re.sub(r'\s*PLEASE PRAY THAT THE HOLY SPIRIT[^.]*\.', '', h)
        h = re.sub(r'^[^\[\]]{0,200}spurgeongems\.org\S*\s*\.?\]?\s*', '', h, flags=re.I)
        h = re.sub(r'\s*\[[^\[\]]{0,200}spurgeongems\S*\s*$', '', h, flags=re.I)
        if not re.sub(r'<[^>]+>|\s', '', h): continue
        out.append([k, h])
    # re-join paragraphs split mid-sentence by a page break
    res = []
    for k, h in out:
        if res and k == 'p' and res[-1][0] == 'p':
            prev = res[-1][1]; pt = re.sub(r'(</?[ib]>)+$', '', prev)
            if re.match(r'^(<[ib]>)?[a-z]', h) and not re.search(r'[.!?:;"”’)\]]\s*$', pt):
                if re.search(r'[a-z]-$', pt): res[-1][1] = re.sub(r'-((</?[ib]>)*)$', r'\1', prev) + h
                else: res[-1][1] = prev + ' ' + h
                continue
        res.append([k, h])
    return [tuple(x) for x in res], hits

class Conv(HTMLParser):
    """Collect block elements of one <div1> as (kind, html) with inline formatting kept."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []; self.cur = None; self.kind = None; self.refs = []; self.com = []
        self.depth_bq = 0; self.in_verse = 0; self.skip = 0; self.cur_refs = []
    def start(self, kind):
        self.flush(); self.cur = []; self.kind = kind; self.cur_refs = []
    def flush(self):
        if self.cur is not None:
            h = re.sub(r'\s+', ' ', ''.join(self.cur)).strip()
            if re.sub(r'<[^>]+>|\s', '', h): self.blocks.append((self.kind, h, self.cur_refs))
        self.cur = None
    def handle_starttag(self, t, a):
        a = dict(a)
        if t == 'scripcom':
            if a.get('parsed') or a.get('passage'): self.com.append((a.get('passage') or '', a.get('parsed') or ''))
            return
        if t in ('h1', 'h2', 'h3', 'h4'): self.start('h' if t != 'h1' else 'title'); return
        if t == 'p': self.start('bq' if self.depth_bq else ('verse' if self.in_verse else 'p')); return
        if t == 'blockquote': self.depth_bq += 1; return
        if t == 'verse': self.in_verse += 1; self.start('verse'); return
        if t == 'l':
            if self.cur is None: self.start('verse')
            return
        if self.cur is None:
            if t in ('i', 'b', 'em', 'strong', 'a', 'scripref', 'span'): self.start('bq' if self.depth_bq else 'p')
            else: return
        if t == 'scripref': self.cur_refs.append((a.get('passage') or '', a.get('parsed') or '')); return
        if t in ('i', 'em'): self.cur.append('<i>')
        elif t in ('b', 'strong'): self.cur.append('<b>')
        elif t == 'br': self.cur.append('<br>')
        elif t == 'a' and a.get('title') and re.search(r'Sermon #\s*(\d+)', a['title']):
            self.cur.append(f'<a href="spurgeon-{int(re.search(r"Sermon #\s*(\d+)", a["title"]).group(1)):04d}.html">'); self._a = True
    def handle_endtag(self, t):
        if t in ('h1', 'h2', 'h3', 'h4', 'p'): self.flush(); return
        if t == 'blockquote': self.depth_bq = max(0, self.depth_bq - 1); return
        if t == 'verse': self.in_verse = max(0, self.in_verse - 1); self.flush(); return
        if self.cur is None: return
        if t == 'l': self.cur.append('<br>')
        elif t in ('i', 'em'): self.cur.append('</i>')
        elif t in ('b', 'strong'): self.cur.append('</b>')
        elif t == 'a' and getattr(self, '_a', False): self.cur.append('</a>'); self._a = False
    def handle_data(self, d):
        if self.cur is not None: self.cur.append(html.escape(d, quote=False))

def tidy(h):
    for rx in INLINE_JUNK: h = rx.sub('', h)
    h = re.sub(r'(<br>\s*)+$', '', h); h = re.sub(r'^(\s*<br>)+', '', h)
    h = re.sub(r'<i>\s*</i>|<b>\s*</b>', '', h)
    # balance stray tags
    for tg in ('i', 'b', 'a'):
        o = len(re.findall(f'<{tg}[ >]', h)); c = h.count(f'</{tg}>')
        if o > c: h += f'</{tg}>' * (o - c)
        elif c > o:
            for _ in range(c - o): h = h.replace(f'</{tg}>', '', 1)
    return h.strip()

SMALL = {'on', 'at', 'the', 'by', 'of', 'in', 'for', 'a', 'an', 'and', 'to', 'from', 'with'}
def decaps(s):
    letters = re.sub(r'[^A-Za-z]', '', s)
    if not letters or sum(ch.isupper() for ch in letters) / len(letters) < .7: return s
    words = re.split(r'(\s+)', s.lower()); out = []
    for i, w in enumerate(words):
        if not w.strip(): out.append(w); continue
        if i and w in SMALL: out.append(w); continue
        out.append(re.sub(r"^([^a-z]*)([a-z])", lambda m: m.group(1) + m.group(2).upper(), w))
    s = ''.join(out)
    s = re.sub(r'\bC\. ?h\. ', 'C. H. ', s); s = re.sub(r"Lord'S", "Lord's", s); s = re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m.group(1) + m.group(2).lower(), s)
    s = re.sub(r'\bRev\.', 'Rev.', s)
    return s

MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
DATE_RE = re.compile(rf'\b({MONTHS})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})', re.I)
HEAD_RE = re.compile(r'^(A SERMON|SERMON|DELIVERED|BY\b|REV\.|AT\b|ON\b|PUBLISHED|INTENDED|PREACHED|\(No|NO\.|A Sermon|Delivered|By the|At |On |Published|Intended|Preached|Spoken|An Address|AN ADDRESS|A Communion|A COMMUNION|A Lecture|A LECTURE|A Prayer|SPOKEN|“?For )', re.I)
NOS_RE = re.compile(r'^\(?\s*Nos?\.?\s*[\d\-–, &and]+[A-Z]?\s*\)?\.?$', re.I)

BR = re.compile(r'\b(honour|saviour|labour|favour|colour|behaviour|neighbour|endeavour|savour)\w*', re.I)
AM = re.compile(r'\b(honor|savior|labor|favor|color|behavior|neighbor|endeavor|savor)\w*', re.I)
AR = re.compile(r'\b(thou|thee|thy|thine|hath|doth|saith|hast|shalt|wilt)\b')

def roman(n):
    out = ''
    for v, s in ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s; n -= v
    return out

def series(vol): return 'The New Park Street Pulpit' if vol <= 6 else 'The Metropolitan Tabernacle Pulpit'

def parse_volume(path, vol):
    raw = open(path, encoding='utf-8').read()
    body = raw[raw.find('<ThML.body'):]
    sermons = []; items = []
    for chunk in re.split(r'(?=<div1[\s>])', body)[1:]:
        head = re.match(r'<div1([^>]*)>', chunk).group(1)
        title_attr = html.unescape((re.search(r'title="([^"]*)"', head) or [None, ''])[1])
        div_id = (re.search(r'\bid="([^"]*)"', head) or [None, ''])[1]
        if title_attr in ('Indexes',) or not title_attr: continue
        m = re.match(r'Sermon\s+([\w.\-]+?)\.\s+(.*)$', title_attr)
        raw_no = m.group(1) if m else ''
        title = m.group(2) if m else title_attr
        cv = Conv(); cv.feed(chunk); cv.flush()
        blocks = cv.blocks
        # CCEL occasionally runs two sermons together ("... Sermon #2883" / "Metropolitan Tabernacle Pulpit" / title)
        for idx in range(len(blocks) - 2):
            mm = re.search(r'Sermon #\s*(\d+)\s*$', re.sub('<[^>]+>', '', blocks[idx][1]))
            if mm and re.sub('<[^>]+>', '', blocks[idx + 1][1]).strip() == 'Metropolitan Tabernacle Pulpit':
                items.append((raw_no, title, div_id, blocks[:idx + 1], cv.com))
                items.append((mm.group(1), html.unescape(re.sub('<[^>]+>', '', blocks[idx + 2][1])).strip(), div_id, blocks[idx + 3:], []))
                break
        else:
            items.append((raw_no, title, div_id, blocks, cv.com))
    for raw_no, title, div_id, blocks, com in items:
        cv = Conv(); cv.com = com
        # number
        nm = re.match(r'^(\d+)([A-Za-z]?)$', raw_no)
        if not nm:
            nos = [re.search(r'\d+', b[1]) for b in blocks[:6] if NOS_RE.match(re.sub('<[^>]+>', '', b[1]))]
            nm2 = re.match(r'^(\d+)', raw_no)
            no_num = int(nos[0].group()) if nos and nos[0] else (int(nm2.group(1)) if nm2 else None)
            suffix = ''
        else:
            no_num = int(nm.group(1)); suffix = nm.group(2).lower()
        # leading title blocks
        i = 0
        while i < len(blocks) and blocks[i][0] in ('title', 'h') and i < 2: i += 1
        def plain_of(h): return html.unescape(re.sub('<[^>]+>', '', h)).strip()
        def looks_text(h, rr):
            pl = plain_of(h)
            if rr and (pl[:1] in '"“\'‘' or len(pl) < 600): return True
            if pl[:1] in '"“\'‘' and len(pl) < 900:
                tail = pl[-80:]
                return bool(parse_refs(tail))
            return False
        epi = None
        for j in range(i, min(len(blocks), i + 10)):
            if looks_text(blocks[j][1], blocks[j][2]): epi = j; break
            if len(plain_of(blocks[j][1])) > 300: break
        header, text_block, text_refs = [], None, []
        if epi is not None:
            header = [plain_of(b[1]) for b in blocks[i:epi] if len(plain_of(b[1])) < 300]
            text_block, text_refs = blocks[epi][1], blocks[epi][2]; j = epi + 1
        else:
            j = i
            while j < len(blocks) and j < i + 9:
                pl = plain_of(blocks[j][1])
                if NOS_RE.match(pl) or HEAD_RE.match(pl) or (len(pl) < 160 and pl.upper() == pl and re.search('[A-Z]', pl)):
                    header.append(pl); j += 1; continue
                break
        nos_line = next((h for h in header if NOS_RE.match(h)), '')
        hn = [int(x) for x in re.findall(r'\d+', nos_line)]
        if hn and (no_num is None or no_num > 3563): no_num = hn[0]
        no_label = f"{no_num}{suffix.upper()}" if no_num is not None else ''
        if len(hn) > 1 and hn[0] == no_num:
            last = hn[-1]
            if last < hn[0]: last = int(str(hn[0])[:len(str(hn[0])) - len(str(last))] + str(last))
            if last > hn[0]: no_label = f"{hn[0]}–{last}"
        m3 = re.match(r'^(\d+)-(\d+)$', raw_no)
        if m3 and no_label == str(no_num):
            a, b = m3.groups(); b = a[:len(a) - len(b)] + b if len(b) < len(a) else b
            no_label = f"{a}–{b}"
        rest = blocks[j:]
        # refs: stated text first, then CCEL scripCom, then free-text parse
        refs = []
        for passage, parsed in text_refs:
            refs += parse_ccel(parsed) if parsed else parse_refs(passage)
        src = 'text'
        if not refs:
            for passage, parsed in cv.com: refs += parse_ccel(parsed) if parsed else parse_refs(passage)
            src = 'scripCom'
        if not refs and text_block:
            refs = parse_refs(html.unescape(re.sub('<[^>]+>', '', text_block))); src = 'free'
        if not refs:
            for cand in [title] + header + [plain_of(b[1]) for b in blocks[j:j + 2]]:
                if re.search(r'["“”]', cand) or cand is title or len(cand) < 300:
                    rr = parse_refs(cand[-120:]) if cand is not title else parse_refs(cand)
                    if rr: refs = rr; src = 'free'; break
        refs = merge_refs(refs)
        hdr = [h for h in header if not NOS_RE.match(h) and not re.match(r'^A Sermon\.?$', h, re.I)]
        delivered = re.sub(r'\s+', ' ', ' '.join(decaps(h) for h in hdr)).strip(' ,')
        dm = DATE_RE.search(' '.join(hdr))
        # body paragraphs
        out_blocks = []
        for k, h, rr in rest:
            plain = re.sub('<[^>]+>', '', h)
            if DROP_P.search(plain): continue
            h = tidy(h)
            if not re.sub(r'<[^>]+>|\s', '', h): continue
            out_blocks.append((k, h))
        out_blocks, heads = clean_blocks(out_blocks, html.unescape(title), no_num)
        txt = ' '.join(re.sub('<[^>]+>', ' ', h) for _, h in out_blocks)
        sermons.append(dict(vol=vol, no=no_num, suffix=suffix, no_label=no_label, raw_no=raw_no, div=div_id, title=re.sub(r"(\w)'S\b", r"\1's", html.unescape(title).strip()),
            delivered=delivered, date=(f'{dm.group(1).title()} {int(dm.group(2))}, {dm.group(3)}' if dm else ''),
            text_html=tidy(text_block) if text_block else '', refs=refs, ref_src=src if refs else '',
            blocks=out_blocks, heads=heads, words=len(txt.split()),
            br=len(BR.findall(txt)), am=len(AM.findall(txt)), ar=len(AR.findall(txt))))
    return sermons

# ---------- page templates ----------
MARK = '''<svg class="mark" viewBox="0 0 64 64" width="48" height="48" aria-hidden="true" focusable="false">
        <rect width="64" height="64" rx="14" fill="#1f3a5f"/>
        <path d="M32 9c4.6 5.2 6.4 9.2 6.4 12.6A6.4 6.4 0 0 1 32 28a6.4 6.4 0 0 1-6.4-6.4C25.6 18.2 27.4 14.2 32 9z" fill="#d4a94e"/>
        <path d="M32 17.5c1.9 2.3 2.7 4 2.7 5.4a2.7 2.7 0 0 1-5.4 0c0-1.4.8-3.1 2.7-5.4z" fill="#f6f1e7" opacity=".85"/>
        <path d="M30 29.5h4l-.6 3.5h-2.8z" fill="#d4a94e"/>
        <path d="M10 37.5c7.6-2.2 15-1.6 22 2.4 7-4 14.4-4.6 22-2.4V53c-7.6-2.2-15-1.6-22 2.4-7-4-14.4-4.6-22-2.4z" fill="none" stroke="#d4a94e" stroke-width="2.6" stroke-linejoin="round"/>
        <path d="M32 39.9V55.4" stroke="#d4a94e" stroke-width="2.2"/>
      </svg>'''

def page(title, desc, canonical, main):
    return restyle(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — Reading His Word</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#1f3a5f">
<link rel="canonical" href="https://readinghisword.com{canonical}">
<link rel="icon" href="/study/icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/study/icons/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/study/icons/apple-touch-icon.png">
<link rel="manifest" href="/manifest.json">
<link rel="stylesheet" href="/study/fonts/fonts.css">
<link rel="stylesheet" href="/study/style.css?v={CSSV}">
<link rel="stylesheet" href="/study/sermons/sermons.css?v={CSSV}">
</head>
<body>
<header class="masthead">
  <div class="wrap masthead-inner">
    <a class="brand" href="/study/">
      {MARK}
      <span class="brand-text">
        <span class="wordmark">Reading His Word <span class="study-badge">Study</span></span>
      </span>
    </a>
    <nav class="sitenav" aria-label="Reading His Word">
      <a href="/">Home</a>
      <a href="/study/">Study Tools</a>
      <a href="/lessons/">Lessons</a>
      <a href="/sermons/" class="active" aria-current="page">Sermons</a>
      <a href="/about/">About</a>
    </nav>
  </div>
</header>
<main class="wrap bio-page sermon-page">
{main}
</main>
<footer class="site-footer">
  <div class="wrap">
    <blockquote class="psalm">
      <p>“Thy word is a lamp unto my feet, and a light unto my path.”</p>
      <cite>Psalm 119:105 (KJV)</cite>
    </blockquote>
    <p class="cc0">This site's own code and writing are dedicated to the public domain under <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Copy, print and share freely.</p>
  </div>
</footer>
<script>if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js", {{ scope: "/" }}).catch(function () {{}});</script>
</body>
</html>
''')

CSS = '''/* Spurgeon sermon pages (generated by scripts/sermons.py). Builds on .bio-page in style.css. */
.sermon-page { max-width: 720px; }
.sermon-page .sermon-meta { font: .88rem/1.5 var(--ui); color: var(--ink-2, #555); margin: 0 0 14px; }
.sermon-page .sermon-meta b { color: var(--navy); font-weight: 600; }
.sermon-page .delivered { font-style: italic; }
.sermon-page .sermon-text { margin: 18px 0 22px; padding: 12px 18px; border-left: 3px solid var(--gold, #d4a94e); background: var(--paper-2, #efe8da); font-size: 1.08rem; }
.sermon-page .sermon-text p { margin: 0; }
.sermon-page .sermon-text .ref { display: block; margin-top: 6px; font: 600 .85rem var(--ui); }
.sermon-page .sermon-body p { margin: 0 0 1em; line-height: 1.7; hyphens: auto; }
.sermon-page .sermon-body h2 { text-align: center; }
.sermon-page .sermon-body blockquote, .sermon-page .sermon-body .verse { margin: 0 0 1em 1.5em; }
.sermon-page .sermon-body .verse { font-style: italic; }
.sermon-page .study-links { font: .9rem/1.6 var(--ui); margin: 6px 0 0; }
.sermon-page .study-links a { white-space: nowrap; }
.sermon-page .sermon-source { font: .82rem/1.5 var(--ui); color: var(--ink-2, #555); border-top: 1px solid var(--line, #ddd); margin-top: 28px; padding-top: 12px; }
.sermon-page .pager { display: flex; justify-content: space-between; gap: 12px; font: .88rem var(--ui); margin-top: 16px; }
.sermon-index .book-list { columns: 3 11em; font: .95rem/1.7 var(--ui); padding: 0; list-style: none; }
.sermon-index h2 { border-bottom: 1px solid var(--line, #ddd); padding-bottom: 4px; }
.sermon-index h3 { font: 600 .95rem var(--ui); color: var(--navy); margin: 16px 0 4px; }
.sermon-index ul.sermons { list-style: none; padding: 0; margin: 0 0 8px; font-size: .98rem; }
.sermon-index ul.sermons li { margin: 0 0 4px; padding-left: 1.2em; text-indent: -1.2em; }
.sermon-index .r { font: .8rem var(--ui); color: var(--ink-2, #555); }
.sermon-index .top { font: .8rem var(--ui); }
@media print {
  .masthead, .site-footer, .crumbs, .study-links, .pager, .top { display: none !important; }
  .sermon-page { max-width: none; padding: 0; }
  .sermon-page .sermon-text { background: none; }
  .sermon-page .sermon-body p { orphans: 3; widows: 3; }
  .sermon-page a { color: inherit; text-decoration: none; }
}
'''

SOURCE_LINE = ('Text: C. H. Spurgeon, <cite>{series}</cite>, vol. {vol} (sermon published {pub}). Spurgeon died in 1892; the sermons are in the public domain. '
               'Digital text from the <a href="https://www.ccel.org/ccel/spurgeon/sermons{vv}.html">Christian Classics Ethereal Library</a> edition, '
               'which follows <cite>The C. H. Spurgeon Collection</cite> (Ages Software, 1998). That edition modernized some spelling, pronouns and Scripture wording; digitizers’ notes have been removed.')

_NV = {}
def nverses(bid, c):
    k = (bid, c)
    if k not in _NV:
        try: _NV[k] = len(json.load(open(f"/home/claude/rhw/demo/data/{BY_ID[bid]['slug']}/{c}.json"))['verses'])
        except Exception: _NV[k] = 0
    return _NV[k]

def sid(s): return f"spurgeon-{s['no']:04d}{s['suffix']}" if s['no'] is not None else None

def render_sermon(s, prev, nxt):
    num = ('Nos. ' if '–' in s['no_label'] else 'No. ') + s['no_label']
    refs_txt = refs_label(s['refs'])
    meta = [f'<b>{num}</b>', f"{series(s['vol'])}, vol. {s['vol']}"]
    m = f'<p class="sermon-meta">{" · ".join(meta)}'
    if s['delivered']: m += f'<br><span class="delivered">{html.escape(s["delivered"])}</span>'
    m += '</p>'
    text = ''
    if s['text_html'] or s['refs']:
        text = '<blockquote class="sermon-text">' + (f'<p>{s["text_html"]}</p>' if s['text_html'] else '')
        if s['refs'] and not s['text_html']: text += f'<span class="ref">{html.escape(refs_txt)}</span>'
        text += '</blockquote>'
    links = ''
    if s['refs']:
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{ref_hash(r)}">{html.escape(ref_label(r))}</a>' for r in s['refs']) + '</p>'
    body = []
    for k, h in s['blocks']:
        if k in ('h', 'title'): body.append(f'<h2>{h}</h2>')
        elif k == 'bq': body.append(f'<blockquote><p>{h}</p></blockquote>')
        elif k == 'verse': body.append(f'<p class="verse">{h}</p>')
        else: body.append(f'<p>{h}</p>')
    pager = '<nav class="pager" aria-label="Sermons">' + (f'<a href="{sid(prev)}.html" rel="prev">← No. {prev["no"]}{prev["suffix"].upper()}</a>' if prev else '<span></span>') + \
            '<a href="./">All sermons</a>' + (f'<a href="{sid(nxt)}.html" rel="next">No. {nxt["no"]}{nxt["suffix"].upper()} →</a>' if nxt else '<span></span>') + '</nav>'
    src = SOURCE_LINE.format(series=series(s['vol']), vol=s['vol'], vv=f"{s['vol']:02d}", pub=str(1854 + s['vol']) if s['vol'] <= 38 else str(1854 + s['vol']))
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/">Spurgeon’s sermons</a></p>'
            f'<h1>{html.escape(s["title"])}</h1>{m}{text}{links}<div class="sermon-body">{"".join(body)}</div>'
            f'<p class="sermon-source">{src}</p>{pager}')
    desc = f'C. H. Spurgeon, sermon {num}' + (f', on {refs_txt}' if refs_txt else '') + '.'
    return page(f'{s["title"]} (Spurgeon, {num})', desc, f'/study/sermons/{sid(s)}.html', main)

def main():
    os.makedirs(WORK, exist_ok=True)
    allS = []
    for vol in range(1, 64):
        allS += parse_volume(f'{SRC}/s{vol:02d}.xml', vol)
    # drop non-sermons without a number, dedupe ids (keep longest)
    byid = {}
    skipped = []
    for s in allS:
        i = sid(s)
        if not i or s['words'] < 150: skipped.append((s['vol'], s['raw_no'], s['title'], s['words'])); continue
        if i in byid:
            if s['words'] <= byid[i]['words']: skipped.append((s['vol'], s['raw_no'], s['title'] + ' (duplicate)', s['words'])); continue
            skipped.append((byid[i]['vol'], byid[i]['raw_no'], byid[i]['title'] + ' (duplicate)', byid[i]['words']))
        byid[i] = s
    S = sorted(byid.values(), key=lambda s: (s['no'], s['suffix']))
    sd = f'{OUT}/sermons'; dd = f'{OUT}/data/sermons'
    for d in (sd, dd):
        if os.path.isdir(d): shutil.rmtree(d)
        os.makedirs(d)
    open(f'{sd}/sermons.css', 'w').write(CSS)
    index = {}
    for i, s in enumerate(S):
        open(f'{sd}/{sid(s)}.html', 'w').write(render_sermon(s, S[i - 1] if i else None, S[i + 1] if i + 1 < len(S) else None))
        per = {}
        for r in s['refs']:
            bid, c1, v1, c2, v2 = r
            for c in range(c1, c2 + 1):
                if not v1: a, z = 0, 0                      # whole chapter(s)
                else:
                    a = v1 if c == c1 else 1
                    z = (v2 or v1) if c == c2 else nverses(bid, c)
                per.setdefault((bid, c), []).append((a, z, r))
        for (bid, c), lst in per.items():
            whole = any(a == 0 for a, z, r in lst)
            e = dict(id=sid(s), title=s['title'], ref=refs_label([r for _, _, r in lst if r not in [x for _, _, x in lst][:0]]),
                     v1=0 if whole else min(a for a, z, r in lst), v2=0 if whole else max(z for a, z, r in lst),
                     vol=s['vol'], no=s['no_label'],
                     url='https://ccel.org/ccel/spurgeon/sermons%02d/sermons%02d.%s.html' % (s['vol'], s['vol'], s['div']))
            index.setdefault(BY_ID[bid]['slug'], {}).setdefault(str(c), []).append(e)
    for slug, chs in index.items():
        for c in chs: chs[c].sort(key=lambda e: (e['v1'], e['v2'], e['id']))
        json.dump(dict(sorted(chs.items(), key=lambda kv: int(kv[0]))), open(f'{dd}/{slug}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    # index page
    secs, nav = [], []
    for b in BOOKS:
        chs = index.get(b['slug'])
        if not chs: continue
        n = len({e['id'] for c in chs.values() for e in c})
        nav.append(f'<li><a href="#{b["slug"]}">{b["name"]}</a> <span class="r">{n}</span></li>')
        part = [f'<h2 id="{b["slug"]}">{b["name"]}</h2>']
        for c in sorted(chs, key=int):
            part.append(f'<h3>{"Psalm" if b["id"] == "Psa" else "Chapter"} {c}</h3><ul class="sermons">' + ''.join(
                f'<li><a href="{e["id"]}.html">{html.escape(e["title"])}</a> <span class="r">{html.escape(e["ref"])} · No. {e["no"]}</span></li>' for e in chs[c]) + '</ul>')
        part.append('<p class="top"><a href="#top">↑ Books</a></p>')
        secs.append(''.join(part))
    unref = [s for s in S if not s['refs']]
    if unref:
        secs.append('<h2 id="other">Other sermons and addresses</h2><ul class="sermons">' + ''.join(
            f'<li><a href="{sid(s)}.html">{html.escape(s["title"])}</a> <span class="r">No. {s["no_label"]}</span></li>' for s in unref) + '</ul>')
        nav.append(f'<li><a href="#other">Other</a> <span class="r">{len(unref)}</span></li>')
    main_html = (f'<div class="sermon-index"><p class="crumbs" id="top"><a href="/study/">Bible study</a></p><h1>Spurgeon’s Sermons</h1>'
                 f'<p>{len(S):,} sermons by Charles Haddon Spurgeon (1834–1892) from <cite>The New Park Street Pulpit</cite> (1855–1860) and '
                 '<cite>The Metropolitan Tabernacle Pulpit</cite> (1861–1917), listed by the Bible passage each one preaches on. '
                 'A sermon on more than one text is listed under each.</p>'
                 f'<ul class="book-list">{"".join(nav)}</ul>{"".join(secs)}</div>')
    open(f'{sd}/index.html', 'w').write(page('Spurgeon’s Sermons', 'Charles Spurgeon’s sermons, indexed by Bible passage.', '/study/sermons/', main_html).replace('bio-page sermon-page', 'bio-page sermon-page sermon-index-page'))
    # report
    rep = dict(total=len(S), with_refs=len(S) - len(unref), unparsed=[(sid(s), s['vol'], s['title'], re.sub('<[^>]+>', '', s['text_html'])[:160]) for s in unref],
               ref_src={k: sum(1 for s in S if s['ref_src'] == k) for k in ('text', 'scripCom', 'free')},
               skipped=skipped, missing_numbers=sorted(set(range(1, 3564)) - {n for s in S for n in (range(s['no'], int(s['no_label'].split('–')[1]) + 1) if '–' in s['no_label'] else [s['no']])}),
               modern=dict(british_majority=sum(1 for s in S if s['br'] > s['am']), american_majority=sum(1 for s in S if s['am'] > s['br']),
                           no_archaic=sum(1 for s in S if s['ar'] == 0)),
               running_heads_removed=sum(s['heads'] for s in S), sermons_with_heads=sum(1 for s in S if s['heads']), no_delivered=sum(1 for s in S if not s['delivered']), no_text=sum(1 for s in S if not s['text_html']))
    json.dump(rep, open(f'{WORK}/report.json', 'w'), indent=1, ensure_ascii=False)
    json.dump([dict(id=sid(s), vol=s['vol'], title=s['title'], delivered=s['delivered'], date=s['date'], refs=[ref_label(r) for r in s['refs']], src=s['ref_src'],
                    text=re.sub('<[^>]+>', '', s['text_html'])[:200], words=s['words']) for s in S], open(f'{WORK}/catalog.json', 'w'), indent=0, ensure_ascii=False)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in rep.items()}, indent=1))

if __name__ == '__main__':
    main()
