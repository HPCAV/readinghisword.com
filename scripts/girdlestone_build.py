"""Build data/syn/girdlestone.json from the archive.org OCR of Girdlestone, Synonyms of the Old Testament, 2nd ed. (1897;
scan of the Grand Rapids reprint). The OCR loses the Hebrew (and most Greek) type; Girdlestone's transliterations survive and
are mapped to Strong's numbers through STEPBible transliterations. Usage: python3 -I girdlestone_build.py OCR.txt OUT.json"""
import sys, re, json, glob, difflib, collections, html as H
sys.path.insert(0, '/home/claude/rhw/scripts')
import syn_common as S
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
CHAPS = ['On Translation and Interpretation of Biblical Terms', 'The Names of God', 'The Names of Man', 'The Soul and the Spirit',
 'Heart, Will, Conscience and Understanding', 'Sin', 'Repentance, Conversion and Amendment', 'Perfection', 'Righteousness, Faith and Hope',
 'Grace, Mercy and Love', 'Redemption and Salvation', 'Atonement, Forgiveness and Acceptance', 'Purification and Baptism', 'Justification',
 'Sanctification and Anointing', 'Offerings and Altar', 'Word, Law and Covenant', 'Worship, Praise and Preach',
 'Temple, Tabernacle, Congregation and Church', 'Prophet, Priest, Elder and Minister', 'King, Judge and Punish', 'Nation and People',
 'Earth, World and Heaven', 'Destruction, Death and Hell', 'Satan and Tempter', 'Witchcraft, Divination and Soothsaying',
 'Idol, Grove and High Place', 'Eternal and Age to Come']
ROMAN = ['i','ii','iii','iv','v','vi','vii','viii','ix','x','xi','xii','xiii','xiv','xv','xvi','xvii','xviii','xix','xx','xxi','xxii','xxiii','xxiv','xxv','xxvi','xxvii','xxviii']
END = next(i for i, l in enumerate(L) if l.strip().startswith('INDEX OF SUBJECTS'))
chap_lines = [i for i, l in enumerate(L) if re.match(r'^\s*CHAPTER\s+[IVXL]+\.?\s*$', l) and i < END]
assert len(chap_lines) == 28, len(chap_lines)

# ---- Hebrew transliteration -> Strong's ----
HEB = {}
for f in glob.glob(f'{S.W}/H*.json'): HEB.update(json.load(open(f)))
def tnorm(s):
    s = s.lower()
    s = re.sub(r"[.\-’'‘ʼʽ`\s]", '', s)
    for a, b in (('th', 't'), ('kh', 'k'), (r'(?<=[aeiou])h$', ''), (r'(?<=.)y', 'i'), ('ph', 'p'), ('f', 'p'), ('v', 'b'), ('w', 'b'), ('q', 'k'), ('c(?!h)', 'k'), ('tz', 'ts'), ('j', 'y'), ('ee', 'i')):
        s = re.sub(a, b, s)
    s = re.sub(r'(.)\1', r'\1', s)
    return s
def skel(s): return re.sub(r'[aeiou]', '', s.replace('sh', 's'))
TR = collections.defaultdict(list); SK = collections.defaultdict(list)
for k, e in HEB.items():
    if not e.get('tr') or not k[1:5].isdigit(): continue
    n = tnorm(e['tr']); f = e.get('stats', {}).get('ot', 0)
    TR[n].append((f, k)); SK[skel(n)].append((f, k, n))
OVR = {'ra': 'H7451', 'el': 'H0410', 'sheret': 'H8334', 'sharat': 'H8334', 'ima': None, 'mn': None, 'metim': None, 'itim': None, 'mans': None, 'naot': None}
def heb_lookup(w):
    n = tnorm(w)
    if n in OVR: return OVR[n]
    if len(n) < 3: return None
    if n in TR: return max(TR[n])[1]
    c = SK.get(skel(n))
    if c:
        best = max(c, key=lambda x: (difflib.SequenceMatcher(None, n, x[2]).ratio(), x[0]))
        if difflib.SequenceMatcher(None, n, best[2]).ratio() >= 0.75: return best[1]
    return None
ENG2 = set(w for w in re.findall(r'\b[a-z]+\b', open('/home/claude/synsrc/ia/synonymsofnewtes0000rich.txt', encoding='utf-8').read()))
ENG = set(w for b in json.load(open('/home/claude/rhw/demo/data/meta.json'))['books'] for ch in json.load(open(f'/home/claude/rhw/demo/kjv/{b["id"]}.json')).values() for t in ch.values() for w in re.findall(r'\b[a-z]+\b', t))
NOT_HEB = {'ass', 'lxx', 'see', 'gr', 'heb', 'cf', 'comp', 'chald', 'syr', 'arab', 'vulg', 'ver', 'vers', 'note', 'esther', 'ezra', 'hosea', 'amos'}
TRANS = re.compile(r"(?<![A-Za-z])([’'‘]?[A-Za-z][a-z’'‘\-]{1,15})\s*\(([^()\s]{1,14}(?:\s?[—–-]\s?Ass[^()]{0,25})?)\)")
def hebrew_words(text):
    found = []
    for m in TRANS.finditer(text):
        w, inner = m.group(1), m.group(2)
        lw = w.lower().strip("’'‘")
        if re.match(r'^\d+\.?\s?\d|^\d{4}', inner) or lw in NOT_HEB or (lw in ENG and not w[0].isupper()) or len(lw) < 2: continue
        if (lw in ENG or lw in ENG2) and lw not in ('ish', 'adam', 'el', 'gibbor', 'tob', 'ruach', 'shem', 'chen', 'bara', 'nabi'):
            continue
        s = heb_lookup(w)
        found.append((w.strip("’'‘"), s))
    return found

# ---- body ----
HDR = re.compile(r'Testament\s+Synonyms|SYNONYMS|^\S{1,5}\]\s+[A-Z]|^\s*§\s*\d+\.?\s*\]|^\s*Cuap\.|\[cHap|\[Cuap|\[CHAP', re.I)
SEC = re.compile(r'^\s*[§$S8]\s*(\d{1,2})\.\s+(.+?)\s*$')
FN_START = re.compile(r"^\s*(?:[1-9]|[*†])\s+[A-Z‘'\"]")
def clean_lines(lines):
    out = []
    for l in lines:
        s = l.strip()
        if HDR.search(s) and len(s) < 70: out.append(''); continue
        if re.fullmatch(r'[\dIl|.,:;\s]{1,6}', s): out.append(''); continue
        out.append(l)
    return out
def paragraphs(lines):
    paras, cur = [], []
    for l in lines:
        if not l.strip():
            if cur: paras.append(cur); cur = []
        else: cur.append(l)
    if cur: paras.append(cur)
    return [S.dehyphen(p) for p in paras]
def merge(ps):
    out = []
    for p in ps:
        if out and (not re.search(r'[.!?:;’”\'")\]]$', out[-1]) or re.match(r'[a-z(]', p)):
            out[-1] = out[-1][:-1] + p if out[-1].endswith('-') and p[:1].islower() else out[-1] + ' ' + p
        else: out.append(p)
    return out
def fmt(t):
    return S.link_refs(H.escape(t, quote=False))

# pass 1: book-wide lexicon of transliterations that the text introduces with (Hebrew) in parentheses
LEX = {}
for w, st in hebrew_words(S.dehyphen(L[chap_lines[0]:END])):
    if st: LEX.setdefault(tnorm(w), st)
print('lexicon', len(LEX))
out = []; total = mapped = 0; unm = collections.Counter(); gaps = []
for ci, cl in enumerate(chap_lines):
    ce = chap_lines[ci + 1] if ci + 1 < len(chap_lines) else END
    body = clean_lines(L[cl + 1:ce])
    # skip the chapter-title lines (upper-case) right after CHAPTER
    k = 0
    while k < len(body) and (not body[k].strip() or (body[k].strip().upper() == body[k].strip() and not SEC.match(body[k]))): k += 1
    body = body[k:]
    # section starts
    starts = []; want = 1
    for j, l in enumerate(body):
        m = SEC.match(l)
        if m and int(m.group(1)) in (want, want + 1) and not re.search(r'\s[\dIl]{2,3}$', l.strip()):
            if int(m.group(1)) != want: gaps.append((ci + 1, want))
            starts.append((j, int(m.group(1)))); want = int(m.group(1)) + 1
    segs = []
    if not starts or starts[0][0] > 0: segs.append((None, 0, starts[0][0] if starts else len(body)))
    for q, (j, n) in enumerate(starts): segs.append((n, j, starts[q + 1][0] if q + 1 < len(starts) else len(body)))
    for n, a, b in segs:
        seg = body[a:b]
        if n:
            # heading may wrap to a second line (ends without a period)
            h = SEC.match(seg[0]).group(2); r = 1
            while not h.rstrip().endswith('.') and r < len(seg) and seg[r].strip() and len(seg[r].strip()) < 70 and r < 3: h += ' ' + seg[r].strip(); r += 1
            seg = seg[r:]; title = re.sub(r'\s+', ' ', h)
            title = title if title.endswith(' T.') else title.rstrip('.')
            for a, b2 in (('ELouiM', 'Elohim'), ('ELouim', 'Elohim'), ('Etoum', 'Elohim'), ('Exon', 'Elohim'), ('Lhe ', 'The ')): title = title.replace(a, b2)
        else: title = None
        ps = merge(paragraphs(seg))
        if not ps: continue
        text = ' '.join(ps)
        hw = hebrew_words(text)
        for m in re.finditer(r"(?<![A-Za-z’'])([A-Z][a-z’']{2,14})(?![A-Za-z])", text):
            t = tnorm(m.group(1))
            if m.group(1).lower() in ENG or m.group(1).lower() in ENG2: continue
            if t in LEX: hw.append((m.group(1), LEX[t]))
            elif t in TR and len(t) >= 4 and t not in OVR: hw.append((m.group(1), max(TR[t])[1]))
        total += len(hw); mapped += sum(1 for w, s in hw if s); unm.update(w for w, s in hw if not s)
        words = list(dict.fromkeys(s for w, s in hw if s))
        eid = f'c{ci+1}' + (f's{n}' if n else '')
        out.append({'id': eid, 'title': f'{ROMAN[ci].upper()}. {CHAPS[ci]}' + (f' — § {n}. {title}' if n else ''),
                    'html': ''.join(f'<p>{fmt(p)}</p>' for p in ps), 'words': words})
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print('entries', len(out), 'transliterations', total, 'mapped', mapped, 'gaps', gaps, 'refs', S.stats)
print('unmapped', len(unm), unm.most_common(80))
