# Builds Alexander Maclaren's "Expositions of Holy Scripture" sermon pages from the Project Gutenberg
# HTML editions in /home/claude/sermons2/src/maclaren/pg<N>.html (original wording; untrusted input).
#
#   python3 -I scripts/sermons_maclaren.py
#
# Writes /home/claude/rhw/demo/sermons/maclaren-<n>.html, demo/sermons/maclaren.html (index),
# demo/data/sermons2/maclaren/<book-slug>.json and /home/claude/sermons2/work/maclaren-report.json.
import sys, os, re, json, html, difflib, shutil
sys.path.insert(0, '/home/claude/rhw/scripts')
import sermons as S  # reuse parse_refs, labels, page template
S._al('Eph', 'Ephes'); S._al('Php', 'Philipp', 'Phil'); S._al('Col', 'Coloss'); S._al('Gal', 'Galat'); S._al('Jdg', 'Judges', 'Jud'.upper())
S._al('Ecc', 'Eccles', 'Eccl'); S._al('Sng', 'Cant', 'Canticles'); S._al('Lam', 'Lament'); S._al('Hab', 'Habak'); S._al('Zec', 'Zechar')

SRC = '/home/claude/sermons2/src/maclaren'
OUTP = '/home/claude/rhw/demo/sermons'
OUTD = '/home/claude/rhw/demo/data/sermons2/maclaren'
WORK = '/home/claude/sermons2/work'
AUTHOR = 'Alexander Maclaren'

# Gutenberg volumes, in Bible order: (ebook no., short label used in index/meta)
VOLS = [(7069, 'Genesis–Numbers'), (8068, 'Deuteronomy–2 Kings 7'), (7883, '2 Kings 8–Ecclesiastes'), (7925, 'Psalms'),
        (8069, 'Isaiah and Jeremiah'), (15836, 'Ezekiel–Matthew 8'), (7351, 'Matthew 9–28'), (8071, 'Mark'), (8200, 'Luke'),
        (8070, 'John 1–14'), (8381, 'John 15–21'), (8397, 'Acts'), (13601, 'Romans–2 Corinthians 5'),
        (21190, '2 Corinthians–1 Timothy'), (24674, 'Ephesians; Peter; John')]

ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
def rom(s):
    s = s.lower(); n = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]; n += -v if i + 1 < len(s) and ROMAN[s[i + 1]] > v else v
    return n

def arabize(s):
    """'Genesis i. 26--ii. 3' -> 'Genesis 1:26-2:3'; 'Psalm xxiii.' -> 'Psalm 23'."""
    s = html.unescape(s)
    s = re.sub(r'\b(?:R\.\s?V\.?|A\.\s?V\.?|marg\.?|margin|Rev\.\s?Ver\.?|etc\.?|ff?\.)(?=\W|$)', '', s)
    s = s.replace('—', '-').replace('–', '-').replace('‒', '-').replace('--', '-')
    s = re.sub(r'(?<=\.\s)I(?=\.?\s*$)', '1', s)
    s = re.sub(r'^(\s*(?:[123]\s*)?[A-Za-z]+),', r'\1', s)
    s = re.sub(r'(?<=[\s\-,.])[lI](?=\d)', '1', s)                    # OCR 'l6' -> 16
    s = re.sub(r'(?<=\d)[lI](?=\b)', '1', s)
    s = re.sub(r'(?<=[A-Za-z.] )(\d+)\.\s?(\d+)', r'\1:\2', s)
    s = re.sub(r'\b([ivxlc]+)\.?,?\s*(\d+)', lambda m: f'{rom(m.group(1))}:{m.group(2)}', s)
    s = re.sub(r'\b([ivxlc]+)\b\.?', lambda m: str(rom(m.group(1))), s)   # chapter-only, lower-case numerals only
    s = re.sub(r'\b(?:St\.|Saint)\s+', '', s)
    s = re.sub(r'\b([A-Z])([A-Z]{2,})\b', lambda m: m.group(0) if re.fullmatch('[IVXLC]+', m.group(0)) else m.group(1) + m.group(2).lower(), s)
    s = re.sub(r'\bCanticles\b', 'Song of Solomon', s)
    return s

def refs_of(s):
    a = arabize(s)
    r = S.parse_refs(a)
    return S.merge_refs(r), a

def norm(s): return re.sub(r'[^A-Z0-9]', '', html.unescape(s).upper().replace('’', "'"))

# ---------- HTML -> blocks ----------
KEEP = {'i': 'em', 'em': 'em', 'b': 'strong', 'strong': 'strong', 'sup': 'sup', 'sub': 'sub'}
def inline(h):
    h = re.sub(r'<br\s*/?>', '\n', h, flags=re.I)
    def tag(m):
        close, name = m.group(1), m.group(2).lower()
        t = KEEP.get(name)
        return f'<{close}{t}>' if t else ''
    h = re.sub(r'<(/?)([a-zA-Z0-9]+)\b[^>]*>', tag, h)
    h = html.escape(html.unescape(h), quote=False).replace('&lt;', '<').replace('&gt;', '>')  # keep our own tags
    h = re.sub(r'<(?!/?(?:em|strong|sup|sub)>)', '&lt;', h)
    lines = [' '.join(l.split()) for l in h.split('\n')]
    h = '\n'.join(l for l in lines if l)
    h = h.replace('--', '—')
    h = re.sub(r'\s*\[Pg \d+\]', '', h)
    h = re.sub(r'<(em|strong)>\s*</\1>', '', h)
    return h.strip()

def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h)).replace('\n', ' ').strip()

def blocks(path):
    t = open(path, encoding='utf-8').read()
    a = t.find('*** START'); z = t.find('*** END')
    t = t[a:z if z > 0 else None]
    t = re.sub(r'<(?:div|section|header|footer)[^>]*class="[^"]*pg-boilerplate.*?</(?:div|section|header|footer)>', '', t, flags=re.S)
    out = []
    for m in re.finditer(r'<(h[1-6]|p|pre|blockquote)\b([^>]*)>(.*?)</\1>', t, re.S | re.I):
        tg, attr, inner = m.group(1).lower(), m.group(2), m.group(3)
        if tg == 'blockquote':  # paragraphs inside a blockquote: mark them indented
            for p in re.findall(r'<p\b[^>]*>(.*?)</p>', inner, re.S) or [inner]:
                h = inline(p)
                if h: out.append(('p', True, h))
            continue
        h = inline(inner)
        if not h: continue
        ind = bool(re.search(r'margin-left:\s*[1-9]', attr)) or 'blockquote' in attr or tg == 'pre'
        out.append((tg if tg[0] == 'h' else 'p', ind, h))
    # blockquote regex above may have double-captured inner <p>; drop exact consecutive duplicates
    ded = []
    for b in out:
        if ded and ded[-1][2] == b[2]: continue
        ded.append(b)
    return ded

ENTRY_RE = re.compile(r"\s*([^()]*?[A-Z][^()a-z]*?)\s*\(([^()]*?(?:\b[ivxlc]+\b|\d)[^()]*)\)")

def is_contents_head(h): return re.sub(r'[^A-Z ]', '', plain(h).upper()).strip() in ('CONTENTS', 'TABLE OF CONTENTS')

def is_book_head(h):
    t = plain(h).upper()
    toks = re.sub(r'\b(?:THE|BOOKS?|OF|ST|SAINT|GOSPELS?|EPISTLES?|ACCORDING|TO|AND|CHAPTERS?|[IVXLC]+\s+TO\s+[IVXLC]+|END)\b\.?|[,;.]', ' ', t).split()
    toks = [x for x in toks if x not in ('FIRST', 'SECOND', 'THIRD', 'I', 'II', 'III', '1', '2', '3')] or toks
    i = 0; ok = bool(toks)
    while i < len(toks):
        tk = {'FIRST': '1', 'SECOND': '2', 'THIRD': '3', 'I': '1', 'II': '2', 'III': '3'}.get(toks[i], toks[i])
        if tk in '123' and i + 1 < len(toks) and S.book_of(tk + ' ' + toks[i + 1]): i += 2; continue
        if S.book_of(tk) and len(tk) > 2: i += 1; continue
        ok = False; break
    if ok: return True
    if len(t.split()) > 9: return False
    t = re.sub(r';.*$|\bCHAP(?:TER)?S?\.?.*$|\bVOLUME\b.*$', '', t)
    t = re.sub(r'\b(?:THE|BOOK|OF|ST|SAINT|GOSPEL|EPISTLES?|ACCORDING|TO|AND)\b\.?', ' ', t)
    t = re.sub(r'\bFIRST\b', '1', re.sub(r'\bSECOND\b', '2', re.sub(r'\bTHIRD\b', '3', t)))
    t = re.sub(r'\bIII\b', '3', re.sub(r'\bII\b', '2', re.sub(r'\bI\b', '1', t)))
    t = ' '.join(t.replace('.', ' ').split())
    return bool(t) and S.book_of(t) is not None

def parse_volume(no):
    B = blocks(f'{SRC}/pg{no}.html')
    entries = []          # dicts: title, refstr, contents order
    used = set()
    i = 0
    while i < len(B):
        tg, ind, h = B[i]
        if tg[0] == 'h' and is_contents_head(h):
            used.add(i); j = i + 1; region = []
            while j < len(B):
                tg2, _, h2 = B[j]
                if tg2[0] == 'h' and region and any(norm(e['title']) == norm(plain(h2)) for e in region): break
                if tg2[0] == 'h' and not is_contents_head(h2):
                    txt = plain(h2)
                    if txt.upper() == txt and re.search('[A-Z]{3}', txt): region.append(dict(title=txt, refstr='', head=True))
                elif tg2 == 'p':
                    txt = plain(h2)
                    ms = list(ENTRY_RE.finditer(txt))
                    if ms:
                        for m in ms: region.append(dict(title=m.group(1).strip(' ,;'), refstr=m.group(2)))
                    elif txt.upper() == txt and re.search('[A-Z]{3}', txt) and len(txt) < 120:
                        region.append(dict(title=txt, refstr=''))
                    elif len(txt) > 200: break  # ran into body text: contents ended without a heading match
                used.add(j); j += 1
            entries += region; i = j; continue
        i += 1
    entries = [e for e in entries if not (e.get('head') and is_book_head(e['title'])) and not re.match(r'(?i)by\s|part\s+\d|expositions of', e['title'])]
    # match entries to body headings, in order
    heads = [k for k, b in enumerate(B) if b[0][0] == 'h' and k not in used]
    if len(entries) < 10:   # no usable contents: every heading of the commonest level that isn't a book/contents heading
        import collections
        lvl = collections.Counter(B[k][0] for k in heads).most_common(1)[0][0]
        entries = [dict(title=plain(B[k][2]), refstr='') for k in heads if B[k][0] == lvl and not is_book_head(B[k][2])
                   and not is_contents_head(B[k][2]) and not re.match(r'(?i)by\s|part\s+\d', plain(B[k][2])) and not re.fullmatch(r'[IVXLC]+\.?|EXPOSITIONS OF HOLY SCRIPTURE.*|ALEXANDER MACLAREN.*', plain(B[k][2]).upper())]
    # candidate starts: headings, plus short paragraphs that begin with an upper-case title (some volumes set titles as <p>)
    cands = sorted(set(heads) | {k for k, bb in enumerate(B) if bb[0] == 'p' and k not in used and len(plain(bb[2])) < 260
                                 and re.match(r"[A-Z'‘’\-—,.:;!? ]{6,}", plain(bb[2]))})
    def close(nh, ne):
        if nh == ne: return 3
        bh, be = re.sub(r'[IVXLC]+$', '', nh), re.sub(r'[IVXLC]+$', '', ne)
        if bh == be and len(bh) > 6: return 0   # numbered parts must match exactly
        for x, y in ((nh, ne), (ne, nh)):
            if len(y) > 6 and x.startswith(y) and not re.fullmatch(r'[IVXLC]*', x[len(y):]): return 2
        if len(ne) > 7 and difflib.SequenceMatcher(None, nh, ne).ratio() > 0.9: return 1
        return 0
    pos = 0; starts = []; missing = []
    for e in entries:
        ne = norm(e['title']); best = None
        win = cands[pos:pos + 25]
        for lvl in (3, 2, 1):
            for ci, hk in enumerate(win):
                bb = B[hk]
                nh = norm(plain(bb[2]))
                if bb[0] == 'p':  # paragraph title: compare its leading upper-case run only
                    m = re.match(r"[A-Z0-9'‘’\-—,.:;!? ]+", plain(bb[2])); nh = norm(m.group(0)) if m else ''
                    if close(nh, ne) < 3 and not nh.startswith(ne): continue
                    if lvl < 3: continue
                    best = hk; break
                if (heads and hk in heads and close(nh, ne) >= lvl) and (lvl > 1 or ci < 4): best = hk; break
            if best is not None: break
        if best is None: missing.append(e); continue
        pos = cands.index(best) + 1
        starts.append((best, e))
    # unmatched headings at the sermon level (titles that differ from the contents) also start sermons
    import collections
    hl = collections.Counter(B[k][0] for k, _ in starts if B[k][0][0] == 'h').most_common(1)
    if hl:
        got = {k for k, _ in starts}
        first = min(got)
        for k in heads:
            if k > first and k not in got and B[k][0] == hl[0][0] and not is_book_head(B[k][2]) and not is_contents_head(B[k][2]) \
               and not re.fullmatch(r'[IVXLC]+\.?|PART\s+\d+|EXPOSITIONS OF HOLY SCRIPTURE.*|ALEXANDER MACLAREN.*', plain(B[k][2]).upper()) \
               and re.search('[A-Z]{3}', plain(B[k][2])) and plain(B[k][2]).upper() == plain(B[k][2]):
                starts.append((k, dict(title=plain(B[k][2]), refstr='', extra=True)))
        starts.sort(key=lambda x: x[0])
    # contents entries whose heading is missing from the body: start them at their Scripture text if it can be found
    got = sorted(k for k, _ in starts)
    for e in list(missing):
        r = refs_of(e['refstr'])[0] if e['refstr'] else []
        if not r: continue
        for k, bb in enumerate(B):
            if k in used or bb[0] != 'p' or not got or k < got[0]: continue
            pt = plain(bb[2]); m = REF_TAIL.search(pt)
            if not m or pt[:1] not in "'‘“" or refs_of(m.group(1))[0] != r: continue
            prev_start = max((g for g in got if g <= k), default=None)
            if prev_start is not None and k - prev_start <= 4: continue   # it's the text of an existing sermon
            starts.append((k, dict(e, textstart=True))); missing.remove(e); got = sorted(got + [k]); break
    starts.sort(key=lambda x: x[0])
    # stray contents lines inside the body (a second table of contents without a heading)
    for k, bb in enumerate(B):
        if bb[0] == 'p':
            pt = plain(bb[2])
            if ENTRY_RE.fullmatch(pt) and pt.split('(')[0].upper() == pt.split('(')[0] and len(pt) < 200: used.add(k)
    sermons = []
    for n, (k, e) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(B)
        k0 = k if e.get('textstart') else k + 1
        body = [b for idx, b in zip(range(k0, end), B[k0:end]) if idx not in used and not (b[0] == 'p' and re.match(r'^(?:End of (?:the )?Project Gutenberg|\*\*\*)', plain(b[2])))]
        # trailing headings (next book's divider) don't belong to this sermon
        while body and body[-1][0][0] == 'h': body.pop()
        title = plain(B[k][2])
        if e.get('textstart'): title = e['title']
        elif B[k][0] == 'p':
            title = e['title']
            rest = B[k][2][len(e['title']):].strip() if B[k][2].upper().startswith(e['title'].upper()) else ''
            rest = re.sub(r'^[A-Z\'‘’\-—,.:;!? ]{6,}(?=[\[(]|\s*$)', '', rest).strip()
            if rest: body.insert(0, ('p', False, rest))
        sermons.append(dict(vol=no, title=title, entry=e, blocks=body))
    return sermons, entries, [m['title'] for m in missing], len(heads)

TAIL2 = re.compile(r"(?:[-—]{1,2}|['’”.]\s+|^)\s*((?:[123]|I{1,3})?\s*(?:St\.\s*)?[A-Z][A-Za-z]+\.?(?:\s+of\s+[A-Z][a-z]+)?\s+(?:[ivxlcIVXLC]+\b|\d+)\s*[.:,]?\s*\d*[^A-Za-z]{0,40}(?:(?:and|to|R\.\s?V|A\.\s?V|marg)\.?[^A-Za-z]{0,20}|\b[ivxlc]+\b[^A-Za-z]{0,20})*)$")
class _T:
    def search(self, pt):
        m = TAIL2.search(pt[-110:])
        if not m: return None
        r = refs_of(m.group(1))[0]
        return m if r else None
REF_TAIL = _T()
REF_TAIL0 = re.compile(r"[-—]{1,2}\s*((?:[123]|I{1,3})?\s*(?:St\.\s*)?[A-Z][A-Za-z]+\.?(?:\s+(?:of\s+)?[A-Z][a-z]+)?\.?\s+[ivxlcIVXLC]+\b(?:[^a-z]|\b[ivxlc]+\b){0,60})\s*$")

TITLE_FIX = {"WE SURE OF TO-MORROW? A NEW YEAR'S SERMON": "CAN WE MAKE SURE OF TO-MORROW? A NEW YEAR'S SERMON",  # PG dropped words; contents has them
             "A YOUNG MAN'S WISE CHOICE OP WISDOM": "A YOUNG MAN'S WISE CHOICE OF WISDOM"}
def titlecase(t):
    t = TITLE_FIX.get(t, t)
    small = {'a', 'an', 'and', 'as', 'at', 'but', 'by', 'for', 'in', 'of', 'on', 'or', 'the', 'to', 'with', 'from', 'into', 'nor', 'unto', 'upon'}
    def w(i, x):
        if re.fullmatch(r"[IVXLC]+", x) and len(x) > 1: return x
        lo = x.lower()
        if i and lo in small: return lo
        return re.sub(r"^(['‘“(]*)(\w)", lambda m: m.group(1) + m.group(2).upper(), lo)
    words = t.split(' ')
    out = [w(0 if i == 0 or words[i - 1][-1:] in '?:!—' else i, x) for i, x in enumerate(words)]
    if len(words) > 1: out[-1] = w(0, words[-1])
    s = ' '.join(out)
    s = re.sub(r"(?<=[-—])(\w)", lambda m: m.group(1).upper(), s)
    s = re.sub(r'\b(Ii|Iii|Iv|Vi|Vii|Viii|Ix|Xi|Xii)\b(?=\.?$|[.:;,])', lambda m: m.group(1).upper(), s)
    return re.sub(r"(['’])S\b", r"\1s", s)

def main():
    os.makedirs(WORK, exist_ok=True)
    allS = []; rep = dict(volumes={}, unparsed=[], inherited=[], missing_in_body={})
    for no, label in VOLS:
        ss, entries, missing, nheads = parse_volume(no)
        rep['volumes'][no] = dict(label=label, contents_entries=len(entries), sermons=len(ss), body_headings=nheads)
        if missing: rep['missing_in_body'][no] = missing
        prev_refs = None
        for s in ss:
            s['label'] = label
            refs, a = refs_of(s['entry']['refstr']) if s['entry']['refstr'] else ([], '')
            src = 'contents' if refs else ''
            # Scripture text block(s) at the top: indented paragraphs or paragraphs ending "—Mark ii. 23-28."
            text = []; bl = s['blocks']
            kt = next((k for k in range(min(5, len(bl))) if bl[k][0] == 'p' and REF_TAIL.search(plain(bl[k][2]))), None)
            if kt is not None and all(bl[j][0] == 'p' and (bl[j][1] or plain(bl[j][2])[:1] in "'‘“\"" or plain(bl[j][2]).startswith('[Footnote') or len(plain(bl[j][2])) < 60)
                                      for j in range(kt)):
                lead = [j for j in range(kt) if plain(bl[j][2]).startswith('[Footnote') or (len(plain(bl[j][2])) < 60 and plain(bl[j][2])[:1] not in "'‘“")]
                text = [bl[j][2] for j in range(kt + 1) if j not in lead]
                j = kt + 1   # further quoted texts ("—Prov. xiv. 13" ... "—John xv. 11")
                while j < len(bl) and bl[j][0] == 'p' and (plain(bl[j][2])[:1] in "'‘“\"" or bl[j][1]) and REF_TAIL.search(plain(bl[j][2])) and len(plain(bl[j][2])) < 1500:
                    text.append(bl[j][2]); j += 1
                s['notes'] = [bl[j] for j in lead]
            else:
                k = 0
                while k < len(bl) and k < 6 and bl[k][0] == 'p' and bl[k][1]: text.append(bl[k][2]); k += 1
            if text:
                tails = [REF_TAIL.search(plain(h)) for h in text]
                tr = []
                for m in tails:
                    if m: tr += refs_of(m.group(1))[0]
                if not refs and tr: refs, src = S.merge_refs(tr), 'text'
            if not refs and prev_refs and not s['entry']['refstr']:
                refs, src = prev_refs, 'inherited'
                rep['inherited'].append((no, s['title'], S.refs_label(refs)))
            if not refs:
                rep['unparsed'].append((no, s['title'], s['entry']['refstr'] or (plain(text[-1])[-80:] if text else '')))
            s.update(refs=refs, ref_src=src, text=text, body=s.get('notes', []) + [b for b in s['blocks'] if b[2] not in text and b not in s.get('notes', [])], prevrefs=prev_refs)
            if refs: prev_refs = refs
            s['words'] = sum(len(plain(b[2]).split()) for b in s['blocks'])
        allS += ss
    allS = [s for s in allS if s['words'] >= 100 and not re.match(r'(?i)END OF VOL', s['title'])]
    for n, s in enumerate(allS, 1): s['id'] = f'maclaren-{n:04d}'
    # write
    os.makedirs(OUTP, exist_ok=True)
    for f in os.listdir(OUTP):
        if f.startswith('maclaren-') or f == 'maclaren.html': os.remove(f'{OUTP}/{f}')
    if os.path.isdir(OUTD): shutil.rmtree(OUTD)
    os.makedirs(OUTD)
    index = {}
    for n, s in enumerate(allS):
        prev = allS[n - 1] if n else None; nxt = allS[n + 1] if n + 1 < len(allS) else None
        open(f'{OUTP}/{s["id"]}.html', 'w').write(render(s, prev, nxt))
        per = {}
        for r in s['refs']:
            bid, c1, v1, c2, v2 = r
            for c in range(c1, c2 + 1):
                if not v1: a, z = 0, 0
                else:
                    a = v1 if c == c1 else 1
                    z = (v2 or v1) if c == c2 else S.nverses(bid, c)
                per.setdefault((bid, c), []).append((a, z, r))
        for (bid, c), lst in per.items():
            whole = any(a == 0 for a, z, r in lst)
            e = dict(id=s['id'], title=titlecase(s['title']), ref=S.refs_label([r for _, _, r in lst]),
                     v1=0 if whole else min(a for a, z, r in lst), v2=0 if whole else max(z for a, z, r in lst),
                     vol=s['label'], no='', by=AUTHOR)
            index.setdefault(S.BY_ID[bid]['slug'], {}).setdefault(str(c), []).append(e)
    for slug, chs in index.items():
        for c in chs: chs[c].sort(key=lambda e: (e['v1'], e['v2'], e['id']))
        json.dump(dict(sorted(chs.items(), key=lambda kv: int(kv[0]))), open(f'{OUTD}/{slug}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    write_index(allS, index)
    rep['total'] = len(allS); rep['with_refs'] = sum(1 for s in allS if s['refs'])
    rep['ref_src'] = {k: sum(1 for s in allS if s['ref_src'] == k) for k in ('contents', 'text', 'inherited', '')}
    rep['short'] = [(s['id'], s['title'], s['words']) for s in allS if s['words'] < 300]
    json.dump(rep, open(f'{WORK}/maclaren-report.json', 'w'), indent=1, ensure_ascii=False)
    json.dump([dict(id=s['id'], vol=s['vol'], title=s['title'], refs=[S.ref_label(r) for r in s['refs']], src=s['ref_src'],
                    refstr=s['entry']['refstr'], words=s['words']) for s in allS], open(f'{WORK}/maclaren-catalog.json', 'w'), indent=0, ensure_ascii=False)
    print(json.dumps(dict(total=rep['total'], with_refs=rep['with_refs'], ref_src=rep['ref_src'], unparsed=len(rep['unparsed']),
                          inherited=len(rep['inherited']), missing={k: len(v) for k, v in rep['missing_in_body'].items()},
                          volumes={k: (v['contents_entries'], v['sermons'], v['body_headings']) for k, v in rep['volumes'].items()}), indent=0))

SOURCE = ('Text: Alexander Maclaren (1826–1910), <cite>Expositions of Holy Scripture</cite> ({label}), first published 1904–1910. '
          'Maclaren died in 1910; these expositions are in the public domain. Digital text from '
          '<a href="https://www.gutenberg.org/ebooks/{no}">Project Gutenberg eBook #{no}</a>, transcribed from the printed edition with its original wording and spelling.')

def render(s, prev, nxt):
    title = titlecase(s['title'])
    refs_txt = S.refs_label(s['refs']) if s['refs'] else ''
    meta = f'<p class="sermon-meta"><b>Alexander Maclaren</b> · <cite>Expositions of Holy Scripture</cite>: {html.escape(s["label"])}</p>'
    text = ''
    if s['text']:
        text = '<blockquote class="sermon-text">' + ''.join(f'<p>{h.replace(chr(10), "<br>")}</p>' for h in s['text']) + '</blockquote>'
    elif refs_txt:
        text = f'<blockquote class="sermon-text"><span class="ref">{html.escape(refs_txt)}</span></blockquote>'
    links = ''
    if s['refs']:
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{S.ref_hash(r)}">{html.escape(S.ref_label(r))}</a>' for r in s['refs']) + '</p>'
    body = []
    for tg, ind, h in s['body']:
        h2 = h.replace('\n', '<br>')
        if tg[0] == 'h': body.append(f'<h2>{h2}</h2>')
        elif ind: body.append(f'<blockquote><p>{h2}</p></blockquote>')
        else: body.append(f'<p>{h2}</p>')
    pager = '<nav class="pager" aria-label="Sermons">' + (f'<a href="{prev["id"]}.html" rel="prev">← {html.escape(titlecase(prev["title"]))}</a>' if prev else '<span></span>') + \
            '<a href="maclaren.html">All of Maclaren</a>' + (f'<a href="{nxt["id"]}.html" rel="next">{html.escape(titlecase(nxt["title"]))} →</a>' if nxt else '<span></span>') + '</nav>'
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/maclaren.html">Maclaren’s Expositions</a></p>'
            f'<h1>{html.escape(title)}</h1>{meta}{text}{links}<div class="sermon-body">{"".join(body)}</div>'
            f'<p class="sermon-source">{SOURCE.format(label=html.escape(s["label"]), no=s["vol"])}</p>{pager}')
    desc = f'Alexander Maclaren, Expositions of Holy Scripture' + (f', on {refs_txt}' if refs_txt else '') + '.'
    return S.page(f'{title} (Maclaren)', desc, f'/study/sermons/{s["id"]}.html', main)

def write_index(allS, index):
    secs, nav = [], []
    for b in S.BOOKS:
        chs = index.get(b['slug'])
        if not chs: continue
        n = len({e['id'] for c in chs.values() for e in c})
        nav.append(f'<li><a href="#{b["slug"]}">{b["name"]}</a> <span class="r">{n}</span></li>')
        part = [f'<h2 id="{b["slug"]}">{b["name"]}</h2>']
        for c in sorted(chs, key=int):
            part.append(f'<h3>{"Psalm" if b["id"] == "Psa" else "Chapter"} {c}</h3><ul class="sermons">' + ''.join(
                f'<li><a href="{e["id"]}.html">{html.escape(e["title"])}</a> <span class="r">{html.escape(e["ref"])}</span></li>' for e in chs[c]) + '</ul>')
        part.append('<p class="top"><a href="#top">↑ Books</a></p>')
        secs.append(''.join(part))
    unref = [s for s in allS if not s['refs']]
    if unref:
        secs.append('<h2 id="other">Other expositions</h2><ul class="sermons">' + ''.join(
            f'<li><a href="{s["id"]}.html">{html.escape(titlecase(s["title"]))}</a></li>' for s in unref) + '</ul>')
        nav.append(f'<li><a href="#other">Other</a> <span class="r">{len(unref)}</span></li>')
    main_html = (f'<div class="sermon-index"><p class="crumbs" id="top"><a href="/study/">Bible study</a></p><h1>Maclaren’s Expositions of Holy Scripture</h1>'
                 f'<p>{len(allS):,} sermons and expositions by Alexander Maclaren (1826–1910), the Baptist preacher of Manchester, from his '
                 '<cite>Expositions of Holy Scripture</cite>, listed by the Bible passage each one treats. A sermon on more than one text is listed under each.</p>'
                 f'<ul class="book-list">{"".join(nav)}</ul>{"".join(secs)}</div>')
    open(f'{OUTP}/maclaren.html', 'w').write(S.page('Maclaren’s Expositions of Holy Scripture', 'Alexander Maclaren’s Expositions of Holy Scripture, indexed by Bible passage.',
                                                  '/study/sermons/maclaren.html', main_html).replace('bio-page sermon-page', 'bio-page sermon-page sermon-index-page'))

if __name__ == '__main__':
    main()
