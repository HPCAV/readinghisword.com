"""Build data/extra/plans/mcheyne.json from David F. Haslam's transcription of M'Cheyne's 1842 "Daily Bread"
calendar (www.mcheyne.info/calendar.pdf, converted with `pdftotext -layout`). Validates every ref.
Usage: python3 -I mcheyne.py CAL.txt OUT.json"""
import sys, json, re, datetime
meta = json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']
NAME = {b['name']: b['id'] for b in meta}
NAME.update({'Psalms': 'Psa', 'Song': 'Sng', 'Phillipians': 'Php', 'Song of Solomon': 'Sng', 'Song of Songs': 'Sng'})
SLUG = {b['id']: b['slug'] for b in meta}
_vc = {}
def vcount(bid, c):
    if (bid, c) not in _vc:
        _vc[bid, c] = len(json.load(open(f'/home/claude/rhw/demo/data/{SLUG[bid]}/{c}.json'))['verses'])
    return _vc[bid, c]
FIX = {('Isa', '9:7-21 , 10:1-4'): '9:8-21 , 10:1-4'}   # Haslam typo: 9:7 is already read the day before (8 , 9:1-7)
DAYFIX = {(65, 3): '5'}   # Mar 6 secret: Haslam repeats "2 Corinthians 1"; the sequence (and Bible Gateway) has 2 Cor 5
def pieces(bid, s):
    out = []
    for p in re.split(r'\s*,\s*', s.strip()):
        m = re.fullmatch(r'(\d+)(?::(\d+)(?:-(\d+))?)?', p)
        if not m: raise ValueError(p)
        c = int(m[1]); v1 = int(m[2] or 1); v2 = int(m[3] or (m[2] if m[2] else vcount(bid, c)))
        assert 1 <= v1 <= v2 <= vcount(bid, c), (bid, s)
        out.append((c, v1, v2))
    return out
def fmt(bid, ps):
    groups = [list(ps[0])]   # merge contiguous pieces: (c1,v1,c2,v2)
    groups[0] = [ps[0][0], ps[0][1], ps[0][0], ps[0][2]]
    for c, v1, v2 in ps[1:]:
        g = groups[-1]
        if (c == g[2] and v1 == g[3] + 1) or (c == g[2] + 1 and v1 == 1 and g[3] == vcount(bid, g[2])):
            g[2], g[3] = c, v2
        else: groups.append([c, v1, c, v2])
    refs = []
    for c1, v1, c2, v2 in groups:
        whole = v1 == 1 and v2 == vcount(bid, c2)
        if whole: refs.append(f'{bid}.{c1}' if c1 == c2 else f'{bid}.{c1}-{c2}')
        elif c1 == c2: refs.append(f'{bid}.{c1}.{v1}-{v2}')
        else: refs.append(f'{bid}.{c1}.{v1}-{c2}.{v2}')
    return ','.join(refs)
rows = []
for line in open(sys.argv[1], encoding='utf-8'):
    f = re.split(r'\s{2,}', line.strip())
    if len(f) == 9 and f[4].isdigit() and f[0] != 'Book': rows.append(f)
assert len(rows) == 365, len(rows)
days = []; d0 = datetime.date(2001, 1, 1)
for i, f in enumerate(rows):
    date = d0 + datetime.timedelta(i)
    assert int(f[4]) == date.day, (i, f)
    r = []
    for j, (bk, ch) in enumerate(((f[0], f[1]), (f[2], f[3]), (f[5], f[6]), (f[7], f[8]))):
        bid = NAME[bk]; ch = DAYFIX.get((i + 1, j), FIX.get((bid, ch), ch))
        r.append(fmt(bid, pieces(bid, ch)))
    days.append({'n': i + 1, 'd': date.strftime('%b ') + str(date.day), 'r': r})
# coverage check: OT once, NT and Psalms twice
cover = {}
for d in days:
    for ref in d['r']:
        for part in ref.split(','):
            bid, rest = part.split('.', 1)
            m = re.fullmatch(r'(\d+)(?:-(\d+))?|(\d+)\.(\d+)-(?:(\d+)\.)?(\d+)', rest)
            if m[1]:
                for c in range(int(m[1]), int(m[2] or m[1]) + 1):
                    for v in range(1, vcount(bid, c) + 1): cover[bid, c, v] = cover.get((bid, c, v), 0) + 1
            else:
                c1, v1, c2, v2 = int(m[3]), int(m[4]), int(m[5] or m[3]), int(m[6])
                for c in range(c1, c2 + 1):
                    for v in range(v1 if c == c1 else 1, (v2 if c == c2 else vcount(bid, c)) + 1):
                        cover[bid, c, v] = cover.get((bid, c, v), 0) + 1
probs = []
for b in meta:
    want = 2 if b['id'] == 'Psa' or b['t'] == 'NT' or b.get('t') == 'nt' else 1
    for c in range(1, b['chapters'] + 1):
        for v in range(1, vcount(b['id'], c) + 1):
            if cover.get((b['id'], c, v), 0) != want: probs.append((b['id'], c, v, cover.get((b['id'], c, v), 0)))
print('days', len(days), 'coverage problems', len(probs), probs[:20])
plan = {'name': "M'Cheyne Bible Reading Calendar",
        'about': "Robert Murray M'Cheyne's \"Daily Bread\" calendar (Dundee, 1842): the Old Testament once and the New Testament and Psalms twice in a year. Each day has four readings: two for family worship and two for secret (private) reading. Public domain.",
        'cols': ['Family', 'Family', 'Secret', 'Secret'],
        'days': days}
import os; os.makedirs(os.path.dirname(sys.argv[2]), exist_ok=True)
json.dump(plan, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
