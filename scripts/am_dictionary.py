"""Amharic Bible Dictionary, Bible Society of Ethiopia, 6th ed. (1992 E.C. / 2000), text only (no pictures or maps), published at
Dick Clark's direction (Dec 30, 2026) with credit to the Society. NOT CC0. Cleaned text -> data/dict/d-am/, merged with Door43's translationWords.
Input: a pickle of articles made by the scan-cleaning scripts: [{h, l: [{t: line text, para: bool}]}].
Run: python3 -u scripts/am_dictionary.py <articles.pkl> <folder with refs.py> <aquifer x> <btt/d> <bibles> <study dir> <out dir>"""
import sys, re, pickle, html
ART, RD = sys.argv[1:3]; sys.path.insert(0, RD)
from refs import AB, NOCH, book, ok
import lib
BSE = pickle.load(open(ART, 'rb'))
sys.argv = [sys.argv[0]] + sys.argv[3:]
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import open_resources as O
E_ = '\u1200-\u135a'
O.CREDIT['bse'] = 'የመጽሐፍ ቅዱስ መዝገበ ቃላት፣ 6ኛ እትም፣ 1992 ዓ.ም. · © የኢትዮጵያ መጽሐፍ ቅዱስ ማኅበር (Bible Society of Ethiopia), አዲስ አበባ'
EXP = [(r'አብ\.? ?ክ\.', 'አብያተ ክርስቲያናት'), (r'ቤ\.? ?ክ\.', 'ቤተ ክርስቲያን'), (r'መ\. ?ቅ\.', 'መጽሐፍ ቅዱስ'), (r'ብ\.? ?ኪ\.', 'ብሉይ ኪዳን'), (r'አ\. ?ኪ\.', 'አዲስ ኪዳን'),
       (r'ከ?ክ\.? ?በ\.', 'ከክርስቶስ ልደት በፊት'), (r'ኪ\. ?ሜ\.', 'ኪሎ ሜትር'), (r'እ\. ?ኤ\. ?አ\.', 'እንደ ኤሮፓ አቈጣጠር'), (r'እ\. ?ኢ\. ?አ\.', 'እንደ ኢትዮጵያ አቈጣጠር')]
def clean(t):
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(rf'(?<=\d) ?፥ ?(?=\d)', '፥', t)
    t = re.sub(r'(?<=፥)(\d+) ?([:\-]) ?(?=\d)', r'\1\2', t); t = re.sub(r'(?<=[:\-]\d) ?([:\-]) ?(?=\d)', r'\1', t)
    for a, b in EXP: t = re.sub(rf'(?<![\u1200-\u135a.])([በከለየስእ]?(?:ስለ|እንደ|እስከ|ወደ)?){a}(?=[{E_}]?)', lambda m: m[1] + b, t) if b != 'ከክርስቶስ ልደት በፊት' else re.sub(rf'(?<![{E_}.]){a}', b, t)
    t = re.sub(rf'(?<![{E_}])ይመ\.?(?![{E_}])', 'ይመልከቱ', t)
    t = re.sub(rf'(?<![{E_}])ም\. ?(?=\d)', 'ምዕራፍ ', t); t = re.sub(rf'(?<![{E_}])([በከ]?)ቍ\. ?(?=\d)', r'\1ቍጥር ', t)
    t = re.sub(rf'\(?(?<![{E_}])ካ\. ?\d+ ?[{E_}]?\)?[።፤]?', '', t)                      # map references: the maps are not here
    t = re.sub(rf'(?<=[፤።፥])(?=[{E_}«(])', ' ', t); t = re.sub(r'\s+([፤።፥»)])', r'\1', t); t = re.sub(r'([(«])\s+', r'\1', t)
    t = re.sub(r'ይመልከቱ[.።]*', 'ይመልከቱ።', t); t = re.sub(r'።\s*።', '።', t)
    return re.sub(r'\s+', ' ', t).strip()
VR = r'\d{1,3}፥\d{1,3}(?:-\d{1,3}፥\d{1,3}(?!\d)|[:\-]\d{1,3}(?!\d*፥))*(?!\d)'
TOK = re.compile(rf'(?P<b>(?:[123] ?)?[{E_}][{E_}.]{{0,8}}\.?) ?(?P<r>{VR})|(?P<o>{VR})')
PRE = re.compile(r'^(?:እስከ|ስለ|እንደ|ወደ|[በከለየ])(?=.)')
def link(t, dflt, rs, st):
    out = []; i = 0; cur = None; end = -1
    for m in TOK.finditer(t):
        b = None
        if m['b']:
            w = m['b'].strip().strip('.'); b = book(w) if (len(w) <= 6) else None; pre = ''
            if not b:
                w2 = PRE.sub('', w); b = book(w2) if w2 != w and len(w2) <= 6 else None; pre = w[:len(w) - len(w2)] if b else ''
            r = m['r']
        else: r = m['o']; pre = ''
        gap = t[end:m.start()] if end >= 0 else 'x'
        shown = b
        if not b: b = cur if end >= 0 and re.fullmatch(r'[\s፤፥,።()እና]*', gap) else dflt if not m['b'] or dflt else None
        if not b: st['no book'] += 1; continue
        c, vs = r.split('፥', 1); parts = re.findall(r'([:\-]?)(\d+(?:፥\d+)?)', vs); links = []; c = int(c); a = None
        good = True; seq = []
        for sep, x in parts:
            if '፥' in x: c2, v2 = map(int, x.split('፥')); seq[-1] = seq[-1][:2] + (c2, v2)
            elif sep == '-': seq[-1] = seq[-1][:2] + (seq[-1][2], int(x))
            else: seq.append((c, int(x), c, int(x)))
        good = all(ok(b, q[0], q[1]) and ok(b, q[2], q[3]) and (q[2], q[3]) >= (q[0], q[1]) for q in seq)
        if not good: st['bad verse'] += 1; st[('bad', b, r)] += 1; cur = b; end = m.end(); continue
        ID = AB[b]
        for q in seq: rs.append((ID,) + q)
        q = seq[0]; z = seq[-1] if len(seq) > 1 and all(seq[k][1] == seq[k - 1][3] + 1 for k in range(1, len(seq))) else q
        d = f'{ID}.{q[0]}.{q[1]}' + (f'-{ID}.{z[2]}.{z[3]}' if (z[2], z[3]) != (q[0], q[1]) else '')
        name = (shown + ('.' if shown not in ('ኢያሱ', 'ሩት', 'ኢዮብ', 'ሆሴዕ', 'አሞጽ', 'ዮናስ', 'ናሆም', 'ሐጌ', 'ሮም', 'ቲቶ', 'ፊልሞና', 'ይሁዳ') else '') + ' ') if shown else (m['b'] + ' ' if m['b'] else '')
        if not shown and m['b']: out.append(t[i:m.start()] + name); name = ''
        else: out.append(t[i:m.start()] + pre)
        out.append(f'<a class="ref" data-r="{d}" href="#/{O.SLUG[ID]}/{q[0]}/{q[1]}">{name}{r}</a>'); i = m.end(); cur = b; end = i; st['linked'] += 1
    return ''.join(out) + t[i:]
import collections
NAMES = {'ማቴዎስ': 'ማቴ', 'ማርቆስ': 'ማር', 'ሉቃስ': 'ሉቃ', 'የሐዋርያት': 'ሐ.ሥ', 'ሐዋርያት': 'ሐ.ሥ', 'ዘፍጥረት': 'ዘፍ', 'ዘጸአት': 'ዘጸ', 'ዘሌዋውያን': 'ዘሌ', 'ዘኍልቍ': 'ዘኍ', 'ዘኍልቁ': 'ዘኍ', 'ዘዳግም': 'ዘዳ', 'ኢያሱ': 'ኢያሱ', 'መሳፍንት': 'መሳ',
 'ሩት': 'ሩት', 'ዕዝራ': 'ዕዝ', 'ነህምያ': 'ነህ', 'አስቴር': 'አስ', 'ኢዮብ': 'ኢዮብ', 'ምሳሌ': 'ምሳ', 'መክብብ': 'መክ', 'መኃልየ': 'መ.መ', 'ኢሳይያስ': 'ኢሳ', 'ሰቆቃወ': 'ሰ.ኤ', 'ኤርምያስ': 'ኤር', 'ሕዝቅኤል': 'ሕዝ', 'ዳንኤል': 'ዳን', 'ሆሴዕ': 'ሆሴዕ',
 'ኢዩኤል': 'ኢዩ', 'አሞጽ': 'አሞጽ', 'ዮናስ': 'ዮናስ', 'ሚክያስ': 'ሚክ', 'ናሆም': 'ናሆም', 'ዕንባቆም': 'ዕን', 'ሶፎንያስ': 'ሶፎ', 'ሐጌ': 'ሐጌ', 'ዘካርያስ': 'ዘካ', 'ሚልክያስ': 'ሚል', 'ሮሜ': 'ሮም', 'ሮም': 'ሮም', 'ገላትያ': 'ገላ', 'ኤፌሶን': 'ኤፌ',
 'ፊልጵስዩስ': 'ፊል', 'ቆላስይስ': 'ቆላ', 'ቲቶ': 'ቲቶ', 'ዕብራውያን': 'ዕብ', 'ያዕቆብ': 'ያዕ', 'ራእይ': 'ራእ'}
KIND = re.compile('ወንጌል|ትንቢት|መጽሐፈ|ኦሪት|መልእክት|ሰቆቃወ|መኃልየ|የሐዋርያት ሥራ|የዮሐንስ ራእይ')
def dbook(h):
    if not KIND.search(h): return None
    if 'ወንጌል' in h and 'ዮሐንስ' in h: return 'ዮሐ'
    for n, b in NAMES.items():
        if re.search(rf'(?:^|[ የዘበለ፥]){n}', h): return b
    m = re.search(r'([12])', h)
    if m:
        for n, b in (('ሳሙኤል', 'ሳሙ'), ('ነገሥት', 'ነገ'), ('ዜና', 'ዜ.መ'), ('ቆሮንቶስ', 'ቆሮ'), ('ተሰሎንቄ', 'ተሰ'), ('ጢሞቴዎስ', 'ጢሞ'), ('ጴጥሮስ', 'ጴጥ')):
            if n in h: return m[1] + b
def items():
    st = collections.Counter(); H = {}; out = []
    for a in BSE: H.setdefault(re.sub(r'\s+', ' ', a['h']), None)
    key = lambda h: re.sub(rf'[^{E_}]', '', h)
    K = {}
    for h in H:
        K.setdefault(key(h), h)
        if h.startswith('የ'): K.setdefault(key(h[1:]), h)
    for a in BSE:
        paras = []
        for l in a['l']:
            if l['para'] or not paras: paras.append(l['t'])
            else: paras[-1] += ' ' + l['t']
        h = re.sub(r'\s+', ' ', a['h']).strip(); h = h.rstrip(')') if h.count(')') > h.count('(') else h; rs = []; body = []
        dflt = dbook(h)
        if dflt: st['book article'] += 1; print(h, '=', dflt)
        for k, p in enumerate(paras):
            if k == 0:
                m = re.match(r'^[^፤]{1,60}?፤\s*', p)
                if m and len(m[0]) <= len(a['h']) + 8: p = p[m.end():]
                elif p.startswith(a['h']): p = p[len(a['h']):].lstrip(' ፤፥.')
            p = html.escape(clean(p), quote=False)
            if not p: continue
            p = link(p, dflt, rs, st)
            def see(m):
                t = K.get(key(m[1]))
                if t and t != h: st['see'] += 1; return f'«<a href="#" class="dict" data-u="bse|{t}">{m[1]}</a>»'
                return m[0]
            p = re.sub(r'«([^»<]{2,40})»(?=(?:[፥፤,\s]*(?:እና\s*)?«[^»]*»)*[^«]{0,12}ይመልከቱ)', see, p)
            body.append(f'<p>{p}</p>')
        if body: out.append((h, h, ''.join(body), rs))
    print({k: v for k, v in st.items() if isinstance(k, str)}); print([k[1:] for k in st if isinstance(k, tuple)][:80])
    return out
def everywhere(arts):
    """add the verses where a headword stands in the Amharic Bibles (up to 250), so that names are linked even where the article cites only a chapter"""
    import json
    V = collections.defaultdict(set)
    for d in O.BIBLES['am']:
        for b in O.IDS:
            for c, vs in json.load(open(f'{O.BIB}/{d}/{b}.json', encoding='utf-8')).items():
                if c.isdigit():
                    for v, x in vs.items():
                        if v.isdigit():
                            for w in re.findall(rf'[{E_}]+', re.sub('<[^>]+>', '', str(x))): V[w].add((b, int(c), int(v)))
    n = 0
    for u, h, body, rs in arts:
        for w in [x.strip() for x in re.split('[፥(),]', h)]:
            if not re.fullmatch(rf'[{E_}]{{3,}}', w): continue
            got = set().union(*[V.get(w + s, set()) for s in ('', 'ን', 'ም', 'ና')])
            if len(got) <= 250: n += len(got); rs.extend((b, c, v, c, v) for b, c, v in sorted(got))
    print('headwords found in', n, 'verses'); return arts
if __name__ == '__main__':
    U = O.D43 + '/../u'
    O.build_dict('am', [('bse', everywhere(items())), ('tw', O.ts_tw(U, 'am', 'burje_duroble_tw.0'))])
