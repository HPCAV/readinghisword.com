"""Helpers for building sermon text from archive.org djvu.xml OCR, using several scans of the same book (or of other
printings of it) to vote out scanning errors. Used by sermons_classic2.py. Input files are untrusted data; run with -I."""
import re, html, json, os, glob, difflib, unicodedata, collections, statistics

LIG = {'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl', '­': '', '﻿': '', '¬': '-', '„': '"', '‘': "'", '’': "'", '“': '"', '”': '"', '—': '—', '–': '-'}

def load_pages(path):
    """-> list of pages; page = list of lines; line = dict(x, y, h, r, words=[...])."""
    pages = []
    xml = open(path, encoding='utf-8', errors='replace').read()
    for obj in re.finditer(r'<OBJECT\b(.*?)</OBJECT>', xml, re.S):
        body = obj.group(1)
        mw = re.search(r'width="(\d+)"', body)
        lines = []
        for ln in re.finditer(r'<LINE>(.*?)</LINE>', body, re.S):
            ws = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)"[^>]*>(.*?)</WORD>', ln.group(1), re.S)
            if not ws: continue
            words = []
            for x1, y2, x2, y1, w in ws:
                w = html.unescape(w).strip()
                for a, b in LIG.items(): w = w.replace(a, b)
                w = unicodedata.normalize('NFC', w)
                if w: words.append(w)
            if not words: continue
            xs = []
            for x1, y2, x2, y1, w in ws:   # a WORD holding several words ('triarchs. As') is boxed round its last word only
                w = html.unescape(w).strip(); x1, x2 = int(x1), int(x2)
                if ' ' in w:
                    last = w.split()[-1]; cw = (x2 - x1) / max(1, len(last)); x1 = int(x2 - cw * len(w))
                xs.append(x1)
            xe = [int(a[2]) for a in ws]
            ys = [int(a[3]) for a in ws]; ye = [int(a[1]) for a in ws]
            lines.append(dict(x=min(xs), r=max(xe), y=min(ys), h=statistics.median([b - a for a, b in zip(ys, ye)]), words=words))
        pages.append(dict(w=int(mw.group(1)) if mw else 0, lines=lines))
    return pages

def text_of(line): return ' '.join(line['words'])

HEAD_RE = [re.compile(r'^\s*[\dIl]{1,3}\s+[A-Z\'"’.,;:\- ]{3,}\.?\s*$'), re.compile(r'^\s*[A-Z\'"’.,;:\- ]{3,}\s+[\dIlO]{1,3}\s*$'),
           re.compile(r'^\s*[\divxlcIVXLC]{1,5}\.?\s*$')]
def is_runhead(t):
    t = t.strip()
    if any(r.match(t) for r in HEAD_RE): return True
    if len(t.split()) <= 7 and (re.match(r'^\W*\d{1,3}\W*\s+\S', t) or re.search(r'\S\s+\W*\d{1,3}\W*$', t)): return True
    if len(t.split()) <= 3 and re.search(r'S[EK][RB]M[O0]NS', t): return True
    if len(t.split()) <= 6 and re.search(r'\s(?=[\dIlGSO]{0,2}\d)[\dIlGSO]{2,3}\W*$', t) and re.match(r'^\W*[A-Z]{3,}', t): return True
    return False

VOCAB_FILE = '/home/claude/sermons2/work/vocab.json'
TIE = set('he be me we bo ho lie the tho but bat hut and arid bad had hid did band hand his bis him liim then tben sin sun heard beard bear hear '
          'be he hath bath hut him bim lie die life fife mind wind most must fight light might night sight right bight hope bope'.split())
BIGRAM_FILE = '/home/claude/sermons2/work/bigrams.json'
_BG = None
def bigrams():
    global _BG
    if _BG is not None: return _BG
    if os.path.exists(BIGRAM_FILE): _BG = collections.Counter(json.load(open(BIGRAM_FILE))); return _BG
    c = collections.Counter()
    files = glob.glob('/home/claude/sermons2/src/maclaren/*.txt') + glob.glob('/home/claude/sermons2/src/other/*.html') + glob.glob('/home/claude/sermons2/src/moody/*.html') \
        + glob.glob('/home/claude/rhw/demo/data/*/[0-9]*.json')
    for f in files:
        t = open(f, encoding='utf-8', errors='replace').read()
        t = html.unescape(re.sub(r'<[^>]+>', ' ', t)).replace('’', "'")
        ws = [re.sub(r'[^a-z0-9]', '', w.lower()) for w in t.split()]
        for a, b in zip(ws, ws[1:]):
            if a in TIE or b in TIE: c[a + ' ' + b] += 1
    json.dump(dict(c), open(BIGRAM_FILE, 'w'))
    _BG = c; return c

def build_vocab():
    """Words from clean transcriptions already on disk (Gutenberg texts of 18th/19th-century sermons, KJV)."""
    if os.path.exists(VOCAB_FILE): return set(json.load(open(VOCAB_FILE)))
    c = collections.Counter()
    files = glob.glob('/home/claude/sermons2/src/maclaren/*.txt') + glob.glob('/home/claude/sermons2/src/other/*.html') + glob.glob('/home/claude/sermons2/src/moody/*.html')
    for f in files:
        t = open(f, encoding='utf-8', errors='replace').read()
        if f.endswith('.html'): t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
        c.update(w.lower() for w in re.findall(r"[A-Za-z]+(?:'[a-z]+)?", t.replace('’', "'")))
    for f in glob.glob('/home/claude/rhw/demo/data/*/[0-9]*.json'):   # KJV + Matthew Henry per chapter
        t = html.unescape(re.sub(r'<[^>]+>', ' ', open(f, encoding='utf-8').read()))
        c.update(w.lower() for w in re.findall(r"[A-Za-z]+(?:'[a-z]+)?", t.replace('’', "'")))
    v = {re.sub(r'[^a-z0-9]', '', w) for w, n in c.items() if n >= 2}
    json.dump(sorted(v), open(VOCAB_FILE, 'w'))
    return v

def pct(a, q):
    a = sorted(a); return a[min(len(a) - 1, max(0, int(q * len(a))))] if a else 0

FOOT_RE = re.compile(r'^[A-Z0-9 .*,\'"]{1,10}$')
def page_lines(pages):
    """Flatten pages to lines without running heads / signatures, with flags: pg, indent, centered, small."""
    out = []
    for pi, p in enumerate(pages):
        L = sorted(p['lines'], key=lambda l: l['y'])
        if not L: continue
        hb0 = statistics.median([l['h'] for l in L]) or 30
        M_ = []
        for l in L:   # one printed line split into two OCR lines side by side (e.g. a large first word)
            q = next((q for q in M_[-3:] if abs((l['y'] + l['h']) - (q['y'] + q['h'])) < 0.6 * hb0 and (l['x'] > q['r'] or l['r'] < q['x'])), None)
            if q is None: M_.append(dict(l)); continue
            first, second = (q, l) if q['x'] < l['x'] else (l, q)
            q.update(words=first['words'] + second['words'], x=min(q['x'], l['x']), r=max(q['r'], l['r']), h=max(q['h'], l['h']), y=min(q['y'], l['y']))
        L = M_
        wide = [l for l in L if l['r'] - l['x'] > 0.5 * (max(x['r'] for x in L) - min(x['x'] for x in L))] or L
        margin = pct([l['x'] for l in wide], 0.2); right = pct([l['r'] for l in wide], 0.8)
        hb = statistics.median([l['h'] for l in wide]) or 30
        # running head: first line with a page number at either end, or "( 297 )"
        while L and (is_runhead(text_of(L[0])) or re.match(r'^\W*\d+\W*$', text_of(L[0]))) : L = L[1:]
        while L and FOOT_RE.match(text_of(L[-1])) and L[-1]['r'] - L[-1]['x'] < 0.3 * (right - margin): L = L[:-1]
        foot = False
        for l in L:
            if l['h'] < 0.8 * hb and re.match(r'^[*†‡§]', text_of(l)) and l['y'] > L[len(L) // 2]['y']: foot = True
            if foot: continue
            out.append(dict(pg=pi, words=[x for w in l['words'] for x in w.split()], x=l['x'], r=l['r'], h=l['h'],
                            indent=l['x'] - margin > 0.8 * hb, centered=(l['x'] - margin > 2 * hb and right - l['r'] > 2 * hb),
                            small=l['h'] < 0.8 * hb, end=right - l['r'] > 3 * hb))
    return out

SERMON_HEAD = re.compile(r"^(S[EK]R[MN][O0]N|LECTURE)[S*'’.,]?\s+([IVXLCl1]+)\b\.?\*?$")
def segment(lines, first_page=0, last_page=10**9):
    """-> list of (kind, roman, [lines]) for lines that are 'SERMON IV.' headings."""
    heads = []
    for i, l in enumerate(lines):
        if not (first_page <= l['pg'] <= last_page): continue
        t = text_of(l).strip()
        m = SERMON_HEAD.match(t)
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        real = nxt is not None and (nxt['small'] or nxt['centered'] or re.match(r'^\W', text_of(nxt)))
        first = i == 0 or lines[i - 1]['pg'] != l['pg']
        if m and l['centered'] and real and not (first and not nxt['centered'] and not nxt['small']):
            heads.append((i, 'lecture' if m.group(1).startswith('L') else 'sermon', m.group(2).replace('l', 'I').replace('1', 'I')))
    out = []
    for k, (i, kind, rn) in enumerate(heads):
        j = heads[k + 1][0] if k + 1 < len(heads) else next((n for n in range(i, len(lines)) if lines[n]['pg'] > last_page), len(lines))
        out.append((kind, rn, lines[i + 1:j]))
    return out

def key(t): return re.sub(r'[^a-z0-9]', '', t.lower())
PUNCT_ONLY = re.compile(r'^[;:?!,.)\]’”]+["\']?$')
OPEN_ONLY = re.compile(r'^[(\[‘“]+$')
QUOTE_ONLY = re.compile(r'^["\']{1,2}$')

def fix_hyphen(a, b, V):
    """a ends a line with '-', b starts the next. Return the joined word."""
    stem = a[:-1]
    joined = stem + b
    if key(joined) in V: return joined
    if key(stem) in V and key(b.strip('.,;:?!"\'')) in V and key(stem) and key(b): return stem + '-' + b
    return joined

def tokens_from_lines(lines, V, info=True):
    """Lines (dicts with 'words' and flags) -> tokens [dict(t, li)] with line-end hyphens joined and stray punctuation attached."""
    toks = []
    for li, l in enumerate(lines):
        ws = list(l['words'])
        for wi, w in enumerate(ws):
            toks.append(dict(t=w, li=li))
    # hyphens across lines
    out = []
    i = 0
    while i < len(toks):
        tk = toks[i]
        if (tk['t'].endswith('-') and not tk['t'].endswith('--') and len(tk['t']) > 2 and i + 1 < len(toks)
                and toks[i + 1]['li'] == tk['li'] + 1):
            nx = toks[i + 1]
            if re.match(r'^[a-z]', nx['t']):
                out.append(dict(t=fix_hyphen(tk['t'], nx['t'], V), li=tk['li'])); i += 2; continue
        out.append(dict(tk)); i += 1
    # stray punctuation
    res = []
    pend = ''
    for k, tk in enumerate(out):
        t = tk['t']
        if PUNCT_ONLY.match(t) and res:
            res[-1]['t'] += t; continue
        if OPEN_ONLY.match(t):
            pend += t; continue
        if QUOTE_ONLY.match(t):
            nxt = out[k + 1]['t'] if k + 1 < len(out) else ''
            prev = res[-1]['t'] if res else ''
            if res and not (re.match(r'^[A-Z]', nxt) and re.search(r'[,:;.?!—-]$', prev)) and not prev.endswith('—'):
                res[-1]['t'] += t
            else: pend += t
            continue
        if pend: tk['t'] = pend + t; pend = ''
        res.append(tk)
    return res

def txt_lines(path):
    """Plain djvu.txt as a list of pseudo-lines (for witnesses used only for voting)."""
    t = open(path, encoding='utf-8', errors='replace').read()
    for a, b in LIG.items(): t = t.replace(a, b)
    return [dict(words=l.split()) for l in t.split('\n') if l.strip()]

def ngram_index(keys, n=4):
    d = collections.defaultdict(list)
    for i in range(len(keys) - n + 1):
        g = tuple(keys[i:i + n])
        if all(g): d[g].append(i)
    return d

def locate(bkeys, okeys, oidx, n=4):
    """Offsets (start, end) in okeys of the span matching bkeys, from unique 4-grams near each end (most common offset)."""
    def anchor(rng):
        offs = []
        for i in rng:
            g = tuple(bkeys[i:i + n])
            if len(g) == n and all(g) and len(oidx.get(g, ())) == 1: offs.append(oidx[g][0] - i)
            if len(offs) >= 40: break
        if not offs: return None
        best = max(offs, key=lambda o: sum(1 for x in offs if abs(x - o) <= 25))
        if sum(1 for x in offs if abs(x - best) <= 25) < 2: return None
        return statistics.median([x for x in offs if abs(x - best) <= 25])
    L = len(bkeys)
    a = anchor(range(0, min(L, 1200))); b = anchor(range(L - n, max(-1, L - 1200), -1))
    if a is None or b is None or b < a - 200: return None
    return max(0, int(a) - 40), min(len(okeys), int(b) + L + 40)

def align(bkeys, okeys):
    """-> list per base index of aligned other index (or None), plus list of (i1,i2,j1,j2) unequal replace spans."""
    sm = difflib.SequenceMatcher(None, bkeys, okeys, autojunk=False)
    m = [None] * len(bkeys); spans = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): m[i1 + k] = j1 + k
        elif op == 'replace': spans.append((i1, i2, j1, j2))
    return m, spans

CONF = {frozenset(p) for p in [('h', 'b'), ('n', 'fl'), ('cl', 'd'), ('rn', 'm'), ('c', 'e'), ('i', 'l'), ('1', 'l'), ('t', 'f'), ('o', 'c'),
        ('a', 'o'), ('u', 'n'), ('ii', 'u'), ('h', 'li'), ('ri', 'n'), ('in', 'm'), ('e', 'o'), ('s', 'a'), ('c', 'o'), ('v', 'y'), ('h', 'k'),
        ('f', 'l'), ('t', 'l'), ('i', 'j'), ('m', 'n'), ('r', 'n'), ('w', 'v'), ('n', 'h'), ('l', 'b'), ('e', 'a'), ('d', 'a'), ('u', 'a'),
        ('fi', 'h'), ('ni', 'm'), ('tli', 'th'), ('d', 'b'), ('g', 'q'), ('y', 'j'), ('i', 't'), ('s', 'e'), ('o', 'u'), ('k', 'r')]}
STRONG = {frozenset(p) for p in [('1', 'i'), ('i', 'h'), ('h', 'b'), ('n', 'fl'), ('cl', 'd'), ('rn', 'm'), ('h', 'li'), ('ri', 'n'), ('in', 'm'), ('tli', 'th'),
          ('fi', 'h'), ('ni', 'm'), ('b', 'l'), ('t', 'f'), ('h', 'k'), ('ii', 'u'), ('li', 'b')]}
def confusable(a, b, strong=False):
    """Could OCR have read word b as a? (lower-case letters; at most two small confusions)"""
    a, b = a.lower(), b.lower()
    conf = STRONG if strong else CONF
    if a == b or abs(len(a) - len(b)) > 2: return False
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != 'equal']
    if len(ops) > 2: return False
    for op, i1, i2, j1, j2 in ops:
        x, y = a[i1:i2], b[j1:j2]
        if frozenset((x, y)) in conf: continue
        if not strong and op == 'replace' and len(x) == len(y) == 1 and len(a) >= 5: continue
        return False
    return True

ODD = re.compile(r"[^A-Za-z0-9 .,;:?!'\"()\-—&*’‘“”]")
def edges(t):
    m = re.match(r'^([^A-Za-z0-9]*)(.*?)([^A-Za-z0-9]*)$', t, re.S); return m.group(1), m.group(2), m.group(3)

def vote(base, others, V):
    """Correct scanning errors in the base printing. Other printings (aligned) may outvote a base word only when the base
    word is not a known word, or when it is a word the scanner could have misread for theirs (e.g. 'naming' for 'flaming').
    Capitalisation and punctuation are the base printing's own, except stray characters the scanner invented."""
    out = [b['t'] for b in base]; log = []
    for i, b in enumerate(base):
        alts = [o[0][o[1][i]]['t'] for o in others if o[1][i] is not None]
        if not alts: continue
        bt = b['t']; bk = key(bt); pre, core, suf = edges(bt)
        kc = collections.Counter(key(c) for c in alts)
        new = bt
        if kc:
            kbest, nk = kc.most_common(1)[0]
            alt = next(c for c in alts if key(c) == kbest)
            apre, acore, asuf = edges(alt)
            ok_new = (kbest in V or kbest.isdigit() or (nk >= 2 and not (bk in V))) and not (re.search(r'\d', bk) and not re.search(r'\d', kbest))
            base_word = bool(bk) and (bk in V or bk.isdigit())
            if kbest != bk and nk == kc[bk] and bk in TIE and kbest in TIE and confusable(bk, kbest, strong=True):
                bg = bigrams()
                pv = key(base[i - 1]['t']) if i else ''; nx = key(base[i + 1]['t']) if i + 1 < len(base) else ''
                ap, an = bg[pv + ' ' + kbest], bg[kbest + ' ' + nx]; bp, bn = bg[pv + ' ' + bk], bg[bk + ' ' + nx]
                wins = (an > 3 * bn + 2) + (ap > 3 * bp + 2); losses = (bn > 3 * an + 2) + (bp > 3 * ap + 2)
                if wins > losses: nk = kc[bk] + 1; kc[bk] = 0
            if kbest != bk and ok_new:
                if not base_word:
                    if nk >= 2 or confusable(bk, kbest) or ODD.search(core) or len(bk) <= 2 or nk == len(alts):
                        new = pre + acore + suf
                elif nk > kc[bk] and ((nk >= 1 and confusable(bk, kbest, strong=True)) or (nk >= 2 and kc[bk] == 0 and confusable(bk, kbest))):
                    c2 = acore.lower()                      # keep the base's capitalisation pattern
                    if core[:1].isupper(): c2 = c2[:1].upper() + c2[1:]
                    if core.isupper() and len(core) > 1: c2 = c2.upper()
                    new = pre + c2 + suf
        # stray characters in the base punctuation: take the others' punctuation
        p2, c2_, s2 = edges(new)
        if (ODD.search(p2) or ODD.search(s2)) and alts:
            ap, _, as_ = edges(alts[0])
            new = (ap if ODD.search(p2) else p2) + c2_ + (as_ if ODD.search(s2) else s2)
        if new != bt: log.append((i, bt, new)); out[i] = new
    # merged/split words: base span of non-words replaced by an other's span of words
    done = set()
    for toks, mp, spans in others:
        for i1, i2, j1, j2 in spans:
            if any(k in done for k in range(i1, i2)) or i2 - i1 > 3 or j2 - j1 > 4: continue
            bs = [out[k] for k in range(i1, i2)]; os_ = [toks[j]['t'] for j in range(j1, j2)]
            joined = ''.join(map(key, bs)) == ''.join(map(key, os_))
            if joined and (len(os_) != 1 or len(bs) < 2 or all(key(x) in V for x in bs if key(x))): continue
            if not joined and all(key(x) in V for x in bs if key(x)) and i2 - i1 > 1: continue
            if not all(key(x) in V for x in os_ if key(x)): continue
            if difflib.SequenceMatcher(None, ''.join(map(key, bs)), ''.join(map(key, os_))).ratio() < 0.6: continue
            p0 = edges(bs[0])[0]; s0 = (' ' + bs[-1]) if not key(bs[-1]) else edges(bs[-1])[2]
            rep = p0 + edges(' '.join(os_))[1] + s0
            log.append((i1, ' '.join(bs), rep))
            out[i1] = rep
            for k in range(i1 + 1, i2): out[k] = ''
            done.update(range(i1, i2))
    return out, log

COMMON = set("""a about after again all also am an and any are as at be because been before being but by can could did do does for from had
has hath have he her him his how i if in into is it its let like may me more most my no not now o of on one or our out shall she should so some such
than that the thee their them then there these they thine this those thou thy to unto up upon us was we were what when which who whom why will with
would ye yea yet you your god lord christ jesus""".split())
def repair(words, V):
    """Join words the scanner split ('whi ch'), split words it ran together ('andhis')."""
    w = list(words)
    for i in range(len(w) - 1):
        a, b = key(w[i]), key(w[i + 1])
        if not a or not b or (a in V and b in V): continue
        if a + b in V and len(a + b) >= 4 and not re.search(r'[.,;:?!—]$', w[i]):
            w[i] = w[i] + w[i + 1].lstrip(); w[i + 1] = ''
    for i, t in enumerate(w):
        pre, core, suf = edges(t)
        k = core.lower()
        if len(k) < 5 or not k.isalpha() or k in V or core[:1].isupper() and not core.isupper(): continue
        opts = [(k[:j], k[j:]) for j in range(1, len(k)) if (k[:j] in COMMON and k[j:] in V and len(k[j:]) >= 2) or (k[j:] in COMMON and k[:j] in V and len(k[:j]) >= 2)]
        if len(opts) == 1:
            x, y = opts[0]; c = core
            w[i] = pre + c[:len(x)] + ' ' + c[len(x):] + suf
    return w

DASH = ('—', '--', '—-', '-—', '——')
def restore_dashes(words, otoks, mp):
    """Put back dashes that the base scan lost, where the other printing has them at the same place."""
    w = list(words)
    for i in range(len(w)):
        j = mp[i]
        if j is None or not w[i]: continue
        ot = otoks[j]['t']
        if re.match(r'^[—-]{1,2}\w', ot) and not w[i].startswith(('—', '-')) and not (i and w[i - 1].endswith(('—', '-'))):
            w[i] = '—' + w[i]
        if re.search(r'\w[.,;:!?]?[—-]{1,2}$', ot) and not ot.endswith('-') or ot.endswith(('—', '--')):
            if not w[i].endswith(('—', '-')) and not (i + 1 < len(w) and w[i + 1].startswith(('—', '-'))) and re.search(r'[—]|--$', ot): w[i] = w[i] + '—'
    for i in range(len(w) - 1):
        k = mp[i + 1]
        if k and otoks[k - 1]['t'] in DASH and w[i] and not w[i].endswith(('—', '-')) and not w[i + 1].startswith(('—', '-')):
            w[i] = w[i] + '—'
    return w
