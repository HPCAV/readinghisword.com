"""Build data/syn/bystrong.json from trench.json and girdlestone.json. Usage: python3 -I syn_index.py SYNDIR"""
import sys, json, collections, os
D = sys.argv[1]; out = collections.defaultdict(list)
for book in ('trench', 'girdlestone'):
    for e in json.load(open(f'{D}/{book}.json')):
        for s in e['words']: out[s].append([book, e['id'], e['title']])
out = dict(sorted(out.items()))
json.dump(out, open(f'{D}/bystrong.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('strongs', len(out), 'G', sum(1 for k in out if k[0] == 'G'), 'H', sum(1 for k in out if k[0] == 'H'))
for f in os.listdir(D): print(f, os.path.getsize(f'{D}/{f}'))
