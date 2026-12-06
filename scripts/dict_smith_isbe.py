"""Build Smith's Bible Dictionary (1863) and the International Standard Bible Encyclopedia (1915) for ReadingHisWord Study Tools,
in the same format as easton.py (public domain; CrossWire SWORD modules "Smith" and "ISBE", DistributionLicense=Public Domain).
Inputs : /home/claude/dictsrc/Smith.raw.json, ISBE.raw.json (from sword_dict_dump.py); demo/data/dict/easton/*.json (for alias.json)
Outputs: demo/data/dict/smith/<bucket>.json + index.json ; demo/data/dict/isbe/<bucket>.json + index.json (+ buckets.json if split);
         demo/data/dict/alias.json  {"easton-slug": {"smith": slug, "isbe": slug}}
Entry  : {"slug": {"h": headword, "html": ...}}; refs <a class="ref" data-r="Gen.11.27">, cross-links <a class="dict" data-d="slug" data-src="smith|isbe">
Run    : python3 -I /home/claude/rhw/scripts/dict_smith_isbe.py"""
import json, re, os, sys, glob, shutil, collections, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refparse as R

SRC = '/home/claude/dictsrc'
OUT = f'{R.DEMO}/data/dict'
MAXB = 2_000_000      # split a letter bucket above this size
TARGET = 1_500_000    # packing target for split buckets
wrap = lambda ref, label: f'<a class="ref" data-r="{ref}">{label}</a>'

# ---- headwords ----
SMALL = {'of', 'the', 'and', 'or', 'in', 'to', 'a', 'an', 'on', 'at', 'by', 'for', 'with', 'from', 'as', 'into', 'upon'}
ROMAN = re.compile(r'^(?:I|II|III|IV|V|VI|VII|VIII|IX|X)$')
def titlecase(s):
    out = []
    for i, w in enumerate(s.split(' ')):
        core = w.strip('(),;:.=')
        if i and ROMAN.match(core): out.append(w)
        elif i and core.lower() in SMALL: out.append(w.lower())
        else: out.append(re.sub(r'[A-Za-z]', lambda m: m.group(0).upper(), w.lower(), count=1))
    return ' '.join(out)
def norm(s): return re.sub(r'[^a-z]', '', R.slugify(re.sub(r'\s*\(\d+\)\s*$', '', s)))

def make_slugs(pairs):
    """[(key, headword)] -> [(slug, key, headword)] unique"""
    seen = collections.Counter(); out = []
    for k, h in pairs:
        s = R.slugify(h) or R.slugify(k) or 'x'; seen[s] += 1
        if seen[s] > 1: s = f'{s}-{seen[s]}'
        out.append((s, k, h))
    return out

# ---- free-text refs with context resets (apocrypha / unknown abbreviations must not inherit the previous book) ----
APOC = re.compile(r'(?<![A-Za-z])(?:[1-4]\s?)?(?:Macc|Maccabees|Esdras|Esd|Sirach|Ecclesiasticus|Ecclus|Baruch|Judith|Tobit|Tob|Enoch|Wisdom|Wisd|Jubilees|Susanna|Bel|Manasses|Koran|Sura|Ant|Antiq|Josephus|BJ|Apion|Talmud|Mishna|Mishnah|Clement|Didache|Barnabas|Hermas|Philo|Herodotus|Pliny|Strabo|Tacitus|Ps Sol|Assumption|Ascension|Testament|Test|Jth|Bar|Sir)\b')
CAPTOK = re.compile(r'(?<![A-Za-z0-9])((?:[1-4]\s?)?[A-Z][A-Za-z]*\.?)\s*\(?\s*(?=\d{1,3}\s*:\s*\d)')
OKWORD = {'In', 'See', 'Compare', 'And', 'Also', 'Cf.', 'Cf', 'Comp.', 'The', 'Of', 'Ver.', 'Vers.', 'Verse', 'Verses', 'Chapter', 'Ch.', 'With', 'From', 'So', 'As', 'Thus'}
def abbr_rx(abbr):
    return re.compile(r'(?<![A-Za-z0-9])(' + '|'.join(re.escape(k) for k in sorted(abbr, key=len, reverse=True)) + r')\.?\s*(?=\d{1,3}\s*:\s*\d)')

def link_plain(t, ctx, abbr=None, arx=None):
    """link free-text refs; abbr: this dictionary's own abbreviations {form: book id} (they set the book context);
    apocrypha / unknown capitalised abbreviations reset the context so a bare c:v after them is not misattributed"""
    ev = {}
    for m in APOC.finditer(t): ev[m.start()] = ('cut', m.start(), None)
    for m in CAPTOK.finditer(t):
        tok = m.group(1).strip()
        if tok in OKWORD or (abbr and (tok in abbr or tok.rstrip('.') in abbr)): continue
        if R.FORM2ID.get(tok) is None and R.FORM2ID.get(tok.rstrip('.')) is None: ev[m.start()] = ('cut', m.start(), None)
    if arx:
        for m in arx.finditer(t): ev[m.start()] = ('book', m.end(), abbr[m.group(1)])
    if not ev: return R.link_text(t, ctx, wrap)
    out = [R.link_text(t[:min(ev)], ctx, wrap)]
    keys = sorted(ev) + [len(t)]
    for i, p in enumerate(keys[:-1]):
        kind, end, book = ev[p]; nxt = max(keys[i + 1], end)
        if kind == 'cut':
            ctx.update({'b': None, 'c': None, 'chmode': False}); out.append(R.link_text(t[p:nxt], ctx, wrap))
        else:
            ctx.update({'b': book, 'c': None, 'chmode': False}); prefix = t[p:end]
            h = R.link_text(t[end:nxt], ctx, wrap)
            out.append(re.sub(r'^(<a [^>]*>)', lambda m: m.group(1) + prefix, h, count=1) if h.startswith('<a ') else prefix + h)
    return ''.join(out)

def set_ctx(ctx, ref):
    if not ref: ctx['b'] = None; ctx['c'] = None; ctx['chmode'] = False; return
    p = ref.split('-')[0].split('.'); ctx['b'] = p[0]
    ctx['c'] = int(p[1]) if len(p) > 2 else None; ctx['chmode'] = len(p) == 2

def finish(html):
    html = ' '.join(html.replace('\xa0', ' ').split())
    html = re.sub(r'<p>\s*</p>', '', html)
    html = re.sub(r'\s+(</(?:p|li|h4)>)', r'\1', html); html = re.sub(r'(<(?:p|li|h4)>)\s+', r'\1', html)
    html = re.sub(r'\s*(</?(?:ol|ul|li|p|h4)>)\s*', r'\1', html)
    return html

def run_text(r, link_seg):
    """r: html with only allowed tags + already-built anchors; apply link_seg to text outside tags/anchors"""
    parts = re.split(r'(<a [^>]*>.*?</a>|<[^>]+>)', r); out = []
    for p in parts:
        out.append(p if p.startswith('<') else link_seg(p))
    return ''.join(out)

# ======================= SMITH =======================
SM_BOOK = {'ge': 'Gen', 'genesis': 'Gen', 'ex': 'Exo', 'le': 'Lev', 'nu': 'Num', 'de': 'Deu', 'deuteronomy': 'Deu', 'jos': 'Jos', 'jud': 'Jdg', 'ru': 'Rut',
           '1sa': '1Sa', '2sa': '2Sa', '2sam': '2Sa', '1ki': '1Ki', '2ki': '2Ki', '1ch': '1Ch', '2ch': '2Ch', 'ezr': 'Ezr', 'ne': 'Neh', 'es': 'Est', 'job': 'Job',
           'ps': 'Psa', 'pr': 'Pro', 'ec': 'Ecc', 'so': 'Sng', 'isa': 'Isa', 'jer': 'Jer', 'la': 'Lam', 'eze': 'Ezk', 'da': 'Dan', 'ho': 'Hos', 'joe': 'Jol',
           'am': 'Amo', 'ob': 'Oba', 'jon': 'Jon', 'mic': 'Mic', 'na': 'Nam', 'hab': 'Hab', 'zep': 'Zep', 'hag': 'Hag', 'zec': 'Zec', 'mal': 'Mal',
           'mt': 'Mat', 'mr': 'Mrk', 'lu': 'Luk', 'joh': 'Jhn', 'ac': 'Act', 'ro': 'Rom', '1co': '1Co', '2co': '2Co', 'ga': 'Gal', 'eph': 'Eph', 'php': 'Php',
           'col': 'Col', '1th': '1Th', '2th': '2Th', '1ti': '1Ti', '2ti': '2Ti', 'tit': 'Tit', 'phm': 'Phm', 'heb': 'Heb', 'jas': 'Jas', '1pe': '1Pe', '2pe': '2Pe',
           '1jo': '1Jn', '2jo': '2Jn', '3jo': '3Jn', 'jude': 'Jud', 're': 'Rev'}
stats = collections.Counter()
SM_ABBR = {'1 Chronicles': '1Ch', '2 Chronicles': '2Ch'}
for k, v in {'Gene': 'Gen', 'Exod': 'Exo', 'Levi': 'Lev', 'Numb': 'Num', 'Deut': 'Deu', 'Josh': 'Jos', 'Judg': 'Jdg', 'Ruth': 'Rut', '1Sam': '1Sa', '2Sam': '2Sa',
             '1Kin': '1Ki', '2Kin': '2Ki', '1Chr': '1Ch', '2Chr': '2Ch', 'Ezra': 'Ezr', 'Nehe': 'Neh', 'Esth': 'Est', 'Psal': 'Psa', 'Prov': 'Pro', 'Eccl': 'Ecc',
             'Song': 'Sng', 'Isai': 'Isa', 'Jere': 'Jer', 'Lame': 'Lam', 'Ezek': 'Ezk', 'Dani': 'Dan', 'Hose': 'Hos', 'Joel': 'Jol', 'Amos': 'Amo', 'Obad': 'Oba',
             'Jona': 'Jon', 'Mica': 'Mic', 'Nahu': 'Nam', 'Habb': 'Hab', 'Zeph': 'Zep', 'Hagg': 'Hag', 'Zech': 'Zec', 'Mala': 'Mal', 'Matt': 'Mat', 'Mark': 'Mrk',
             'Luke': 'Luk', 'John': 'Jhn', 'Acts': 'Act', 'Roma': 'Rom', '1Cor': '1Co', '2Cor': '2Co', 'Gala': 'Gal', 'Ephe': 'Eph', 'Phil': 'Php', 'Colo': 'Col',
             '1The': '1Th', '2The': '2Th', '1Tim': '1Ti', '2Tim': '2Ti', 'Titu': 'Tit', 'Phle': 'Phm', 'Phlm': 'Phm', 'Hebr': 'Heb', 'Jame': 'Jas', '1Pet': '1Pe',
             '2Pet': '2Pe', '1Joh': '1Jn', '2Joh': '2Jn', '3Joh': '3Jn', 'Jude': 'Jud', 'Reve': 'Rev'}.items(): SM_ABBR[k] = v
SM_ARX = abbr_rx(SM_ABBR)

def passage_ref(book, nums):
    """'13:3,4' / '28:11-19' / '21' -> first ref"""
    m = re.match(r'\s*(\d+)(?:\s*:\s*(\d+))?(?:\s*-\s*(\d+)(?:\s*:\s*(\d+))?)?', nums)
    if not m: return None
    a, b, c, d = [int(x) if x else None for x in m.groups()]
    if c is not None and d is not None: return R._mk(book, a, b, c, d) if b else None
    return R._mk(book, a, b, c, None)

def smith_scrip(passage, label, ctx):
    pm = re.match(r'\s*(\d?\s*[a-z]+)\.?\s*(.*)', passage.lower())
    book = SM_BOOK.get(pm.group(1).replace(' ', '')) if pm else None
    label = label.replace('\xa0', ' ')
    if not book: stats['smith passage unknown book'] += 1; set_ctx(ctx, None); return label
    if book in R.SINGLE and re.match(r'\s*1:\d', pm.group(2)) is None and ':' not in pm.group(2): pass
    lm = re.match(r'^(\s*(?:[1-3]\s*)?[A-Za-z][A-Za-z. ]*?\s*)(?=\d)', label)
    prefix, rest = (lm.group(1), label[lm.end():]) if lm else ('', label)
    c2 = {'b': book, 'c': None, 'chmode': False}
    html = R.link_text(rest, c2, wrap) if ':' in rest else rest
    if '<a ' not in html:
        ref = passage_ref(book, pm.group(2))
        if not ref and book in R.SINGLE: ref = passage_ref(book, '1:' + pm.group(2).split(':')[-1])
        if not ref: stats['smith unresolved scripRef'] += 1; set_ctx(ctx, None); return label
        set_ctx(ctx, ref); return wrap(ref, label)
    if prefix and html.startswith('<a '):
        html = re.sub(r'^(<a [^>]*>)', lambda m: m.group(1) + prefix, html, count=1)
    elif prefix: html = prefix + html
    ctx.update({'b': c2['b'], 'c': c2.get('c'), 'chmode': c2.get('chmode', False)})
    last = re.findall(r'data-r="([^"]+)"', html)
    if last: set_ctx(ctx, last[-1])
    return html

def build_smith():
    raw = json.load(open(f'{SRC}/Smith.raw.json'))
    ents = make_slugs([(k, titlecase(H.unescape(k).strip())) for k, _ in raw])
    bykey = {k: s for s, k, _ in ents}; bynorm = collections.defaultdict(list)
    for s, k, h in ents: bynorm[norm(k)].append(s)
    def term(m):
        t = m.group(1); k = H.unescape(t).strip().upper()
        s = bykey.get(k) or (bynorm.get(norm(k)) or [None])[0]
        if not s:
            s = next((bykey[x] for x in bykey if x.startswith(k + ',') or x.startswith(k + ' OR') or x.startswith(k + ' =')), None)
        stats['smith term ' + ('linked' if s else 'unlinked')] += 1
        return f'<a class="dict" data-d="{s}" data-src="smith">{t}</a>' if s else t
    dic = {}
    for (s, k, h), (_, r) in zip(ents, raw):
        r = H.unescape(r) if '&' in r else r
        r = r.replace('&', '&amp;')
        r = re.sub(r'<term>(.*?)</term>', term, r, flags=re.S)
        ctx = {'b': None, 'c': None, 'chmode': False}
        # walk scripRefs in order, linking plain text between them with the running context
        out = []; pos = 0
        for m in re.finditer(r'<scripRef passage="([^"]*)">(.*?)</scripRef>', r, flags=re.S):
            out.append(run_text(r[pos:m.start()], lambda p: link_plain(p, ctx, SM_ABBR, SM_ARX)))
            out.append(smith_scrip(m.group(1), re.sub(r'<[^>]+>', '', m.group(2)), ctx)); pos = m.end()
        out.append(run_text(r[pos:], lambda p: link_plain(p, ctx, SM_ABBR, SM_ARX)))
        html = ''.join(out)
        html = re.sub(r'<(?!/?(?:i|b|ol|ul|li)>)(?!a [^>]*>|/a>)[^>]+>', '', html)
        # paragraphs: text outside lists goes in <p>
        segs = re.split(r'(<ol>.*?</ol>|<ul>.*?</ul>)', html, flags=re.S)
        html = ''.join(x if x.startswith(('<ol>', '<ul>')) else (f'<p>{x.strip()}</p>' if x.strip() else '') for x in segs)
        dic[s] = {'h': h, 'html': finish(html)}
    return dic

# ======================= ISBE =======================
def cont_ref(ctx, label, sep):
    a, b2, c2, d2 = [int(x) if x else None for x in R.NUM_RX.match(label.strip()).groups()]
    b = ctx['b']
    if b2: return R._mk(b, a, b2, c2, d2) if c2 and d2 else R._mk(b, a, b2, c2, None)
    if sep == ';' or ctx.get('chmode'): return R._mk(b, a, None, c2, None)
    if ctx.get('c'): return R._mk(b, ctx['c'], a, c2, None)
    return None
HEADP = re.compile(r'^(?:[IVXL]+\.|\d+\.|[A-Z]\.|\(\d+\)|\([a-z]\)|[a-z]\))\s+\S.{0,90}:$')
def build_isbe():
    raw = json.load(open(f'{SRC}/ISBE.raw.json'))
    heads = []
    for k, r in raw:
        m = re.search(r'<entryFree n="([^"]*)"', r); n = H.unescape(m.group(1) if m else k)
        heads.append((n, titlecase(n.strip())))
    ents = make_slugs(heads)
    cnt = collections.defaultdict(collections.Counter)
    for _, r in raw:
        for o, l in re.findall(r'<ref osisRef="Bible:([^"]*)">(.*?)</ref>', r):
            m = re.match(r'^((?:[1-3] ?)?[A-Z][A-Za-z]*)\.?\s*(?=\d)', l); b = R.FROM_OSIS.get(o.split('.')[0])
            if m and b: cnt[m.group(1)][b] += 1
    abbr = {k: c.most_common(1)[0][0] for k, c in cnt.items() if sum(c.values()) >= 10 and c.most_common(1)[0][1] / sum(c.values()) >= 0.95 and k != 'Hebrew'}
    arx = abbr_rx(abbr); stats['isbe abbreviations'] = len(abbr)
    bykey = {k.upper(): s for s, k, _ in ents}; bynorm = collections.defaultdict(list)
    for s, k, h in ents: bynorm[norm(k)].append(s)
    part = {}
    for i in range(4):
        for s_, k, _ in ents:
            ps = [x.strip() for x in re.sub(r'\s*\(\d+\)$', '', k.upper()).split(';')]
            if len(ps) > i: part.setdefault(ps[i], s_)
    def xref(m):
        tgt = H.unescape(m.group(1)).upper().strip(); t = m.group(2)
        tgt = tgt.rstrip('.').strip()
        s = (bykey.get(tgt) or bykey.get(tgt + ' (1)') or bykey.get(tgt + ', THE') or (bynorm.get(norm(tgt)) or [None])[0]
             or part.get(tgt) or next((bykey[x] for x in (tgt + ', BOOK OF', tgt + ', BOOKS OF', tgt + ', THE BOOK OF') if x in bykey), None)
             or part.get(tgt[:-1] if tgt.endswith('S') else tgt + 'S'))
        stats['isbe xref ' + ('linked' if s else 'unlinked')] += 1
        return f'<a class="dict" data-d="{s}" data-src="isbe">{t}</a>' if s else t
    dic = {}
    for (s, k, h), (_, r) in zip(ents, raw):
        r = re.sub(r'</?entryFree[^>]*>', '', r)
        r = r.replace('<lb/>', '</p><p>')
        r = re.sub(r'<ref target="ISBE:([^"]*)">(.*?)</ref>', xref, r, flags=re.S)
        # whole-paragraph highlighted lines are subheads
        r = re.sub(r'<p>\s*<hi rend="[^"]*">((?:(?!</?p>|<hi\b|</hi>).)*)</hi>\s*</p>', lambda m: f'<h4>{m.group(1).strip()}</h4>', r, flags=re.S)
        r = re.sub(r'<hi rend="bold">(.*?)</hi>', r'<b>\1</b>', r, flags=re.S)
        r = re.sub(r'<hi rend="(?:italic|underline)">(.*?)</hi>', r'<i>\1</i>', r, flags=re.S)
        ctx = {'b': None, 'c': None, 'chmode': False}
        out = []; pos = 0
        for m in re.finditer(r'<ref osisRef="Bible:([^"]*)">(.*?)</ref>', r, flags=re.S):
            out.append(run_text(r[pos:m.start()], lambda p: link_plain(p, ctx, abbr, arx)))
            ref = R.osis_to_ours(m.group(1)); label = re.sub(r'<[^>]+>', '', m.group(2))
            gap = re.fullmatch(r'\s*([,;])\s*(?:and\s+)?', r[pos:m.start()])
            if gap and ctx.get('b') and re.fullmatch(r'\d[\d:\-–\s]*', label) and (not ref or ref.split('.')[0] != ctx['b']):
                # module bug: continuation numbers after "Jud" (Judges) are tagged as Revelation/Jude; reparse from the label in context
                ref = cont_ref(ctx, label, gap.group(1)); stats['isbe continuation retagged'] += 1
            stats['isbe osisRef ' + ('ok' if ref else 'unresolved')] += 1
            out.append(wrap(ref, label) if ref else label); set_ctx(ctx, ref); pos = m.end()
        out.append(run_text(r[pos:], lambda p: link_plain(p, ctx, abbr, arx)))
        html = ''.join(out)
        html = re.sub(r'<(?!/?(?:p|i|b|h4)>)(?!a [^>]*>|/a>)[^>]+>', '', html)
        html = finish(html)
        # plain subhead paragraphs ("1. Identification and Description:")
        html = re.sub(r'<p>([^<]{2,100})</p>', lambda m: f'<h4>{m.group(1)}</h4>' if HEADP.match(m.group(1)) else m.group(0), html)
        if not html.startswith('<'): html = f'<p>{html}</p>'
        dic[s] = {'h': h, 'html': html}
    return dic

# ======================= write =======================
def write(name, dic):
    d = f'{OUT}/{name}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    letters = collections.defaultdict(dict)
    for s, e in dic.items(): letters[s[0] if s[0].isalpha() else '0'][s] = e
    size = lambda x: len(json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode())
    bmap = {}; files = {}
    for L, ents in sorted(letters.items()):
        if size(ents) <= MAXB: files[L] = ents; continue
        groups = collections.defaultdict(dict)
        for s, e in ents.items(): groups[s[:2]][s] = e
        n = 1; cur = {}; curp = []
        for p in sorted(groups):
            if cur and size(cur) + size(groups[p]) > TARGET:
                files[f'{L}{n}'] = cur; bmap.update({x: f'{L}{n}' for x in curp}); n += 1; cur = {}; curp = []
            cur.update(groups[p]); curp.append(p)
        files[f'{L}{n}'] = cur; bmap.update({x: f'{L}{n}' for x in curp})
    for k, v in files.items(): json.dump(v, open(f'{d}/{k}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump([[s, e['h']] for s, e in sorted(dic.items(), key=lambda x: x[1]['h'].lower())], open(f'{d}/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    if bmap: json.dump(bmap, open(f'{d}/buckets.json', 'w'), separators=(',', ':'))
    return files, bmap

# ======================= alias =======================
def refset(html):
    vs, cs = set(), set()
    for r in re.findall(r'data-r="([^"]+)"', html):
        p = r.split('-')[0].split('.'); cs.add((p[0], int(p[1])))
        if len(p) > 2: vs.update(R.expand(r)[:200])
    return vs, cs
def variants(k, name='isbe'):
    """'ABIA, ABIAH, OR ABIJAH' -> {abia, abiah, abijah}; 'ARCHITE, THE' -> {archite}; 'ACHAR = ACHAN' -> {achar, achan}"""
    k = re.sub(r'\s*\(\d+\)\s*$', '', k); k = re.sub(r',\s*THE$', '', k, flags=re.I)
    comma = name == 'smith' and (re.search(r'\bor\b', k, re.I) or all(len(x.split()) == 1 for x in k.split(',')))
    parts = [p.strip() for p in re.split((r',\s*(?:OR\s+)?|' if comma else '') + r'\s+OR\s+|\s*=\s*|;\s*', k, flags=re.I) if p.strip()]
    if len(parts) == 1 and parts[0] != k.strip(): return {norm(parts[0])} - {''}
    if len(parts) > 1 and all(not re.search(r'\b(OF|THE|BOOK|AND|EPISTLE|GOSPEL)\b', p, re.I) for p in parts):
        return {norm(p) for p in parts} - {''}
    return set()
PREFIX = []
LOOSE_STOP = {'the', 'to', 'of', 'according', 'unto', 'a', 'an'}
def loose_keys(h):
    """looser keys: drop articles/of/to, British -our -> -or, and the un-inverted form of 'X, Y of (the)' (Covenant, Ark of the -> Ark of the Covenant)"""
    h = re.sub(r'\s*\(\d+\)\s*$', '', h)
    def k(x):
        w = [re.sub(r'our\b', 'or', t) for t in re.findall(r'[a-z]+', R.slugify(x).replace('-', ' ')) if t not in LOOSE_STOP]
        return ''.join(w)
    out = {k(h)}
    m = re.match(r'^([^,;]+),\s*([^,;]+)$', h)
    if m: out.add(k(m.group(2) + ' ' + m.group(1)))
    return out - {''}
def first_seg(h): return norm(re.split(r'[,;(]', h)[0])
def build_alias(sm, isb):
    E = {}
    for f in glob.glob(f'{OUT}/easton/*.json'):
        if not f.endswith('index.json'): E.update(json.load(open(f)))
    tiers = {}
    for name, dic in (('smith', sm), ('isbe', isb)):
        ex, va, lo, fs = (collections.defaultdict(list) for _ in range(4))
        for s, e in dic.items():
            ex[norm(e['h'])].append(s)
            for v in variants(e['h'], name): va[v].append(s)
            for v in loose_keys(e['h']) | {x.replace('our', 'or') for x in variants(e['h'], name)}: lo[v].append(s)
            if re.search(r'[,;(]', e['h']) and not re.search(r',\s*(?!(?:the\s+)?books?\s+of\b)[^,;]*\bof( the)?$', e['h'], re.I): fs[first_seg(e['h'])].append(s)
        tiers[name] = (ex, va, lo, fs, {s: refset(e['html']) for s, e in dic.items()})
    alias = {}; cov = collections.Counter(); dic_of = {'smith': sm, 'isbe': isb}
    for es, e in E.items():
        k = norm(e['h']); ev, ec = refset(e['html']); row = {}
        for name, (ex, va, lo, fs, rs) in tiers.items():
            sc = lambda s: 3 * len(ev & rs[s][0]) + len(ec & rs[s][1])
            kind = None
            for kind, c in (('exact', ex.get(k)), ('variant', va.get(k)), ('loose', sorted({x for lk in loose_keys(e['h']) for x in lo.get(lk, [])}))):
                if c: break
            else:
                c = [s for s in fs.get(k, []) if sc(s) > 0]; kind = 'prefix+refs'
            if not c: continue
            row[name] = max(c, key=lambda s: (sc(s), -c.index(s))); cov[f'{name} {kind}'] += 1
            if kind == 'prefix+refs': PREFIX.append((e['h'], name, dic_of[name][row[name]]['h']))
        if row: alias[es] = row
    json.dump(alias, open(f'{OUT}/alias.json', 'w'), separators=(',', ':'))
    return alias, cov, len(E)

if __name__ == '__main__':
    sm = build_smith(); isb = build_isbe()
    fs, bs = write('smith', sm); fi, bi = write('isbe', isb)
    alias, cov, ne = build_alias(sm, isb)
    nref = lambda d: sum(e['html'].count('class="ref"') for e in d.values())
    print(f'smith entries {len(sm)} refs {nref(sm)} files {len(fs)}; isbe entries {len(isb)} refs {nref(isb)} files {len(fi)} split {sorted(set(bi.values()))}')
    print('prefix matches', PREFIX)
    print('alias', len(alias), 'of', ne, dict(cov)); print(dict(stats))
