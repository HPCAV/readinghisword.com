"""Septuagint renderings: which Greek word the LXX used for each Hebrew word.

Sources: Open Scriptures LXX lemmas (CC BY 4.0; lemmas only, no CCAT text) and
the Hebrew (STEPBible TAHOT) already in demo/data. Verses are paired by content
(LXX numbering differs in Psalms, Jeremiah, Kings, etc.), then words are aligned
with IBM Model 1 in both directions and only mutual best links are counted.
Apocryphal books and additions are left out (they have no Hebrew verse to pair with).

Output: out/lxx.json  {"H1234": [[lemma, strongG or "", count, [refs...]], ...], ...}
Usage: python3 scripts/lxx_align.py
"""
import json, os, re, collections, math

ROOT = '/home/claude/rhw'
DATA = ROOT + '/demo/data'
LEM = '/home/claude/lxx/GreekResources/LxxLemmas'
GWL = '/home/claude/lxx/GreekResources/GreekWordList.js'

meta = json.load(open(DATA + '/meta.json'))
ot = [b for b in meta['books'] if b['t'] == 'ot']
LXXFILES = ['Gen', 'Exod', 'Lev', 'Num', 'Deut', 'JoshB', 'JudgB', 'Ruth', '1Sam', '2Sam', '1Kgs', '2Kgs',
            '1Chr', '2Chr', '2Esd', '2Esd', 'Esth', 'Job', 'Ps', 'Prov', 'Eccl', 'Song', 'Isa', 'Jer', 'Lam',
            'Ezek', 'DanTh', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal']
assert len(ot) == 39

# Greek word list: key -> (lemma, strong)
src = open(GWL, encoding='utf-8-sig').read()
src = src[src.index('{'): src.rindex('}') + 1]
gwl = json.loads(src)
def strong_of(key):
    e = gwl.get(key)
    seen = 0
    while e and not e.get('strong') and e.get('v') and seen < 3:
        e = gwl.get(e['v']); seen += 1
    return ('G%04d' % int(e['strong'])) if e and e.get('strong', '').isdigit() else ''

GSKIP = {'ο', 'και', 'δε', 'γαρ', 'μεν', 'τε', 'αυτος', 'ουτος', 'εγω', 'συ', 'ος', 'ειμι'}
HSKIP = {'H0853'}

# Hebrew verses, grouped by LXX file (Ezra + Nehemiah share 2Esd)
heb = collections.defaultdict(dict)   # group -> {ref: [strongs]}
for b, lf in zip(ot, LXXFILES):
    for c in range(1, b['chapters'] + 1):
        d = json.load(open(f"{DATA}/{b['slug']}/{c}.json"))
        for v in d['verses']:
            ws = [w['s'] for w in v.get('words', []) if w.get('s', '').startswith('H') and w['s'] not in HSKIP
                  and int(re.sub(r'\D', '', w['s']) or 0) < 9000]
            if ws: heb[lf][f"{b['id']}.{c}.{v['v']}"] = ws

# LXX verses
gk = collections.defaultdict(dict)    # group -> {lxxref: [keys]}
for lf in sorted(set(LXXFILES)):
    d = json.load(open(f'{LEM}/{lf}.js', encoding='utf-8'))
    for ref, ws in d.items():
        ks = [w['key'] for w in ws if w['key'] not in GSKIP]
        if ks: gk[lf][ref] = ks
lemma_of = {}
for lf in gk:
    for ws in json.load(open(f'{LEM}/{lf}.js', encoding='utf-8')).values():
        for w in ws: lemma_of.setdefault(w['key'], w['lemma'])

def cv(ref):  # 'Gen.1.1' / 'Gen.1.1a' -> (1, 1)
    p = ref.split('.')
    try: return int(p[1]), int(re.sub(r'\D', '', p[2]) or 0)
    except Exception: return None

def ibm1(pairs, iters=6):
    """pairs: list of (src tokens, tgt tokens); returns t[tgt][src] = p(tgt|src) with NULL."""
    t = collections.defaultdict(lambda: collections.defaultdict(lambda: 1e-3))
    for it in range(iters):
        cnt = collections.defaultdict(lambda: collections.defaultdict(float)); tot = collections.defaultdict(float)
        for s, g in pairs:
            ss = s + ['∅']
            for w in g:
                z = sum(t[w][x] for x in ss)
                for x in ss:
                    c = t[w][x] / z; cnt[w][x] += c; tot[x] += c
        t = collections.defaultdict(lambda: collections.defaultdict(lambda: 1e-6))
        for w, row in cnt.items():
            for x, c in row.items(): t[w][x] = c / tot[x]
    return t

# Pass 1: same-reference pairs
def same_ref_pairs():
    out = []
    for b, lf in zip(ot, LXXFILES):
        for ref, ws in heb[lf].items():
            if not ref.startswith(b['id'] + '.'): continue
            _, c, v = ref.split('.')
            lref = f'{lf}.{c}.{v}'
            if lref in gk[lf]: out.append((ws, gk[lf][lref], ref, lref))
    return out
p1 = same_ref_pairs()
print('pass1 pairs', len(p1))
t = ibm1([(h, g) for h, g, _, _ in p1], iters=5)

# Pass 2: pair each LXX verse with its best Hebrew verse in the same group (content score)
def best_h(g, hw):
    tops = {}
    for w in set(g):
        row = t.get(w)
        if not row: continue
        for x, p in row.items():
            if x != '∅' and p > 0.02: tops.setdefault(x, []).append(p)
    return tops
pairs = []; dropped = 0
for lf in sorted(set(LXXFILES)):
    H = heb[lf]
    inv = collections.defaultdict(set)
    for ref, ws in H.items():
        for x in set(ws): inv[x].add(ref)
    for lref, g in gk[lf].items():
        cand = collections.Counter()
        gs = set(g)
        for w in gs:
            row = t.get(w)
            if not row: continue
            for x, p in sorted(row.items(), key=lambda kv: -kv[1])[:4]:
                if x == '∅' or p < 0.05: continue
                for r in inv.get(x, ()): cand[r] += p
        if not cand: dropped += 1; continue
        # score = mean over greek tokens of max p, normalised by length mismatch
        lcv = cv(lref)
        best, bs = None, 0
        for r, _ in cand.most_common(40):
            hw = set(H[r])
            sc = sum(max((t[w][x] for x in hw), default=0) for w in g) / len(g)
            sc *= min(len(g), len(H[r])) / max(len(g), len(H[r])) ** 0.5 / max(len(g), len(H[r])) ** 0.5
            if lcv and r.split('.', 1)[1] == f'{lcv[0]}.{lcv[1]}': sc *= 1.3
            if sc > bs: best, bs = r, sc
        if best and bs > 0.08: pairs.append((H[best], g, best, lref))
        else: dropped += 1
order = {b['id']: i for i, b in enumerate(ot)}
pairs.sort(key=lambda q: (order[q[2].split('.')[0]], int(q[2].split('.')[1]), int(q[2].split('.')[2])))
print('pass2 pairs', len(pairs), 'dropped', dropped)

# Pass 3: both directions, keep mutual best links
tg = ibm1([(h, g) for h, g, _, _ in pairs], iters=6)   # p(g|h)
th = ibm1([(g, h) for h, g, _, _ in pairs], iters=6)   # p(h|g)
links = collections.defaultdict(collections.Counter); refs = collections.defaultdict(lambda: collections.defaultdict(list))
for h, g, href, lref in pairs:
    hs, gs = set(h), set(g)
    bg = {w: max(hs | {'∅'}, key=lambda x: tg[w][x]) for w in gs}
    bh = {x: max(gs | {'∅'}, key=lambda w: th[x][w]) for x in hs}
    for w, x in bg.items():
        if x != '∅' and bh.get(x) == w:
            links[x][w] += 1
            if len(refs[x][w]) < 3 and href not in refs[x][w]: refs[x][w].append(href)

out = {}
for x, ctr in links.items():
    tot = sum(ctr.values())
    PRON = {'ημας', 'ημιν', 'υμιν', 'υμας', 'ημων', 'ημεις', 'υμεις', 'υμων', 'σου', 'μου', 'εμος', 'σος', 'ημετερος', 'υμετερος', 'εαυτου', 'σεαυτου', 'εμαυτου'}
    rows = [[lemma_of.get(w, w), strong_of(w), n, refs[x][w]] for i, (w, n) in enumerate(ctr.most_common(8))
            if (n >= 2 or n / tot >= 0.5) and not (i and w in PRON)]
    if rows: out[x] = rows
os.makedirs(ROOT + '/out', exist_ok=True)
json.dump(out, open(ROOT + '/out/lxx.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('hebrew words with renderings', len(out))
for s in ['H0430', 'H2617', 'H1285', 'H7307', 'H3068', 'H5315', 'H6662', 'H7965', 'H0571']:
    print(s, out.get(s, [])[:4])
