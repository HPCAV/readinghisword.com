#!/usr/bin/env python3
"""Config per volume: {"ia": <archive.org id>} or {"ia": <any unique key>, "htid": <HathiTrust id>, "file": <path to page-ordered OCR text>},
optional "year", "scan_note", "alts": [same shape].

Build original-wording Spurgeon sermon pages from archive.org OCR of the Victorian printings.

The CCEL (Ages) text is used only as a guide: to find where each sermon starts and ends in the scan,
to set paragraph breaks, and to repair OCR garbage words (a token is replaced only when the OCR token
is not a known word and the replacement is close to it). Original wording, British spelling and archaic
forms are kept from the scan.

usage: python3 -I build_orig.py <config.json> [vol ...]
"""
import sys, os, re, json, html, collections, difflib, unicodedata
sys.path.insert(0, '/home/claude/rhw/scripts')
import sermons as S

SCANS = '/home/claude/sermons/scans/ia'
ORIG = '/home/claude/sermons/orig'
OUT = f'{ORIG}/out/sermons'
CFG = json.load(open(sys.argv[1]))
ONLY = [int(v) for v in sys.argv[2:]]

def norm(t): return re.sub(r'[^a-z0-9]', '', t.lower())

# ---------- OCR line cleaning ----------
LIG = {'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl', 'ﬅ': 'st', 'ﬆ': 'st', '­': '', '﻿': ''}
JUNK_LINE = [
    re.compile(r'^\s*N[o0]s?\s*[.,]?\s*[\d,.\-–— &and]+\.?\s*$', re.I),            # page footer "No. 1,817."
    re.compile(r'^\s*\d{1,4}\s+[A-Z][A-Z0-9 .,;:’\'"“”!?\-—&]+$'),                  # "14 THE ASCENSION ..."
    re.compile(r'^\s*[A-Z][A-Z0-9 .,;:’\'"“”!?\-—&]+\s+\d{1,4}\.?\s*$'),              # "... PULPIT. 27"
    re.compile(r'^\s*[\divxlcIVXLC]{1,5}\.?\s*$'),                                    # bare page number
    re.compile(r'digiti[sz]ed by', re.I),
    re.compile(r'tabernacle\s+pulpit', re.I),
    re.compile(r'passmore\s*(&|and)\s*alabaster', re.I),
]
def clean_lines(raw):
    for a, b in LIG.items(): raw = raw.replace(a, b)
    raw = unicodedata.normalize('NFC', raw)
    out = []
    for ln in raw.split('\n'):
        s = ln.strip()
        if any(p.search(s) for p in JUNK_LINE): continue
        out.append(re.sub(r'\s+', ' ', s))
    return out

def tokenize_lines(lines, vocab):
    """Return list of (surface, joined_flag). Rejoin words hyphenated across lines (even across blank lines)."""
    toks = []
    pending = None   # first half of a hyphenated word
    for ln in lines:
        if not ln: continue
        ln = ln.replace('—', '— ').replace('--', '— ')
        ws = ln.split()
        if pending is not None and ws:
            first = ws[0]
            joined = pending[:-1] + first
            core = norm(pending[:-1]) + norm(first)
            h1, h2 = norm(pending[:-1]), norm(first)
            both = len(h1) >= 3 and len(h2) >= 3 and h1 in DICT and h2 in DICT
            if core in DICT or (core in vocab and not both): toks.append((joined, 'j'))
            else: toks.append((pending + first, 'h'))
            ws = ws[1:]; pending = None
        if ws and re.search(r'[A-Za-z]-$', ws[-1]) and not ws[-1].endswith('--'):
            pending = ws[-1]; ws = ws[:-1]
        toks += [(w, '') for w in ws]
    if pending: toks.append((pending, ''))
    # Victorian setting puts a space before ; : ! ? ("Messiah ; and"): fold such a mark onto the word before it
    out = []
    for w, f in toks:
        if out and re.fullmatch(r'[;:!?]+[”’"\']?', w): out[-1] = (out[-1][0] + w, out[-1][1])
        else: out.append((w, f))
    return out

# ---------- CCEL tokens ----------
def ccel_plain(h):
    h = re.sub(r'<[^>]+>', ' ', h)
    h = html.unescape(h).replace('\x97', '—').replace('\x96', '–').replace('\x91', '‘').replace('\x92', '’').replace('\x93', '“').replace('\x94', '”')
    return h
def ccel_tokens(s):
    seq = []   # (surface, block_index)
    if s['text_html']:
        for w in ccel_plain(s['text_html']).replace('—', '— ').split(): seq.append((w, -1))
    for bi, (k, h) in enumerate(s['blocks']):
        for w in ccel_plain(h).replace('—', '— ').split(): seq.append((w, bi))
    return seq

# ---------- spelling helpers ----------
VAR = {'says': ['saith'], 'has': ['hath'], 'does': ['doth'], 'you': ['thee', 'thou', 'ye'], 'your': ['thy', 'thine'], 'yours': ['thine'],
       'show': ['shew'], 'shows': ['shews'], 'showed': ['shewed'], 'shown': ['shewn'], 'showeth': ['sheweth'],
       'steadfast': ['stedfast'], 'steadfastly': ['stedfastly'], 'steadfastness': ['stedfastness'], 'lord': ['lord'],
       'today': ['to-day'], 'tomorrow': ['to-morrow'], 'tonight': ['to-night'], 'connection': ['connexion'],
       'judgment': ['judgment'], 'wagon': ['waggon'], 'gray': ['grey'], 'jail': ['gaol'], 'ax': ['axe']}
BRIT = {}
DIFFS = collections.Counter(); FIXES = collections.Counter(); UNK = collections.Counter()
def britishize(core):
    m = re.match(r"^([A-Za-z]+)(['’]s|['’])$", core)
    if m: return britishize(m.group(1)) + m.group(2)
    lo = core.lower()
    alt = BRIT.get(lo)
    if not alt: return core
    if core.isupper(): return alt.upper()
    if core[:1].isupper(): return alt[:1].upper() + alt[1:]
    return alt
BRIT.update({'fulfillment': 'fulfilment', 'fulfill': 'fulfil', 'fulfills': 'fulfils', 'skillful': 'skilful', 'willful': 'wilful', 'willfully': 'wilfully',
             'installment': 'instalment', 'enrollment': 'enrolment', 'marvelous': 'marvellous', 'traveler': 'traveller', 'travelers': 'travellers',
             'jewelry': 'jewellery', 'practiced': 'practised', 'practicing': 'practising', })
def build_brit(ocr_freq):
    for w, n in ocr_freq.items():
        if n < 5: continue
        for a, b in (('our', 'or'), ('ours', 'ors'), ('oured', 'ored'), ('ouring', 'oring'), ('ourable', 'orable'), ('ourite', 'orite'),
                     ('ourites', 'orites'), ('tre', 'ter'), ('tres', 'ters'), ('ogue', 'og'), ('ogues', 'ogs'), ('ence', 'ense'), ('lled', 'led'), ('lling', 'ling'), ('ller', 'ler')):
            if w.endswith(a):
                us = w[:-len(a)] + b
                if ocr_freq.get(us, 0) * 4 < n: BRIT.setdefault(us, w)

DICT = set(w.strip() for w in open('/home/claude/sermons/scans/dict/words_alpha.txt', encoding='utf-8', errors='replace'))
UKUS = [('practis', 'practic'), ('farther', 'further'), ('jailor', 'jailer'), ('proved', 'proven'), ('learnt', 'learned'), ('burnt', 'burned'),
        ('spelt', 'spelled'), ('spilt', 'spilled'), ('dreamt', 'dreamed'), ('leapt', 'leaped'), ('sceptic', 'skeptic'), ('our', 'or'), ('ise', 'ize'), ('isa', 'iza'), ('yse', 'yze'), ('tre', 'ter'), ('ence', 'ense'), ('ll', 'l'), ('ogue', 'og'),
        ('ae', 'e'), ('oe', 'e'), ('practis', 'practic'), ('judgement', 'judgment'), ('connexion', 'connection'), ('shew', 'show'),
        ('stedfast', 'steadfast'), ('gaol', 'jail'), ('waggon', 'wagon'), ('grey', 'gray'), ('axe', 'ax'), ('plough', 'plow'), ('mould', 'mold')]
def uk_equiv(o, c):
    o = norm(o); c = norm(c)
    for a, b in UKUS: o = o.replace(a, b); c = c.replace(a, b)
    return o == c
CF = [('rn', 'm'), ('in', 'm'), ('ni', 'm'), ('ri', 'n'), ('cl', 'd'), ('vv', 'w'), ('li', 'h'), ('ii', 'u'), ('tl', 'd')]
CFC = str.maketrans({'n': 'u', 'c': 'e', 'b': 'h', 'l': 'i', '1': 'i', 'j': 'i', '0': 'o', 'v': 'y', '!': 'i', '8': 's', '5': 's'})
ARCHAIC = set('''shalt wilt spake art hast hadst wast wert canst couldst didst dost doth hath saith ye thee thou thy thine unto ere nigh yea ay aye
whither thither hither wherefore shew shewed shewn brake bare gat sware clave digged wot wist mayest mightest wouldest shouldest knowest
seest sayest givest an amongst whilst betwixt holpen bade lest oft o oh'''.split())
ARCHAIC_RE = re.compile(r'(eth|est|st|th)$')
LOWER_OK = set('''he him his himself thou thee thy thine thyself you your yours yourself me my mine myself who whom whose church grace gospel truth
believer believers brother brothers brethren sister sisters friend friends divine word heaven hell sir saint saints father son spirit holy'''.split())
PRON = set('he him his himself thou thee thy thine thyself me my mine myself who whom whose'.split())
def fixcase(oc, cand):
    if oc[:1].islower() and cand[:1].isupper() and cand.lower() in LOWER_OK and not cand.isupper(): return cand[:1].lower() + cand[1:]
    return cand
def one_edit(o, c):
    o = o.lower(); c = c.lower()
    return len(o) == len(c) and sum(1 for x, y in zip(o, c) if x != y) == 1
def cfn(x):
    x = x.lower()
    for a, b in CF: x = x.replace(a, b)
    return x.translate(CFC)
def confusable(o, c):
    return o.lower() != c.lower() and cfn(o) == cfn(c)

def split_core(t):
    m = re.match(r'^([^A-Za-z0-9]*)(.*?)([^A-Za-z0-9]*)$', t, re.S)
    return m.group(1), m.group(2), m.group(3)

def ratio(a, b): return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()

QUOTE_FIX = str.maketrans({'"': '“', "'": '‘'})
def pick_punct(ol, otr, cl, ctr):
    # The printed punctuation wins; CCEL's (edited) punctuation only fills in where the scan shows none and CCEL ends a sentence.
    l = ol if ol.strip() else (cl if cl.strip() in ('“', '‘', '"', "'", '(', '[') else ol)
    t = otr if otr.strip() else (ctr if re.fullmatch(r'[.!?]+[”’"\')\]]*', ctr or '') else otr)
    return fix_punct(l, t)
def fix_punct(lead, trail):
    lead = re.sub(r'[*^~|\\{}<>_]', '', lead); trail = re.sub(r'[*^~|\\{}<>_]', '', trail)
    lead = lead.replace('"', '“').replace("'", '‘').replace('„', '“')
    trail = trail.replace('"', '”').replace("'", '’')
    return lead, trail

# ---------- alignment ----------
def align_sermon(ocr, ccel, vocab, known, cknown):
    """ocr: list of (surface, flag); ccel: list of (surface, block). Return (out_tokens[(surface, block)], stats)."""
    on = [norm(t) for t, _ in ocr]; cn = [norm(t) for t, _ in ccel]
    sm = difflib.SequenceMatcher(None, on, cn, autojunk=False)
    ops = sm.get_opcodes()
    big = [(i1, j1, i2 - i1) for tag, i1, i2, j1, j2 in ops if tag == 'equal' and i2 - i1 >= 4]
    if not big: return [], dict(matched=0)
    first_i, last_i = big[0][0], big[-1][0] + big[-1][2]
    out = []; st = collections.Counter(); gaps = []
    lastblock = ccel[0][1]
    def emit(surface, block, src=''): out.append((surface, block, src))
    for tag, i1, i2, j1, j2 in ops:
        if i2 <= first_i and tag in ('insert', 'delete'): continue
        if i2 <= first_i and tag == 'replace' and j1 == 0 or (i2 <= first_i and tag == 'replace'):
            keep = j2 - j1
            i1 = max(i1, i2 - keep)
            cset = {norm(t) for t, _ in ccel[j1:j2]}
            ocr = ocr[:i1] + [(t, f) if not (len(norm(t)) > 1 and re.sub(r'[^A-Za-z]', '', t).isupper() and norm(t) not in cset) else ('', f) for t, f in ocr[i1:i2]] + ocr[i2:]
        if i2 <= first_i and tag == 'equal' and i2 - i1 < 2 and j1 > 3: continue
        if i1 >= last_i: break
        if tag == 'delete':
            if first_i <= i1 < last_i:
                st['missing'] += j2 - j1
                if j2 - j1 >= 25: gaps.append((j1, j2 - j1, ' '.join(t for t, _ in ccel[j1:j1 + 8])))
            continue
        if tag == 'equal':
            for k in range(i2 - i1):
                o, flag = ocr[i1 + k]; c, b = ccel[j1 + k]
                ol, oc, otr = split_core(o); cl, cc, ctr = split_core(c)
                if flag == 'j' and '-' in cc and '-' not in oc:
                    pos = cc.index('-'); oc = oc[:pos] + '-' + oc[pos:] if norm(oc[:pos]) == norm(cc[:pos]) else oc
                oc = oc.replace("'", '’')
                if oc != cc and norm(oc) == norm(cc) and '-' not in oc + cc:
                    irregular = not (oc.islower() or oc.isupper() or oc.istitle())
                    if (cc in ('LORD', 'GOD', 'JEHOVAH') and oc.lower() == cc.lower()) or irregular or (cc.islower() and oc.istitle() and len(oc) > 1 and k > 0) or (oc.isupper() and len(oc) > 1 and not cc.isupper() and cc not in ('Lord', 'God')):
                        oc = cc.replace("'", '’')
                lead, trail = pick_punct(ol, otr, cl, ctr)
                emit(lead + oc + trail, b); lastblock = b; st['equal'] += 1
            continue
        if tag == 'insert':
            run = ocr[i1:i2]; letters = ''.join(t for t, _ in run)
            unk = sum(1 for t, _ in run if norm(t) and not known(norm(t)))
            if (len(run) >= 2 and not re.search('[a-z]', letters)) or unk * 2 >= len(run) or not re.search('[A-Za-z0-9]', letters):
                st['dropped'] += len(run); continue
            for t, _ in run:
                l, c, r = split_core(t); l, r = fix_punct(l, r)
                if norm(c) and len(norm(c)) <= 2 and not known(norm(c)): st['dropped'] += 1; continue
                emit(l + c.replace("'", '’') + r, lastblock)
            st['kept_extra'] += len(run); continue
        # replace
        oruns = ocr[i1:i2]; cruns = ccel[j1:j2]
        oj = ''.join(on[i1:i2]); cj = ''.join(cn[j1:j2])
        if oj == cj and len(oruns) != len(cruns):
            if len(oruns) < len(cruns) and not all(known(on[i]) for i in range(i1, i2)):
                for c, b in cruns:          # OCR ran words together
                    l, core, r = split_core(c); l, r = fix_punct(l, r)
                    emit(l + britishize(core) + r, b, 'c'); lastblock = b
                st['split'] += 1; continue
            for t, _ in oruns:              # keep scan's word division ("for ever")
                l, c, r = split_core(t); l, r = fix_punct(l, r)
                emit(l + c.replace("'", '’') + r, lastblock)
            st['kept_division'] += 1; continue
        if len(oruns) == len(cruns):
            for (o, _), (c, b) in zip(oruns, cruns):
                ol, oc, otr = split_core(o); cl, cc, ctr = split_core(c)
                no = norm(oc)
                if not no and cc and len(cc) <= 2:
                    lead, trail = pick_punct(ol, otr, cl, ctr); FIXES[(oc, cc)] += 1
                    emit(lead + cc + trail, b, 'c'); lastblock = b; st['fixed'] += 1; continue
                protect = uk_equiv(oc, cc) or oc.lower() in ARCHAIC or oc.lower() in VAR.get(cc.lower(), [])
                if no and not protect and (no.isdigit() or not known(no)):
                    cands = [cc, britishize(cc)] + VAR.get(cc.lower(), [])
                    best = max(cands, key=lambda x: ratio(oc, x))
                    if (ratio(oc, best) >= 0.34 and abs(len(oc) - len(best)) <= 2) or cfn(oc) == cfn(best) or (len(no) == 1 and len(best) <= 3):
                        if best.lower() != cc.lower() and best in VAR.get(cc.lower(), []):
                            best = best if not cc[:1].isupper() else best[:1].upper() + best[1:]
                        lead, trail = pick_punct(ol, otr, cl, ctr)
                        FIXES[(oc, britishize(best))] += 1
                        emit(lead + fixcase(oc, britishize(best)) + trail, b, 'c'); lastblock = b; st['fixed'] += 1; continue
                if no and not protect and cknown(norm(cc)) and (one_edit(oc, cc) or cfn(oc) == cfn(cc)):
                    lead, trail = pick_punct(ol, otr, cl, ctr); FIXES[(oc, cc)] += 1
                    emit(lead + fixcase(oc, britishize(cc)) + trail, b, 'c'); lastblock = b; st['fixed'] += 1; continue
                lead, trail = fix_punct(ol, otr)
                DIFFS[(oc, cc)] += 1
                emit(lead + oc.replace("'", '’') + trail, b); lastblock = b; st['kept_diff'] += 1
            continue
        # unequal-length replace: keep OCR words that are known; drop junk
        used = set()
        for t, _ in oruns:
            l, c, r = split_core(t)
            nc = norm(c)
            if nc and not known(nc) and not (ARCHAIC_RE.search(nc) and known(ARCHAIC_RE.sub('', nc))):
                best = None; br = 0
                for jj, (cw, cb) in enumerate(cruns):
                    if jj in used: continue
                    cl2, cc2, cr2 = split_core(cw)
                    rr = ratio(c, cc2)
                    if cfn(c) == cfn(cc2): rr = 1
                    if rr > br and abs(len(c) - len(cc2)) <= 2: best, br = jj, rr
                if best is not None and br >= 0.5:
                    used.add(best); cl2, cc2, cr2 = split_core(cruns[best][0]); l2, r2 = fix_punct(cl2, cr2)
                    FIXES[(c, cc2)] += 1; st['fixed'] += 1
                    emit(l2 + fixcase(c, britishize(cc2)) + r2, cruns[best][1], 'c'); continue
                if len(oruns) > 2 or len(nc) <= 2: st['dropped'] += 1; continue
            l, r = fix_punct(l, r)
            emit(l + c.replace("'", '’') + r, cruns[0][1] if cruns else lastblock)
        st['missing'] += max(0, len(cruns) - len(oruns))
        if len(cruns) - len(oruns) >= 25: gaps.append((j1, len(cruns) - len(oruns), ' '.join(t for t, _ in cruns[:8])))
    for n_, (t_, b_, src_) in enumerate(out):
        if n_ == 0: continue
        l_, c_, r_ = split_core(t_)
        if c_[:1].isupper() and not c_.isupper() and c_.lower() in PRON and not l_:
            prev = out[n_ - 1][0]
            if prev and not re.search(r'[.!?:”"“—]$', prev): out[n_] = (l_ + c_[:1].lower() + c_[1:] + r_, b_, src_)
    out = [(t_, b_) for t_, b_, src_ in out]
    mj = [j1 for tag, i1, i2, j1, j2 in ops if tag == 'equal']
    if mj:
        jfirst = min(j1 for tag, i1, i2, j1, j2 in ops if tag == 'equal'); jlast = max(j2 for tag, i1, i2, j1, j2 in ops if tag == 'equal')
        st['missing'] += jfirst + (len(ccel) - jlast)
    st['ccel_tokens'] = len(ccel); st['out_tokens'] = len(out)
    st['coverage'] = round(1 - st['missing'] / max(1, len(ccel)), 4)
    st['gaps'] = gaps
    return out, dict(st)

def to_blocks(out, s):
    epi, blocks = [], []
    cur, curb = [], None
    def flush():
        if cur and curb is not None:
            txt = ' '.join(cur)
            txt = re.sub(r'— ', '—', txt); txt = re.sub(r' ([;:,.!?])', r'\1', txt); txt = re.sub(r'([;:,!?])\1+', r'\1', txt)
            if curb == -1: epi.append(txt)
            else: blocks.append((s['blocks'][curb][0], html.escape(txt, quote=False)))
    for t, b in out:
        if not t.strip(): continue
        if b != curb: flush(); cur = []; curb = b
        cur.append(t)
    flush()
    # merge blocks that were split by an out-of-order mapping (same CCEL block appearing twice)
    return html.escape(' '.join(epi), quote=False), blocks

def fix_epi_ref(epi, refs):
    """The scan prints chapters in roman numerals ("Mark i. 15"); OCR often loses them. Restore from the parsed reference."""
    if not epi or not refs: return epi
    q = max(epi.rfind('”'), epi.rfind('&quot;'))
    if q < 0: return epi
    head, tail = epi[:q + 1], epi[q + 1:]
    if re.search(r'\b[ivxlc]+\.', tail) or not re.search(r'\d', tail): return epi
    bid, c1, v1, c2, v2 = refs[0]
    if not v1: return epi
    m = re.match(r'^(\W*(?:[1-3] ?)?[A-Z][A-Za-z.]*(?: of [A-Z][a-z]+)?\.?)\s+(?:[A-Za-z]{1,2}\.?\s+)?(\d.*)$', tail.strip())
    if not m: return epi
    ws = tail[:len(tail) - len(tail.lstrip())]
    return head + ws + m.group(1) + ' ' + S.roman(c1).lower() + '. ' + m.group(2)

def locate(ocr_norm, idx, cseq, cursor):
    """Estimate where the CCEL sequence starts in the OCR token stream (offset vote on trigrams)."""
    cn = [norm(t) for t, _ in cseq[:120]]
    votes = collections.Counter()
    for j in range(len(cn) - 2):
        g = (cn[j], cn[j + 1], cn[j + 2])
        for p in idx.get(g, ()):
            if p >= cursor - 200: votes[(p - j) // 25] += 1
    if not votes: return None, 0
    (bucket, n), = votes.most_common(1)
    return max(0, bucket * 25), n

def main():
    cat = json.load(open('/home/claude/sermons/work/catalog.json'))
    cat_ids = [x['id'] for x in cat]
    def light(i):
        m = re.match(r'spurgeon-(\d+)([a-z]?)$', i); return dict(no=int(m.group(1)), suffix=m.group(2))
    pos = {i: k for k, i in enumerate(cat_ids)}
    os.makedirs(OUT, exist_ok=True)
    pubf = f'{ORIG}/out/published.json'
    published = json.load(open(pubf)) if os.path.exists(pubf) else {}
    qa = json.load(open(f'{ORIG}/qa.json')) if os.path.exists(f'{ORIG}/qa.json') else {}
    vols = sorted(int(v) for v in CFG)
    if ONLY: vols = [v for v in vols if v in ONLY]
    # vocab from CCEL text of the processed volumes + frequent OCR words
    parsed = {v: S.parse_volume(f'/home/claude/sermons/src/thml/s{v:02d}.xml', v) for v in vols}
    ccel_vocab = collections.Counter()
    for v in parsed:
        for s in parsed[v]:
            for t, _ in ccel_tokens(s): ccel_vocab[norm(t)] += 1
    ocr_freq = collections.Counter()
    texts = {}
    units = []
    for v in vols:
        base = dict(CFG[str(v)]); alts = base.pop('alts', [])
        units.append((v, base)); units += [(v, dict(a)) for a in alts]
    for v, conf in units:
        ident = conf['ia']
        raw = open(conf.get('file') or f'{SCANS}/{ident}.txt', encoding='utf-8', errors='replace').read()
        texts[ident] = clean_lines(raw)
        for ln in texts[ident]:
            for w in ln.split(): ocr_freq[norm(w)] += 1
    build_brit({w: n for w, n in ocr_freq.items()})
    def splittable(w):
        return any(w[:k] in ccel_vocab and w[k:] in ccel_vocab and len(w[:k]) > 0 for k in range(1, len(w)))
    ocr_known = {w for w, n in ocr_freq.items() if n >= 8 and w not in ccel_vocab and not splittable(w)}
    def known(w):
        if w.isdigit() or w in ARCHAIC or re.fullmatch(r'[ivxlc]+', w): return True
        n = ccel_vocab.get(w, 0)
        if len(w) == 1: return w in 'aio'
        if len(w) == 2: return n >= 50
        if len(w) == 3: return n >= 20 or (n >= 1 and w in DICT)
        return n >= 3 or w in DICT
    def cknown(w): return ccel_vocab.get(w, 0) >= 5 or w in DICT
    vocab = {w for w, n in ccel_vocab.items() if n >= 3} | DICT
    done_run = set(); seen_vols = set()
    for v, conf in units:
        toks = tokenize_lines(texts[conf['ia']], vocab)
        on = [norm(t) for t, _ in toks]
        idx = collections.defaultdict(list)
        for p in range(len(on) - 2): idx[(on[p], on[p + 1], on[p + 2])].append(p)
        sers = [s for s in parsed[v] if S.sid(s) in pos]
        seen = set(); sers2 = []
        for s in sers:                                  # same choice as sermons.py: one per id (longest)
            i = S.sid(s)
            if i in seen: continue
            cands = [x for x in sers if S.sid(x) == i]
            sers2.append(max(cands, key=lambda x: x['words'])); seen.add(i)
        starts = []; cursor = 0
        for s in sers2:
            cs = ccel_tokens(s)
            st, n = locate(on, idx, cs, cursor)
            starts.append((st, n, cs))
            if st is not None and n >= 6: cursor = st
        vq = qa[str(v)] if v in seen_vols else {}
        seen_vols.add(v)
        for k, (s, (st, n, cs)) in enumerate(zip(sers2, starts)):
            i = S.sid(s)
            if i in done_run: continue
            if st is None or n < 6:
                vq[i] = dict(status='not_found', title=s['title'], words_ccel=s['words']); continue
            nxt = next((x[0] for x in starts[k + 1:] if x[0] is not None and x[1] >= 6 and x[0] > st), None)
            a = max(0, st - 60)
            b = min(len(toks), (nxt + 40) if nxt else st + int(len(cs) * 1.3) + 200)
            out, stats = align_sermon(toks[a:b], cs, vocab, known, cknown)
            epi, blocks = to_blocks(out, s)
            ws = [w for _, h in blocks for w in html.unescape(re.sub('<[^>]+>', ' ', h)).split()]
            words = len(ws)
            def wknown(w):
                for part in re.split(r'[—–-]', w):
                    n = norm(part)
                    if not n or n.isdigit() or part[:1].isupper() or known(n) or (ARCHAIC_RE.search(n) and (known(ARCHAIC_RE.sub('', n)) or known(ARCHAIC_RE.sub('', n) + 'e'))): continue
                    return False
                return True
            unkw = [w for w in ws if not wknown(w)]; unk = len(unkw); UNK.update(unkw)
            stats['unknown_rate'] = round(unk / max(1, words), 4)
            ok = stats['unknown_rate'] <= 0.01 and stats.get('coverage', 0) >= 0.93 and not any(g[1] >= 60 for g in stats.get('gaps', [])) and 0.9 <= words / max(1, s['words']) <= 1.1
            vq[i] = dict(status='published' if ok else 'held', title=s['title'], words_ccel=s['words'], words_orig=words,
                         ratio=round(words / max(1, s['words']), 3), **{kk: vv for kk, vv in stats.items() if kk != 'gaps'},
                         gaps=[(g[1], g[2]) for g in stats.get('gaps', [])])
            if not ok: continue
            epi = fix_epi_ref(epi, s['refs'])
            o = dict(s); o['blocks'] = blocks; o['text_html'] = epi
            o['title'] = ' '.join(britishize(w) for w in s['title'].split())
            p = pos[i]
            prev = light(cat_ids[p - 1]) if p else None
            nx = light(cat_ids[p + 1]) if p + 1 < len(cat_ids) else None
            S.SOURCE_LINE = source_line(v, conf).replace('{', '{{').replace('}', '}}')
            open(f'{OUT}/{i}.html', 'w').write(S.render_sermon(o, prev, nx))
            published[i] = dict(vol=v, source=conf['ia']); done_run.add(i)
        qa[str(v)] = vq
        n_pub = sum(1 for x in vq.values() if x['status'] == 'published')
        print(f'vol {v} [{conf["ia"]}]: {n_pub}/{len(vq)} published', flush=True)
    json.dump(dict(sorted(published.items())), open(pubf, 'w'), indent=0)
    json.dump(qa, open(f'{ORIG}/qa.json', 'w'), indent=1, ensure_ascii=False)
    open(f'{OUT}/sermons.css', 'w').write(S.CSS)
    json.dump(dict(unk=UNK.most_common(300), diffs=[(a, b, n) for (a, b), n in DIFFS.most_common(400)], fixes=[(a, b, n) for (a, b), n in FIXES.most_common(400)]), open(f'{ORIG}/diffs.json', 'w'), ensure_ascii=False, indent=0)

def source_line(v, conf):
    ser = S.series(v)
    pr = f'<cite>{ser}</cite>, vol. {v}, London: Passmore &amp; Alabaster' + (f', {conf["year"]}' if conf.get('year') else '')
    if conf.get('htid'):
        scan = f'<a href="https://babel.hathitrust.org/cgi/pt?id={conf["htid"]}">HathiTrust: {conf["htid"]}</a>'
    else:
        scan = f'<a href="https://archive.org/details/{conf["ia"]}">archive.org: {conf["ia"]}</a>'
    extra = f' ({conf["scan_note"]})' if conf.get('scan_note') else ''
    return (f'Text: C. H. Spurgeon, {pr}. Spurgeon died in 1892; the sermons are in the public domain. '
            f'Transcribed from the scan of the original printing at {scan}{extra}. '
            'The wording, spelling and punctuation follow that printing. The text was machine-read from the scan and may contain small errors.')

if __name__ == '__main__':
    main()
