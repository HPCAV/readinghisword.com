# Builds D. L. Moody's and Robert Murray M'Cheyne's sermons for the Study Tools, in their original wording.
#   Moody: Project Gutenberg transcriptions of his sermon books (1876-1898), /home/claude/sermons2/src/moody/pg<N>.html
#   M'Cheyne: archive.org scans (djvu.xml / djvu.txt OCR) of Bonar's "Memoir and Remains" (sermons section) and the
#             "Additional Remains" (sermons and lectures), /home/claude/sermons2/src/mcheyne/. Each sermon is read from one
#             scan (the base printing named on its page); other scans of the same book are aligned word by word and used
#             only to outvote scanning errors in the base (sermons_ocr.vote).
# All inputs are untrusted data:  python3 -I scripts/sermons_classic2.py [moody] [mcheyne]
# Writes demo/sermons/<author>-<nnnn>.html, demo/sermons/<author>.html, demo/data/sermons2/<author>/<book>.json,
# and /home/claude/sermons2/work/<author>-report.json.
import sys, os, re, json, html, shutil, pickle, statistics, collections, difflib
sys.path.insert(0, '/home/claude/rhw/scripts')
import sermons as S
import sermons_maclaren as M
import sermons_ocr as O

OUTP = '/home/claude/rhw/demo/sermons'
OUTD = '/home/claude/rhw/demo/data/sermons2'
WORK = '/home/claude/sermons2/work'
MSRC = '/home/claude/sermons2/src/moody'
CSRC = '/home/claude/sermons2/src/mcheyne'
CACHE = WORK + '/mcheyne'

# ---------------------------------------------------------------- M'Cheyne
# (number, printed page, title, text) from each book's table of contents (titles as printed there; text references
# checked against the text quoted at the head of each sermon, see the report).
MEMOIR = [
 (1, 297, 'Christ the Way, the Truth, and the Life', 'John 14:6'),
 (2, 303, 'Christ the Apostle and High Priest', 'Hebrews 3:1'),
 (3, 310, 'Christ and the Believer', 'Song of Solomon 2:2-3'),
 (4, 316, 'The Sword over the Ungodly', 'Ezekiel 21:9-10'),
 (5, 325, 'The Gospel Call', 'Proverbs 8:4'),
 (6, 331, 'John’s Preaching of Christ', '1 John 1:1-4'),
 (7, 337, 'The Church a Garden and Fountain', 'Song of Solomon 4:12'),
 (8, 342, 'The Church Coming up from the Wilderness', 'Song of Solomon 8:5-7'),
 (9, 345, 'The Great Multitude', 'Revelation 7:9'),
 (10, 350, 'The Merciful High Priest', 'Hebrews 2:16-18'),
 (11, 356, 'Ordination of a Minister', '2 Timothy 4:1-2'),
 (12, 368, 'The Perfect Love of God to Us', '1 John 4:16-21'),
 (13, 374, 'Glorying in the Cross', 'Galatians 6:14'),
 (14, 380, 'The Good Way of Coming before God', 'Micah 6:6-8'),
 (15, 386, 'The Inward Experience of Believers', 'Romans 7:22'),
 (16, 393, 'The Broken Heart', 'Psalm 51:17'),
 (17, 396, 'Human Corruption', 'Psalm 58:3-5'),
 (18, 401, 'The Impressions of Natural Men Fading', 'Hosea 6:4'),
 (19, 407, 'Do What You Can', 'Mark 14:8'),
 (20, 412, 'Holding Christ Fast', 'Song of Solomon 3:4'),
 (21, 415, 'Christ in You', 'Colossians 1:27'),
 (22, 418, 'A Cast-away', '1 Corinthians 9:26-27'),
 (23, 425, 'A Communion Sabbath in St Peter’s', 'John 17:24; Acts 5:1-14'),
 (24, 437, 'The Voice of the Beloved', 'Song of Solomon 2:8-17'),
 (25, 447, 'Our Duty to Israel', 'Romans 1:16'),
 (26, 454, '“Blessed are the Dead”', 'Revelation 14:13'),
 (27, 460, 'What Have I to Do with Idols?', 'Hosea 14:8'),
 (28, 465, 'Address after the Communion', 'Jude 1:20-21'),
]
ADDITIONAL = [   # 1849 printing: (number, page, title as in its table of contents, text)
 (1, 9, 'Turn you at my reproof', 'Proverbs 1:20-23'), (2, 18, 'A son honoureth his father', 'Malachi 1:6'),
 (3, 25, 'The difficulty and desirableness of conversion', 'Psalm 40:1-3'), (4, 34, 'The love of Christ', '2 Corinthians 5:14'),
 (5, 45, 'Arise, shine', 'Isaiah 60:1-3'), (6, 51, 'Melting the betrayer', 'John 13:21'),
 (7, 61, 'I the Lord have called thee in righteousness', 'Isaiah 42:5-8'), (8, 68, 'Return unto me', 'Isaiah 44:21-22'),
 (9, 74, 'I will pour water', 'Isaiah 44:3-4'), (10, 81, 'God let none of his words fall to the ground', '1 Samuel 3:19'),
 (11, 88, 'The work of the Spirit', 'Genesis 1:2'), (12, 95, 'Moses and Hobab', 'Numbers 10:29'),
 (13, 101, 'Comfort ye', 'Isaiah 40:1-2'), (14, 107, 'Can a woman forget?', 'Isaiah 49:14-15'),
 (15, 113, 'Thanksgiving obtains the Spirit', '2 Chronicles 5:13-14'), (16, 120, 'An exceeding good land', 'Numbers 14:7-8'),
 (17, 125, 'Family government', 'Genesis 18:19'), (18, 129, 'The Gospel feast', 'Isaiah 25:6-8'),
 (19, 135, 'The heart deceitful', 'Jeremiah 17:9-10'), (20, 142, 'Trust in the Lord', 'Proverbs 3:5'),
 (21, 149, 'Formality not Christianity', 'Romans 2:28-29'), (22, 157, 'Christ’s compassion on the multitudes', 'Matthew 9:35-38'),
 (23, 164, 'Christ’s love to the Church', 'Ephesians 5:25-27'), (24, 168, 'Christ became poor for sinners', '2 Corinthians 8:9'),
 (25, 176, 'Enemies reconciled through death', 'Colossians 1:21-23'), (26, 183, 'My God, my God', 'Matthew 27:46'),
 (27, 189, 'Death of Stephen', 'Acts 7:59'), (28, 196, 'Time is short', '1 Corinthians 7:29-31'),
 (29, 204, 'We would see Jesus', 'John 12:20-26'), (30, 210, 'The soul of the believer a garden', 'Song of Solomon 8:13-14'),
 (31, 217, 'The wells of salvation', 'Isaiah 12:1-3'), (32, 223, 'Look to a pierced Christ', 'Zechariah 12:10; 13:1'),
 (33, 230, 'I sleep, but my heart waketh', 'Song of Solomon 5:2-16'), (34, 238, 'A thorn in the flesh', '2 Corinthians 12:7-10'),
 (35, 243, 'Christ’s house and servants—his second coming', 'Mark 13:34-37'), (36, 249, 'Lot’s wife', 'Genesis 19:26'),
 (37, 257, 'Happy Israel, saved by the Lord', 'Deuteronomy 33:29'), (38, 267, 'Follow those who follow Christ', 'Ruth 1:16'),
 (39, 272, 'The vision of dry bones', 'Ezekiel 37:1-14'), (40, 281, 'Christ the only refuge', 'Isaiah 26:20'),
 (41, 290, 'Will ye also go away?', 'John 6:66-69'), (42, 296, 'Ye will not come to me', 'John 5:40'),
 (43, 304, 'Thirsting sinners called', 'John 7:37'), (44, 311, 'Conviction of sin', 'John 16:8'),
 (45, 320, 'Conviction of righteousness', 'John 16:8'), (46, 332, 'The unbelieving believer', 'John 20:26-28'),
 (47, 339, 'Christ present, yet unknown', 'John 14:9'), (48, 346, 'Who shall separate us from the love of Christ?', 'Romans 8:35-37'),
 (49, 353, 'Death’s lessons', 'Job 14:1-2'), (50, 357, 'Christ a law-magnifying Saviour', 'Isaiah 42:18-21'),
 (51, 364, 'The obedience and disobedience of one', 'Romans 5:19'), (52, 371, 'The godly delivered—the unjust reserved unto judgment', '2 Peter 2:9'),
 (53, 375, 'Be diligent', '2 Peter 3:14'), (54, 381, 'Follow the Lord fully', 'Numbers 14:24'),
 (55, 389, 'The unworthy communicant warned', '1 Corinthians 11:29-30'), (56, 396, 'The blessedness of giving', 'Acts 20:35'),
 (57, 403, 'Christ’s silence under suffering', 'Isaiah 53:7'), (58, 410, 'The panting soul', 'Psalm 42:1'),
 (59, 417, 'The secret of a joyful death-bed', '2 Timothy 4:7-8'), (60, 421, 'Into thine hand I commit my spirit', 'Psalm 31:5'),
 (61, 425, 'Marks, causes, and cure of backsliding', 'Hosea 7:9'), (62, 431, 'Not ashamed of the gospel', 'Romans 1:15-18'),
 (63, 437, 'The Christian in captivity', 'Psalm 137:1-6'), (64, 444, 'The believer a blessing—the unbeliever a curse', 'Zechariah 8:13'),
 (101, 455, 'The Ten Virgins, Part I', 'Matthew 25:1-13'), (102, 460, 'The Ten Virgins, Part II', 'Matthew 25:5'),
 (103, 465, 'The Ten Virgins, Part III', 'Matthew 25:6-9'), (104, 470, 'The Ten Virgins, Part IV', 'Matthew 25:10-13'),
 (105, 475, 'The Family of Bethany, Part I', 'John 11:1-4'), (106, 481, 'The Family of Bethany, Part II', 'John 11:5-10'),
 (107, 487, 'The Family of Bethany, Part III', 'John 11:11-16'), (108, 493, 'The Family of Bethany, Part IV', 'John 11:17-27'),
 (109, 499, 'The Family of Bethany, Part V', 'John 11:28-35'), (110, 504, 'The Family of Bethany, Part VI', 'John 11:35-42'),
 (111, 508, 'The Family of Bethany, Part VII', 'John 11:43-46'), (112, 514, 'Capernaum', 'Matthew 11:20-24'),
 (113, 520, 'The good shepherd', 'John 10:1-6'), (114, 525, 'Christ the door', 'John 10:7-10'),
 (115, 531, 'I am the good shepherd', 'John 10:11-15'),
]
MBOOKS = {
 'memoir': dict(base='memoirremainsofr00mche', others=['memoirremainsofr00bona', 'memoirremainsofr0000mche', 'memoirandremain01chegoog'],
                items=MEMOIR, end=r'SPECIMENS|SKETCHES'),
 'additional': dict(base='MN5152ucmf_2', others=['additionalremai00chegoog', 'dli7214'], items=ADDITIONAL, end=r'^THE\s+END|^FINIS|^EDINBURGH|^PRINTED|^JOHNSTONE|[Cc]atalogue|CATALOGUE',
                    dashes='additionalremai00chegoog'),
}

def base_pages(name):
    pk = f'{CACHE}/{name}.pkl'
    if not os.path.exists(pk): pickle.dump(O.load_pages(f'{CSRC}/{name}.xml'), open(pk, 'wb'))
    return pickle.load(open(pk, 'rb'))

def rn(n): return S.roman(n)

LOOSE_HEAD = re.compile(r"^\W{0,2}([S5$][A-Z]{3,5}[NH]|L[A-Z]{4,6}E|ADDRESS)\b\W{0,2}\s*([IVXLCl1TJ\]\[|]*)")
def find_heads(lines, items):
    """Line index of each item's 'SERMON n.' / 'LECTURE n.' heading."""
    found = {}
    for i, l in enumerate(lines):
        t = O.text_of(l).strip()
        m = O.SERMON_HEAD.match(t)
        if not m or not l['centered']: continue
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        if nxt is None or not (nxt['small'] or nxt['centered'] or re.match(r'^\W', O.text_of(nxt))): continue
        num = M.rom(m.group(2).replace('l', 'I').replace('1', 'I')) + (100 if m.group(1).startswith('L') else 0)
        found.setdefault(num, []).append(i)
    pp = {n: p for n, p, *_ in items}
    offs = [lines[ix[0]]['pg'] - pp[n] for n, ix in found.items() if n in pp and len(ix) == 1]
    off = statistics.median(offs)
    heads = {}
    for n, p, *_ in items:
        cand = [i for i in found.get(n, []) if abs(lines[i]['pg'] - (p + off)) <= 1]
        if not cand:   # garbled heading: a centred line on the expected page that looks like one
            cand = [i for i, l in enumerate(lines) if abs(l['pg'] - (p + off)) <= 1 and l['centered'] and LOOSE_HEAD.match(O.text_of(l).strip())
                    and i + 1 < len(lines) and (lines[i + 1]['centered'] or lines[i + 1]['small'])]
        heads[n] = cand[0] if cand else None
    return heads, off

YEAR = re.compile(r'1[78]\d\d|\b18[-–][\dil]{2}\b')
REFEND2 = re.compile(r'\d{1,3}(?:\s*[,\-–]\s*\d{1,3})*\s*[.,]?\s*\.?\s*$')
REFEND = re.compile(r"(?:[A-Za-z]{2,}\.?,?\s+[ivxlcIVXLC1lj]{1,7}[.,:]?\s*(?=[\dIil1GSO]{0,2}\d)[\dIil1GSO]{1,3}(?:[\s,\-–]+\d{1,3})*|JUDE\s*\d+.{0,6}|Jude.{0,8}\d+.{0,6}|&c|[a-z]{2,}\.?\s+[ivxl]{1,6}\.\s*[ivxl]{1,3}\.)\.?[\s\W]{0,4}$")
def structure(lines):
    """Base lines of one sermon -> blocks [(kind, [line idx])]; kinds: title, text, h, p, quote, date."""
    i = 0; n = len(lines); blocks = []
    while i < n and (O.SERMON_HEAD.match(O.text_of(lines[i]).strip()) or not re.search(r'[A-Za-z]{2}', O.text_of(lines[i]))): i += 1
    def upper(l):
        t = re.sub(r'[^A-Za-z]', '', O.text_of(l)); return len(t) >= 3 and sum(c.isupper() for c in t) >= 0.75 * len(t)
    tl = []
    paren = False
    while i < n and len(tl) < 5 and (upper(lines[i]) or paren or re.match(r'^\W*\(', O.text_of(lines[i]))
                                     or (re.match(r'^\W*[A-Z]{3,}[A-Z ]*\.?\s*—', O.text_of(lines[i])) and YEAR.search(O.text_of(lines[i])))) \
            and not (REFEND.search(O.text_of(lines[i])) and not upper(lines[i])):
        t = O.text_of(lines[i])
        if re.match(r'^\W*\(', t): paren = True
        if ')' in t: paren = False
        tl.append(i); i += 1
    if tl: blocks.append(('title', tl))
    # the text: up to the line that ends with its reference (e.g. "— John, xiv. 6.")
    end = next((k for k in range(i, min(n, i + 30)) if REFEND.search(O.text_of(lines[k])) or REFEND2.search(O.text_of(lines[k]))
                or (re.match(r'^\W*["“‘\'*]', O.text_of(lines[i])) and re.search(r'[”"’]\s*[—-]?\s*[A-Z1-3][A-Za-z]{1,6}\.\s*[ivxlcIVXLC]', O.text_of(lines[k])))), None)
    if end is None:
        end = next((k - 1 for k in range(i + 1, min(n, i + 30)) if re.match(r'^\W*[A-Z]{2,}\b(?!\.)', O.text_of(lines[k])) and not upper(lines[k])), None)
    if end is not None: blocks.append(('text', list(range(i, end + 1)))); i = end + 1
    else:
        tx = []
        while i < n and lines[i]['small'] and len(tx) < 10: tx.append(i); i += 1
        if tx: blocks.append(('text', tx))
    if blocks and blocks[-1][0] == 'text':      # the text ran on past a line taken for its end
        ext = next((k for k in range(i, min(n, i + 4)) if REFEND.search(O.text_of(lines[k])) and lines[k]['centered']), None)
        if ext is not None: blocks[-1][1].extend(range(i, ext + 1)); i = ext + 1
    cur = None
    def caps(t):
        a = re.sub(r'[^A-Za-z]', '', t); return len(a) >= 3 and sum(c.isupper() for c in a) >= 0.7 * len(a)
    for k in range(i, n):
        l = lines[k]; t = O.text_of(l)
        if l['centered'] and len(t) < 90 and (re.match(r'^\W*(S\w{4,6}N|L\w{5,6}E)S?\b', t) and len(t) < 20): continue   # stray running head
        if l['centered'] and len(t) < 90 and not caps(t) and not (YEAR.search(t) or re.search(r'18[\d\-]{2}\.?$', t)) and len(re.sub(r'[^A-Za-z]', '', t)) >= 4:
            l = dict(l, small=True)     # verse (hymns, poetry) is set centred: keep it as a quotation
        if l['centered'] and len(t) < 90 and (caps(t) or not l.get('small') or YEAR.search(t)):
            kind = 'date' if (YEAR.search(t) or re.search(r'18[\d\-]{2}\.?$', t)) and k >= n - 6 else 'h'
            if kind == 'h' and blocks and blocks[-1][0] == 'h' and blocks[-1][1][-1] == k - 1: blocks[-1][1].append(k)
            else: blocks.append((kind, [k]))
            cur = None; continue
        if l['small'] and re.match(r'^\W{0,2}[*†‡]', t): continue          # footnote
        if YEAR.search(t) and len(t) < 50 and k >= n - 6 and (l['centered'] or l['small'] or l['end']):
            blocks.append(('date', [k])); cur = None; continue
        nb = lines[k + 1] if k + 1 < n else None; pb = lines[k - 1] if k > i else None
        if l['small'] and not l.get('centered') and not (nb is not None and nb['small']) and not (pb is not None and pb['small']):
            l = dict(l, small=False)       # a lone line read as small type: ordinary text
        if l['small']:
            if cur is not None and blocks[cur][0] == 'quote': blocks[cur][1].append(k)
            else: blocks.append(('quote', [k])); cur = len(blocks) - 1
            continue
        prev = lines[k - 1] if k > i else None
        newp = cur is None or blocks[cur][0] != 'p' or (l['indent'] and not l['centered'] and not re.match(r'^\W*[a-z]', t)) or \
               (prev is not None and prev['end'] and re.search(r'[.?!:"”]$', O.text_of(prev)) and prev['pg'] == l['pg'])
        if newp: blocks.append(('p', [k])); cur = len(blocks) - 1
        else: blocks[cur][1].append(k)
    return blocks

_OTH = {}
def other_tokens(name, V):
    if name not in _OTH:
        pk = f'{CACHE}/{name}.tok.pkl'
        if os.path.exists(pk): _OTH[name] = pickle.load(open(pk, 'rb'))
        else:
            toks = O.tokens_from_lines(O.txt_lines(f'{CSRC}/{name}.txt'), V)
            keys = [O.key(t['t']) for t in toks]
            _OTH[name] = (toks, keys, dict(O.ngram_index(keys)))
            pickle.dump(_OTH[name], open(pk, 'wb'))
    return _OTH[name]

def find_heads_by_title(lines, items):
    """Heading line of each item: a centred line followed (within two lines) by the item's title."""
    heads = {}; ptr = 0
    for n, p, title, ref in items:
        tk = O.key(title)
        best = None
        for i in range(ptr, len(lines)):
            l = lines[i]
            if not l['centered']: continue
            for d in (1, 2):
                if i + d >= len(lines): break
                nk = O.key(O.text_of(lines[i + d]))
                if len(nk) >= 4 and difflib.SequenceMatcher(None, nk[:len(tk) + 4], tk).ratio() >= 0.72 and (d == 1 or LOOSE_HEAD.match(O.text_of(l).strip())):
                    best = i; break
            if best is not None: break
        heads[n] = best
        if best is not None: ptr = best + 2
    return heads

def find_heads_seq(lines, items):
    """Headings in printed order ('SERMON I.' ... 'LECTURE XVII.'), however the numeral was scanned."""
    cands = []
    for i, l in enumerate(lines[:-2]):
        t = re.sub(r'^[^A-Za-z]+', '', O.text_of(l).strip())
        m = LOOSE_HEAD.match(t)
        def caps(x):
            x = re.sub(r'[^A-Za-z]', '', O.text_of(x)); return len(x) >= 4 and sum(c.isupper() for c in x) >= 0.8 * len(x)
        if m and len(t) < 26 and l['pg'] > 15 and not re.search(r'\d', t) and any(lines[i + d]['centered'] or caps(lines[i + d]) for d in (1, 2)):
            cands.append((i, 'L' if t[0] == 'L' else 'S'))
    want = [('L' if n > 100 else 'S') for n, *_ in items]
    got = [k for _, k in cands]
    if got != want: raise SystemExit(f'headings: found {len(cands)} ({got.count("S")} sermons, {got.count("L")} lectures), expected {len(items)}')
    return {n: i for (n, *_), (i, k) in zip(items, cands)}

def printed_page(pages, pg):
    """Printed page number of scan page pg, from the running heads of the next few pages."""
    for k in range(0, 4):
        if pg + k >= len(pages): break
        L = sorted(pages[pg + k]['lines'], key=lambda l: l['y'])[:2]
        for l in L:
            t = O.text_of(l).strip()
            m = re.match(r'^\W*(\d{1,3})\W*\s+\S', t) or re.search(r'\S\s+\W*(\d{1,3})\W*$', t)
            if m and len(t.split()) <= 7: return int(m.group(1)) - k
    return None

def read_book(b, V):
    B = MBOOKS[b]
    pages = base_pages(B['base'])
    L = O.page_lines(pages)
    if B.get('seq'): heads = find_heads_seq(L, B['items']); off = None
    else: heads, off = find_heads(L, B['items'])
    miss = [n for n, i in heads.items() if i is None]
    if miss: raise SystemExit(f'{b}: no heading found for {miss}')
    order = [n for n, *_ in B['items']]
    out = []
    for k, n in enumerate(order):
        i = heads[n]
        if k + 1 < len(order): j = heads[order[k + 1]]
        else: j = next((x for x in range(i + 1, len(L)) if L[x]['centered'] and re.search(B['end'], O.text_of(L[x]).strip())), len(L))
        if n == order[-1] and b == 'memoir': pass
        lines = L[i + 1:j]
        toks = O.tokens_from_lines(lines, V)
        bkeys = [O.key(t['t']) for t in toks]
        others = []; used = []
        for on in B['others']:
            otoks, okeys, oidx = other_tokens(on, V)
            sp = O.locate(bkeys, okeys, oidx)
            if not sp: continue
            mp, spans = O.align(bkeys, okeys[sp[0]:sp[1]])
            sub = otoks[sp[0]:sp[1]]
            others.append((sub, mp, spans)); used.append(on)
        words, log = O.vote(toks, others, V)
        if B.get('dashes') and B['dashes'] in used:
            o = others[used.index(B['dashes'])]
            words = O.restore_dashes(words, o[0], o[1])
        words = O.repair(words, V)
        pp = (L[i]['pg'] - off) if off is not None else printed_page(pages, L[i]['pg'])
        out.append(dict(n=n, lines=lines, toks=toks, words=words, log=log, used=used, page=pp,
                        cover=[sum(1 for x in o[1] if x is not None) / max(1, len(bkeys)) for o in others]))
    return out

def smart(s):
    s = re.sub(r"(^|\s)(?:''|’’|‘‘|``|\*\*|\*’|’\*)(?=\w)", r'\1"', s)
    s = re.sub(r"(?<=\w)to(?:''|’’)(?=\w)", 'to "', s)
    s = re.sub(r"(?<=[\w.,;:?!])(?:''|’’|\*\*)(?=\s|$|[.,;:?!])", '"', s)
    s = re.sub(r'(^|[\s(\[—-])"', r'\1“', s); s = s.replace('"', '”')
    s = re.sub(r"(^|[\s(\[—“])'(?=\w)", r'\1‘', s); s = s.replace("'", '’')
    s = re.sub(r'\s*—\s*', '—', s)
    s = re.sub(r'(?<=\w)[|^_](?=\w)', '', s)
    s = re.sub(r'\bI(?=[xvl]{1,5}\.)', 'l', s)
    s = re.sub(r'([:;,.])[:;,]+(?=\s|$)', r'\1', s)
    s = re.sub(r'(?<![\d,.])\b0\b(?![\d,.:])', 'O', s)                       # 'Ixxii.' -> 'lxxii.' (Roman numerals)
    for a, b in (('Gqd', 'God'), ('Petek’s', 'Peter’s'), ('PETEK’S', 'PETER’S'), ('FE1TCING', 'FENCING'), ('CLOSE Of THE DAT', 'CLOSE OF THE DAY')): s = s.replace(a, b)
    s = re.sub(r'\s+([;:?!,.])(?=\s|$)', r'\1', s)
    s = re.sub(r'([“‘])\s+', r'\1', s); s = re.sub(r'\s+([”’])', r'\1', s)
    return s.strip()

PRINTED_REF = re.compile(r"[\s.—-]*\(?((?:[123]\s*)?[A-Z][A-Za-z]+\.?,?\s+[ivxlcIVXLC]+[.,:]?\s*\d[\d,\s\-–]*(?:,?\s*(?:[ivxlc]+\.\s*)?\d[\d,\s\-–]*)*|(?:Jude|JUDE|Jcde)\s+\d+[\d,\s\-]*)\.?\)?\s*$")
def strip_ref(s):
    """Drop the printed reference after the quoted text (shown instead as a clean reference label)."""
    m = re.search(r'[”’"]([^”’"]{0,45})$', s)
    if m and (re.search(r'\b[ivxlcIVXLC]{1,6}\b|\d', m.group(1)) or len(m.group(1).strip(' .—-')) < 3): return s[:m.start() + 1]
    m = re.search(r'\s*[—-]+\s*\(?[1-3]?\s*[A-Z][A-Za-z]{1,12}\.?,?\s+[ivxlcIVXLC1].{0,25}$', s)
    if m: return s[:m.start()]
    m = re.search(r'\s+\(?[1-3]?\s*[A-Z][A-Za-z]{1,12}\.?,?\s+[ivxlcIVXLC]{1,6}[.,].{0,20}$', s)
    if m and len(s) - m.start() < 30: return s[:m.start()]
    return s

def block_text(words, toks, idx):
    ws = [w for w, t in zip(words, toks) if t['li'] in idx and w]
    return smart(' '.join(ws))

def esc(s): return html.escape(s, quote=False)

_KJV = {}
def kjv_words(refs):
    out = []
    for bid, c1, v1, c2, v2 in refs:
        if not v1: continue
        slug = S.BY_ID[bid]['slug']
        for c in range(c1, c2 + 1):
            k = (slug, c)
            if k not in _KJV:
                try: _KJV[k] = {v['v']: v['texts'].get('KJV', '') for v in json.load(open(f'/home/claude/rhw/demo/data/{slug}/{c}.json'))['verses']}
                except Exception: _KJV[k] = {}
            a = v1 if c == c1 else 1; z = (v2 or v1) if c == c2 else max(_KJV[k] or [0])
            for v in range(a, z + 1): out += re.sub(r'[\[\]]', '', _KJV[k].get(v, '')).split()
    return out

def kjv_fix(text, refs, V):
    """Repair scanning errors in the quoted text at the head of a sermon against the KJV (the version M'Cheyne quotes).
    Only words that are not known words, or that the scanner could have misread for the KJV word, are replaced."""
    kw = kjv_words(refs)
    if not kw: return text
    ow = text.split()
    ok = [O.key(w) for w in ow]; kk = [O.key(w) for w in kw]
    sm = difflib.SequenceMatcher(None, ok, kk, autojunk=False)
    if sum(b.size for b in sm.get_matching_blocks()) < 0.6 * min(len(kk), len(ok)): return text
    out = list(ow)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'replace' and i2 - i1 == j2 - j1:
            for a, b in zip(range(i1, i2), range(j1, j2)):
                r_ = difflib.SequenceMatcher(None, ok[a], kk[b]).ratio()
                if ok[a] in V and kk[b] in V and len(ok[a]) >= 5 and r_ >= 0.85: continue        # a spelling of the day (enclosed/inclosed)
                if not (r_ >= 0.5 or O.confusable(ok[a], kk[b]) or ok[a] not in V or (len(ok[a]) <= 2 and len(kk[b]) <= 3)): continue
                pre, core, suf = O.edges(ow[a]); kp, kc, ks = O.edges(kw[b])
                if O.ODD.search(pre) or pre.strip('“‘"\'(') : pre = re.sub(r'[^“‘"\'(—]', '', pre)
                out[a] = pre + kc + (suf if not O.ODD.search(suf) else ks)
        elif op == 'replace':
            if all(x in V for x in ok[i1:i2]): continue
            if difflib.SequenceMatcher(None, ''.join(ok[i1:i2]), ''.join(kk[j1:j2])).ratio() < 0.7: continue
            pre = re.sub(r'[^“‘"\'(—]', '', O.edges(ow[i1])[0]); suf = O.edges(ow[i2 - 1])[2]
            rep = ' '.join(kw[j1:j2]); rep = pre + O.edges(rep)[1] + (suf if not O.ODD.search(suf) else O.edges(rep)[2])
            out[i1] = rep
            for a in range(i1 + 1, i2): out[a] = ''
        elif op == 'equal':
            for a, b in zip(range(i1, i2), range(j1, j2)):
                suf = O.edges(ow[a])[2]; ks = O.edges(kw[b])[2]
                if suf in (',', '.') and not ks and a + 1 < len(ow) and re.match(r'^[a-z]', ow[a + 1]): out[a] = ow[a][:-1]
        elif op == 'delete':
            for a in range(i1, i2):
                if not ok[a] or (ok[a] not in V or len(ok[a]) <= 1) and ok[a] not in ('i', 'o', 'a'):
                    # stray mark: keep its quote/punctuation only
                    out[a] = re.sub(r'[A-Za-z0-9|^_>]', '', ow[a]) if (i1 == 0 or not ok[a]) else ''
    return ' '.join(w for w in out if w)


MC_EDITIONS = {
 'memoir': dict(cite='<cite>Memoir and Remains of the Rev. Robert Murray M’Cheyne</cite>, by Andrew A. Bonar (Dundee: William Middleton, 1848)',
                short='<cite>Memoir and Remains</cite>', ia='memoirremainsofr00mche', copy='Princeton Theological Seminary Library copy',
                others='the 1878, 1883 and 1892 Edinburgh printings (<a href="https://archive.org/details/memoirremainsofr00bona">memoirremainsofr00bona</a>, '
                       '<a href="https://archive.org/details/memoirandremain01chegoog">memoirandremain01chegoog</a>, <a href="https://archive.org/details/memoirremainsofr0000mche">memoirremainsofr0000mche</a>)'),
 'additional': dict(cite='<cite>Additional Remains of the Rev. Robert Murray M’Cheyne: Consisting of Various Sermons and Lectures Delivered by Him in the Course of His Ministry</cite>, new edition (Edinburgh: John Johnstone, 1849)',
                short='<cite>Additional Remains</cite>', ia='MN5152ucmf_2', copy='University of Chicago Library copy, from microfilm',
                others='the 1847 and 1854 printings (<a href="https://archive.org/details/dli.bengal.10689.7214">dli.bengal.10689.7214</a>, '
                       '<a href="https://archive.org/details/additionalremai00chegoog">additionalremai00chegoog</a>; dashes the microfilm scan lost are restored from the 1854 printing)'),
}
MC_SOURCE = ('Text: Robert Murray M’Cheyne (1813–1843), {what}, in {cite}, p. {page}. M’Cheyne died in 1843; the sermons are in the public domain. '
             'Read from the scan of that printing at the Internet Archive (<a href="https://archive.org/details/{ia}">{ia}</a>, {copy}); '
             'scanning errors were corrected by comparing {others}, keeping the wording, spelling and punctuation of the {year} printing. The text was machine-read from the scans and may contain small errors. Footnotes are omitted.')

def mc_sermons(V):
    allS = []
    for b in ('memoir', 'additional'):
        R = read_book(b, V)
        items = {n: (p, t, r) for n, p, t, r in MBOOKS[b]['items']}
        for r in R:
            n = r['n']; p, title, refstr = items[n]; p = r['page'] or p
            blocks = structure(r['lines'])
            text, body, occ, heads_txt = [], [], [], []; lead = ''
            for kind, idx in blocks:
                idx = set(idx); s = block_text(r['words'], r['toks'], idx)
                if not s: continue
                if kind == 'title': heads_txt.append(s); continue
                if kind == 'text':
                    m = re.search(r'([”"’])\s*[—-]?\s*[1-3]?\s*[A-Z][A-Za-z.]{1,10}\s*[ivxlcIVXLC]{1,6}[.,]?\s*[\dIL][\d,\s\-–]*(?:[ivxlc]+\.\s*[\dIL]+)?\.?\s+([A-Za-z][a-z].{20,})$', s)
                    if m: lead = m.group(2); s = s[:m.start() + 1]
                    else: lead = ''
                    s = strip_ref(s).rstrip(' “‘')
                    s = smart(kjv_fix(s, M.refs_of(items[n][2])[0], V))
                    if not s.endswith(('.', '?', '!', '”', '’')): s += ''
                    text.append(s); continue
                if kind == 'date': occ.append(s); continue
                if lead and kind == 'p': s = lead + ' ' + s; lead = ''
                if kind == 'h':
                    if len(re.sub('[^A-Za-z]', '', s)) < 4: continue
                    if sum(c.isupper() for c in s) > 0.7 * sum(c.isalpha() for c in s): s = M.titlecase(s.lower())
                    body.append(('h', s)); continue
                ws_ = [O.key(w) for w in s.split() if O.key(w)]
                if ws_ and sum(1 for w in ws_ if w in V and len(w) >= 2 and w.isalpha()) < 0.5 * len(ws_) and len(s) < 120: continue   # scanner noise
                if kind == 'quote' and text and all(b_[0] == 'ind' for b_ in body) and len(body) < 3 and (REFEND.search(s) or REFEND2.search(s)):
                    joined = ' '.join([text[-1]] + [b_[1] for b_ in body] + [s]); body = []
                    text[-1] = smart(kjv_fix(strip_ref(joined).rstrip(' “‘'), M.refs_of(items[n][2])[0], V)); continue
                if kind == 'quote':
                    if len(re.sub(r'[^A-Za-z]', '', s)) < 4: continue
                    ls = sorted(idx)
                    lines = [block_text(r['words'], r['toks'], {li}) for li in ls]
                    short = sum(1 for li in ls if r['lines'][li]['end']) >= max(1, len(ls) // 2)
                    body.append(('verse', '<br>'.join(x for x in lines if x)) if short and len(ls) > 1 else ('ind', s)); continue
                body.append(('p', s))
            refs, _ = M.refs_of(refstr)
            if b == 'memoir':
                num = n; sid = f'mcheyne-{n:04d}'; what = f'Sermon {rn(n)}' if n <= 26 else 'Address'
                if n == 23: what = 'Sermon XXIII'
            elif n < 100: num = 100 + n; sid = f'mcheyne-{num:04d}'; what = f'Sermon {rn(n)}'
            else: num = 100 + n; sid = f'mcheyne-{num:04d}'; what = f'Lecture {rn(n - 100)}'
            words = sum(len(x[1].split()) for x in body)
            allS.append(dict(id=sid, num=num, book=b, title=title, dtitle=M.titlecase(title) if b == 'additional' else title, refs=refs, text=text, body=body,
                             occasion=occasions(heads_txt, title, b), dates=[re.sub(r'\b18[-–]([\dil])([\dil])\b', lambda m: '184' + m.group(2).replace('i', '1').replace('l', '1'), re.sub(r'[*’”"]+(?=\s|$)|^[“"\W]+(?=[A-Z])', '', d)).strip(' -') for d in occ], page=p, what=what, words=words, fixes=len(r['log']), used=r['used'], cover=r['cover'],
                             loglist=r['log'][:400]))
    return allS

def occasions(heads, title, b):
    out = []
    for h in heads:
        h = re.sub(r'[*†]', '', h).strip(' .”’"\'')
        if not h or O.SERMON_HEAD.match(h): continue
        if h.isupper() or sum(c.isupper() for c in h) > 0.7 * sum(c.isalpha() for c in h): h = M.titlecase(h.lower())
        if difflib.SequenceMatcher(None, O.key(h), O.key(title)).ratio() > 0.75: continue
        out.append(h)
    return out

def mc_render(s, prev, nxt):
    E = MC_EDITIONS[s['book']]
    refs_txt = S.refs_label(s['refs']) if s['refs'] else ''
    meta = f'<p class="sermon-meta"><b>Robert Murray M’Cheyne</b> · {s["what"]} · {E["short"]}' + \
           ''.join(f'<br><span class="delivered">{esc(h)}</span>' for h in s['occasion'] + s['dates']) + '</p>'
    text = ''
    if s['text'] or refs_txt:
        text = '<blockquote class="sermon-text">' + ''.join(f'<p>{esc(h)}</p>' for h in s['text']) + \
               (f'<span class="ref">{esc(refs_txt)}</span>' if refs_txt else '') + '</blockquote>'
    links = ''
    if s['refs']:
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{S.ref_hash(r)}">{esc(S.ref_label(r))}</a>' for r in s['refs']) + '</p>'
    body = []
    for kind, h in s['body']:
        if kind == 'h': body.append(f'<h2>{esc(h)}</h2>')
        elif kind == 'verse': body.append('<p class="verse">' + '<br>'.join(esc(x) for x in h.split('<br>')) + '</p>')
        elif kind == 'ind': body.append(f'<blockquote><p>{esc(h)}</p></blockquote>')
        else: body.append(f'<p>{esc(h)}</p>')
    def lab(x): return esc(x['dtitle'])
    pager = '<nav class="pager" aria-label="Sermons">' + (f'<a href="{prev["id"]}.html" rel="prev">← {lab(prev)}</a>' if prev else '<span></span>') + \
            '<a href="mcheyne.html">All of M’Cheyne</a>' + (f'<a href="{nxt["id"]}.html" rel="next">{lab(nxt)} →</a>' if nxt else '<span></span>') + '</nav>'
    src = MC_SOURCE.format(what=s['what'], cite=E['cite'], page=s['page'], ia=E['ia'], copy=E['copy'], others=E['others'],
                           year='1848' if s['book'] == 'memoir' else '1849')
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/mcheyne.html">M’Cheyne’s Sermons</a></p>'
            f'<h1>{esc(s["dtitle"])}</h1>{meta}{text}{links}<div class="sermon-body">{"".join(body)}</div>'
            f'<p class="sermon-source">{src}</p>{pager}')
    desc = f'Robert Murray M’Cheyne, {s["what"]}' + (f', on {refs_txt}' if refs_txt else '') + '.'
    return S.page(f'{s["dtitle"]} (M’Cheyne)', desc, f'/study/sermons/{s["id"]}.html', main)

# ---------------------------------------------------------------- Moody
MOODY_BOOKS = [
 dict(no=33520, key='wondrous-love', title='Wondrous Love, and Other Gospel Addresses',
      pub='(London and Glasgow: Pickering & Inglis, reprint; first issued 1876)', mode='h1',
      note='addresses delivered during Moody and Sankey’s first campaign in Great Britain'),
 dict(no=33015, key='overcoming-life', title='The Overcoming Life, and Other Sermons', pub='(New York, Chicago and Toronto: Fleming H. Revell, 1896)', mode='h1'),
 dict(no=33340, key='weighed-and-wanting', title='Weighed and Wanting: Addresses on the Ten Commandments',
      pub='(Chicago, New York and Toronto: Fleming H. Revell; copyright 1898 by the Bible Institute Colportage Association)', mode='h1', skip=['THE TEN COMMANDMENTS.']),
 dict(no=30740, key='men-of-the-bible', title='Men of the Bible', pub='(Chicago, New York and Toronto: Fleming H. Revell; copyright 1898 by the Bible Institute Colportage Association)', mode='h1'),
 dict(no=33014, key='to-the-work', title='To the Work! To the Work! Exhortations to Christians', pub='(Chicago, New York and Toronto: Fleming H. Revell, 1884)', mode='chapter'),
 dict(no=30449, key='way-to-god', title='The Way to God and How to Find It', pub='(Chicago, New York and Toronto: Fleming H. Revell, 1884)', mode='chapter'),
 dict(no=30657, key='sovereign-grace', title='Sovereign Grace: Its Source, Its Nature and Its Effects', pub='(Chicago, New York and Toronto: Fleming H. Revell, 1891)', mode='chapter', stop='GOSPEL DIALOGUES'),
 dict(no=27316, key='blessed-hope', title='That Gospel Sermon on the Blessed Hope', pub='(Yarmouth, Maine: Scriptural Publishing Society, tract no. 16; preached 1877)', mode='tract'),
]
VERSE_CLS = re.compile(r'^p\d(s?)\b')
def moody_blocks(no):
    t = open(f'{MSRC}/pg{no}.html', encoding='utf-8').read()
    t = t[t.find('*** START'):t.find('*** END')]
    t = re.sub(r'<img\b[^>]*\balt="([A-Za-z])"[^>]*>\s*', r'\1', t)        # drop-cap images
    t = re.sub(r'<img\b[^>]*>', '', t)
    t = re.sub(r'<a\b[^>]*\bpginternal\b[^>]*>.*?</a>', '', t, flags=re.S)
    t = re.sub(r'<span class="pagenum">.*?</span>', '', t, flags=re.S)
    out = []
    for m in re.finditer(r'<(h[1-6]|p)\b([^>]*)>(.*?)</\1>', t, re.S | re.I):
        tg, attr, inner = m.group(1).lower(), m.group(2), m.group(3)
        h = M.inline(inner).replace('\n', ' ')
        if not h: continue
        cls = (re.search(r'class="([^"]*)"', attr) or [None, ''])[1]
        if tg[0] == 'h': kind = tg
        elif VERSE_CLS.match(cls): kind = 'vs' if VERSE_CLS.match(cls).group(1) else 'v'
        elif cls.startswith('pt'): kind = 'tx'
        elif 'center' in attr or cls in ('pch', 'pc'): kind = 'c'
        else: kind = 'p'
        out.append((kind, h))
    # verse lines -> one block per stanza
    res = []
    for kind, h in out:
        if kind in ('v', 'vs'):
            if res and res[-1][0] == 'verse' and kind == 'v': res[-1] = ('verse', res[-1][1] + '<br>' + h)
            else: res.append(('verse', h))
        else: res.append((kind, h))
    return res

def moody_split(B):
    bl = moody_blocks(B['no'])
    P = lambda h: M.plain(h)
    starts = []
    if B['mode'] == 'tract': starts = [0]
    for i, (k, h) in enumerate(bl):
        if k == 'h1' and B['mode'] in ('h1', 'chapter'):
            if P(h) in B.get('skip', []): starts.append(-i - 1); continue
            if B.get('stop') and B['stop'] in P(h): starts.append(-i - 1); break
            starts.append(i)
    out = []
    for n, i in enumerate(starts):
        if i < 0: continue
        j = next((abs(x) - 1 if x < 0 else x for x in starts[n + 1:]), len(bl))
        seg = bl[i:j]
        if B['mode'] == 'tract':
            seg = bl[[k for k, (kk, h) in enumerate(bl) if kk == 'h3'][0] + 1:]
            seg = seg[:next((k for k, (kk, h) in enumerate(seg) if kk == 'h2'), len(seg))]
            title = 'That Gospel Sermon on the Blessed Hope'
        else:
            title = P(seg[0][1]); seg = seg[1:]
            if B['mode'] == 'chapter' or re.match(r'(?i)^(sovereign grace|chapter\b)', title):
                while seg and (seg[0][0] in ('c', 'p') and re.match(r'(?i)^chapter\s+[ivxl]+\.?$', P(seg[0][1]))): seg = seg[1:]
                if seg and seg[0][0] in ('h2', 'tx', 'c'): title = P(seg[0][1]); seg = seg[1:]
            if B['key'] == 'sowing': pass
        out.append(dict(title=title.strip(' .'), blocks=seg))
    return out

MOODY_REFS = {   # stated texts not given in a heading line, and misprinted references (printed reference kept on the page)
 ('wondrous-love', 7): 'Acts 16:23-40',
 ('overcoming-life', 1): '1 John 5:4-5', ('overcoming-life', 4): 'Genesis 7:1', ('overcoming-life', 6): 'Matthew 11:28',
 ('weighed-and-wanting', 1): 'Daniel 5:27', ('weighed-and-wanting', 2): 'Exodus 20:3', ('weighed-and-wanting', 3): 'Exodus 20:4-6',
 ('weighed-and-wanting', 4): 'Exodus 20:7', ('weighed-and-wanting', 5): 'Exodus 20:8-11', ('weighed-and-wanting', 6): 'Exodus 20:12',
 ('weighed-and-wanting', 7): 'Exodus 20:13', ('weighed-and-wanting', 8): 'Exodus 20:14', ('weighed-and-wanting', 9): 'Exodus 20:15',
 ('weighed-and-wanting', 10): 'Exodus 20:16', ('weighed-and-wanting', 11): 'Exodus 20:17',
 ('to-the-work', 1): 'John 11:39', ('to-the-work', 2): '1 Corinthians 13', ('to-the-work', 4): 'Luke 5:17-26', ('to-the-work', 5): 'Ephesians 5:14',
 ('to-the-work', 6): 'Exodus 25:1-8', ('to-the-work', 7): 'Mark 14:1-9', ('to-the-work', 8): 'Luke 10:29', ('to-the-work', 9): 'Matthew 5:14; Daniel 12:3',
 ('way-to-god', 3): 'Luke 18:10', ('way-to-god', 5): 'Matthew 16:16; John 6:69',
 ('sovereign-grace', 7): 'Titus 2:11-14',
}
REF_IN = re.compile(r"(?:—|\(|\bRead\s+|^|[”’]\s*)\s*((?:[1-3]\s*)?[A-Z][A-Za-z]+\.?\s+[\divxlc]+[.:]?\s*\d*[\d,\s\-–]*(?:;\s*(?:[1-3]\s*)?[A-Z][a-z]+\.?\s+[\divxlc]+[.:]?\s*[\d,\s\-–]*)*)\.?\s*\)?\.?\s*$")
def moody_ref(pt):
    pt = re.sub(r'\b([ivxlc]+):\s*', r'\1. ', pt.strip())
    m = REF_IN.search(pt)
    if not m: return [], pt
    refs, _ = M.refs_of(m.group(1))
    rest = pt[:m.start()].rstrip(' —(') if m.start() else ''
    return refs, rest

def moody_render_head(blocks, key, idx):
    head, i, refs, occasion = [], 0, [], []
    P = M.plain
    if blocks and blocks[0][0] == 'p' and P(blocks[0][1]).startswith('A Sermon delivered'):
        occasion.append(P(blocks[0][1])); blocks = blocks[1:]
    while i < len(blocks) and i < 4:
        k, h = blocks[i]; pt = P(h)
        isq = pt[:1] in '“"‘'
        refonly = bool(re.match(r'^\(?\s*(Read\s+)?(?:[1-3]\s*)?[A-Z][A-Za-z]+\.?\s+[ivxlc\d]+[.:,]?[\s\d,\-–.:]*\)?\.?$', pt))
        if k in ('tx', 'c') or (k == 'verse' and i == 0 and isq) or (k == 'p' and i == 0 and isq and len(pt) < 700 and
                (REF_IN.search(re.sub(r'\b([ivxlc]+):\s*', r'\1. ', pt)) or (i + 1 < len(blocks) and blocks[i + 1][0] == 'tx'))) or (refonly and i <= 2):
            r, rest = moody_ref(pt)
            refs += r
            if rest and not refonly: head.append(esc(rest) if k != 'verse' else h)
            elif not r: head.append(h)
            i += 1; continue
        break
    over = MOODY_REFS.get((key, idx))
    if over: refs = M.refs_of(over)[0]
    return head, S.merge_refs(refs), occasion, blocks[i:]

DROP_I = re.compile(r'^(<[^>]+>)*I(WANT|CAN|AM|HAVE|THINK|SHALL|WILL|DO|KNOW|BELIEVE|REMEMBER|HAD|SUPPOSE|WISH|SHOULD|WOULD|FIND|LIKE)\b')
def moody_body(blocks):
    out = []
    for n, (k, h) in enumerate(blocks):
        h = DROP_I.sub(lambda m: (m.group(1) or '') + 'I ' + m.group(2), h)
        if k[0] == 'h':
            nxt = blocks[n + 1] if n + 1 < len(blocks) else None
            pt = M.plain(h)
            # run-in side heads ("THE BIBLE STORIES REAL, | for that is what they are"): keep them in the sentence
            if nxt and nxt[0] == 'p' and re.match(r'^[a-z]', M.plain(nxt[1])) and not re.search(r'[.?!]$', pt):
                blocks[n + 1] = ('p', f'<strong>{esc(M.titlecase(pt)) if pt.isupper() else h}</strong> ' + nxt[1]); continue
            if out and out[-1][0] == 'p' and not re.search(r'[.?!:;”’)]$', M.plain(out[-1][1])) and pt.endswith(':') :
                out[-1] = ('p', out[-1][1] + f' <strong>{esc(M.titlecase(pt)) if pt.isupper() else h}</strong>'); continue
            out.append(('h3' if k == 'h4' else 'h2', esc(M.titlecase(pt)) if pt.isupper() else h)); continue
        out.append((k, h))
    return out

def build_moody():
    allS = []; num = 0
    for B in MOODY_BOOKS:
        for k, sm in enumerate(moody_split(B)):
            num += 1
            head, refs, occ, rest = moody_render_head(sm['blocks'], B['key'], k + 1)
            t = sm['title']
            dt = M.titlecase(t) if sum(c.isupper() for c in t) > 0.7 * max(1, sum(c.isalpha() for c in t)) else t
            dt = re.sub(r'([—-][“‘])(\w)', lambda m: m.group(1) + m.group(2).upper(), dt)
            body = moody_body(rest)
            words = sum(len(M.plain(h).split()) for _, h in body)
            allS.append(dict(id=f'moody-{num:04d}', num=num, book=B, idx=k + 1, title=t, dtitle=dt, refs=refs, text=head, body=body,
                             occasion=occ, words=words, vol=B['title']))
    write_author('moody', MOODY, allS, moody_render)
    rep = dict(total=len(allS), with_refs=sum(1 for s in allS if s['refs']),
               list=[dict(id=s['id'], book=s['book']['key'], title=s['dtitle'], ref=S.refs_label(s['refs']), words=s['words'],
                          text=[M.plain(x)[:80] for x in s['text']]) for s in allS])
    json.dump(rep, open(f'{WORK}/moody-report.json', 'w'), indent=1, ensure_ascii=False)
    print('moody', rep['total'], 'with refs', rep['with_refs'], 'words', sum(s['words'] for s in allS))

MOODY_SOURCE = ('Text: D. L. Moody (1837–1899), {what}, in <cite>{book}</cite> {pub}. Moody died in 1899; the sermons are in the public domain. '
                'Digital text from <a href="https://www.gutenberg.org/ebooks/{no}">Project Gutenberg eBook #{no}</a>, a transcription of that edition '
                'with its original wording and spelling.')
def moody_render(s, prev, nxt):
    B = s['book']
    refs_txt = S.refs_label(s['refs']) if s['refs'] else ''
    meta = f'<p class="sermon-meta"><b>D. L. Moody</b> · <cite>{esc(B["title"])}</cite>' + \
           ''.join(f'<br><span class="delivered">{esc(h)}</span>' for h in s['occasion']) + '</p>'
    text = ''
    if s['text'] or refs_txt:
        text = '<blockquote class="sermon-text">' + ''.join(f'<p>{h}</p>' for h in s['text']) + \
               (f'<span class="ref">{esc(refs_txt)}</span>' if refs_txt else '') + '</blockquote>'
    links = ''
    if s['refs']:
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{S.ref_hash(r)}">{esc(S.ref_label(r))}</a>' for r in s['refs']) + '</p>'
    body = []
    for k, h in s['body']:
        if k in ('h2', 'h3'): body.append(f'<{k}>{h}</{k}>')
        elif k == 'verse': body.append(f'<p class="verse">{h}</p>')
        else: body.append(f'<p>{h}</p>')
    pager = '<nav class="pager" aria-label="Sermons">' + (f'<a href="{prev["id"]}.html" rel="prev">← {esc(prev["dtitle"])}</a>' if prev else '<span></span>') + \
            '<a href="moody.html">All of Moody</a>' + (f'<a href="{nxt["id"]}.html" rel="next">{esc(nxt["dtitle"])} →</a>' if nxt else '<span></span>') + '</nav>'
    what = 'the sermon' if B['mode'] == 'tract' else (f'chapter {rn(s["idx"]).upper()}' if B['mode'] == 'chapter' else f'“{esc(s["dtitle"])}”')
    src = MOODY_SOURCE.format(what=what, book=esc(B['title']), pub=esc(B['pub']), no=B['no'])
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/moody.html">Moody’s Sermons</a></p>'
            f'<h1>{esc(s["dtitle"])}</h1>{meta}{text}{links}<div class="sermon-body">{"".join(body)}</div>'
            f'<p class="sermon-source">{src}</p>{pager}')
    desc = f'D. L. Moody, from {B["title"]}' + (f', on {refs_txt}' if refs_txt else '') + '.'
    return S.page(f'{s["dtitle"]} (Moody)', desc, f'/study/sermons/{s["id"]}.html', main)

MOODY = dict(name='D. L. Moody', short='Moody’s Sermons',
             about='and addresses by D. L. Moody (1837–1899), the American evangelist, from eight of his books published between 1876 and 1898',
             srcname=lambda s: f'<cite>{esc(s["book"]["title"])}</cite>')

# ---------------------------------------------------------------- shared output
def write_author(a, A, allS, render_fn):
    for f in os.listdir(OUTP):
        if f.startswith(a + '-') or f == a + '.html': os.remove(f'{OUTP}/{f}')
    dd = f'{OUTD}/{a}'
    if os.path.isdir(dd): shutil.rmtree(dd)
    os.makedirs(dd)
    index = {}
    for n, s in enumerate(allS):
        open(f'{OUTP}/{s["id"]}.html', 'w', encoding='utf-8').write(render_fn(s, allS[n - 1] if n else None, allS[n + 1] if n + 1 < len(allS) else None))
        per = {}
        for r in s['refs']:
            bid, c1, v1, c2, v2 = r
            for c in range(c1, c2 + 1):
                if not v1: x, z = 0, 0
                else:
                    x = v1 if c == c1 else 1
                    z = (v2 or v1) if c == c2 else S.nverses(bid, c)
                per.setdefault((bid, c), []).append((x, z, r))
        for (bid, c), lst in per.items():
            whole = any(x == 0 for x, z, r in lst)
            e = dict(id=s['id'], title=s['dtitle'], ref=S.refs_label([r for _, _, r in lst]),
                     v1=0 if whole else min(x for x, z, r in lst), v2=0 if whole else max(z for x, z, r in lst),
                     vol=s.get('vol', ''), no='', by=A['name'])
            index.setdefault(S.BY_ID[bid]['slug'], {}).setdefault(str(c), []).append(e)
    for slug, chs in index.items():
        for c in chs: chs[c].sort(key=lambda e: (e['v1'], e['v2'], e['id']))
        json.dump(dict(sorted(chs.items(), key=lambda kv: int(kv[0]))), open(f'{dd}/{slug}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    # author index page: by passage, then sermons with no stated text
    secs, nav = [], []
    for b in S.BOOKS:
        chs = index.get(b['slug'])
        if not chs: continue
        n = len({e['id'] for c in chs.values() for e in c})
        nav.append(f'<li><a href="#{b["slug"]}">{b["name"]}</a> <span class="r">{n}</span></li>')
        part = [f'<h2 id="{b["slug"]}">{b["name"]}</h2>']
        for c in sorted(chs, key=int):
            part.append(f'<h3>{"Psalm" if b["id"] == "Psa" else "Chapter"} {c}</h3><ul class="sermons">' + ''.join(
                f'<li><a href="{e["id"]}.html">{esc(e["title"])}</a> <span class="r">{esc(e["ref"])}</span></li>' for e in chs[c]) + '</ul>')
        part.append('<p class="top"><a href="#top">↑ Books</a></p>')
        secs.append(''.join(part))
    unref = [s for s in allS if not s['refs']]
    if unref:
        secs.append('<h2 id="other">Other sermons</h2><ul class="sermons">' + ''.join(
            f'<li><a href="{s["id"]}.html">{esc(s["dtitle"])}</a> <span class="r">{A["srcname"](s)}</span></li>' for s in unref) + '</ul>')
        nav.append(f'<li><a href="#other">Other sermons</a> <span class="r">{len(unref)}</span></li>')
    main_html = (f'<div class="sermon-index"><p class="crumbs" id="top"><a href="/study/">Bible study</a></p><h1>{A["short"]}</h1>'
                 f'<p>{len(allS)} sermons {A["about"]}, in their original wording, listed by the Bible passage each one preaches on. '
                 'A sermon on more than one text is listed under each. Each sermon also appears in the Study Tools beside its passage.</p>'
                 f'<ul class="book-list">{"".join(nav)}</ul>{"".join(secs)}</div>')
    open(f'{OUTP}/{a}.html', 'w', encoding='utf-8').write(S.page(A['short'], f'{A["name"]}’s sermons in their original wording, indexed by Bible passage.',
                                        f'/study/sermons/{a}.html', main_html).replace('bio-page sermon-page', 'bio-page sermon-page sermon-index-page'))
    return index

MC = dict(name='Robert Murray M’Cheyne', short='M’Cheyne’s Sermons',
          about='and lectures by Robert Murray M’Cheyne (1813–1843), minister of St Peter’s Church, Dundee, from the <cite>Memoir and Remains</cite> '
                'edited by Andrew Bonar (1848 printing) and the <cite>Additional Remains</cite> (1849)',
          srcname=lambda s: MC_EDITIONS[s['book']]['short'])

def build_mcheyne():
    V = O.build_vocab()
    allS = mc_sermons(V)
    for s in allS: s['vol'] = 'Memoir and Remains' if s['book'] == 'memoir' else 'Additional Remains'
    write_author('mcheyne', MC, allS, mc_render)
    rep = dict(total=len(allS), with_refs=sum(1 for s in allS if s['refs']),
               list=[dict(id=s['id'], title=s['dtitle'], ref=S.refs_label(s['refs']), what=s['what'], page=s['page'], words=s['words'],
                          fixes=s['fixes'], cover=[round(c, 3) for c in s['cover']], text=s['text'][:1], occasion=s['occasion'], dates=s['dates'])
                     for s in allS])
    json.dump(rep, open(f'{WORK}/mcheyne-report.json', 'w'), indent=1, ensure_ascii=False)
    json.dump({s['id']: s['loglist'] for s in allS}, open(f'{WORK}/mcheyne-fixes.json', 'w'), indent=0, ensure_ascii=False)
    print('mcheyne', rep['total'], 'with refs', rep['with_refs'], 'words', sum(s['words'] for s in allS))

if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
    which = sys.argv[1:] or ['moody', 'mcheyne']
    if 'mcheyne' in which: build_mcheyne()
    if 'moody' in which: build_moody()
