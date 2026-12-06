"""Validate Easton/Nave/link outputs: every ref resolves to a real KJV verse/chapter, every slug exists, every link phrase is in its verse."""
import json, glob, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refparse as R
D = f'{R.DEMO}/data'
def ok(r):
    try:
        for b, c, v in (R.expand(r)[:1] + R.expand(r)[-1:]):
            if not R.has(b, c, v): return False
        return True
    except Exception: return False
E = {}; [E.update(json.load(open(f))) for f in glob.glob(f'{D}/dict/easton/*.json') if not f.endswith('index.json')]
N = {}; [N.update(json.load(open(f))) for f in glob.glob(f'{D}/topics/nave/*.json') if not f.endswith('index.json')]
bad = collections.Counter(); n = collections.Counter()
for s, e in E.items():
    for r in re.findall(r'data-r="([^"]+)"', e['html']): n['easton refs'] += 1; bad['easton refs'] += not ok(r)
    for t in re.findall(r'data-d="([^"]+)"', e['html']): n['easton see'] += 1; bad['easton see'] += t not in E
    left = re.sub(r'<a [^>]*>.*?</a>', '', e['html'])
    n['easton unlinked c:v'] += len(re.findall(r'\b\d{1,3}:\d{1,3}\b', left))
for s, e in N.items():
    for it in e['items']:
        for r in it[1]: n['nave refs'] += 1; bad['nave refs'] += not ok(r)
    for t in e.get('see', []): n['nave see'] += 1; bad['nave see'] += t not in N
inv = {v: k for k, v in R.SLUG.items()}
for f in glob.glob(f'{D}/dict/links/*.json'):
    b = inv[os.path.basename(f)[:-5]]
    for c, vs in json.load(open(f)).items():
        for v, ls in vs.items():
            t = R.KJV[b][c][v]
            for w, s in ls: n['links'] += 1; bad['link phrase not in verse'] += w not in t; bad['link slug'] += s not in E
for f in glob.glob(f'{D}/topics/byverse/*.json'):
    b = inv[os.path.basename(f)[:-5]]
    for c, vs in json.load(open(f)).items():
        for v, ls in vs.items():
            bad['byverse verse'] += not R.has(b, int(c), int(v))
            for s in ls: n['byverse pairs'] += 1; bad['byverse slug'] += s not in N
assert len(json.load(open(f'{D}/dict/easton/index.json'))) == len(E) and len(json.load(open(f'{D}/topics/nave/index.json'))) == len(N)
print('counts', dict(n)); print('problems', {k: v for k, v in bad.items() if v} or 'none')
for sub in ('dict/easton', 'dict/links', 'topics/nave', 'topics/byverse'):
    fs = glob.glob(f'{D}/{sub}/*.json'); print(f'{sub}: {len(fs)} files, {sum(os.path.getsize(x) for x in fs)/1e6:.2f} MB, largest {max(os.path.getsize(x) for x in fs)/1e6:.2f} MB')
