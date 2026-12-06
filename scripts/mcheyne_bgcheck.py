"""Compare mcheyne.json with Bible Gateway's M'Cheyne plan day titles ("MM/DD|<title>Listen to Family: A; B. Secret: C; D.").
Usage: python3 -I mcheyne_bgcheck.py BG_TITLES.txt PLAN.json"""
import sys, json, re
meta = json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']
NAME = {b['name']: b['id'] for b in meta}; NAME.update({'Psalm': 'Psa', 'Psalms': 'Psa', 'Song of Songs': 'Sng', 'Song of Solomon': 'Sng'})
SLUG = {b['id']: b['slug'] for b in meta}
def vc(b, c): return len(json.load(open(f'/home/claude/rhw/demo/data/{SLUG[b]}/{c}.json'))['verses'])
def conv(s):
    s = s.replace('–', '-').strip()
    if ', ' in s:   # "Jeremiah 36, 45"
        b, rest = s.rsplit(' ', 1)[0].split(', ')[0].rsplit(' ', 1)[0], None
        first, second = s.split(', ')
        return conv(first) + ',' + conv(first.rsplit(' ', 1)[0] + ' ' + second)
    if s in NAME: return f'{NAME[s]}.1'
    m = re.fullmatch(r'(.+?) (\d+)(?::(\d+))?(?:-(\d+)(?::(\d+))?)?', s)
    b = NAME[m[1]]; c1 = int(m[2])
    if m[3] is None and m[5] is None:   # chapters
        return f'{b}.{c1}' if not m[4] else f'{b}.{c1}-{m[4]}'
    if m[3] is None:   # 11-12:21
        return f'{b}.{c1}.1-{m[4]}.{m[5]}'
    if m[5] is None:   # 9:8-21 or 13:1
        return f'{b}.{c1}.{m[3]}-{m[4] or m[3]}'
    return f'{b}.{c1}.{m[3]}-{m[4]}.{m[5]}'
plan = json.load(open(sys.argv[2])); bad = 0
for line, d in zip(open(sys.argv[1]), plan['days']):
    t = line.split('Listen to ', 1)[1].strip().rstrip('.')
    fam, sec = re.fullmatch(r'Family: (.*)\. Secret: (.*)', t).groups()
    bg = []
    for x in fam.split('; ') + sec.split('; '):
        if x.isdigit(): bg[-1] += ',' + bg[-1].split('.')[0] + '.' + x   # "Jeremiah 36; 45" is one reading
        else: bg.append(conv(x))
    # normalise our refs the same way (a whole-chapter range written as c.1-c2.v when it starts at verse 1)
    ours = [re.sub(r'^(\w+)\.(\d+)\.1-(\d+)\.(\d+)$', r'\1.\2.1-\3.\4', r) for r in d['r']]
    if bg != ours: bad += 1; print(d['d'], ours, bg)
print('days differing from Bible Gateway:', bad)
