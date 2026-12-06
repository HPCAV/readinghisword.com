"""Build data/syn/trench.json from the archive.org DLI OCR of Trench, Synonyms of the New Testament, 9th ed. (1880).
Usage: python3 -I trench_build.py OCR.txt OUT.json [--heads]"""
import sys, re, json, html as H
sys.path.insert(0, '/home/claude/rhw/scripts')
import syn_common as S
from ocr_collate import Collator
COLL = Collator(open(sys.argv[1].replace('in.ernet.dli.2015.20778', 'synonymsofnewtes0000rich'), encoding='utf-8').read(), open(sys.argv[1], encoding='utf-8').read())
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
# 1-based start lines of § i .. § cvii, located by hand from the OCR (headings are noisy: "§ xil,", "ᾧ vill.", "Slv.")
STARTS = [1312, 1596, 1734, 1829, 1931, 2123, 2332, 2421, 2599, 2802, 2932, 3085, 3261, 3340, 3452, 3649, 3862, 3966, 4236, 4383,
          4502, 4597, 4763, 4910, 5030, 5139, 5335, 5556, 5657, 5957, 6154, 6203, 6351, 6590, 6816, 6935, 7043, 7247, 7350, 7602,
          7726, 7810, 8051, 8229, 8359, 8490, 8640, 8869, 9235, 9399, 9560, 9771, 9879, 10090, 10177, 10260, 10490, 10630, 10667, 10908,
          11178, 11308, 11469, 11639, 11728, 11811, 12256, 12419, 12519, 12774, 13030, 13226, 13351, 13489, 13636, 13847, 13988, 14253, 14517, 14658,
          14812, 14924, 15029, 15107, 15280, 15430, 15494, 15647, 15957, 16079, 16197, 16426, 16620, 16792, 16973, 17143, 17269, 17389, 17481, 17617,
          17718, 17828, 17904, 18042, 18138, 18249, 18368]
END = 18576
# § cvii's numbered short articles (line, headwords from the contents list, OCR-corrected)
SUB107 = [18376, 18397, 18411, 18419, 18441, 18448, 18456, 18464, 18473, 18483, 18491, 18501, 18514, 18519, 18534, 18554, 18567]
HEAD107 = ['ἐλπίς, πίστις', 'πρεσβύτης, γέρων', 'φρέαρ, πηγή', 'σχίσμα, αἵρεσις', 'μακροθυμία, πραότης', 'ἀνάμνησις, ὑπόμνησις',
           'φόρος, τέλος', 'τύπος, ἀλληγορέω', 'λοιδορέω, βλασφημέω', 'ὀφείλω, δεῖ', 'πραΰς|G4239, ἡσύχιος', 'θεμελιόω, ἑδραῖος',
           'θνητός, νεκρός', 'ἔλεος, οἰκτιρμός', 'ψιθυριστής, κατάλαλος', 'ἄχρηστος, ἀχρεῖος', 'νομικός, νομοδιδάσκαλος, γραμματεύς']
assert len(STARTS) == 107 and STARTS == sorted(STARTS)
ROMANS = [None] + ['i','ii','iii','iv','v','vi','vii','viii','ix','x']
def toroman(n):
    out = ''
    for v, s in [(100,'c'),(90,'xc'),(50,'l'),(40,'xl'),(10,'x'),(9,'ix'),(5,'v'),(4,'iv'),(1,'i')]:
        while n >= v: out += s; n -= v
    return out
G = re.compile(r'[Ͱ-Ͽἀ-῿]')
# OCR misreadings of headwords (Greek read as Latin letters, or garbled Greek) -> intended lemma
FIX = json.load(open('/home/claude/rhw/scripts/trench_fix.json'))
idx, info = S.lemma_index('G'); keys = list(idx)

def heading(i):
    h = L[i].strip(); j = i + 1
    while h.endswith((',', '-')) and j < len(L):
        if L[j].strip(): h = h.rstrip('-') + (' ' if h.endswith(',') else '') + L[j].strip()
        j += 1
    h = re.sub(r'^\S{0,3}\s*[^\sͰ-Ͽἀ-῿“"]{0,10}[.,\]]?\s+', '', h, count=1) if not G.match(h[:1]) else h
    return h, j

def words_of(h):
    toks = [t.strip() for t in re.split(r'[,.;()·]|\s—', h) if t.strip()]
    out = []
    for t in toks:
        t = t.strip('“”"‘’\'- ')
        if not t or len(t) > 30: continue
        for t2 in (FIX[t] if t in FIX else t).split('|'):
            if not t2: continue
            s, r = S.lookup(t2, idx, keys)
            out.append((t2, s, r))
    return out

HDR = re.compile(r'TESTAMENT|N[O0]NYMS|NONYM', re.I)
FN_START = re.compile(r"^\s*(?:[1-9]|[‘'’*†!])\s+(?!\d)\S")
def page_blocks(lines):
    """split a section's raw lines into pages (running headers dropped)."""
    pages, cur = [], []
    for l in lines:
        if HDR.search(l) and len(l.strip()) < 70: pages.append(cur); cur = []; continue
        cur.append(l)
    pages.append(cur); return pages
def split_footnotes(pg):
    n = len(pg)
    for k in range(1, n):
        if not pg[k - 1].strip() and FN_START.match(pg[k]) and not re.match(r'^\s*\d+\.\s', pg[k]):
            body_lines = sum(1 for x in pg[:k] if x.strip())
            if body_lines >= 4 or k > n * 0.3: return pg[:k], pg[k:]
    return pg, []
def paragraphs(lines):
    paras, cur = [], []
    for l in lines:
        s = l.strip()
        if not s or (len(s) <= 3 and not G.search(s) and not s[0].isdigit()) or re.fullmatch(r'[\d\s.,:;‘’\'"]+', s):
            if cur: paras.append(cur); cur = []
            continue
        cur.append(l)
    if cur: paras.append(cur)
    return [S.dehyphen(p) for p in paras]
def fmt(t):
    t = COLL.fix(t)
    t = H.escape(t, quote=False)
    t = S.link_refs(t)
    t = re.sub(r'‘([^‘’]{1,400})’', r'‘\1’', t)
    return t

def section_html(lines):
    body, notes = [], []
    for pg in page_blocks(lines):
        b, f = split_footnotes(pg)
        ps = paragraphs(b)
        if body and ps and (not re.search(r'[.!?:;’”\'")\]]$', body[-1]) or re.match(r'[a-zα-ω(]', ps[0])):
            body[-1] = body[-1] + (' ' if not body[-1].endswith('-') else '') + ps[0] if not body[-1].endswith('-') else body[-1][:-1] + ps[0]
            ps = ps[1:]
        body += ps
        fs = paragraphs(f)
        # a footnote continued from the previous page starts without a marker
        for x in fs:   # a note paragraph without a marker continues the previous note (across lines or pages)
            if notes and not FN_START.match(x): notes[-1] = notes[-1][:-1] + x if notes[-1].endswith('-') and x[:1].islower() else notes[-1] + ' ' + x
            else: notes.append(x)
    h = ''.join(f'<p>{fmt(p)}</p>' for p in body)
    if notes: h += '<div class="notes">' + ''.join(f'<p class="fn">{fmt(n)}</p>' for n in notes) + '</div>'
    return h, body, notes

def disp(word, strong):
    if strong and strong in info and S.norm(info[strong]['lemma'].split(',')[0]) == S.norm(word): return info[strong]['lemma'].split(',')[0].strip()
    return word

if '--heads' not in sys.argv:
    out = []; miss = []; allw = 0; mapped = 0
    bounds = STARTS + [END]
    for n in range(107):
        st, en = bounds[n] - 1, bounds[n + 1] - 1
        h, j = heading(st)
        ws = [(t, s) for t, s, r in words_of(h)]
        rn = toroman(n + 1)
        if n + 1 == 107:   # the closing miscellany: numbered short articles -> separate entries
            lines = L[j:en]
            keep = [x - 1 - j for x in SUB107]
            intro_h, _, _ = section_html(lines[:keep[0]])
            out.append({'id': 's107', 'title': f'§ cvii. Other synonyms', 'html': intro_h, 'words': []})
            for q, k in enumerate(keep):
                seg = lines[k:(keep[q + 1] if q + 1 < len(keep) else len(lines))]
                ws2 = [(t.split('|')[0], t.split('|')[1] if '|' in t else S.lookup(t, idx, keys)[0]) for t in HEAD107[q].split(', ')]
                allw += len(ws2); mapped += sum(1 for t, s in ws2 if s); miss += [(f'107.{q+1}', t) for t, s in ws2 if not s]
                hh, _, _ = section_html(seg)
                out.append({'id': f's107-{q+1}', 'title': f'§ cvii. {q+1}. ' + ', '.join(disp(t, s) for t, s in ws2), 'html': hh,
                            'words': sorted({s for t, s in ws2 if s})})
            continue
        hh, body, notes = section_html(L[j:en])
        allw += len(ws); mapped += sum(1 for t, s in ws if s); miss += [(n + 1, t) for t, s in ws if not s]
        out.append({'id': f's{n+1}', 'title': f'§ {rn}. ' + ', '.join(disp(t, s) for t, s in ws), 'html': hh,
                    'words': list(dict.fromkeys(s for t, s in ws if s))})
    json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
    print('ocr fixes', sum(COLL.fixed.values()), COLL.fixed.most_common(40)); print('entries', len(out), 'headwords', allw, 'mapped', mapped, 'unmapped', miss, 'refs', S.stats)
