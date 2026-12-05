# Adds each commentator's book introduction ("prologue") to data/<book>/1.json. Run after build.py.
# Source: HelloAO books.json for Henry, JFB, Gill and Keil & Delitzsch (public domain), saved in src/helloao/books/.
import json, html, re
MAP = {'matthew-henry': 'henry', 'jamieson-fausset-brown': 'jfb', 'john-gill': 'gill', 'keil-delitzsch': 'kd'}
meta = json.load(open('demo/data/meta.json'))
names = {b['name'].lower(): b['slug'] for b in meta['books']}
names['song of solomon'] = 'song-of-songs'
def to_html(t): return ''.join('<p>' + html.escape(p.strip(), quote=False) + '</p>' for p in re.split(r'\n+', t or '') if p.strip())
pro = {}
for fn, cid in MAP.items():
    for b in json.load(open(f'src/helloao/books/{fn}.json'))['books']:
        slug = names.get((b.get('commonName') or b.get('name')).lower())
        if slug and b.get('introduction'): pro.setdefault(slug, {})[cid] = to_html(b['introduction'])
for slug, p in pro.items():
    f = f'demo/data/{slug}/1.json'; x = json.load(open(f)); x['prologue'] = p
    json.dump(x, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
print('prologues for', len(pro), 'books')
