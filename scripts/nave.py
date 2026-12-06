"""Build Nave's Topical Bible (public domain; CrossWire SWORD module "Nave" v3.0) for ReadingHisWord Study Tools.
Input : /home/claude/dictsrc/Nave.raw.json (from sword_dict_dump.py)
Output: demo/data/topics/nave/<a-z>.json  {"slug": {"h": topic, "items": [[subheading, [refs], (1 if a sub-item)], ...], "see": [slugs]}}
        demo/data/topics/nave/index.json [[slug, topic], ...];  demo/data/topics/byverse/<book-slug>.json {"ch": {"v": [slugs]}}
Run   : python3 -I /home/claude/rhw/scripts/nave.py"""
import json, re, os, sys, shutil, collections, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refparse as R
OUT = f'{R.DEMO}/data/topics'
raw = json.load(open('/home/claude/dictsrc/Nave.raw.json'))
SMALL = {'a', 'an', 'and', 'as', 'at', 'by', 'for', 'in', 'of', 'on', 'or', 'the', 'to', 'with', 'from', 'into', 'unto'}
def title(h):
    ws = h.lower().split(' ')
    out = []
    for i, w in enumerate(ws):
        out.append(w if i and w in SMALL else re.sub(r"(^|[-(“\"])([a-z])", lambda m: m.group(1) + m.group(2).upper(), w))
    return ' '.join(out).replace("'S ", "'s ").replace("’S ", "’s ")
def clean(t):
    t = H.unescape(re.sub(r'<[^>]+>', '', t)).replace('→', '')
    t = re.sub(r"(\w)' s\b", r"\1's", t)       # "Abraham' s" source spacing
    t = re.sub(r';\s*$|^[\s;,]+|[\s;,]+$', '', ' '.join(t.split()))
    return t.replace('“;', '“')
topics = {}; seen = collections.Counter(); names = {}
for key, r in raw:
    m = re.search(r'<entryFree n="([^"]*)"', r); h = H.unescape(m.group(1) if m else key)
    s = R.slugify(h); seen[s] += 1
    if seen[s] > 1: s = f'{s}-{seen[s]}'
    names[s] = h; topics[s] = (h, r)
norm_slug = {}
for s, h in names.items():   # duplicate headwords (two SIN entries): cross-references go to the larger one
    k = R.slugify(h)
    if k not in norm_slug or len(topics[s][1]) > len(topics[norm_slug[k]][1]): norm_slug[k] = s
dups = {s for s in names if seen[R.slugify(names[s])] > 1}
nbad = 0; nref = 0
out = {}
for s, (h, r) in topics.items():
    body = re.sub(r'</?(entryFree|def)[^>]*>', '', r)
    see = []
    def seeref(m):
        t = R.slugify(H.unescape(m.group(1)))
        if t in norm_slug and norm_slug[t] != s: see.append(norm_slug[t])
        return m.group(2)
    body = re.sub(r'<ref target="Nave:([^"]*)">(.*?)</ref>', seeref, body)
    # split into segments: <lb/> starts a top-level line, <item> a sub-item
    segs = re.split(r'(<lb/>|<item>|</item>|<list>|</list>)', body)
    items = []; depth = 0; cur = None
    def flush():
        global nbad, nref
        if cur is None: return
        txt, lvl = cur
        refs = []
        for o in re.findall(r'<ref osisRef="([^"]+)"', txt):
            x = R.osis_to_ours(o.replace('Bible:', ''))
            if x: refs.append(x)
            else: nbad += 1
        nref += len(refs)
        sub = re.sub(r'<ref[^>]*>.*?</ref>', '\x00', txt)
        sub = re.sub(r'[\s;,:.]*\x00(?:[\s;,:.]*\x00)*[\s;,:.]*', ' ', sub)   # drop refs and the separators between them
        sub = clean(sub)
        sub = re.sub(r'\s+(with|and|also|see)$', '', sub) if refs else sub
        if sub or refs: items.append([sub, refs] + ([1] if lvl else []))
    for p in segs:
        if p == '<list>': flush(); cur = None; depth += 1
        elif p == '</list>': flush(); cur = None; depth = max(0, depth - 1)
        elif p in ('<lb/>', '<item>'): flush(); cur = ['', depth]
        elif p == '</item>': flush(); cur = None
        else:
            if cur is None: cur = ['', depth]
            cur[0] += p
    flush()
    e = {'h': title(h), 'items': items}
    if s in dups and items:   # label duplicates by their first line: "Sin (1. Desert of, a wilderness…)"
        lab = items[0][0] if items[0][0] and 'MISCELLANY' not in items[0][0] else 'topic'
        e['h'] += ' (' + (lab[:40].rsplit(' ', 1)[0] + '…' if len(lab) > 40 else lab) + ')'
    if see: e['see'] = sorted(set(see), key=see.index)
    out[s] = e
# write
for sub in ('nave', 'byverse'): shutil.rmtree(f'{OUT}/{sub}', ignore_errors=True); os.makedirs(f'{OUT}/{sub}')
b = collections.defaultdict(dict)
for s, e in out.items(): b[s[0] if s[0].isalpha() else '0'][s] = e
for k, d in b.items(): json.dump(d, open(f'{OUT}/nave/{k}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump([[s, e['h']] for s, e in sorted(out.items(), key=lambda x: x[1]['h'].lower())], open(f'{OUT}/nave/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# by verse: whole-chapter refs and ranges over 12 verses tag only their first verse, to keep verse pages focused
bv = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
for s, e in out.items():
    for it in e['items']:
        for r in it[1]:
            vs = R.expand(r)
            for bk, c, v in (vs if len(vs) <= 12 and r.count(".") >= 2 else vs[:1]):
                L = bv[R.SLUG[bk]][str(c)][str(v)]
                if s not in L: L.append(s)
pairs = 0
for bs, d in bv.items():
    pairs += sum(len(x) for ch in d.values() for x in ch.values())
    json.dump(d, open(f'{OUT}/byverse/{bs}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'nave topics {len(out)}, items {sum(len(e["items"]) for e in out.values())}, refs {nref}, unresolved refs dropped {nbad}, verse-topic pairs {pairs}')
