#!/usr/bin/env python3
"""Write data/sizes.json for the app's "Save for offline" screen: bytes per book and for the
word-study files. Run after any change to data/. Public domain (CC0)."""
import json, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'demo')
data = os.path.join(root, 'data')
meta = json.load(open(os.path.join(data, 'meta.json')))
books = {}
for b in meta['books']:
    d = os.path.join(data, b['slug'])
    if not os.path.isdir(d):
        continue
    files = [f for f in os.listdir(d) if f.endswith('.json')]
    books[b['slug']] = {'bytes': sum(os.path.getsize(os.path.join(d, f)) for f in files), 'chapters': len(files)}
wd = os.path.join(data, 'words')
words = sorted(f for f in os.listdir(wd) if f.endswith('.json'))
out = {'books': books, 'words': {'bytes': sum(os.path.getsize(os.path.join(wd, f)) for f in words), 'files': words}}
# Dec 5, 2026: the public-domain Bibles kept on the server as study/<dir>/<Book>.json (bytes per book, saved with the book),
# and the pronunciation recordings (study/audio/*.mp3; their list goes in data/audio.json)
local = {}
for d in sorted(os.listdir(root)):
    p = os.path.join(root, d)
    if os.path.isdir(p) and os.path.exists(os.path.join(p, 'README.txt')) and any(f.endswith('.json') for f in os.listdir(p)):
        local[d] = {f[:-5]: os.path.getsize(os.path.join(p, f)) for f in os.listdir(p) if f.endswith('.json')}
out['local'] = local
ad = os.path.join(root, 'audio')
if os.path.isdir(ad):
    mp3 = sorted(f for f in os.listdir(ad) if f.endswith('.mp3'))
    out['audio'] = {'bytes': sum(os.path.getsize(os.path.join(ad, f)) for f in mp3), 'count': len(mp3)}
    json.dump(mp3, open(os.path.join(data, 'audio.json'), 'w'), separators=(',', ':'))
json.dump(out, open(os.path.join(data, 'sizes.json'), 'w'), separators=(',', ':'))
print('books', len(books), 'words', len(words), round(out['words']['bytes'] / 1e6, 1), 'MB')
