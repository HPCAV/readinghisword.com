# Builds J. C. Ryle's sermons, papers and addresses for the Study Tools, in their original wording.
#   Practical Religion: Project Gutenberg #38162 (a transcription of the original 1878 text), checked word by word against
#                       the 1883 Hunt printing (archive.org practicalreligio00ryle).
#   Other books: archive.org scans of printings from Ryle's lifetime (djvu.xml OCR), read as the M'Cheyne pages are
#                (sermons_classic2.py): one base scan per book; where another printing or a transcription of another
#                printing exists, it is aligned word by word and used only to outvote scanning errors in the base.
#                Remaining non-words are repaired only when one known word could have been misread as them.
# Not used: "Expository Thoughts on the Gospels" (a commentary), modern editions and later anthologies; "The Two Bears, and
# Other Sermons for Children" (BEARS below), whose only scan has a library stamp over words on most pages.
# All inputs are untrusted data:  python3 -I scripts/sermons_ryle.py
# Writes demo/sermons/ryle-<nnnn>.html, demo/sermons/ryle.html, demo/data/sermons2/ryle/<book>.json,
# and /home/claude/sermons2/work/ryle-report.json.
import sys, os, re, json, html, pickle, statistics, collections, difflib, glob
sys.path.insert(0, '/home/claude/rhw/scripts')
import sermons as S
import sermons_maclaren as M
import sermons_ocr as O
import sermons_classic2 as C

SRC = '/home/claude/sermons2/src/ryle'
WORK = '/home/claude/sermons2/work'
CACHE = WORK + '/ryle'
esc = C.esc

# (number, title as printed in the contents, printed page or None)
HOLINESS = [(1, 'Sin', 1), (2, 'Sanctification', 22), (3, 'Holiness', 49), (4, 'The Fight', 74), (5, 'The Cost', 97),
            (6, 'Growth', 119), (7, 'Assurance', 143), (8, 'Moses—An Example', 191), (9, 'Lot—A Beacon', 212),
            (10, 'A Woman to Be Remembered', 232), (11, 'Christ’s Greatest Trophy', 258), (12, 'The Ruler of the Waves', 278),
            (13, 'The Church Which Christ Builds', 306), (14, 'Visible Churches Warned', 324), (15, '“Lovest Thou Me?”', 340),
            (16, 'Without Christ', 358), (17, 'Thirst Relieved', 370), (18, '“Unsearchable Riches”', 394), (19, 'Wants of the Times', 411),
            (20, '“Christ Is All”', 436), (0, 'Extracts from Old Writers', 460)]
OLDPATHS = [(1, 'Inspiration', 1), (2, 'Our Souls', 40), (3, 'Few Saved', 64), (4, 'Our Hope', 93), (5, 'Alive or Dead', 121),
            (6, 'Our Sins', 150), (7, 'Forgiveness', 179), (8, 'Justification', 211), (9, 'The Cross of Christ', 239), (10, 'The Holy Ghost', 263),
            (11, 'Having the Spirit', 291), (12, 'Conversion', 322), (13, 'The Heart', 340), (14, 'Christ’s Invitation', 358), (15, 'Faith', 376),
            (16, 'Repentance', 403), (17, 'Christ’s Power to Save', 436), (18, 'Election', 458), (19, 'Perseverance', 476)]
KNOTS = [(1, 'Evangelical Religion', 1), (2, 'Only One Way of Salvation', 26), (3, 'Private Judgment', 44), (4, 'The Thirty-Nine Articles', 62),
         (5, 'Baptism', 87), (6, 'Regeneration', 110), (7, 'Prayer-Book Statements about Regeneration', 130), (8, 'The Lord’s Supper', 163),
         (9, 'The Real Presence', 190), (10, 'The Church', 212), (11, 'The Priest', 242), (12, 'Confession', 260), (13, 'Worship', 277),
         (14, 'The Sabbath', 298), (15, 'Pharisees and Sadducees', 325), (16, 'Divers and Strange Doctrines', 347),
         (17, 'The Fallibility of Ministers', 363), (18, 'Apostolic Fears', 385), (19, 'Idolatry', 400)]
COMING = [(1, 'Watch', 1), (2, 'Occupy', 41), (3, 'What Time Is It?', 71), (4, 'Idolatry to Be Destroyed at Christ’s Coming', 97),
          (5, 'Scattered Israel to Be Gathered', 123), (6, 'The Reading Which Is Blessed', 149), (7, '“And So All Israel Shall Be Saved”', 178),
          (8, 'The Heirs of God', 198)]
RACE = [(1, 'A Bad Heart', 1), (2, 'Regeneration (1)', None), (3, 'Regeneration (2)', None), (4, 'Regeneration (3)', 42), (5, 'Saving Faith', 57),
        (6, 'Come unto Me', 67), (7, 'The Lord Our Righteousness', 79), (8, 'Self-Righteousness', 97), (9, 'The Character of the True Christian', None),
        (10, 'The Privileges of the True Christian', 126), (11, 'The Grace of God in Vain', 139), (12, 'The Christian Race', 154),
        (13, 'What Think Ye of Christ?', 168), (14, 'The Unchanging Christ', 179), (15, 'The Second Advent (The Ten Virgins)', None),
        (16, 'The Compassion of Jesus', 219), (17, 'Profit and Loss', 231), (18, 'Enoch Walking with God|Enoch', None), (19, 'Daniel Found Faithful|Daniel', 258),
        (20, 'A Pillar in God’s Temple', 269), (21, '“Knocking, Knocking”', 280), (22, 'The Blood of the Lamb', None), (23, 'Heaven', 312),
        (24, 'Ready to Be Offered', 325)]
BEARS = [(1, 'The Two Bears', 1), (2, 'Children Walking in Truth', 21), (3, 'Little and Wise', 43), (4, 'No More Crying!', 63),
         (5, 'The Happy Little Girl', 83), (6, 'Little Things', 89), (7, 'Seeking the Lord Early', 111)]

# Texts at the head of each piece, as printed there (checked by hand; see the report).
REFS = {
 ('race', 1): 'Jeremiah 17:9-10', ('race', 2): 'John 3:3', ('race', 3): 'John 3:3', ('race', 4): 'John 3:3', ('race', 5): 'John 3:16',
 ('race', 6): 'Matthew 11:28', ('race', 7): 'Jeremiah 23:6', ('race', 8): 'Luke 18:9', ('race', 9): 'John 10:27-28', ('race', 10): 'John 10:27-28',
 ('race', 11): '2 Corinthians 6:1', ('race', 12): 'Hebrews 12:1-2', ('race', 13): 'Matthew 22:42', ('race', 14): 'Hebrews 13:8',
 ('race', 15): 'Matthew 25:1-13', ('race', 16): 'Mark 6:34', ('race', 17): 'Mark 8:36', ('race', 18): 'Genesis 5:24', ('race', 19): 'Daniel 6:5',
 ('race', 20): 'Revelation 3:12', ('race', 21): 'Revelation 3:20', ('race', 22): 'Revelation 7:14-17', ('race', 23): 'Revelation 21:27',
 ('race', 24): '2 Timothy 4:6-8',
 ('coming', 1): 'Matthew 25:1-13', ('coming', 2): 'Luke 19:11-13', ('coming', 3): 'Romans 13:12', ('coming', 4): 'Isaiah 2:18',
 ('coming', 5): 'Jeremiah 31:10', ('coming', 6): 'Revelation 1:1-3', ('coming', 7): 'Romans 11:26', ('coming', 8): 'Romans 8:14-17',
 ('bears', 1): '2 Kings 2:23-24', ('bears', 2): '2 John 1:4', ('bears', 3): 'Proverbs 30:24-28', ('bears', 4): 'Revelation 21:4', ('bears', 7): 'Proverbs 8:17',
 ('knots', 3): '1 Thessalonians 5:21', ('knots', 7): 'John 3:3', ('knots', 9): 'Exodus 33:15', ('knots', 11): 'Hebrews 4:14', ('knots', 12): '1 John 1:9',
 ('knots', 13): 'John 4:24; Philippians 3:3; Matthew 15:9; Colossians 2:23', ('knots', 14): 'Exodus 20:8', ('knots', 15): 'Matthew 16:6',
 ('knots', 16): 'Hebrews 13:9', ('knots', 17): 'Galatians 2:11-16', ('knots', 18): '2 Corinthians 11:3', ('knots', 19): '1 Corinthians 10:14',
 ('holiness', 1): '1 John 3:4', ('holiness', 2): 'John 17:17; 1 Thessalonians 4:3', ('holiness', 3): 'Hebrews 12:14', ('holiness', 4): '1 Timothy 6:12',
 ('holiness', 5): 'Luke 14:28', ('holiness', 6): '2 Peter 3:18', ('holiness', 7): '2 Timothy 4:6-8', ('holiness', 8): 'Hebrews 11:24-26',
 ('holiness', 9): 'Genesis 19:16', ('holiness', 10): 'Luke 17:32', ('holiness', 11): 'Luke 23:39-43', ('holiness', 12): 'Mark 4:37-40',
 ('holiness', 13): 'Matthew 16:18', ('holiness', 14): 'Revelation 3:22', ('holiness', 15): 'John 21:16', ('holiness', 16): 'Ephesians 2:12',
 ('holiness', 17): 'John 7:37-38', ('holiness', 18): 'Ephesians 3:8', ('holiness', 19): '1 Chronicles 12:32', ('holiness', 20): 'Colossians 3:11',
 ('oldpaths', 1): '2 Timothy 3:16', ('oldpaths', 2): 'Mark 8:36', ('oldpaths', 3): 'Luke 13:23', ('oldpaths', 4): '2 Thessalonians 2:16',
 ('oldpaths', 5): 'Ephesians 2:1', ('oldpaths', 6): 'Job 13:23; Isaiah 59:12; Psalm 51:2', ('oldpaths', 7): '1 John 2:12', ('oldpaths', 8): 'Romans 5:1',
 ('oldpaths', 9): 'Galatians 6:14', ('oldpaths', 10): 'Romans 8:9', ('oldpaths', 11): 'Jude 1:19', ('oldpaths', 12): 'Acts 3:19',
 ('oldpaths', 13): 'Proverbs 23:26; Acts 8:21', ('oldpaths', 14): 'Matthew 11:28', ('oldpaths', 15): 'John 3:16', ('oldpaths', 16): 'Luke 13:3',
 ('oldpaths', 17): 'Hebrews 7:25', ('oldpaths', 18): '1 Thessalonians 1:4; 2 Peter 1:10', ('oldpaths', 19): 'John 10:28',
}
TEXTS = {   # quotations the scans damaged beyond repair against the KJV, as printed
 ('holiness', 4): ['“Fight the good fight of faith.”'],                       # the scan lost the italic "faith"
 ('holiness', 17): ['“In the last day, that great day of the feast, Jesus stood and cried, saying, If any man thirst, let him come unto Me, and drink. '
                    'He that believeth on Me, as the Scripture hath said, out of his belly shall flow rivers of living water.”'],   # scan: "ended"; the 1952 printing reads "cried"
}
TEXTS[('holiness', 11)] = ['“And one of the malefactors which were hanged railed on Him, saying, If Thou be Christ, save Thyself and us. But the other answering '
    'rebuked him, saying, Dost not thou fear God, seeing thou art in the same condemnation? And we indeed justly; for we receive the due reward of our '
    'deeds: but this Man hath done nothing amiss. And he said unto Jesus, Lord, remember me when Thou comest into Thy kingdom. And Jesus said unto him, '
    'Verily I say unto thee, To-day shalt thou be with Me in paradise.”']
TEXTS[('knots', 13)] = ['“God is a Spirit: and they that worship Him must worship Him in spirit and in truth.”',
    '“We are the circumcision, which worship God in the spirit.”', '“In vain they do worship Me.”', '“A show of wisdom in will-worship.”']
WORDFIX = {   # (piece) -> [(as machine-read, as printed)], each checked against the scan or a second reading of it
 ('coming', 7): [('corns out of Sion', 'come out of Sion')],
 ('knots', 3): [('holdfast that', 'hold fast that')],
 ('race', 15): [('bride groom', 'bridegroom')],
 ('holiness', 11): [(r'^thou be with Me in paradise\.”—‘Luke xxiii\. 39—43\.\s*', ''), ('THE BE are few', 'THERE are few')],
 ('race', 6): [('^are few texts', 'THERE are few texts')],
 ('race', 20): [('^“ORETHREN', 'BRETHREN'), ('turn to JD the', 'turn to the')],
 ('race', 11): [('these […] words', 'these words')],
}
RUNHEADS = {'coming': ['comingevents', 'andpresentduties', 'presentduties'], 'knots': ['knotsuntied'], 'holiness': ['holiness'],
            'oldpaths': ['oldpaths'], 'race': ['thechristianrace']}
NOTEXT = {('knots', n) for n in (1, 2, 4, 5, 6, 8, 10)} | {('bears', 5), ('bears', 6)}

END = r'(?i)^\W*(?:L[O0]ND[O0]N|LOVDOV|London)\W*$|Date Due|^\W*(?:L[O0]ND[O0]N|LOVDOV)\s*:|^\W*W[O0][RE]K?E?K?S\W*$|SELECTION FROM THE|PUBLI\w+ BY|^THE\s+END|^FINIS|PRINTED\s+BY|Print\w{0,3}\s*by|Ayl\w{1,3}sbury'
def TESS(i): return ('tess:' + i, 'a second reading of the same scan with another OCR program (Tesseract)')
BOOKS = [
 dict(key='coming', base='comingeventsand00evengoog', items=COMING, unit='Sermon', num0=100,
      title='Coming Events and Present Duties', vol='Coming Events and Present Duties',
      cite='<cite>Coming Events and Present Duties: Being Miscellaneous Sermons on Prophetical Subjects</cite>, second, enlarged edition (this copy dated 1879; first published 1867)',
      copy='Oxford University copy, scanned by Google', others=[TESS('comingeventsand00evengoog')], end=None),
 dict(key='knots', base='knotsuntied00ryleuoft', items=KNOTS, unit='Paper', num0=300,
      title='Knots Untied', vol='Knots Untied',
      cite='<cite>Knots Untied: Being Plain Statements on Disputed Points in Religion, from the Standpoint of an Evangelical Churchman</cite>, tenth edition (London: William Hunt and Company, 1885; first published 1874)',
      copy='Trinity College, University of Toronto copy', others=[TESS('knotsuntied00ryleuoft'), ('knotsuntied0000john', 'the 1927 London printing (<a href="https://archive.org/details/knotsuntied0000john">knotsuntied0000john</a>)')], end=None),
 dict(key='holiness', base='hol1887', ia='HolinessJ.C.Ryle1887', items=HOLINESS, unit='Paper', num0=400,
      title='Holiness', vol='Holiness',
      cite='<cite>Holiness: Its Nature, Hindrances, Difficulties, and Roots</cite>, enlarged edition (London: William Hunt and Company, 1887; first published 1877, enlarged 1879)',
      copy='a scan uploaded by an Internet Archive user', others=[('ccel_holiness', 'the 1952 London (James Clarke) printing as transcribed by the Christian Classics Ethereal Library')],
      end=None),
 dict(key='oldpaths', base='oldpathsbeingpla00ryle', items=OLDPATHS, unit='Paper', num0=500,
      title='Old Paths', vol='Old Paths',
      cite='<cite>Old Paths: Being Plain Statements on Some of the Weightier Matters of Christianity</cite> (London: William Hunt and Company, 1878; first published 1877)',
      copy='Princeton Theological Seminary Library copy', others=[TESS('oldpathsbeingpla00ryle')], minpg=17, end=None),
 dict(key='practical', gutenberg=38162, items=None, unit='Paper', num0=600,
      title='Practical Religion', vol='Practical Religion',
      cite='<cite>Practical Religion: Being Plain Papers on the Daily Duties, Experience, Dangers, and Privileges of Professing Christians</cite> (first published 1878)'),
 dict(key='race', base='thechristianrace00ryleuoft', items=RACE, unit='Sermon', num0=700,
      title='The Christian Race, and Other Sermons', vol='The Christian Race, and Other Sermons',
      cite='<cite>The Christian Race, and Other Sermons</cite>, selected from his manuscripts with his consent by T. J. Madden, Archdeacon of Warrington (London: Hodder and Stoughton, 1900)',
      copy='Trinity College, University of Toronto copy', others=[TESS('thechristianrace00ryleuoft')], minpg=17, end=None),
]
BY = {b['key']: b for b in BOOKS}

# ---------------------------------------------------------------- scans
def pages_of(name):
    pk = f'{CACHE}/{name}.pkl'
    if not os.path.exists(pk):
        x = open(f'{SRC}/{name}.xml', encoding='utf-8', errors='replace').read()
        x = re.sub(r'coords="(\d+,\d+,\d+,\d+),\d+"', r'coords="\1"', x)          # some scans give five coordinates
        tmp = f'{CACHE}/{name}.norm.xml'; open(tmp, 'w', encoding='utf-8').write(x)
        pickle.dump(O.load_pages(tmp), open(pk, 'wb')); os.remove(tmp)
    return pickle.load(open(pk, 'rb'))

ROMAN_HEAD = re.compile(r'^\W*[IVXLCivxlc]{1,7}\.?\s+[A-Z][A-Z’\'.,;:\- ]{2,}\.?\s*$|^\W*[A-Z][A-Z’\'.,;:\- ]{2,}\.?\s+[IVXLCivxlc]{1,7}\.?\s*$')
FOOTMARK = re.compile(r'^[*†‡§](?![*"\'“])')
def page_lines(pages):
    """O.page_lines, with: running heads with roman page numbers dropped, Google notices dropped, and footnotes found by their
    mark (a line in the lower half of the page that opens with *, †, ‡ or §) whatever their type size."""
    out = []
    for pi, p in enumerate(pages):
        L = sorted(p['lines'], key=lambda l: l['y'])
        if not L: continue
        hb0 = statistics.median([l['h'] for l in L]) or 30
        M_ = []
        for l in L:
            q = next((q for q in M_[-3:] if abs((l['y'] + l['h']) - (q['y'] + q['h'])) < 0.6 * hb0 and (l['x'] > q['r'] or l['r'] < q['x'])), None)
            if q is None: M_.append(dict(l)); continue
            first, second = (q, l) if q['x'] < l['x'] else (l, q)
            q.update(words=first['words'] + second['words'], x=min(q['x'], l['x']), r=max(q['r'], l['r']), h=max(q['h'], l['h']), y=min(q['y'], l['y']))
        L = [l for l in M_ if not (re.search(r'Digitized by|by\s+Google|^\W*Google\W*$|^\W*[CG]oo[gq]le\W*$', O.text_of(l)) and len(O.text_of(l)) < 40)]
        if not L: continue
        wide = [l for l in L if l['r'] - l['x'] > 0.5 * (max(x['r'] for x in L) - min(x['x'] for x in L))] or L
        margin = O.pct([l['x'] for l in wide], 0.2); right = O.pct([l['r'] for l in wide], 0.8)
        hb = statistics.median([l['h'] for l in wide]) or 30
        chap = None
        while L and (O.is_runhead(O.text_of(L[0])) or ROMAN_HEAD.match(O.text_of(L[0])) or re.match(r'^\W*\d+\W*$', O.text_of(L[0]))):
            if L[0]['h'] > 1.3 * hb and not re.match(r'^\W*[\dIVXLCivxlc]+\W*$', O.text_of(L[0])): break     # a title in large type
            chap = re.fullmatch(r'\W*[IVXLC]{1,6}\.?\W*', O.text_of(L[0]).strip())
            L = L[1:]
            if chap: break                                   # a chapter numeral: the title follows
        if L and len(L) > 3 and not chap:   # a running head whose page number was misread ('A BAD HEART n')
            t0 = O.text_of(L[0]).strip(); a0 = re.sub(r'[^A-Za-z]', '', t0)
            if L[0]['h'] <= 1.15 * hb and not re.match(r'^\W*[IVXLC]+\.?\W*$', O.text_of(L[1]).strip()) and len(t0) < 50 and len(a0) >= 4 and sum(c.isupper() for c in a0[:-2]) >= 0.9 * len(a0[:-2]) and re.search(r'\s\W*[a-z0-9IlO]{1,3}\W*$', t0) \
                    and not re.search(r'\s(?:I|A|O)\W*$', t0): L = L[1:]
        while L and O.FOOT_RE.match(O.text_of(L[-1])) and L[-1]['r'] - L[-1]['x'] < 0.3 * (right - margin): L = L[:-1]
        if not L: continue
        top, bot = L[0]['y'], L[-1]['y']
        foot = False
        for k, l in enumerate(L):
            t = O.text_of(l)
            if (l['h'] < 0.8 * hb and re.match(r'^[*†‡§]', t) and l['y'] > L[len(L) // 2]['y']) or \
               (FOOTMARK.match(t) and k >= 3 and l['y'] > top + 0.4 * (bot - top)): foot = True
            if foot: continue
            out.append(dict(pg=pi, words=[x for w in l['words'] for x in w.split()], x=l['x'], r=l['r'], h=l['h'], y=l['y'],
                            indent=l['x'] - margin > 0.8 * hb, centered=(l['x'] - margin > 2 * hb and right - l['r'] > 2 * hb),
                            small=l['h'] < 0.8 * hb, end=right - l['r'] > 3 * hb))
    return out

def find_heads(L, items, minpg=0):
    """Index of each item's title line: a centred capitals line close to the item's title, in order (and near its page)."""
    def caps(t):
        a = re.sub(r'[^A-Za-z]', '', t); return len(a) >= 3 and sum(c.isupper() for c in a) >= 0.75 * len(a)
    cands = []
    for i, l in enumerate(L):
        t = O.text_of(l).strip()
        if l['pg'] < minpg or not caps(t) or len(t) > 70: continue
        cands.append(i)
    heads = {}; ptr = 0; offs = []
    for n, title, p in items:
        tks = [O.key(t) for t in title.split('|')]
        best = None
        for i in cands:
            if i < ptr: continue
            k1 = O.key(O.text_of(L[i]))
            k2 = k1 + (O.key(O.text_of(L[i + 1])) if i + 1 < len(L) else '')
            if not any(max(difflib.SequenceMatcher(None, k1, tk).ratio(), difflib.SequenceMatcher(None, k2[:len(tk) + 2], tk).ratio())
                       >= (0.8 if len(tk) <= 6 else 0.72) for tk in tks): continue
            if p is not None and offs:
                if abs(L[i]['pg'] - (p + statistics.median(offs))) > 2: continue
            # a real heading starts a page or follows a numeral line / blank page top
            prev = O.text_of(L[i - 1]).strip() if i else ''
            if not (i == 0 or L[i - 1]['pg'] != L[i]['pg'] or re.match(r'^\W*[IVXLCivxlc1l\]\[|HUn]{1,6}\W*$', prev) or len(prev) < 6
                    or (L[i - 1]['centered'] and (caps(prev) or len(prev) < 30) and len(prev) < 40)
                    or (i >= 2 and L[i - 2]['pg'] != L[i - 1]['pg'] and len(prev) < 30)):
                continue
            best = i; break
        heads[n] = best
        if best is not None:
            ptr = best + 1
            if p is not None: offs.append(L[best]['pg'] - p)
    return heads, (statistics.median(offs) if offs else 0)

def split_dashes(toks):
    """'religion,—when' -> 'religion,—' 'when': words joined by a dash are voted on one by one."""
    out = []
    for t in toks:
        parts = re.split(r'(?<=[—])(?=[\w“‘"\'(])|(?<=\w[.,;:!?])(?=—)|(?<=[a-z])(?=—)', t['t'])
        parts = [x for x in re.split(r'(?<=—)(?=[\w“‘"\'(])', t['t']) if x]
        if len(parts) > 1: out.extend(dict(t, t=x) for x in parts)
        else: out.append(t)
    return out

JUNK = {'hy', 'wa', 'tbe', 'aud', 'bo', 'iu', 'thc', 'bnt', 'ihe', 'tiie', 'liis', 'tlie', 'aa', 'tho', 'whicli', 'wliich', 'Avhich', 'avas', 'av'}

_TXT = {}
def other_tokens(name, V):
    if name not in _TXT:
        pk = f'{CACHE}/{name}.tok.pkl'
        if name.startswith('tess:'):          # join the page files of the second reading
            d = f'{CACHE}/tess/{name[5:]}'
            if not os.path.isdir(d): _TXT[name] = ([], [], {}); return _TXT[name]
            open(f'{d}.txt', 'w', encoding='utf-8').write('\n'.join(open(f, encoding='utf-8', errors='replace').read() for f in sorted(glob.glob(d + '/p-*.txt'))))
            if os.path.exists(pk): os.remove(pk)
        if os.path.exists(pk): _TXT[name] = pickle.load(open(pk, 'rb'))
        else:
            p = f'{CACHE}/tess/{name[5:]}.txt' if name.startswith('tess:') else f'{SRC}/{name}.txt'
            toks = split_dashes(O.tokens_from_lines(O.txt_lines(p), V))
            keys = [O.key(t['t']) for t in toks]
            _TXT[name] = (toks, keys, dict(O.ngram_index(keys)))
            if not name.startswith('tess:'): pickle.dump(_TXT[name], open(pk, 'wb'))
    return _TXT[name]

def locate(bkeys, okeys, oidx, n=4):
    sp = O.locate(bkeys, okeys, oidx)
    if sp: return sp
    offs = []                                   # the base runs on past the witness (notes, appendix): anchor the start only
    for i in range(0, min(len(bkeys), 1500)):
        g = tuple(bkeys[i:i + n])
        if len(g) == n and all(g) and len(oidx.get(g, ())) == 1: offs.append(oidx[g][0] - i)
    if len(offs) < 5: return None
    best = max(offs, key=lambda o: sum(1 for x in offs if abs(x - o) <= 25))
    if sum(1 for x in offs if abs(x - best) <= 25) < 5: return None
    return max(0, int(best) - 40), min(len(okeys), int(best) + int(len(bkeys) * 1.1) + 200)

def balance_quotes(lines):
    """Attach lone double quotes to the word they belong to, by counting open and closed quotes (the scans often set a
    space inside the quotation marks)."""
    out = [dict(l, words=list(l['words'])) for l in lines]
    flat = [(li, wi) for li, l in enumerate(out) for wi in range(len(l['words']))]
    state = False; carry = None
    for n, (li, wi) in enumerate(flat):
        if wi == 0 and out[li].get('indent') and not out[li].get('centered'): state = False
        w = out[li]['words'][wi]
        if carry is not None:
            w = carry + w; out[li]['words'][wi] = w; carry = None
        if re.fullmatch(r'["“”]{1,2}|\'\'|«|»|\*\*|<<|>>', w):
            if not state:
                out[li]['words'][wi] = ''; carry = '"'; state = True
            else:
                pli, pwi = next(((a, b) for a, b in reversed(flat[:n]) if out[a]['words'][b]), (None, None))
                if pli is not None: out[pli]['words'][pwi] += '"'
                out[li]['words'][wi] = ''; state = False
            continue
        k = len(re.findall(r'["“”]', w))
        if k == 0: continue
        if k >= 2: state = not re.search(r'["”]\W*$', w) and state; continue
        if re.match(r'^\W*["“]', w) and not re.search(r'["”]\W*$', w): state = True
        elif re.search(r'["”]\W*$', w): state = False
        elif re.match(r'^\W*”', w): state = True
    for l in out: l['words'] = [w for w in l['words'] if w]
    return out

def span_repair(words, others, V, log):
    """Runs of scanner garbage (a library stamp, a blot) that a witness reads as ordinary words: take the witness's words."""
    out = list(words)
    for toks, mp, spans in others:            # letters read as figures ('part43'): the witness's word
        for i, w in enumerate(out):
            if w and mp[i] is not None and re.search(r'[A-Za-z]\d|\d[A-Za-z]', w) and not re.fullmatch(r'\W*\d+(st|nd|rd|th|d)\W*', w):
                a = toks[mp[i]]['t']
                if re.fullmatch(r'\W*[A-Za-z’\'-]+\W*', a) and O.key(a) in V:
                    pre, core, suf = O.edges(w); out[i] = pre + O.edges(a)[1] + suf; log.append((i, w, out[i]))
    for toks, mp, spans in others[:1]:
        for i1, i2, j1, j2 in spans:
            if i2 - i1 > 12 or j2 - j1 > 12 or j2 <= j1: continue
            bs = out[i1:i2]; ws = [toks[j]['t'] for j in range(j1, j2)]
            bad = sum(1 for w in bs if O.key(w) not in V or O.ODD.search(O.edges(w)[1]) or re.search(r'[\\^|{}\[\]]', w))
            if bad < max(2, 0.6 * len(bs)): continue
            if not all(O.key(w) in V or not O.key(w) for w in ws): continue
            rep = ' '.join(ws)
            log.append((i1, ' '.join(bs), rep)); out[i1] = rep
            for k in range(i1 + 1, i2): out[k] = ''
    return out

# spelling repair for words no witness could settle -----------------------------------------
_F = None
def freq():
    global _F
    if _F is None:
        c = collections.Counter()
        for f in glob.glob('/home/claude/sermons2/src/maclaren/*.txt') + [f'{SRC}/pg38162.txt', f'{SRC}/ccel_holiness.txt']:
            t = open(f, encoding='utf-8', errors='replace').read().replace('’', "'")
            c.update(re.sub(r'[^a-z]', '', w.lower()) for w in t.split())
        _F = c
    return _F
PAIRS = [(a, b) for p in O.CONF for a, b in (tuple(p), tuple(p)[::-1])] + [('rn', 'm'), ('m', 'rn'), ('li', 'h'), ('tl', 'd'), ('ii', 'n'), ('n', 'ii'), ('c', 'e'), ('e', 'c')]
def candidates(k, V):
    out = set()
    for a, b in PAIRS:
        st = 0
        while True:
            i = k.find(a, st)
            if i < 0: break
            w = k[:i] + b + k[i + len(a):]
            if w in V: out.add(w)
            st = i + 1
    for i in range(len(k)):                      # a letter the scanner invented
        w = k[:i] + k[i + 1:]
        if w in V and len(w) >= 3: out.add(w)
    return out
REAL = {'hut': 'but', 'tbe': 'the', 'aud': 'and', 'bis': 'his', 'liis': 'his', 'tlie': 'the', 'ou': 'on', 'thc': 'the', 'wbo': 'who'}
def spell(words, V, log):
    F = freq(); out = list(words)
    for i in range(len(out) - 1):           # a word the scanner split ('sinn er')
        a, b = out[i], out[i + 1]
        if not a or not b or re.search(r'[.,;:?!—]$', a): continue
        ka, kb = O.key(a), O.key(b)
        if ka and kb and ka not in V and ka + kb in V and len(ka + kb) >= 5:
            out[i] = a + b.lstrip(); out[i + 1] = ''; log.append((i, a + ' ' + b, out[i]))
    for i, t in enumerate(out):              # 'SermOn', '5tb'
        if not t: continue
        pre, core, suf = O.edges(t)
        if re.fullmatch(r'[A-Z][a-z]+[A-Z][a-z]*', core) and core.lower() in V and core[1:].lower() != core[1:]:
            out[i] = pre + core[0] + core[1:].lower() + suf
        m = re.fullmatch(r'(\d{1,3})(tb|tli|tk|ih|lh)', core)
        if m: out[i] = pre + m.group(1) + 'th' + suf
    words = out; out = list(words)
    for i, t in enumerate(words):
        if not t: continue
        pre, core, suf = O.edges(t)
        if not core: continue
        k = core.lower()
        if k in REAL and core.islower():
            new = REAL[k]
        else:
            if not re.fullmatch(r'[A-Za-z]{3,}', core) or k in V: continue
            if core[:1].isupper() and not core.isupper() and F[k] > 0: continue
            cs = sorted(candidates(k, V), key=lambda w: -F[w])
            if not cs or F[cs[0]] < 3 or (len(cs) > 1 and F[cs[1]] * 3 > F[cs[0]]): continue
            new = cs[0]
        if core.isupper() and len(core) > 1: new = new.upper()
        elif core[:1].isupper(): new = new[:1].upper() + new[1:]
        out[i] = pre + new + suf; log.append((i, t, out[i]))
    return out

def read_scan(B, V):
    pages = pages_of(B['base'])
    L = page_lines(pages)
    heads, off = find_heads(L, B['items'], B.get('minpg', 0))
    miss = [n for n, i in heads.items() if i is None and n]
    if miss: print(B['key'], 'no heading found for', miss, file=sys.stderr)
    order = [n for n, *_ in B['items'] if heads.get(n) is not None]
    res = []
    for k, n in enumerate(order):
        if n == 0: continue
        i = heads[n]
        if k + 1 < len(order): j = heads[order[k + 1]]
        else:
            j = next((x for x in range(i + 1, len(L)) if re.search(B['end'] or END, O.text_of(L[x]).strip()) and len(O.text_of(L[x])) < 80), len(L))
        lines = balance_quotes(L[i:j])
        while lines and re.match(r'^\W*[IVXLCivxlc1l\]\[|HUn]{1,6}\W*$', O.text_of(lines[-1]).strip()): lines = lines[:-1]   # next numeral
        toks = split_dashes(O.tokens_from_lines(lines, V))
        for t in toks:                        # italic letters the scanner split with a stroke ('a/nd', 'm^ade')
            if re.search(r'[A-Za-z][/^\\|][A-Za-z]', t['t']) and O.key(t['t']) in V: t['t'] = re.sub(r'(?<=[A-Za-z])[/^\\|](?=[A-Za-z])', '', t['t'])
        bkeys = [O.key(t['t']) for t in toks]
        others = []; used = []
        for on, _ in B['others']:
            otoks, okeys, oidx = other_tokens(on, V)
            sp = locate(bkeys, okeys, oidx)
            if not sp: continue
            mp, spans = O.align(bkeys, okeys[sp[0]:sp[1]])
            others.append((otoks[sp[0]:sp[1]], mp, spans)); used.append(on)
        words, log = O.vote(toks, others, V) if others else ([t['t'] for t in toks], [])
        if others:   # never take a modern reference style or spelling from a witness
            for (ix, old, new) in list(log):
                if re.search(r'\d', new) and not re.search(r'\d', old) or re.search(r'(?i)(?<![a-z])(honor|savior|labor|favor|color|behavior|neighbor|endeavor|savor)', new):
                    words[ix] = old; log.remove((ix, old, new))
        words = span_repair(words, others, V, log)
        words = O.repair(words, V)
        words = spell(words, V, log)
        res.append(dict(n=n, lines=lines, toks=toks, words=words, log=log, used=used, pg=lines[0]['pg'],
                        page=next(p for m, t, p in B['items'] if m == n) or int(lines[0]['pg'] - off),
                        cover=[sum(1 for x in o[1] if x is not None) / max(1, len(bkeys)) for o in others]))
    return res

def upper_line(l):
    t = re.sub(r'[^A-Za-z]', '', O.text_of(l)); return len(t) >= 3 and sum(c.isupper() for c in t) >= 0.75 * len(t)
REFLINE = re.compile(r'(?:[—-]\s*|\(\s*|[”"’]\s*[—-]?\s*|^\W*)(?:[1-3I]\s*)?(?:St\.\s*)?[A-Z][A-Za-z]{1,12}\.?,?\s+[ivxlcIVXLCl1]{1,7}[.,:]?\s*[\dIlO][\dIlO,\s\-–—]*(?:[;,]\s*(?:[1-3]\s*)?(?:[A-Z][A-Za-z]{1,12}\.?\s+)?[ivxlc]{1,7}\.\s*\d[\d,\s\-–—]*)*\.?\s*\)?\.?\s*$')
LOOSE_END = re.compile(r'(?:[—-]|\(\s*)\W{0,2}(?:\S{1,12}\s*){0,3}[\w>]{0,7}[.,:]?\s*[\dIlOGS]{1,3}(?:[\s,\-–—.;]+[\dIlOGS]{1,3})*\s*[.)]*\s*$')
def is_ref_end(t):
    m = LOOSE_END.search(t)
    return bool(REFLINE.search(t) or (m and len(m.group(0)) <= 40))
def split_head(lines):
    """-> (title line idx, text blocks [[line idx]], first body line)."""
    i = 0; n = len(lines)
    while i < n and (not re.search(r'[A-Za-z]{2}', O.text_of(lines[i])) or re.fullmatch(r'\W*[IVXLCivxlc1l\]\[|]{1,6}\W*', O.text_of(lines[i]).strip())): i += 1
    tl = []
    while i < n and len(tl) < 3 and upper_line(lines[i]) and not (is_ref_end(O.text_of(lines[i])) and re.search(r'\d', O.text_of(lines[i]))): tl.append(i); i += 1
    while i < n and re.fullmatch(r'\W*\d{1,3}\W*', O.text_of(lines[i]).strip()): i += 1          # a stray page number
    texts = []
    while i < n:
        end = next((k for k in range(i, min(n, i + (8 if texts else 45))) if is_ref_end(O.text_of(lines[k]))), None)
        if end is None: break
        if texts and (end - i > 4 or not REFLINE.search(O.text_of(lines[end])) and not LOOSE_END.search(O.text_of(lines[end]))): break
        if not texts and end - i > 40: break
        if not re.match(r'^\W{0,3}["“‘\'*«•`]|^\W*\d\d\s|^\W*[—-]', O.text_of(lines[i])): break
        texts.append(list(range(i, end + 1))); i = end + 1
    return tl, texts, i

def body_blocks(lines, i):
    """The body loop of sermons_classic2.structure (paragraphs, headings, quotations), from line i."""
    n = len(lines); blocks = []; cur = None
    def caps(t):
        a = re.sub(r'[^A-Za-z]', '', t); return len(a) >= 3 and sum(c.isupper() for c in a) >= 0.7 * len(a)
    for k in range(i, n):
        l = lines[k]; t = O.text_of(l)
        if l['centered'] and len(t) < 90 and not caps(t) and len(re.sub(r'[^A-Za-z]', '', t)) >= 4:
            l = dict(l, small=True)     # verse (hymns, poetry) is set centred: keep it as a quotation
        if l['centered'] and len(t) < 90 and (caps(t) or not l.get('small')):
            if blocks and blocks[-1][0] == 'h' and blocks[-1][1][-1] == k - 1: blocks[-1][1].append(k)
            else: blocks.append(('h', [k]))
            cur = None; continue
        nb = lines[k + 1] if k + 1 < n else None; pb = lines[k - 1] if k > i else None
        if l['small'] and not l.get('centered') and not (nb is not None and nb['small']) and not (pb is not None and pb['small']):
            l = dict(l, small=False)
        if l['small']:
            if cur is not None and blocks[cur][0] == 'quote': blocks[cur][1].append(k)
            else: blocks.append(('quote', [k])); cur = len(blocks) - 1
            continue
        prev = lines[k - 1] if k > i else None
        newp = cur is None or blocks[cur][0] != 'p' or (l['indent'] and not l['centered'] and not re.match(r'^\W*[a-z]', t)) or \
               (prev is not None and prev['end'] and re.search(r'[.?!:"”]$', O.text_of(prev)) and prev['pg'] == l['pg'])
        if newp: blocks.append(('p', [k])); cur = len(blocks) - 1
        else: blocks[cur][1].append(k)
    out = []                                # lines of verse, each set as its own short line: one stanza
    for b in blocks:
        one = b[0] == 'p' and len(b[1]) <= 2 and all(len(O.text_of(lines[k])) < 48 for k in b[1]) \
              and not re.match(r'^\W*(?:[IVXL]+\.|\d+\.|\([a-z0-9]\))', O.text_of(lines[b[1][0]]))
        if one and out and out[-1][0] == 'vrun': out[-1][1].extend(b[1])
        elif one: out.append(('vrun', list(b[1])))
        else: out.append(b)
    res = []
    for b in out:
        if b[0] != 'vrun': res.append(b)
        elif len(b[1]) >= 4: res.append(('quote', b[1]))
        else: res.extend(('p', [k]) for k in b[1])
    return res

REFTAIL = re.compile(r'[—-]*\s*\(?\s*((?:[1-3I]\s*)?(?:St\.\s*)?[A-Z][A-Za-z]{1,12}\.?,?\s+[ivxlcIVXLC]{1,7}[.,:]?\s*\d[\d,\s\-–—]*(?:[;,]\s*(?:[1-3]\s*)?(?:[A-Z][A-Za-z]{1,12}\.?\s+)?[ivxlc]{1,7}\.\s*\d[\d,\s\-–—]*)*)\.?\s*\)?\.?\s*$')
def kjv_fix(text, refs, V):
    """sermons_classic2.kjv_fix against only the part of the KJV passage that the quotation covers."""
    kw = C.kjv_words(refs)
    if not kw: return text
    ok = [O.key(w) for w in text.split()]; kk = [O.key(w) for w in kw]
    bl = [b for b in difflib.SequenceMatcher(None, ok, kk, autojunk=False).get_matching_blocks() if b.size]
    if not bl: return text
    j0 = max(0, bl[0].b - bl[0].a); j1 = bl[-1].b + bl[-1].size + (len(ok) - bl[-1].a - bl[-1].size)
    if j0 == 1 and bl[0].a == 0 and len(kk[0]) <= 2 and kw[0][:1].isupper():      # a short first word ("I", "O") lost in the scan
        text = re.sub(r'^(\W*)', lambda m: m.group(1) + kw[0] + ' ', text, count=1); j0 = 0
    win = kw[j0:j1]
    orig = C.kjv_words
    C.kjv_words = lambda r: win
    try: text = C.kjv_fix(text, refs, V)
    finally: C.kjv_words = orig
    ow = text.split(); ok = [O.key(w) for w in ow]; kk = [O.key(w) for w in win]
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ok, kk, autojunk=False).get_opcodes():
        if op == 'replace' and i2 - i1 == j2 - j1:          # words the scanner misread ('tis' for 'us', 'Mm' for 'him'); Ryle's own wording stays
            for a, b in zip(range(i1, i2), range(j1, j2)):
                if ok[a] and (ok[a] not in V or len(ok[a]) <= 3 or O.confusable(ok[a], kk[b])) and abs(len(ok[a]) - len(kk[b])) <= 2 \
                        and difflib.SequenceMatcher(None, ok[a], kk[b]).ratio() >= 0.3:
                    pre, core, suf = O.edges(ow[a]); kc = O.edges(win[b])[1]
                    if core[:1].isupper() and not kc[:1].isupper(): kc = kc[:1].upper() + kc[1:]
                    ow[a] = pre + kc + suf
    return ' '.join(ow)

def head_text(s):
    """The quoted text as one quotation: the scans lose some of the marks round each verse, so set them round the whole."""
    s = re.sub(r'["“”]', '', s)
    s = re.sub(r'^[\W\d]*?(?=[A-Za-z(])', '', s).strip(' —-')
    s = re.sub(r'\s+([.,;:?!])(?=\s|$)', r'\1', s)
    s = re.sub(r'[’\']+(?=[.,;:?!]?$)', '', s).strip()
    if s[:1].islower(): s = s[0].upper() + s[1:]
    return '“' + s + '”' if s else s

NOISE = re.compile(r'(?<=[\w.,;:?!”’")])[*†‡§]+|[•«»■□▪]|(?<=\s)[*†‡§](?=\s)')
_V = set()
GARBAGE = re.compile(r'[\\|{}\[\]~<>]|\w[^\w\s’\'.,;:!?—\-]+\w|[a-z]\d|\d[a-z]{2}')
def illegible(s):
    """Words the scan cannot show (under a library stamp): mark the run as [\u2026] rather than print scanner noise."""
    ws = s.split(' '); out = []
    for w in ws:
        g = bool(GARBAGE.search(w)) and not re.fullmatch(r'\W*\d+(st|nd|rd|th|d)?\W*', w)
        if g and re.fullmatch(r'[>~<]+', w): out.append('—'); continue
        if g:
            pre, core, suf = O.edges(w)
            j = re.sub(r'[\\|{}\[\]~<>]', '', core)
            d = j.translate(str.maketrans('0134568', 'olssses'))
            for c in (j, d):
                if c and c.isalpha() and O.key(c) in _V: out.append(pre + c + suf); break
            else: c = None
            if c: continue
            parts = re.sub(r'[\\|{}\[\]~<>]', ' ', w).split()
            if parts and all(O.key(x) in _V and not re.search(r'\d', x) for x in parts if O.key(x)) and any(O.key(x) for x in parts):
                out.append(' '.join(parts)); continue
        if g:
            if out and out[-1] == '[…]': continue
            out.append('[…]')
        else: out.append(w)
    return ' '.join(out)

def clean(s):
    s = re.sub(r'^(?:[_£]\S{0,2}\s+)+(?=\S)', '', s)
    s = illegible(s)
    s = re.sub(r'^([“"‘]?)([A-Z]) ([A-Z]{2,})\b', lambda m: m.group(1) + m.group(2) + m.group(3) if O.key(m.group(2) + m.group(3)) in _V else m.group(0), s)
    s = re.sub(r'(?<=\s)[.,](?=[a-z])', '', s)
    s = re.sub(r'(?<=[a-z]{2}),(?=[a-z]{2})', ', ', s)
    s = re.sub(r'\b([a-z]{2,})\.([a-z]{2,})\b', lambda m: m.group(1) + ' ' + m.group(2) if O.key(m.group(1)) in _V and O.key(m.group(2)) in _V else m.group(0), s)
    s = NOISE.sub('', s)
    s = re.sub(r'([—-])\^+', r'\1', s); s = re.sub(r'\^', '', s)
    s = re.sub(r'\s+([.,;:?!])(?=[\s”’"]|$)', r'\1', s)
    s = re.sub(r'\s{2,}', ' ', s)
    return s.strip()

def scan_piece(B, r, V):
    title = next(t for n, t, p in B['items'] if n == r['n']).split('|')[0]
    tl, texts, start = split_head(r['lines'])
    if (B['key'], r['n']) in NOTEXT: texts = []; start = (tl[-1] + 1) if tl else 0
    heads_txt = [C.block_text(r['words'], r['toks'], {k}) for k in tl]
    rs = REFS.get((B['key'], r['n']))
    printed = []
    tx = []
    for idx in texts:
        s = C.block_text(r['words'], r['toks'], set(idx))
        m = REFTAIL.search(s); printed.append(m.group(1) if m else '')
        tx.append(s)
    if not rs: rs = '; '.join(M.arabize(p) for p in printed if p)
    refs = M.refs_of(rs)[0] if rs else []
    out = []
    for s in tx:
        s = C.strip_ref(re.sub(r'\s+([.,;:?!])(?=[\s”’"]|$)', r'\1', NOISE.sub('', s))).rstrip(' “‘—-')
        s = ' '.join(w for w in s.split() if O.key(w) or re.fullmatch(r'[“”"‘’\'—–:;,.!?()-]+', w))
        s = C.smart(kjv_fix(s, refs, V)) if refs else C.smart(s)
        out.append(head_text(clean(s)))
    out = TEXTS.get((B['key'], r['n']), out)
    fixes = WORDFIX.get((B['key'], r['n']), [])
    def fix(x):
        for a, b in fixes: x = re.sub(a if a.startswith('^') else re.escape(a), b, x)
        return x
    out = [fix(x) for x in out]
    body = []
    for kind, idx in body_blocks(r['lines'], start):
        idx = set(idx); s = clean(C.block_text(r['words'], r['toks'], idx))
        if not s: continue
        if kind == 'h':
            if len(re.sub('[^A-Za-z]', '', s)) < 3 or re.fullmatch(r'[\W\dIVXLCivxlc]+', s): continue
            if re.search(r'\d', s): continue                              # a running head or a stray reference line
            k = O.key(s)
            if any(difflib.SequenceMatcher(None, k[:len(x) + 3], x).ratio() > 0.7 or difflib.SequenceMatcher(None, k, x).ratio() > 0.7
                   for x in RUNHEADS[B['key']] + [O.key(title)]): continue      # a running head whose page number was not read
            if body and body[-1][0] == 'p' and not re.search(r'[.!?:;”’)]$', body[-1][1]):
                body[-1] = ('p', body[-1][1] + ' ' + s); continue          # the last words of a paragraph, set in capitals
            if sum(c.isupper() for c in s) > 0.7 * sum(c.isalpha() for c in s): s = M.titlecase(s.lower())
            body.append(('h', s)); continue
        ws_ = [O.key(w) for w in s.split() if O.key(w)]
        if ws_ and sum(1 for w in ws_ if w in V and len(w) >= 2 and w.isalpha()) < 0.5 * len(ws_) and len(s) < 120: continue   # scanner noise
        if kind == 'quote':
            if len(re.sub(r'[^A-Za-z]', '', s)) < 4: continue
            ls = sorted(idx)
            lines = [clean(C.block_text(r['words'], r['toks'], {li})) for li in ls]
            short = sum(1 for li in ls if r['lines'][li]['end']) >= max(1, len(ls) // 2)
            body.append(('verse', '<br>'.join(x for x in lines if x)) if short and len(ls) > 1 else ('ind', s)); continue
        body.append(('p', s))
    body = [(k, fix(h)) for k, h in body]
    body = [(k, h) for k, h in body if h.strip()]
    merged = []
    for k, h in body:                       # a paragraph broken where the scan lost a line's indent or a drop initial
        if merged and k == 'p' and merged[-1][0] == 'p' and re.match(r'^[a-z]', h) and not re.search(r'[.!?:;”’)]$', merged[-1][1]):
            merged[-1] = ('p', merged[-1][1] + ' ' + h)
        else: merged.append((k, h))
    return title, refs, out, merged, heads_txt, '; '.join(p for p in printed if p)

# ---------------------------------------------------------------- Practical Religion (Gutenberg)
def gutenberg_blocks(no):
    t = open(f'{SRC}/pg{no}.html', encoding='utf-8').read()
    t = t[t.find('*** START'):]
    t = t[:t.find('<h2>FOOTNOTES</h2>')]
    t = re.sub(r'<a\b[^>]*\bpginternal\b[^>]*>.*?</a>', '', t, flags=re.S)
    t = re.sub(r'<span class="pagenum">.*?</span>', '', t, flags=re.S)
    t = t.replace('<span class="smcap">', '').replace('</span>', '')
    out = []
    for m in re.finditer(r'<blockquote>(.*?)</blockquote>|<(h[1-6]|p)\b([^>]*)>(.*?)</\2>', t, re.S | re.I):
        if m.group(1) is not None:
            inner = re.sub(r'</?div[^>]*>', '', m.group(1))
            ps = re.findall(r'<p\b[^>]*>(.*?)</p>', inner, re.S) or [inner]
            h = ' '.join(M.inline(x).replace('\n', ' ').strip() for x in ps)
            if h.strip(): out.append(('bq', h.strip(), [M.inline(x).replace('\n', ' ').strip() for x in ps]))
            continue
        tg, attr, inner = m.group(2).lower(), m.group(3), m.group(4)
        h = M.inline(inner).replace('\n', ' ').strip()
        h = re.sub(r'\s*<br\s*/?>\s*$', '', h)
        if not h: continue
        cls = (re.search(r'class="([^"]*)"', attr) or [None, ''])[1]
        kind = 'h' if tg[0] == 'h' else ('verse' if cls == 'pbox' else 'p')
        out.append((kind, h, None))
    return out, t

def smart_html(h):
    """Curly quotes in the Gutenberg text (it uses straight ones), leaving tags alone."""
    tags = []
    t = re.sub(r'<[^>]+>', lambda m: tags.append(m.group(0)) or '\x00', h)
    t = re.sub(r'(^|[\s(\[—-])"', r'\1“', t)
    t = re.sub(r'(^|\s)\x00"', '\\1\x00“', t)
    t = t.replace('"', '”')
    t = re.sub(r"(^|[\s(\[—“])'(?=\w)", r'\1‘', t).replace("'", '’')
    it = iter(tags)
    return re.sub('\x00', lambda m: next(it), t)

REFONLY = re.compile(r'^[\s(—-]*(?:[1-3]\s*)?[A-Z][A-Za-z]+\.?\s+[ivxlc]+\.\s*\d[\d,\s\-–—]*\.?\)?\.?$')
def practical(V):
    B = BY['practical']
    bl, raw = gutenberg_blocks(B['gutenberg'])
    starts = [k for k, (kind, h, _) in enumerate(bl) if kind == 'h' and re.fullmatch(r'[IVXL]+', M.plain(h))]
    res = []
    for n, i in enumerate(starts):
        j = starts[n + 1] if n + 1 < len(starts) else len(bl)
        seg = bl[i + 1:j]
        title = M.plain(seg[0][1]).strip(' .!'); seg = seg[1:]
        tx = []; printed = []
        if seg and seg[0][0] == 'bq':
            ps = list(seg[0][2]); seg = seg[1:]
            if seg and seg[0][0] == 'p' and REFONLY.match(M.plain(seg[0][1])):
                ps.append(seg[0][1]); seg = seg[1:]
            cur = []
            for x in ps:                      # one text per printed reference
                cur.append(x)
                m = REFTAIL.search(M.plain(x))
                if m:
                    printed.append(m.group(1))
                    h = ' '.join(cur); cur = []
                    h = re.sub(r'["“”]|</?(?:i|em)>', '', C.strip_ref(h)).strip(' —-(')
                    h = re.sub(r'\s*[—-]+\s*\(?\s*$', '', h)
                    h = re.sub(r'\s*[—-]*\s*\(?\s*(?:[1-3]\s*)?[A-Z][a-z]+\.?\s+[ivxlc]+\.\s*\d[\d,\s\-–—]*\.?\)?\.?$', '', h)
                    if h: tx.append('“' + h + '”')
            if cur:
                h = re.sub(r'["“”]|</?(?:i|em)>', '', ' '.join(cur)).strip(' —-('); tx.append('“' + h + '”')
            tx = [smart_html(x) for x in tx]
        printed = '; '.join(printed)
        refs = M.refs_of(M.arabize(printed))[0] if printed else []
        body = []
        for kind, h, ps in seg:
            if kind == 'h': body.append(('h', esc(M.titlecase(M.plain(h).lower())) if M.plain(h).isupper() else h)); continue
            if kind == 'bq':
                if all(len(M.plain(x)) < 70 for x in ps) and len(ps) > 1: body.append(('verse', '<br>'.join(ps)))
                else: body.append(('ind', h))
                continue
            body.append((kind, h))
        body = [(k, smart_html(h)) for k, h in body]
        res.append(dict(n=n + 1, title=title, refs=refs, text=tx, body=body, printed=printed))
    return res, raw

def practical_check(res):
    """Share of each paper's words found, in order, in the 1883 Hunt printing (scan OCR, which has its own errors)."""
    t = open(f'{SRC}/practicalreligio00ryle.txt', encoding='utf-8', errors='replace').read()
    t = re.sub(r'-\s*\n\s*', '', t)
    ok = [O.key(w) for w in t.split()]; ok = [w for w in ok if w]
    idx = O.ngram_index(ok)
    out = {}
    for r in res:
        bk = [O.key(w) for x in r['text'] + [h for _, h in r['body']] for w in M.plain(x).split()]; bk = [w for w in bk if w]
        sp = O.locate(bk, ok, idx)
        if not sp: out[r['n']] = None; continue
        sm = difflib.SequenceMatcher(None, bk, ok[sp[0]:sp[1]], autojunk=False)
        out[r['n']] = round(sum(b.size for b in sm.get_matching_blocks()) / len(bk), 4)
    return out

# ---------------------------------------------------------------- render
SRC_SCAN = ('Text: J. C. Ryle (1816–1900), {what}, in {cite}, p. {page}. Ryle died in 1900; the text is in the public domain. '
            'Read from the scan of that printing at the Internet Archive (<a href="https://archive.org/details/{ia}">{ia}</a>, {copy}); '
            '{others}keeping the wording, spelling and punctuation of the {year} printing. The text was machine-read from the scan and may contain small errors. '
            'Ryle’s footnotes are omitted.')
SRC_PG = ('Text: J. C. Ryle (1816–1900), {what}, in {cite}. Ryle died in 1900; the text is in the public domain. '
          'Digital text from <a href="https://www.gutenberg.org/ebooks/38162">Project Gutenberg eBook #38162</a>, a transcription of the original text '
          '(from the Baker Book House reprint), checked against the scan of the 1883 London printing at the Internet Archive '
          '(<a href="https://archive.org/details/practicalreligio00ryle">practicalreligio00ryle</a>). Ryle’s footnotes are omitted.')

def render(s, prev, nxt):
    B = s['book']
    refs_txt = S.refs_label(s['refs']) if s['refs'] else ''
    meta = f'<p class="sermon-meta"><b>J. C. Ryle</b> · {s["what"]} · <cite>{esc(B["title"])}</cite>' + \
           ''.join(f'<br><span class="delivered">{esc(h)}</span>' for h in s['occasion']) + '</p>'
    text = ''
    if s['text'] or refs_txt:
        text = '<blockquote class="sermon-text">' + ''.join(f'<p>{h if s["html"] else esc(h)}</p>' for h in s['text']) + \
               (f'<span class="ref">{esc(refs_txt)}</span>' if refs_txt else '') + '</blockquote>'
    links = ''
    if s['refs']:
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{S.ref_hash(r)}">{esc(S.ref_label(r))}</a>' for r in s['refs']) + '</p>'
    body = []
    for kind, h in s['body']:
        x = h if s['html'] else esc(h)
        if kind == 'h': body.append(f'<h2>{x}</h2>')
        elif kind == 'verse': body.append('<p class="verse">' + (h if s['html'] else '<br>'.join(esc(y) for y in h.split('<br>'))) + '</p>')
        elif kind == 'ind': body.append(f'<blockquote><p>{x}</p></blockquote>')
        else: body.append(f'<p>{x}</p>')
    pager = '<nav class="pager" aria-label="Sermons">' + (f'<a href="{prev["id"]}.html" rel="prev">← {esc(prev["dtitle"])}</a>' if prev else '<span></span>') + \
            '<a href="ryle.html">All of Ryle</a>' + (f'<a href="{nxt["id"]}.html" rel="next">{esc(nxt["dtitle"])} →</a>' if nxt else '<span></span>') + '</nav>'
    what = s['what'][:1].lower() + s['what'][1:]
    if 'gutenberg' in B: src = SRC_PG.format(what=what, cite=B['cite'])
    else:
        oth = ''
        if B['others']:
            oth = 'scanning errors were corrected by comparing ' + ' and '.join(d for _, d in B['others']) + ', '
        else: oth = ''
        year = re.search(r'(1[89]\d\d)\)', B['cite']) or re.search(r'(1[89]\d\d)', B['cite'])
        y = {'coming': '1879', 'bears': '1869', 'knots': '1885', 'holiness': '1887', 'oldpaths': '1878', 'race': '1900'}[B['key']]
        src = SRC_SCAN.format(what=what, cite=B['cite'], page=s['page'], ia=B.get('ia', B['base']), copy=B['copy'], others=oth, year=y)
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/ryle.html">Ryle’s Sermons</a></p>'
            f'<h1>{esc(s["dtitle"])}</h1>{meta}{text}{links}<div class="sermon-body">{"".join(body)}</div>'
            f'<p class="sermon-source">{src}</p>{pager}')
    desc = f'J. C. Ryle, from {B["title"]}' + (f', on {refs_txt}' if refs_txt else '') + '.'
    return S.page(f'{s["dtitle"]} (Ryle)', desc, f'/study/sermons/{s["id"]}.html', main)

RYLE = dict(name='J. C. Ryle', short='Ryle’s Sermons',
            about='and papers by J. C. Ryle (1816–1900), Bishop of Liverpool, from six of his books published between 1867 and 1900',
            srcname=lambda s: f'<cite>{esc(s["book"]["title"])}</cite>')

def dtitle(t):
    return re.sub(r'([—-][“‘]?)(\w)', lambda m: m.group(1) + m.group(2).upper(), t)

def main():
    os.makedirs(CACHE, exist_ok=True)
    V = set(O.build_vocab())
    V |= {O.key(w) for w in open(f'{SRC}/pg38162.txt', encoding='utf-8').read().split() if O.key(w).isalpha()}
    V -= {w.lower() for w in JUNK}
    _V.update(V)
    allS = []; rep = dict(books={}, list=[])
    for B in [b for b in BOOKS if not sys.argv[1:] or b["key"] in sys.argv[1:]]:
        if 'gutenberg' in B:
            res, _ = practical(V)
            chk = practical_check(res)
            for r in res:
                allS.append(dict(id=f'ryle-{B["num0"] + r["n"]:04d}', book=B, n=r['n'], title=r['title'], dtitle=M.titlecase(r['title'].lower()),
                                 refs=r['refs'], text=r['text'], body=r['body'], occasion=[], html=True, what=f'Paper {S.roman(r["n"])}',
                                 page='', words=sum(len(M.plain(h).split()) for _, h in r['body']), fixes=0, cover=[], check=chk.get(r['n']),
                                 printed=r['printed'], vol=B['vol']))
            continue
        R = read_scan(B, V)
        found = {r['n'] for r in R}
        rep['books'][B['key']] = dict(missing=[n for n, *_ in B['items'] if n and n not in found])
        for r in R:
            title, refs, tx, body, heads_txt, printed = scan_piece(B, r, V)
            allS.append(dict(id=f'ryle-{B["num0"] + r["n"]:04d}', book=B, n=r['n'], title=title, dtitle=dtitle(title), refs=refs, text=tx, body=body,
                             occasion=[], html=False, what=f'{B["unit"]} {S.roman(r["n"])}', page=r['page'],
                             words=sum(len(h.split()) for _, h in body), fixes=len(r['log']), cover=[round(c, 3) for c in r['cover']],
                             printed=printed, heads=heads_txt, vol=B['vol'], loglist=r['log'][:300]))
    C.write_author('ryle', RYLE, allS, render)
    per = collections.Counter()
    for s in allS:
        for r in s['refs']: per[S.BY_ID[r[0]]['name']] += 1
    rep.update(total=len(allS), with_refs=sum(1 for s in allS if s['refs']), per_book=dict(per.most_common()),
               list=[dict(id=s['id'], book=s['book']['key'], title=s['dtitle'], ref=S.refs_label(s['refs']), printed=s['printed'], page=s['page'],
                          words=s['words'], fixes=s['fixes'], cover=s['cover'], check=s.get('check'), text=[M.plain(x)[:90] for x in s['text'][:1]],
                          heads=s.get('heads', [])) for s in allS])
    rep['sources'] = {B['key']: dict(title=B['title'], base=B.get('base') or f"gutenberg:{B['gutenberg']}", witnesses=[n for n, _ in B.get('others', [])],
                                     pieces=sum(1 for x in allS if x['book'] is B)) for B in BOOKS}
    rep['skipped'] = ['The Two Bears, and Other Sermons for Children (1869; archive.org twobearsandothe00rylegoog): the only scan has a Google library stamp over words on most pages',
                      'The Upper Room (1888): no scan of a printing from Ryle\'s lifetime is open on archive.org (only the 1970 Banner of Truth reprint, lending only); the CCEL text has edited references',
                      'Home Truths and the separate tracts: their papers were revised into Old Paths, Practical Religion, Holiness and Knots Untied; The Cross (1851 tract, Gutenberg #62001) is paper IX of Old Paths',
                      'Expository Thoughts on the Gospels (commentary), Christian Leaders, Light from Old Times, Facts and Men (history and biography), and modern editions/anthologies']
    rep['by_bible_book'] = {}
    for x in allS:
        for b_ in {S.BY_ID[r[0]]['name'] for r in x['refs']} or {'Other'}: rep['by_bible_book'][b_] = rep['by_bible_book'].get(b_, 0) + 1
    json.dump(rep, open(f'{WORK}/ryle-report.json', 'w'), indent=1, ensure_ascii=False)
    json.dump({s['id']: s.get('loglist', []) for s in allS}, open(f'{WORK}/ryle-fixes.json', 'w'), indent=0, ensure_ascii=False)
    print('ryle', rep['total'], 'with refs', rep['with_refs'], 'words', sum(s['words'] for s in allS))

if __name__ == '__main__':
    main()
