"""Validate Smith/ISBE outputs + alias.json: refs resolve to verses in demo/data/<slug>/<ch>.json, data-d slugs exist, buckets map, sizes."""
import json, glob, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refparse as R
D = f'{R.DEMO}/data'; cache = {}
def verses(b, c):
    k = (b, c)
    if k not in cache:
        p = f'{D}/{R.SLUG[b]}/{c}.json'
        cache[k] = {int(v['v']) for v in json.load(open(p))['verses']} if os.path.exists(p) else None
    return cache[k]
def ok(r):
    try:
        ex = R.expand(r)
        for b, c, v in (ex[:1] + ex[-1:]):
            vs = verses(b, c)
            if not vs or v not in vs: return False
        return bool(ex)
    except Exception: return False
load = lambda name: {k: v for f in glob.glob(f'{D}/dict/{name}/*.json') if not f.endswith(('index.json', 'buckets.json')) for k, v in json.load(open(f)).items()}
DIC = {n: load(n) for n in ('smith', 'isbe', 'easton')}
for name in ('smith', 'isbe'):
    E = DIC[name]; n = collections.Counter(); bad = collections.Counter()
    idx = json.load(open(f'{D}/dict/{name}/index.json'))
    bad['index mismatch'] = len(idx) != len(E) or any(s not in E for s, _ in idx)
    for s, e in E.items():
        for r in re.findall(r'data-r="([^"]+)"', e['html']): n['refs'] += 1; bad['bad refs'] += not ok(r)
        for t, src in re.findall(r'data-d="([^"]+)" data-src="([^"]+)"', e['html']): n['xrefs'] += 1; bad['bad xrefs'] += t not in DIC[src] or src != name
        bad['leftover tags'] += bool(re.search(r'<(?!/?(?:p|i|b|ol|ul|li|h4)>|a class="(?:ref|dict)"|/a>)', e['html']))
        n['unlinked c:v'] += len(re.findall(r'\b\d{1,3}:\d{1,3}\b', re.sub(r'<a [^>]*>.*?</a>', '', e['html'])))
    bp = f'{D}/dict/{name}/buckets.json'
    if os.path.exists(bp):
        bm = json.load(open(bp))
        for s in E:
            f = bm.get(s[:2], s[0] if s[0].isalpha() else '0')
            bad['bucket lookup'] += s not in json.load(open(f'{D}/dict/{name}/{f}.json')) if s == min(x for x in E if x[:2] == s[:2]) else 0
    fs = [x for x in glob.glob(f'{D}/dict/{name}/*.json')]
    big = max(fs, key=os.path.getsize)
    print(name, dict(n), 'problems', {k: v for k, v in bad.items() if v} or 'none',
          f'| {len(fs)} files {sum(map(os.path.getsize, fs))/1e6:.2f} MB, largest {os.path.basename(big)} {os.path.getsize(big)/1e6:.2f} MB')
A = json.load(open(f'{D}/dict/alias.json'))
print('alias', len(A), 'bad', sum(1 for k, v in A.items() if k not in DIC['easton'] or any(s not in DIC[src] for src, s in v.items())),
      f'{os.path.getsize(f"{D}/dict/alias.json")/1e3:.0f} KB', 'both', sum(1 for v in A.values() if len(v) == 2))
