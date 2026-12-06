"""Merge per-author sermon indexes (data/sermons2/<author>/<slug>.json) into data/sermons/<slug>.json.
Spurgeon's own index comes from sermons.py (staging /home/claude/sermons/out/data/sermons). Usage: python3 scripts/sermons_merge.py
After it, run scripts/spurgeon_orig.py to put the original-wording Spurgeon pages in and drop their CCEL links."""
import json, os, glob
D = '/home/claude/rhw/demo/data'
SP = '/home/claude/sermons/out/data/sermons'
out = {}
for f in glob.glob(SP + '/*.json'):
    slug = os.path.basename(f)[:-5]
    for ch, lst in json.load(open(f)).items():
        for e in lst: e.setdefault('by', 'C. H. Spurgeon')
        out.setdefault(slug, {}).setdefault(ch, []).extend(lst)
for f in glob.glob(D + '/sermons2/*/*.json'):
    slug = os.path.basename(f)[:-5]
    for ch, lst in json.load(open(f)).items():
        out.setdefault(slug, {}).setdefault(ch, []).extend(lst)
os.makedirs(D + '/sermons', exist_ok=True)
n = 0
for slug, chs in out.items():
    for ch in chs:
        chs[ch].sort(key=lambda e: (e.get('v1', 0), e.get('v2', 0), e.get('by', ''), e['id'])); n += len(chs[ch])
    json.dump(dict(sorted(chs.items(), key=lambda kv: int(kv[0]))), open(f'{D}/sermons/{slug}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('books', len(out), 'entries', n)

# Gutenberg keeps the printed line breaks in the quoted text at the top of each sermon; join them (idempotent).
import re
P = '/home/claude/rhw/demo/sermons'
fixed = 0
for f in glob.glob(P + '/*-*.html'):
    if os.path.basename(f).startswith('spurgeon-'): continue
    s = open(f, encoding='utf-8').read()
    def join(m):
        body = m.group(2)
        lines = re.split(r'<br>\s*', body)
        if len(lines) < 2: return m.group(0)
        prose = sum(len(re.sub('<[^>]+>', '', x)) for x in lines[:-1]) / (len(lines) - 1) > 45
        return m.group(1) + (' '.join(x.strip() for x in lines) if prose else body) + m.group(3)
    t = re.sub(r'(<p[^>]*>)(.*?)(</p>)', join, s, flags=re.S)
    if t != s: open(f, 'w', encoding='utf-8').write(t); fixed += 1
print('printed line breaks joined in', fixed, 'pages')
