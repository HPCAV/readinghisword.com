#!/usr/bin/env python3
"""Join the proofread Gesenius leaf transcriptions (src/gesenius/tx/leaf-NNN.json) into whole entries.
A `cont` block at the top of a leaf is appended to the last entry of the previous leaf.
Writes src/gesenius/entries.json: {"entries": [...], "by_strongs": {"H0001": [index, ...]}} and prints boundary problems.
Run: python3 -I scripts/gesenius_join.py"""
import json, glob, os, re, sys
TX = '/home/claude/rhw/src/gesenius/tx'
leaves = sorted(glob.glob(TX + '/leaf-*.json'))
entries, problems = [], []
prev_leaf = None
for fn in leaves:
    d = json.load(open(fn, encoding='utf-8'))
    leaf = d['leaf']
    if prev_leaf is not None and leaf != prev_leaf + 1:
        problems.append(f'gap: leaf {prev_leaf} -> {leaf}')
    for i, e in enumerate(d['entries']):
        if e.get('cont'):
            if i != 0:
                problems.append(f'leaf {leaf}: cont block not first (#{i})')
            if not entries or prev_leaf != leaf - 1:
                problems.append(f'leaf {leaf}: cont with no previous entry'); continue
            last = entries[-1]
            if e['head'] != last['head'] and last['strongs'] and not (set(e['strongs']) & set(last['strongs'])):
                problems.append(f'leaf {leaf}: cont head {e["head"]} {e["strongs"]} != previous {last["head"]} {last["strongs"]}')
            if not last['strongs'] and e['strongs']:
                last['strongs'], last['match'] = list(e['strongs']), e['match']
            last['html'] += '\n' + e['html']
            last['leaves'].append(leaf)
        else:
            if i == 0 and entries and entries[-1]['leaves'][-1] == leaf - 1:
                tail = re.sub(r'<[^>]+>', '', entries[-1]['html']).rstrip()
                if tail and tail[-1] not in '.;:!?)]”’"\'':
                    problems.append(f'leaf {leaf}: opens with new entry {e["head"]}, but previous entry {entries[-1]["head"]} ends "…{tail[-40:]}"')
            entries.append({'head': e['head'], 'strongs': list(e['strongs']), 'match': e['match'],
                            'page': d['page'], 'leaf': leaf, 'leaves': [leaf], 'html': e['html']})
    prev_leaf = leaf
by = {}
for i, e in enumerate(entries):
    for s in e['strongs']:
        by.setdefault(s, []).append(i)
json.dump({'leaves': [os.path.basename(f) for f in leaves], 'entries': entries, 'by_strongs': by},
          open(TX + '/../entries.json', 'w', encoding='utf-8'), ensure_ascii=False)
from collections import Counter
print(f'{len(leaves)} leaves, {len(entries)} entries, {len(by)} Strong\'s numbers covered')
print('match', dict(Counter(e['match'] for e in entries)))
print('problems:', len(problems))
for p in problems: print(' ', p)
