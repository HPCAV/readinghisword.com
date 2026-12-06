"""Build Easton's Bible Dictionary (1897, public domain; CrossWire SWORD module "Easton" v2.0.1) for ReadingHisWord Study Tools,
plus KJV name/place links (verse word -> Easton entry) derived with STEPBible TIPNR (CC BY 4.0) verse identifications.
Inputs : /home/claude/dictsrc/Easton.raw.json (from sword_dict_dump.py), STEPBible TIPNR in /home/claude/rhw/src/step/Proper Nouns,
         demo/kjv/<book>.json, demo/data/<slug>/<ch>.json (Strong's per word, used to confirm each link)
Outputs: demo/data/dict/easton/<a-z>.json, index.json ; demo/data/dict/links/<book-slug>.json
Run    : python3 -I /home/claude/rhw/scripts/easton.py"""
import json, re, os, sys, glob, collections, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refparse as R

SRC = '/home/claude/dictsrc/Easton.raw.json'
TIPNR = glob.glob('/home/claude/rhw/src/step/Proper Nouns/TIPNR*.txt')[0]
OUT = f'{R.DEMO}/data/dict'
STOP = {'god', 'lord', 'jesus', 'christ', 'holy-ghost', 'holy-spirit', 'spirit', 'son-of-god', 'son-of-man', 'messiah', 'man', 'adam'}
# adam: TIPNR tags many "man/mankind" uses; Easton 'Adam' only for the named person is fine but KJV "Adam" only appears for the person,
# so keep it out only if it proves noisy -> we keep it in STOP for safety? no: handled below (remove from STOP).
STOP.discard('adam')
# TIPNR individuals whose Easton article is under another name
OVERRIDE = {'Philip@Luk.3.1': 'herod-philip-ii', 'Philip@Mat.14.3-Luk': 'herod-philip-i', 'Archelaus@Mat.2.22': 'herod-archelaus',
            ('Paul@Act.7.58-2Pe', 'Saul'): 'paul'}
FIX_HEAD = {'Herod Arippa II.': 'Herod Agrippa II.'}   # typo in the source headword

def norm(s): return re.sub(r'[^a-z]', '', R.slugify(s))

# ---------------- phase 1: entries ----------------
raw = json.load(open(SRC))
entries = []; seen = collections.Counter()
for key, r in raw:
    m = re.search(r'<entryFree n="([^"]*)"', r); h = H.unescape(m.group(1) if m else key.title())
    h = FIX_HEAD.get(h, h)
    s = R.slugify(h) or R.slugify(key); seen[s] += 1
    if seen[s] > 1: s = f'{s}-{seen[s]}'
    entries.append((s, h, r))
by_norm = collections.defaultdict(list)
for s, h, _ in entries: by_norm[norm(h)].append(s)

def see_links(t):
    """(See MOSES.) / (See HAGAR; ISHMAEL.) -> cross-entry links"""
    def seg(m):
        return m.group(1) + re.sub(r"\b[A-Z][A-Z’'\-]+(?:,? [A-Z][A-Z’'\-]+)*\b",
            lambda w: (f'<a class="dict" data-d="{by_norm[norm(w.group(0))][0]}">{w.group(0)}</a>' if len(w.group(0)) > 1 and by_norm.get(norm(w.group(0))) else w.group(0)), m.group(2))
    return re.sub(r'(\b[Ss]ee\s+(?:also\s+)?)([^.)]{1,80})', seg, t)

def body(r, h=''):
    r = re.sub(r'</?entryFree[^>]*>', '', r)
    r = re.sub(r'<title>.*?</title>', '', r, flags=re.S)
    r = re.sub(r'<ref\b[^>]*>(.*?)</ref>', r'\1', r, flags=re.S)
    r = re.sub(r'<foreign[^>]*>(.*?)</foreign>', r'<i>\1</i>', r, flags=re.S)
    r = re.sub(r'<(?!/?(p|i)>)[^>]+>', '', r)  # anything else
    parts = re.split(r'(<[^>]+>)', see_links(r)); ctx = {'b': R.book_from_head(h)}; out = []; inside_a = False
    wrap = lambda ref, label: f'<a class="ref" data-r="{ref}">{label}</a>'
    for p in parts:
        if p.startswith('<'):
            inside_a = p.startswith('<a ') or (inside_a and p != '</a>'); out.append(p)
        else: out.append(p if inside_a else R.link_text(p, ctx, wrap))
    html = ' '.join(''.join(out).split())
    return re.sub(r'<p>\s*</p>', '', html).replace('<p> ', '<p>').replace(' </p>', '</p>')

dic = {}
for s, h, r in entries: dic[s] = {'h': h, 'html': body(r, h)}
ref_rx = re.compile(r'data-r="([^"]+)"')

# ---------------- phase 2: TIPNR -> Easton -> verse links ----------------
def parse_tipnr():
    inds = {}; cat = None; cur = None
    for line in open(TIPNR, encoding='utf-8'):
        f = line.rstrip('\n').split('\t')
        if line.startswith('$=========='):
            cat = 'PLACE' if 'PLACE' in line else 'OTHER' if 'OTHER' in line else 'PERSON'; continue
        m = re.match(r'^([^\s–$][^\t=]*@[^\t=]*)=([HG]\d+[A-Za-z]?)\t', line)
        if m:
            cur = m.group(1); inds[cur] = {'cat': cat, 'subs': [], 'u': m.group(2)}; continue
        if line.startswith('– ') and cur and len(f) > 4 and '@' in f[1] and 'combined' not in f[0] and 'Total' not in f[0]:
            refs = next((x for x in f[4:] if re.match(r'^[1-3A-Z][A-Za-z]{2}\.\d', x.strip())), '')
            refs = [re.sub(r'[a-z]$', '', x.strip()) for x in refs.split(';') if x.strip()]
            st = set(re.findall(r'[HG]\d{4}', f[2]))
            names = f[3].strip()
            if '=' in names:
                parts = [p.strip() for p in names.split(';')]
                forms = [p.split('=')[0].strip() for p in parts if 'KJV' in p] + [p.split('=')[0].strip() for p in parts if 'KJV' not in p]
            else: forms = [p.strip() for p in names.split(';') if p.strip()]
            forms = [re.sub(r'\s*\((?:or|e\.g\.|i\.e\.)\b.*?\)', '', y) for x in forms for y in x.split(',')]
            forms = [' '.join(re.sub(r'[()]', ' ', y).split()) for y in forms]   # "Red (Sea)" -> "Red Sea"
            forms = [x for x in forms if x[:1].isupper()]
            target = f[1].split('|')[-1].strip()
            ind = inds.get(target) or inds[cur]
            ind['subs'].append({'forms': [x for x in forms if x], 'refs': refs, 's': st})
    return inds

inds = parse_tipnr()
# Easton refs per entry: verse set + chapter set
ev, ec = {}, {}
for s, e in dic.items():
    vs, cs = set(), set()
    for r in ref_rx.findall(e['html']):
        p = r.split('-')[0].split('.')
        cs.add((p[0], int(p[1])))
        if len(p) > 2:
            for x in R.expand(r)[:200]: vs.add(x)
    ev[s], ec[s] = vs, cs
EXCL = re.compile(r'\b(Epistle|Epistles|Gospel|Book|Kingdom)\b')
def candidates(names):
    c = set()
    for n in names:
        k = norm(n)
        if not k: continue
        c.update(by_norm.get(k, []))
        first = n.split()[0] if n.split() else n
        for s, e in dic.items():
            hw = e['h']
            if hw.split()[0].rstrip(',') == first and len(n.split()) == 1 and len(hw.split()) > 1 and not EXCL.search(hw):
                c.add(s)
    return c
ind_slug = {}; stats = collections.Counter()
def score(s, refs, chs): return 3 * len(ev[s] & refs) + len(ec[s] & chs)
def pick(cands, refs, chs):
    best = None
    for s in sorted(cands):
        sc = score(s, refs, chs)
        if sc > 0 and (best is None or sc > best[0]): best = (sc, s)
    return best and best[1]
for uid, ind in inds.items():
    allrefs = {(r[0], int(r[1]), int(r[2])) for sub in ind['subs'] for r in [x.split('.') for x in sub['refs']] if len(r) == 3 and r[1].isdigit() and r[2].isdigit()}
    if not allrefs: continue
    chs = {(b, c) for b, c, v in allrefs}
    uname = uid.split('@')[0].replace('_', ' ')
    for i, sub in enumerate(ind['subs']):
        fallback = None; fm = {}
        for f in sub['forms']:
            k = norm(f)
            cands = set(by_norm.get(k, [])) | (set(by_norm.get(k[:-1], [])) if k.endswith('s') else set())
            if len(f.split()) == 1: cands |= candidates({f})   # John -> also "John the Baptist"; Herod -> "Herod the Great" ...
            sl = pick(cands, allrefs, chs)
            if not sl:   # KJV spelling differs from Easton's (Cesarea/Caesarea, Iturea/Ituraea): use the individual's other names
                if fallback is None:
                    names = {uname} | set(sub['forms']); ex = set()
                    for n in names: ex |= set(by_norm.get(norm(n), []))
                    fallback = pick(ex, allrefs, chs) or pick(candidates(names), allrefs, chs) or ''
                sl = fallback
            if uid in OVERRIDE: sl = OVERRIDE[uid]
            sl = OVERRIDE.get((uid, f), sl)
            if sl and sl not in STOP: fm[f] = sl
        if fm: ind_slug[(uid, i)] = fm; stats['matched'] += 1
        else: stats['unmatched'] += 1

# English words that are also names (Put, Sin, Ram, Forsaken): link only mid-sentence, and only to an article named for that word
LOWER = collections.Counter(w for b in R.KJV.values() for ch in b.values() for t in ch.values() for w in re.findall(r"(?<![A-Za-z])[a-z]+(?![A-Za-z])", t))
def common_ok(w, s, t, pos):
    k = w.lower()
    if ' ' in w or LOWER[k] + LOWER[k.rstrip('s')] < 5: return True
    if norm(dic[s]['h'].split()[0]) not in (norm(w), norm(w.rstrip('s'))): return False
    return not re.search(r'(^|[.?!:;“‘(]\s*)$', t[:pos])

# chapter Strong's for confirmation
def words_strongs(slug, ch):
    p = f'{R.DEMO}/data/{slug}/{ch}.json'
    if not os.path.exists(p): return {}
    d = json.load(open(p))
    return {v['v']: {re.sub(r'[A-Za-z]$', '', w.get('s', '') or '')[:5] for w in v.get('words', [])} for v in d['verses']}

def form_rx(f):
    letters = []
    for i, ch in enumerate(f):
        if ch in '-–‐ ': continue
        letters.append(f'[{ch}{ch.lower()}]' if i and f[i - 1] == ' ' and ch.isupper() else re.escape(ch))   # "Red Sea" ~ KJV "Red sea"
    if len(letters) < 3: return None
    return re.compile(r'(?<![A-Za-z’\'])' + '[-–‐ ]?'.join(letters) + r'(?:e?s)?(?![a-z])')

per_verse = collections.defaultdict(list)   # (b,c,v) -> [(form, slug, strongs)]
easton_s = collections.defaultdict(set)
for (uid, i), fm in ind_slug.items():
    for sub in [inds[uid]['subs'][i]]:
        for f, s in fm.items():
            if norm(f) == norm(dic[s]['h']) or s == OVERRIDE.get(uid): easton_s[s] |= sub['s']
        for x in sub['refs']:
            p = x.split('.')
            if len(p) == 3 and p[1].isdigit() and p[2].isdigit(): per_verse[(p[0], int(p[1]), int(p[2]))].append((fm, sub['s']))
links = collections.defaultdict(lambda: collections.defaultdict(dict)); wcache = {}; nlinks = 0; drop = collections.Counter()
for (b, c, v), items in sorted(per_verse.items()):
    t = R.KJV.get(b, {}).get(str(c), {}).get(str(v))
    if not t: drop['no-verse'] += 1; continue
    if (b, c) not in wcache: wcache.clear(); wcache[(b, c)] = words_strongs(R.SLUG[b], c)
    ws = wcache[(b, c)].get(v)
    found = {}
    for fm, st in items:
        if ws and st and not (st & ws): drop['strongs-mismatch'] += 1; continue
        for f, s in fm.items():
            rx = form_rx(f)
            m = rx and rx.search(t)
            if m and not common_ok(m.group(0), s, t, m.start()): drop['common-word'] += 1; break
            if m: found.setdefault(m.group(0), set()).add(s); break
        else: drop['form-not-in-kjv'] += 1
    keep = [(w, next(iter(ss))) for w, ss in found.items() if len(ss) == 1]
    drop['ambiguous'] += sum(1 for ss in found.values() if len(ss) > 1)
    keep = [(w, s) for w, s in keep if not any(w != w2 and re.search(r'(?<![A-Za-z])' + re.escape(w) + r'(?![A-Za-z])', w2) and s != s2 for w2, s2 in keep)]
    if keep:
        links[R.SLUG[b]][str(c)][str(v)] = [[w, s] for w, s in sorted(keep, key=lambda x: t.find(x[0]))]; nlinks += len(keep)
for s, st in easton_s.items():
    if st: dic[s]['s'] = sorted(st)

# ---------------- write ----------------
import shutil
for sub in ('easton', 'links'): shutil.rmtree(f'{OUT}/{sub}', ignore_errors=True); os.makedirs(f'{OUT}/{sub}')
buckets = collections.defaultdict(dict)
for s, e in dic.items(): buckets[s[0] if s[0].isalpha() else '0'][s] = e
for k, d in buckets.items(): json.dump(d, open(f'{OUT}/easton/{k}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump([[s, e['h']] for s, e in sorted(dic.items(), key=lambda x: x[1]['h'].lower())], open(f'{OUT}/easton/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for bs, d in links.items(): json.dump(d, open(f'{OUT}/links/{bs}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
nref = sum(len(ref_rx.findall(e['html'])) for e in dic.values())
print(f'easton entries {len(dic)}, refs linked {nref}, with strongs {sum(1 for e in dic.values() if "s" in e)}')
print(f'TIPNR individuals {len(inds)}, name forms matched/unmatched: {dict(stats)}; verse links {nlinks} in {len(links)} books; dropped {dict(drop)}')
