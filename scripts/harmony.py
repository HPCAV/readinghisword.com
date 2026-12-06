"""Build data/extra/harmony.json from A. T. Robertson, "A Harmony of the Gospels for Students of the Life of Christ"
(1922; Project Gutenberg #36264, public domain in the US): the "Analytical Outline" (parts, sections, sub-sections, refs)
plus the part date notes from the Contents. Validates every ref against our chapter data.
Usage: python3 -I harmony.py PG36264.txt OUT.json"""
import sys, json, re
meta = json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']
SLUG = {b['id']: b['slug'] for b in meta}
BOOK = {'Matt.': 'Mat', 'Mark': 'Mrk', 'Luke': 'Luk', 'John': 'Jhn', 'Acts': 'Act', '1 Cor.': '1Co'}
BRE = r'(?:Matt\.|Mark|Luke|John|Acts|1 Cor\.)'
_vc = {}
def vc(b, c):
    if (b, c) not in _vc: _vc[b, c] = len(json.load(open(f'/home/claude/rhw/demo/data/{SLUG[b]}/{c}.json'))['verses'])
    return _vc[b, c]
SMALL = set('a an the and but or nor of in on at to by for with from as into upon unto over after before'.split())
def tcase(s):
    out = []
    for i, w in enumerate(s.split()):
        if re.fullmatch(r"\(?([A-Z]\.){2,}\)?[,.]?", w): out.append(w); continue   # A.D., P.M.
        lw = w.lower()
        core = re.sub(r'^\W+|\W+$', '', lw)
        if i and core in SMALL and not out[-1].endswith(('.', ':')): out.append(lw); continue
        out.append(re.sub(r"(^|[-(\"'])([a-z])", lambda m: m[1] + m[2].upper(), lw).replace("'S", "'s"))
    return ' '.join(out)
def refs(text):
    """'Mark 14:53, 55-65; Matt. 26:57; Luke 3:19-20; 4:14' -> {'Mrk': ['Mrk.14.53', 'Mrk.14.55-65'], ...}"""
    text = ' '.join(text.split()).rstrip('.')
    res = {}; book = None
    for piece in text.split(';'):
        piece = piece.strip()
        m = re.match(BRE + r'\s*', piece)
        if m: book = BOOK[m[0].strip()]; piece = piece[m.end():]
        ch = None
        for part in piece.split(','):
            part = part.strip()
            m = re.fullmatch(r'(?:(\d+):)?(\d+)(?:-(?:(\d+):)?(\d+))?', part)
            assert m, (text, part)
            if m[1] is None and ch is None:   # whole chapter(s): "John 21", "Matt. 5-7"
                c1, c2 = int(m[2]), int(m[4] or m[2])
                for c in range(c1, c2 + 1): vc(book, c)
                r = f'{book}.{c1}' + (f'-{c2}' if c2 != c1 else '')
            else:
                if m[1]: ch = int(m[1])
                v1 = int(m[2]); c2 = int(m[3]) if m[3] else ch; v2 = int(m[4]) if m[4] else v1
                assert 1 <= v1 <= vc(book, ch) and 1 <= v2 <= vc(book, c2) and (c2, v2) >= (ch, v1), (text, part)
                r = f'{book}.{ch}.{v1}' + ('' if (c2, v2) == (ch, v1) else f'-{v2}' if c2 == ch else f'-{c2}.{v2}')
                ch = c2
            res.setdefault(book, []).append(r)
    return res
def pack(rs):
    d = {k: ','.join(v) for k, v in rs.items() if k in ('Mat', 'Mrk', 'Luk', 'Jhn')}
    other = [x for k, v in rs.items() if k not in d for x in v]
    return d, other
lines = open(sys.argv[1], encoding='utf-8').read().replace('\r', '').split('\n')
start = [i for i, l in enumerate(lines) if l == 'ANALYTICAL OUTLINE OF THE HARMONY'][0]
end = [i for i, l in enumerate(lines) if l.startswith('TABLE FOR FINDING') and i > start][0]
contents = lines[:start]
# part notes from the Contents
notes = {}
for i, l in enumerate(contents):
    m = re.match(r'PART ([IVXL]+):', l)
    if m:
        j = i + 1; txt = ''
        while j < len(contents) and contents[j].strip() and not contents[j].startswith('PART'):
            txt += ' ' + contents[j].strip(); j += 1
        n = re.search(r'\((.*)\)', txt)
        if n: notes[m[1]] = n[1].strip()
ROM = {r: i + 1 for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV'.split())}
def indent(l): return len(l) - len(l.lstrip(' '))
def is_ref(s): return bool(re.match(BRE + r'(\s+\d|$)|\d+(:\d+)?(-\d+(:\d+)?)?([,;.]|$)', s))
secs = []; part = None; groups = []; i = start + 1
L = lines[:end]
while i < end:
    l = L[i]; s = l.strip()
    if l.startswith('PART '):
        m = re.match(r'PART ([IVXL]+): (.*)', l); t = m[2]
        while L[i + 1].strip() and indent(L[i + 1]) >= 10 and not L[i + 1].strip().startswith(('Sect', 'SECTIONS')):
            i += 1; t += ' ' + L[i].strip()
        part = {'no': ROM[m[1]], 'title': tcase(t), 'note': notes.get(m[1], '')}
        i += 1; continue
    m = re.match(r'\s*\((\d)\) (.*)', l)
    if m and not secs or (m and part['no'] == 7 and secs[-1]['n'] == '36'):   # Part VII's eight groups
        t = m[2]; i += 1
        while not L[i].strip().startswith('Sections'): t += ' ' + L[i].strip(); i += 1
        a, b = map(int, re.findall(r'\d+', L[i])); groups.append((a, b, t.strip())); i += 1; continue
    m = re.match(r'\s+Sect\. (\d+[ab]?): (.*)', l)
    if m:
        t = m[2]; i += 1
        while indent(L[i]) == 12 and not is_ref(L[i].strip()) and not re.search('[a-z]', L[i]): t += ' ' + L[i].strip(); i += 1
        rt = ''
        while L[i].strip() and is_ref(L[i].strip()) or (rt and indent(L[i]) == 12 and re.match(r'\d', L[i].strip())):
            rt += ' ' + L[i].strip(); i += 1
        d, other = pack(refs(rt))
        sec = {'n': m[1], 'title': tcase(t), 'part': part['title'], 'partNo': part['no'], 'refs': d}
        if other: sec['other'] = ','.join(other)
        secs.append(sec); continue
    if s and secs and secs[-1]['partNo'] == part['no'] and re.search('[a-z]', s) and not is_ref(s):   # sub-section heading (mixed case) inside a section
        t = s; i += 1
        while L[i].strip() and not is_ref(L[i].strip()) and indent(L[i]) > indent(l): t += ' ' + L[i].strip(); i += 1
        rt = ''
        while L[i].strip() and is_ref(L[i].strip()) or (rt and re.match(r'\d', L[i].strip())):
            rt += ' ' + L[i].strip(); i += 1
        h = re.match(r'_(.+?)_\s*(.*)', t)
        if h and h[2]:   # an italic group heading run into its first item: "_1: To the Crowds by the Sea_ (a) Parable of the Sower"
            secs[-1].setdefault('sub', []).append({'title': h[1].strip()}); t = h[2]
        sub = {'title': t.replace('_', '').strip()}
        if rt:
            d, other = pack(refs(rt)); sub['refs'] = d
            if other: sub['other'] = ','.join(other)
        secs[-1].setdefault('sub', []).append(sub); continue
    i += 1
for sec in secs:
    num = int(re.match(r'\d+', sec['n'])[0])
    for a, b, t in groups:
        if a <= num <= b: sec['group'] = t
out = {'name': 'A Harmony of the Gospels',
       'about': 'A. T. Robertson, A Harmony of the Gospels for Students of the Life of Christ (1922), based on the Broadus Harmony. Public domain.',
       'parts': [], 'sections': secs}
seen = set()
for sec in secs:
    if sec['partNo'] not in seen:
        seen.add(sec['partNo']); out['parts'].append({'no': sec['partNo'], 'title': sec['part'], 'note': notes.get([k for k, v in ROM.items() if v == sec['partNo']][0], '')})
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
nums = [s['n'] for s in secs]
print(len(secs), 'sections;', nums[:3], '...', nums[-3:], '; parts', len(out['parts']), '; with subs', sum('sub' in s for s in secs),
      '; groups', len(groups), '; refs', sum(len(v.split(',')) for s in secs for v in s['refs'].values()))
