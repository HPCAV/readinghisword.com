"""Put translated segments back into the English outline structure.
Usage: python3 assemble.py <lang>  reads work/<lang>/<key>.json + done/<lang>/<key>.json ({"i": html, ...}),
writes /home/claude/rhw/demo/data/outlines/<lang>/<key>.html and index.json"""
import json, re, sys, os, glob
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(__file__)); import prep
LANG = sys.argv[1]; O = '/home/claude/otr'; OUT = f'/home/claude/rhw/demo/data/outlines/{LANG}'
os.makedirs(OUT, exist_ok=True)
idx = {}; bad = []
for f in sorted(glob.glob(f'{O}/done/{LANG}/*.json')):
    key = os.path.basename(f)[:-5]
    tr = json.load(open(f, encoding='utf-8')); w = json.load(open(f'{O}/work/{LANG}/{key}.json', encoding='utf-8'))
    if len(tr) != len(w['segs']) or any(str(s['i']) not in tr for s in w['segs']): bad.append((key, 'count')); continue
    s = open(f'{O}/en/{key}.html', encoding='utf-8').read()
    art = BeautifulSoup(re.search(r'<article class="card outline".*?</article>', s, re.S).group(0), 'html.parser').article
    runs = prep.segments(art)
    if len(runs) != len(w['segs']): bad.append((key, 'structure')); continue
    for run, seg in zip(runs, w['segs']):
        new = BeautifulSoup(tr[str(seg['i'])], 'html.parser')
        first = run[0]
        for n in list(new.contents): first.insert_before(n)
        for n in run: n.extract()
    open(f'{OUT}/{key}.html', 'w', encoding='utf-8').write(str(art))
    idx[w['u']] = 1
json.dump(sorted(idx), open(f'{OUT}/index.json', 'w'), separators=(',', ':'))
print(LANG, 'assembled', len(idx), 'bad', bad[:10], len(bad))
