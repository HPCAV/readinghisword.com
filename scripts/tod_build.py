"""Build data/tod/<psalm>.json from the CrossWire TDavid dump (tod_dump.py output).
Usage: python3 -I tod_build.py RAW.json OUTDIR"""
import sys, json, re, html as H, collections
sys.path.insert(0, '/home/claude/rhw/scripts')
from refparse import osis_to_ours, nverses
raw_all = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SEC = re.compile(r'<title type="x-s">([^<]*)</title>')
VM = re.compile(r'^\s*(?:<[bi]>\s*)?(?:Verses?|Vers?\.)\s*(\d+)(?:\s*(?:[-–,]|and|to)\s*(\d+))*\s*(?:\.|</[bi]>|\(|$)', re.I)
WHOLE = re.compile(r'^\s*(?:<i>)?\s*(Whole Psalm|Title)\b', re.I)
stats = collections.Counter(); bad_refs = collections.Counter(); bad_markers = []

def ref(m):
    o, txt = m.group(1), m.group(2)
    r = osis_to_ours(o)
    if not r: bad_refs[o] += 1; return txt
    return f'<a class="ref" data-r="{r}">{txt}</a>'

def to_html(s):
    s = re.sub(r'<div type="x-milestone"[^>]*/>|</?chapter\b[^>]*>', '', s)
    s = re.sub(r'<reference osisRef="([^"]+)">(.*?)</reference>', ref, s)
    s = re.sub(r'<hi type="italic">', '<i>', s); s = re.sub(r'<hi type="bold">', '<b>', s)
    # close hi tags: OSIS uses </hi> for both; resolve by a stack
    out, stack = [], []
    for tok in re.split(r'(<i>|<b>|</hi>)', s):
        if tok in ('<i>', '<b>'): stack.append(tok[1]); out.append(tok)
        elif tok == '</hi>': out.append(f'</{stack.pop()}>' if stack else '')
        else: out.append(tok)
    s = ''.join(out) + ''.join(f'</{t}>' for t in reversed(stack))
    s = re.sub(r'<lg\b[^>]*/>', '', s); s = re.sub(r'<l\b[^>]*sID[^>]*/>', '', s); s = re.sub(r'<l\b[^>]*eID[^>]*/>', '<br>', s)
    s = re.sub(r'<list>', '<ul>', s); s = re.sub(r'</list>', '</ul>', s)
    s = re.sub(r'<item\b[^>]*>', '<li>', s); s = re.sub(r'</item>', '</li>', s)
    s = re.sub(r'<(?!/?(?:i|b|a|br|ul|li)\b)[^>]+>', '', s)
    s = re.sub(r'(?<=[a-z])- (?=[a-z])', '-', s)            # "twenty- third" line-break residue
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'(<br>\s*)+$', '', s)
    return s

def paras(sec):
    parts = re.split(r'<div sID="[^"]*" type="x-p"/>', sec)
    for p in parts:
        p = re.sub(r'<div eID="[^"]*" type="x-p"/>', '', p)
        h = to_html(p)
        if re.sub(r'<[^>]+>|\s', '', h): yield h

def kind(title):
    t = title.upper()
    if 'EXPOSITION' in t: return 'verses'
    if 'EXPLANATORY' in t: return 'explanatory'
    if 'HINTS' in t: return 'hints'
    if t.startswith('WORK'): return 'works'
    return 'intro'

for c in range(1, 151):
    raw = raw_all[str(c)]['1']
    nv = nverses('Psa', c)
    pieces = SEC.split(raw)
    res = {'intro': '', 'verses': {}, 'explanatory': {}, 'hints': {}}
    intro, works = [], []
    first = pieces[0]
    if re.sub(r'<[^>]+>|\s', '', first): intro += [f'<p>{p}</p>' for p in paras(first)]
    phase = 'intro'
    for i in range(1, len(pieces), 2):
        title, body = pieces[i].strip(), pieces[i + 1]
        k = kind(title); ps = list(paras(body)); sub = None
        if k == 'intro' and phase in ('verses', 'explanatory', 'hints'):
            k, sub = phase, title              # a sub-heading inside the current section (e.g. TITLE. within the notes)
        elif k == 'intro' and not re.search(r'DIVISION|OVERVIEW', title, re.I):
            j = next((n for n, p in enumerate(ps) if VM.match(p)), None)
            if j is not None:   # exposition printed without its own heading (Ps 70)
                print('  untitled exposition in', c, title); intro.append(f'<h4>{H.escape(title.title().rstrip("."))}</h4>')
                intro += [f'<p>{p}</p>' for p in ps[:j]]; ps = ps[j:]; k = 'verses'
                title = None
        if k != 'intro': phase = k
        if k == 'intro':
            if not re.search(r'OVERVIEW|^Psalms? \d+$', title, re.I):
                intro.append(f'<h4>{H.escape(title.title().rstrip("."))}</h4>')
            intro += [f'<p>{p}</p>' for p in ps]
        elif k == 'works':
            works.append(f'<h4>{H.escape(title.capitalize().rstrip("."))}</h4>'); works += [f'<p>{p}</p>' for p in ps]
        else:
            cur = '0'; tgt = res[k]
            if sub: tgt['0'] = tgt.get('0', '') + f'<h4>{H.escape(sub.title().rstrip("."))}</h4>'
            for p in ps:
                m = VM.match(p)
                if m:
                    v = int(m.group(1))
                    if 1 <= v <= nv: cur = str(v)
                    else: bad_markers.append((c, k, p[:40]))
                elif WHOLE.match(p): cur = '0'
                tgt[cur] = tgt.get(cur, '') + f'<p>{p}</p>'
    res['intro'] = ''.join(intro)
    if works: res['works'] = ''.join(works)
    for k in ('verses', 'explanatory', 'hints'):
        res[k] = dict(sorted(res[k].items(), key=lambda kv: int(kv[0])))
        if not res[k]: del res[k]
        stats[k + '_keys'] += len(res.get(k, {}))
    stats['kjv_verses'] += nv
    stats['verses_covered'] += sum(1 for v in range(1, nv + 1) if str(v) in res.get('verses', {}))
    if '0' in res.get('verses', {}): stats['exposition_unkeyed_psalms'] += 1
    json.dump(res, open(f'{OUT}/{c}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(dict(stats)); print('bad refs', sum(bad_refs.values()), bad_refs.most_common(8)); print('bad markers', len(bad_markers), bad_markers[:8])
