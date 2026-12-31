"""Word-study entries for the Strong's numbers that no word in our tagged texts carries (Dec 31, 2026; Dick found a dead link
in Genesis 45:8: "hither", H2008, points to H2004). STEPBible files such words under another number, so build.py, which starts
from the words of the text, made no entry, and links in other entries led nowhere.
usage: python3 scripts/strongs_missing.py <dir with the live data/words/*.json> <out dir>   (writes only the changed files)"""
import sys, re, json, glob, os, collections
SRCPY = open(os.path.join(os.path.dirname(__file__), 'build.py'), encoding='utf8').read()
IN, OUTDIR = sys.argv[1:3]
def cut(a, b): return SRCPY[SRCPY.index(a):SRCPY.index(b)]
exec(SRCPY[:SRCPY.index('def disp(')])
exec(cut('def load_step_lex', "john_s = set("))
exec(cut("HLEX = SRC", "# page scans for letters not yet transcribed"))
D = {}
for f in glob.glob(IN + '/[HG][0-9][0-9].json'): D[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf8'))
have = {s for d in D.values() for s in d}
def main_no(e):   # STEP: "H2004 = a form of | H1931": where the word's occurrences are filed
    m = re.match(r'([HG])(\d+)', e[2] if len(e) > 2 else '')
    n = f'{m[1]}{int(m[2]):04d}' if m else None
    return n if n in have or n in (h_strongs if n and n[0] == 'H' else strongs) else None
new = collections.defaultdict(dict); skipped = []
for p, last, T in (('H', 8674, TBESH), ('G', 5624, TBESG)):
    for i in range(1, last + 1):
        s = f'{p}{i:04d}'
        if s in have: continue
        st = (h_strongs if p == 'H' else strongs).get(s, '')
        if not re.sub('<[^>]+>', '', st).strip(): skipped.append(s); continue
        es = T.get(s, []); tb = pick(es, s) if es else None
        lex, fam = {}, []
        if tb:
            see = main_no(tb)
            tag = '<b lang="he" class="hebrew">' if p == 'H' else '<b>'
            ref = f' → <a class="sref" data-s="{see}">{see}</a>' if see and see != s else ''
            lex['tbesh' if p == 'H' else 'tbesg'] = f'<p>{tag}{tb[3]}</b> <i>{tb[4]}</i> ({tb[5]}) — {html.escape(tb[6])}{ref}</p>' + clean_step_html(tb[7])
            if see and see != s: fam.append(see)
        lex['strongs'] = st
        if p == 'H':
            b = bdb_html(s); g = gesenius_tx_html(s)
            if b: lex['bdb'] = b
            if g: lex['gesenius'] = g
            fam += h_derived.get(s, []) + h_children.get(s, [])
        else:
            if s in abbott: lex['abbott'] = abbott[s]
            if s in thayer: lex['thayer'] = thayer[s]
            fam += sorted(derived_from.get(s, ())) + sorted(children.get(s, ()))
        m = re.search(r'<b[^>]*>([^<]+)</b>(?: <i>([^<]*)</i>)?', st)
        family = []
        for x in dict.fromkeys(fam):
            if x == s or len(family) >= 30: continue
            e = D.get(x[:3], {}).get(x); t = pick(T.get(x, []), x) if not e and T.get(x) else None
            family.append({'s': x, 'lemma': e['lemma'] if e else t[3] if t else '', 'gloss': e['gloss'] if e else t[6] if t else ''})
        new[s[:3]][s] = {'s': s, 'lemma': tb[3] if tb else m[1] if m else '', 'tr': tb[4] if tb else (m[2] or '') if m else '', 'gloss': tb[6] if tb else '',
                         'lex': lex, 'stats': {}, 'occ': [], 'forms': [], 'family': family, 'lxx': [], 'sameWordXref': []}
os.makedirs(OUTDIR, exist_ok=True)
# Greek entries that name a Hebrew word linked to the Greek word of the same number (see build.py); also in data/lex/<language>/
heb = collections.defaultdict(set); grk = collections.defaultdict(set)
for e in sx.iter('entry'):
    for r in e.iter('strongsref'): (heb if r.get('language') == 'HEBREW' else grk)['G%04d' % int(e.get('strongs'))].add(int(r.get('strongs')))
# slips in the source itself (a wrong digit, or Hebrew marked as Greek)
SLIP = {('G0025', 5689): 'H5689', ('G0137', 5869): 'H5869', ('G4460', 7343): 'H7343', ('G3304', 3203): 'G3303', ('G3305', 3203): 'G3303', ('G3642', 6590): 'G5590'}
for s, n in SLIP: heb[s] = heb[s] | set()
SL = {s for s, _ in SLIP}
fixed = 0
def fix(s, t):
    global fixed
    def r(m):
        global fixed
        n = int(m[1])
        if (s, n) in SLIP:
            x = SLIP[s, n]; fixed += 1; return f'<a class="sref" data-s="{x[0]}{int(x[1:]):04d}">{x}</a>'
        if n not in heb[s] or n in grk[s]: return m[0]
        fixed += 1; return f'<a class="sref" data-s="H{n:04d}">' + re.sub(r'^G', 'H', m[2]) + '</a>'
    return re.sub(r'<a class="sref" data-s="G(\d+)">([^<]*)</a>', r, t)
both = [s for s in heb if heb[s] & grk[s]]
changed = set(new)
for k, d in D.items():
    if k[0] != 'G': continue
    for s, e in d.items():
        if e['lex'].get('strongs') and (heb.get(s) or s in SL):
            t = fix(s, e['lex']['strongs'])
            if t != e['lex']['strongs']: e['lex']['strongs'] = t; changed.add(k)
        for y in e['family'] if s in SL else []:
            x = SLIP.get((s, int(y['s'][1:])))
            if x:
                y['s'] = f'{x[0]}{int(x[1:]):04d}'; q = D[y['s'][:3]].get(y['s'], {}); y['lemma'] = q.get('lemma', ''); y['gloss'] = q.get('gloss', ''); changed.add(k)
        if not e['lex'] and TBESG.get(s):   # G20447, G20833: words with no Strong's number of their own
            tb = TBESG[s][0]; e['lex']['tbesg'] = f'<p><b>{tb[3]}</b> <i>{tb[4]}</i> ({tb[5]}) — {html.escape(tb[6])}</p>' + clean_step_html(tb[7]); e['gloss'] = e['gloss'] or tb[6]; changed.add(k)
print('Hebrew links fixed in English', fixed, 'same number both ways', both); fixed = 0
LEXIN = sys.argv[3] if len(sys.argv) > 3 else ''
for f in sorted(glob.glob(LEXIN + '/*/G*.json')) if LEXIN else []:
    t = open(f, encoding='utf8').read(); d = json.loads(t)
    n = {s: fix(s, v) if isinstance(v, str) and (heb.get(s) or s in SL) else v for s, v in d.items()}
    if n != d:
        o = f'{OUTDIR}/lex/' + os.path.relpath(f, LEXIN); os.makedirs(os.path.dirname(o), exist_ok=True)
        json.dump(n, open(o, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
if LEXIN: print('fixed in other languages', fixed)
for k in changed:
    a = {**D.get(k, {}), **new.get(k, {})}
    json.dump({s: a[s] for s in sorted(a)}, open(f'{OUTDIR}/{k}.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
n = {s: e for d in new.values() for s, e in d.items()}
allk = have | set(n); dead = collections.defaultdict(list)
for d in list(D.values()) + list(new.values()):
    for s, e in d.items():
        for x in re.findall(r'data-s=\\"([^"\\]+)\\"', json.dumps(e)) + [y['s'] for y in e['family']]:
            if x not in allk: dead[x].append(s)
print('added', len(n), 'files', len(new), 'no Strong entry', len(skipped), skipped[:8], 'still dead', dict(dead))
