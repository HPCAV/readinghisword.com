"""Build the Uzbek Bible glossary (written for this site, CC0) into the format of the other dictionaries (data/dict/d-uz/).
Sources: translation-records/glossary-uz/*.txt ("=== id | headword | other words", then paragraphs; {Gen 3:15} = reference, [[headword|text]] = link).
Run: python3 -u scripts/uz_glossary.py <folder with *.txt> <kit folder: lib.py, books.json, heads.tsv, uzlv/> <out dir> <meta.json>
Words in the Bible text are linked where the article cites the verse; names and special terms wherever they stand."""
import sys, re, os, json, glob, collections
SRC, KIT, OUT, META = sys.argv[1:5]
sys.path.insert(0, KIT)
from lib import B, BK, HEAD, vs, parse, load, last
LANG = 'uz'; DID = 'd-uz'
meta = json.load(open(META)); meta = meta.get('books', meta) if isinstance(meta, dict) else meta
SLUG = {b['id']: b['slug'] for b in meta}; ORDER = {b['id']: i for i, b in enumerate(meta)}
CREDIT = '<a href="https://readinghisword.com/uz/">Uning Soʻzini oʻqish</a> · CC0'
AB = ["a", "b", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "x", "y", "z", "oʻ", "gʻ", "sh", "ch"]
def key(h):
    t = h.lower().replace('ʼ', ''); o = []; i = 0
    while i < len(t):
        n = 2 if t[i:i + 2] in AB else 1; c = t[i:i + n]; i += n
        o.append(AB.index(c) + 1 if c in AB else 0)
    return o
E = [e for f in sorted(glob.glob(SRC + '/*.txt')) for e in load(f)]
assert len({e['id'] for e in E}) == len(E), 'an id twice'
for e in E: e['s'] = HEAD[e['id']][0]
E.sort(key=lambda e: key(e['h']))
NUM = {}
for i, e in enumerate(E, 1): e['n'] = i; NUM[e['h'].lower()] = i
for n, (s, h, _) in HEAD.items():       # a headword changed by the writer still answers to its old spelling
    for e in E:
        if e['id'] == n: NUM.setdefault(h.lower(), e['n'])
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
def refs_html(m, rs):
    out = []; b0 = None
    for r in parse(m[1]):
        b, c1, v1, c2, v2, q = r; rs.append(r)
        lab = (BK[b] + ' ' if b != b0 else '') + q.replace('-', '-'); b0 = b
        d = f'{b}.{c1}' + (f'.{v1}' if v1 else '') + ('' if (c1, v1) == (c2, v2) else f'-{b}.{c2}' + (f'.{v2}' if v2 else ''))
        out.append(f'<a class="ref" data-r="{d}" href="#/{SLUG[b]}/{c1}/{v1 or 1}">{lab}</a>')
    return '(' + '; '.join(out) + ')'
def fmt(e):
    rs = []; ps = []
    for p in re.split(r'\n\s*\n', e['t']):
        p = esc(re.sub(r'\s+', ' ', p.strip()))
        p = re.sub(r'\{([^}]*)\}', lambda m: refs_html(m, rs), p)
        p = re.sub(r'\)\s*\((?=<a class="ref")', '; ', p)
        def link(m):
            h, _, t = m[1].partition('|'); n = NUM.get(h.lower())
            if not n: print('  no article for link', h, 'in', e['h'])
            return f'<a href="#" class="dict" data-d="{n}" data-src="{DID}">{t or h}</a>' if n and n != e['n'] else (t or h)
        ps.append('<p>' + re.sub(r'\[\[([^\]]*)\]\]', link, p) + '</p>')
    e['refs'] = rs
    also = f'<p><i>{esc(", ".join(e["also"]))}</i></p>' if e['also'] else ''
    return f'<div lang="{LANG}" dir="auto">{also}{"".join(ps)}<p class="lic">{CREDIT}</p></div>'
base = f'{OUT}/data/dict/{DID}'; os.makedirs(base + '/links', exist_ok=True)
files = collections.defaultdict(dict)
for e in E: files[e['n'] // 100][str(e['n'])] = {'h': e['h'], 'html': fmt(e)}
dump = lambda o, f: json.dump(o, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for n, d in files.items(): dump(d, f'{base}/{n}.json')
dump([[e['n'], e['h']] for e in E], base + '/index.json')

# ---------- words in the Bible text ----------
L_ = 'a-zA-ZʻʼʻÀ-ž'
END = r'(?:lar)?(?:im|ing|i|si|m|ng|miz|ngiz|imiz|ingiz)?(?:ning|ni|ga|ka|qa|da|dan|dagi|dagilar|gacha|cha|niki|dek|day)?(?:gina|mi|dir|edi|ku|u|yu|man|san|miz|siz|lar)?'
ENDN = r'(?:liklar)?(?:ning|ni|ga|ka|qa|da|dan|dagi|dagilar|gacha|cha|niki|dek)?(?:gina|mi|dir|edi|ku|u|yu|man|san|miz|siz)?'     # names: no plural or possessive
def rx(s, name):
    p = re.escape(s)
    if len(s) > 2 and s[-1] == 'k': p = re.escape(s[:-1]) + '[kg]'
    if len(s) > 2 and s[-1] == 'q': p = re.escape(s[:-1]) + '(?:q|gʻ)'
    return re.compile(rf'(?<![{L_}])({p}{ENDN if name else END})(?![{L_}])', 0 if name else re.I)
NTB = {b for b in BK if ORDER[b] >= ORDER['Mat']}
ONLY = {'Eli': {'1Sa', '1Ki'}, 'Mixo': {'Mic', 'Jer'}, 'Amos': {'Amo'}, 'Levi': {'Gen', 'Exo'}, 'Ovadiyo': {'Oba'}, 'Naxum': {'Nam'}, 'Natan': {'2Sa', '1Ki', 'Psa', '1Ch', '2Ch'}, 'Yoʻel': {'Jol', 'Act'}, 'Malaki': {'Mal'}, 'Yoshua': set(BK) - {'Luk'}, 'Yehu': {'1Ki', '2Ki', '2Ch', 'Hos'}, 'Markus': NTB, 'Tamar': {'Gen', 'Rut', '2Sa', '1Ch', 'Mat'}, 'Yoash': {'2Ki', '2Ch'}, 'Xanoʻx': {'Gen', 'Luk', 'Heb', 'Jud'}}
AMB = {'Maryam', 'Shimoʻn', 'Anna', 'Yahyo', 'Zakariyo', 'Xananiyo', 'Yusuf', 'Filip Kesariyasi'}      # shared by several people: only where cited
ONLY['Arava'] = {'Deu', 'Jos', '1Sa', '2Sa', '2Ki', 'Ezk', 'Zec'}; ONLY['Odam'] = {'Gen', '1Ch', 'Luk', 'Rom', '1Co', '1Ti', 'Jud'}
def surf(e):
    h = re.sub(r'\s*\(.*?\)', '', e['h'])
    ps = [x.strip() for x in re.split(r',| va ', h)] if e['s'] in 'DEF' else [h]
    return [p for p in ps if len(p) > 1]
text = [(b, int(c), int(v), vs(b, c, v)) for b in BK for c in B[b] if c.isdigit() for v in B[b][c] if v.isdigit()]
WORDS = collections.defaultdict(set)        # every word of the Bible, with its verses
for i, (_, _, _, t) in enumerate(text):
    for w in re.findall(rf'[{L_}]+', t): WORDS[w].add(i)
BUCK = collections.defaultdict(list)
for w in WORDS: BUCK[w[:2].lower()].append(w)
rows = collections.defaultdict(dict); common = []
for e in E:
    cited = set()
    for b, c1, v1, c2, v2, _ in e['refs']:
        if v1 and c1 == c2 and v2 - v1 <= 30: cited |= {(b, c1, v) for v in range(v1, v2 + 1)}
        elif v1: cited.add((b, c1, v1))
    if e['s'] in 'KH':
        if e['s'] == 'K':
            b = [k for k, v in BK.items() if e['h'].startswith(v + ' (')]
            if b: rows[(b[0], 1, 1)].setdefault(('', e['n']), 0)
        continue
    name = e['s'] in 'DEF'; paren = '(' in e['h']
    nh_ = len(surf(e)); R = [rx(s, name) for s in surf(e)] + [rx(s, name) for s in e['also'] if len(s) > 3]
    multi = len(surf(e)) > 1; got = {}; main = None      # other words: only in verses the article cites
    for q, (r, s) in enumerate(zip(R, surf(e) + [s for s in e['also'] if len(s) > 3])):
        if q == nh_: main = set(got)
        if q < nh_ and multi and s in AMB: amb = True
        else: amb = False
        ws = re.findall(rf'[{L_}]+', s)
        if len(ws) == 1 and ws[0] == s:
            for w in BUCK[s[:2].lower()]:
                if r.fullmatch(w):
                    for i in WORDS[w]:
                        if not amb or text[i][:3] in cited: got.setdefault(text[i][:3], set()).add(w)
        elif ws:
            cand = set().union(*[WORDS[w] for w in BUCK[ws[0][:2].lower()] if w.lower().startswith(ws[0].lower()[:-1])] or [set()])
            for i in cand:
                for m in r.finditer(text[i][3]): got.setdefault(text[i][:3], set()).add(m[1])
    main = set(got) if main is None else main; keep = main | (set(got) & cited)
    if paren or (not name and len(e['h']) <= 3) or len(main) > (400 if name else 150): keep &= cited; common.append(f"{e['h']} {len(main)}")
    elif e['s'] == 'D': keep = {k for k in keep if k[0] not in NTB or k in cited or len(got) < 60}
    elif e['s'] == 'E' and e['id'] < 445: keep = {k for k in keep if k[0] in NTB or k in cited}
    o = ONLY.get(e['h'])
    if o: keep = {k for k in keep if k[0] in o or k in cited}
    for k in keep:
        for w in got[k]: rows[k][(w, e['n'])] = 1
    for k in cited - keep: rows[k].setdefault(('', e['n']), len(cited))
HEADW = {}
for e in E:
    for s in surf(e): HEADW[e['n']] = max(len(s), HEADW.get(e['n'], 0))
for k, d in rows.items():        # Balomga: Balom, not Balo
    by = collections.defaultdict(list)
    for w, n in d:
        if w: by[w].append(n)
    for w, ns in by.items():
        if len(ns) > 1 and ' ' not in w:
            fit = {n: max([len(s) for s in surf(E[n - 1]) if w.lower().startswith(s.lower()[:-1])] or [0]) for n in ns}; m = max(fit.values())
            for n in ns:
                if 0 < fit[n] < m: d.pop((w, n), None)
nl = nv = 0; TT = {e['n']: e['h'] for e in E}; per = collections.defaultdict(lambda: collections.defaultdict(dict))
for (b, c, v), d in rows.items():
    hit = [[w, n, TT[n]] for (w, n) in sorted((k for k in d if k[0]), key=lambda k: -len(k[0]))]
    nh = {x[1] for x in hit}; rest = sorted((d[k], k[1]) for k in d if not k[0] and k[1] not in nh)
    r = hit + [['', n, TT[n]] for _, n in rest[:max(0, 8 - len(nh))]]
    if r: per[b][str(c)][str(v)] = r; nl += len(hit); nv += 1
for b in BK: dump(per[b], f'{base}/links/{SLUG[b]}.json')
print(f'{DID}: {len(E)} articles; {nl} linked words in {nv} verses; words = {sum(len(re.sub("<[^>]+>", " ", x["html"]).split()) for f in files.values() for x in f.values())}')
if len(sys.argv) > 5:
    F = collections.defaultdict(collections.Counter)
    for d in rows.values():
        for w, n in d:
            if w: F[n][w] += 1
    open(sys.argv[5], 'w').write('\n'.join(f"{TT[n]}: " + ' '.join(f'{w}{c}' for w, c in F[n].most_common()) for n in sorted(F)))
print('linked only where cited:', ', '.join(common))
