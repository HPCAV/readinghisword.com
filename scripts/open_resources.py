"""Open-licensed Bible dictionaries, study notes and questions already published in the site's languages (Dick, Dec 30, 2026).
Sources, all CC BY-SA 4.0:
  Aquifer (github.com/BibleAquifer): Aquifer Open Bible Dictionary and Aquifer Open Study Notes (adapted from Tyndale's),
    Biblica Study Notes and Key Terms, unfoldingWord Translation Words.
  Door43 (git.door43.org): translationWords, translationNotes, translationQuestions.
Output: data/nc/<id>/<book>/<ch>.json + index.json (commentaries, as NATC in app.js) and data/dict/d-<lang>/<n/100>.json +
index.json + links/<book>.json (dictionaries, as NDICT). Each article ends with its own credit line.
What is left out: articles still in English, advice to translators, Strong's word data, Open Bible Stories examples.
Usage: open_resources.py <aquifer json folder> <door43 folder> <bibles folder> <study dir> <out dir>"""
import sys, os, re, json, glob, html, csv, collections, unicodedata
AQ, D43, BIB, STUDY, OUT = [a.rstrip('/') for a in sys.argv[1:6]]
csv.field_size_limit(10**8)
meta = json.load(open(f'{STUDY}/data/meta.json', encoding='utf-8'))['books']
IDS = [b['id'] for b in meta]; SLUG = {b['id']: b['slug'] for b in meta}; UP = {i.upper(): i for i in IDS}
assert len(IDS) == 66
KJV = {i: {int(c): max(map(int, v)) for c, v in json.load(open(f'{BIB}/rv1909/{i}.json', encoding='utf-8')).items() if c.isdigit()} for i in IDS}
CC = '<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>'
CREDIT = {
 'AquiferOpenBibleDictionary': f'Aquifer Open Bible Dictionary © 2026 Mission Mutual, adapted from Tyndale Open Bible Dictionary © 2023 Tyndale House Publishers · {CC}',
 'AquiferOpenStudyNotesProfiles': f'Aquifer Open Study Notes © 2026 Mission Mutual, adapted from Tyndale Open Study Notes © 2023 Tyndale House Publishers · {CC}',
 'BiblicaStudyNotesKeyTerms': f'Biblica Study Notes (Key Terms) © 2023 Biblica, Inc. · {CC}',
 'UWTranslationWords': f'unfoldingWord® Translation Words © 2022 unfoldingWord · {CC}',
 'tw': f'translationWords, Door43 World Missions Community · {CC}'}
CREDIT['AquiferOpenStudyNotesThemes'] = CREDIT['AquiferOpenStudyNotesProfiles']
AQL = {'ar': 'arb', 'fr': 'fra', 'hi': 'hin', 'nl': 'nld', 'pt': 'por', 'ru': 'rus', 'es': 'spa', 'sw': 'swh', 'vi': 'vie', 'zh-TW': 'zht', 'zh': 'zhs'}
SCRIPT = {'bn': r'[\u0980-\u09ff]', 'hi': r'[\u0900-\u097f]', 'ar': r'[\u0600-\u06ff]', 'zh': r'[\u4e00-\u9fff]', 'zh-TW': r'[\u4e00-\u9fff]', 'uk': r'[\u0400-\u04ff]', 'ru': r'[\u0400-\u04ff]'}
EN = set('the and of to is that was in for with this are from by it as be his he which who not they their'.split())
def english(t, l):
    t = re.sub(r'<[^>]+>', ' ', t)
    if l in SCRIPT: return len(re.findall(SCRIPT[l], t)) < 1.2 * len(re.findall('[A-Za-z]', t))
    w = re.findall(r"[^\W\d_]+", t.lower())
    return len(w) >= 6 and sum(x in EN for x in w) / len(w) > .22
S2T = None
try:
    import opencc; T2S = opencc.OpenCC('t2s').convert
except ImportError: T2S = None

# ---------- references ----------
def ref_a(b, c1, v1, c2, v2, label):
    c1 = max(c1, 1)
    r = f'{b}.{c1}' + (f'.{v1}' if v1 else '')
    if (c2, v2) != (c1, v1) and c2: r += f'-{b}.{c2}' + (f'.{v2}' if v2 else '')
    return f'<a class="ref" data-r="{r}" href="#/{SLUG[b]}/{c1}/{v1 or 1}">{label}</a>'
def aqref(a, z, label, refs=None):
    if not (re.fullmatch(r'\d{8}', a) and 1 <= int(a[:2]) <= 66): return label
    b = IDS[int(a[:2]) - 1]; c1, v1 = int(a[2:5]), int(a[5:])
    c2, v2 = (int(z[2:5]), int(z[5:])) if re.fullmatch(r'\d{8}', z or '') and z[:2] == a[:2] else (c1, v1)
    if v2 > 176: v2 = KJV[b].get(c2, v2)
    if refs is not None: refs.append((b, c1, v1, c2, v2))
    return ref_a(b, c1, v1, c2, v2, label)
OKTAG = {'p', 'ul', 'ol', 'li', 'strong', 'em', 'b', 'i', 'sup', 'sub', 'table', 'tr', 'td', 'th', 'tbody', 'br', 'blockquote'}
def tidy(h, resolve, refs=None):
    """Aquifer HTML -> the site's: linked references, plain tags, headings from h4 down."""
    h = re.sub(r'<style.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<data class="bible-ref" data-start-ref="(\d*)" data-end-ref="(\d*)">(.*?)</data>', lambda m: aqref(m.group(1), m.group(2), m.group(3), refs), h, flags=re.S)
    h = re.sub(r'<data class="resource-ref" data-content-id="([^"]*)" data-resource-code="([^"]*)"[^>]*>(.*?)</data>', lambda m: resolve(m.group(2), m.group(1), m.group(3)), h, flags=re.S)
    def tag(m):
        end, t, at = m.group(1), m.group(2).lower(), m.group(3)
        if t == 'a': return m.group(0) if end or 'class="ref"' in at or 'class="dict"' in at else ''
        if re.fullmatch('h[1-6]', t): return f'<{end}h{min(6, max(4, int(t[1]) + 2))}>'
        if t in OKTAG:
            sp = ''.join(re.findall(r' (?:colspan|rowspan)="\d+"', at)); return f'<{end}{t}{sp}>'
        return ''
    h = re.sub(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)([^>]*)>', tag, h)
    # links stripped of their opening tag would leave a stray </a>
    out, depth = [], 0
    for part in re.split(r'(<a [^>]*>|</a>)', h):
        if part.startswith('<a '): depth += 1
        elif part == '</a>':
            if not depth: continue
            depth -= 1
        out.append(part)
    h = ''.join(out).replace('&nbsp;', ' ').replace('\u200b', '')
    for _ in range(3): h = re.sub(r'<(p|li|ul|ol|em|strong|h4|h5|h6)>\s*</\1>', '', h)
    return re.sub(r'<li><p>((?:(?!</?p>).)*)</p></li>', r'<li>\1</li>', h, flags=re.S).strip()

DROP = re.compile(r'traduc|traduç|raducci|ترجم|بيانات|قصص|donn[ée]e|histoire|अनुवाद|शब्द|कहानि|dados|hist[oó]ria|datos|tafsiri|neno|\bdata\b|hadithi|翻译|翻譯|原文|故事|переклад|дані|істор|перевод|данны|истори|অনুবাদ|শব্দ|গল্প|translation|word data|stories', re.I)
def cut_sections(h):
    """translationWords: keep the definition, the facts and the Bible references."""
    parts = re.split(r'(?=<h2[^>]*>|<h3[^>]*>)', h)
    keep = [p for p in parts if not (re.match(r'<h[23]', p) and DROP.search(re.sub('<[^>]+>', '', re.match(r'<h[23][^>]*>(.*?)</h', p, re.S).group(1) if re.match(r'<h[23][^>]*>(.*?)</h', p, re.S) else '')))]
    return ''.join(keep)

def load_aq(code, l):
    lg = AQL.get(l)
    src = f'{AQ}/{code}-{lg}-0/json'
    conv = None
    if l == 'zh' and not os.path.isdir(src) and T2S: src, conv = f'{AQ}/{code}-zht-0/json', T2S
    if l == 'zh' and code == 'BiblicaStudyNotesKeyTerms': src, conv = f'{AQ}/{code}-zht-0/json', T2S
    out = []
    for f in sorted(glob.glob(src + '/*.json')):
        for x in json.load(open(f, encoding='utf-8')):
            t, c = x['title'], x['content']
            if conv: t, c = conv(t), conv(c)
            out.append((x['content_id'], t.strip(), x['index_reference'], c))
    return out

# ---------- Door43 Markdown ----------
def md_inline(t, twmap, refs):
    t = re.sub(r'\s*[\(（][^()（）]*\[\[?rc://[^)）]*[\)）]', '', t)            # "(See: figures of speech)"
    t = re.sub(r'\s*[\(（][^()（）]*rc://[^)）]*/ta/[^)）]*[\)）]', '', t)
    t = re.sub(r'\[\[rc://[^\]]+\]\]', '', t)
    t = re.sub(r'\]\s+\(rc:', '](rc:', t)
    # "(See: Metaphor)", "(UDB)": cross-references to the translators' manual and drafts, no use to a reader
    t = re.sub(r'\s*[\(（](?=[^()（）]*[\)）])(?:\s*(?:T[iI]n?gnan|Tazama|Angalia|Xem|Tham kh|См|Смотри)[^()（）\d]*|[^()（）\d]*(?:দেখুন|UDB|ULB|ইউডিবি|RSOB|RLOB)[^()（）\d]*)[\)）]', '', t, flags=re.I)
    t = re.sub(r'\[\[([^\]:]+)\]\]', r'\1', t)
    t = html.escape(t.replace('\\', ''), quote=False)
    def link(m):
        lab, url = m.group(1), m.group(2)
        r = re.search(r'tn/help/([0-9a-z]{3})/(\d+)/(\d+)', url)
        if r and r.group(1).upper() in UP:
            b, c, v = UP[r.group(1).upper()], int(r.group(2)), int(r.group(3))
            e = re.search(r'[-–](\d+)$', lab.strip()); e = int(e.group(1)) if e else v
            refs.append((b, c, v, c, max(e, v))); return ref_a(b, c, v, c, max(e, v), lab)
        w = re.search(r'(?:kt|names|other)/([a-z0-9_-]+?)(?:\.md)?$', url)
        if w and w.group(1) in twmap: return f'<a href="#" class="dict" data-d="{twmap[w.group(1)]}">{lab}</a>'
        r = re.fullmatch(r'(?:\.\./)*(?:([a-z0-9]{3})/)?(\d+)/(\d+)\.md', url)
        return lab
    t = re.sub(r'\[([^\[\]]+)\]\(([^)]+)\)', link, t)
    t = re.sub(r'(\*\*|__)(.+?)\1', r'<b>\2</b>', t)
    t = re.sub(r'(?<![\w*])[*_](?!\s)([^*_]+?)(?<!\s)[*_](?![\w*])', r'<i>\1</i>', t)
    return re.sub(r'\*\*|__', '', t).strip()
def md(text, twmap, refs):
    out, lst = [], False
    for s in text.replace('\\n', '\n').replace('<br>', '\n').split('\n'):
        s = s.strip()
        m = re.match(r'^(?:[*+-]|\d+\.)\s+(.*)$', s)
        if m:
            x = md_inline(m.group(1), twmap, refs)
            if not x: continue
            if not lst: out.append('<ul>'); lst = True
            out.append(f'<li>{x}</li>'); continue
        if lst: out.append('</ul>'); lst = False
        if not s: continue
        m = re.match(r'^(#{1,6})\s*(.*?)\s*#*$', s)
        x = md_inline(m.group(2) if m else s, twmap, refs)
        if x: out.append(f'<h{min(6, len(m.group(1)) + 3)}>{x}</h{min(6, len(m.group(1)) + 3)}>' if m else f'<p>{x}</p>')
    if lst: out.append('</ul>')
    return ''.join(out)

# ---------- dictionaries ----------
norm = lambda t: re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', t)).strip().casefold()
BIBLES = {'ar': ['avd'], 'fr': ['lsg', 'ost', 'jnd'], 'es': ['rv1909', 'spaonbv'], 'pt': ['alm', 'poronbv', 'bpm'], 'hi': ['irv', 'hcv'], 'sw': ['onen', 'swlv'], 'zh': ['cuvs', 'occb'], 'zh-TW': ['cuvt', 'occbt'], 'ru': ['syn', 'rusfb'], 'nl': ['sv', 'ov'], 'vi': ['vi1934', 'ovcb'], 'tl': ['asd', 'adb'], 'bn': ['benirv', 'benobcv'], 'uk': ['ogi', 'ufb', 'kp']}
SUFFIX = {'uk': 4, 'ru': 4, 'bn': 4, 'hi': 0, 'ar': 0, 'tl': 0, 'es': 1, 'pt': 1, 'fr': 1, 'nl': 1, 'sw': 0, 'vi': 0}
MARKS = re.compile(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]')
def surfaces(title, l):
    out = []
    for ch in re.split(r'[,;/（(）)،、，;]| - | – ', re.sub(r'<[^>]+>', '', title)):
        ch = ch.strip(' .*"“”«»')
        if len(ch) >= (2 if l in ('zh', 'zh-TW') else 3): out.append(ch)
    return out[:6]
def finder(l):
    cache = {}
    def rx(s):
        k = s
        if k in cache: return cache[k]
        if l == 'ar':
            core = MARKS.sub('', s).replace('ٱ', 'ا')
            core = re.sub(r'^ال', '', core) if len(core) > 4 else core
            p = ''.join((r'[اأإآٱ]' if c in 'اأإآ' else re.escape(c)) + r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]*' for c in core)
            r = re.compile(r'(?<![\u0620-\u06ff])((?:[وفبلك][\u064b-\u065f]*)?(?:[اٱ][\u064b-\u065f]*ل[\u064b-\u065f]*)?' + p + r')(?![\u0620-\u06ff])')
        elif l in ('zh', 'zh-TW'): r = re.compile('(' + re.escape(s) + ')')
        else:
            stem, n = s, SUFFIX.get(l, 0)
            if l in ('uk', 'ru') and len(s) > 4: stem = s[:-1] if s[-1] in 'аеиіїоуяюьйыє' else s
            W = r'\w\u0900-\u097f\u0980-\u09ff'
            r = re.compile(rf'(?<![{W}])(' + re.escape(stem) + (rf'[{W}]{{0,{n}}}' if n else '') + rf')(?![{W}])', re.I)
        cache[k] = r; return r
    return rx
TITLES = {'ar': {'The Ten Commandments': 'الوصايا العشر', 'Covenant': 'عهد', 'High Priest': 'رئيس الكهنة', 'Justice': 'العدل', 'Lawful': 'شرعي', 'Shame': 'خزي'}, 'hi': {'Architecture': 'वास्तुकला', 'Priests’ clothes': 'याजकों के वस्त्र'}, 'zh': {'Quench': '熄灭'}, 'zh-TW': {'Quench': '熄滅'}, 'ru': {'Alexandria': 'Александрия'}, 'uk': {'Awe, Awesome': 'благоговіння, благоговійний', 'Hivite': 'хіввеянин', 'Jebus, Jebusite': 'Євус, євусеянин', 'selah': 'села'}}   # headings left in English
def build_dict(l, sources):
    """sources: list of (credit key, [(uid, title, body html, refs)]) in order of preference."""
    did = 'd-' + l.lower(); base = f'{OUT}/data/dict/{did}'; arts, by, uid = [], {}, {}
    for key, items in sources:
        for u, title, body, refs in items:
            title = TITLES.get(l, {}).get(title, title); k = norm(title); n = by.get(k)
            if n is None or key in arts[n]['k']:
                n = len(arts); arts.append({'h': title, 'p': [], 'k': set(), 'r': []}); by.setdefault(k, n)
            arts[n]['p'].append((key, body)); arts[n]['k'].add(key); arts[n]['r'] += refs; uid[(key, u)] = n + 1
    def fix(h):   # links between articles, by source id
        return re.sub(r'<a href="#" class="dict" data-u="([^"|]*)\|([^"]*)">(.*?)</a>', lambda m: f'<a href="#" class="dict" data-d="{uid[(m.group(1), m.group(2))]}" data-src="{did}">{m.group(3)}</a>' if (m.group(1), m.group(2)) in uid else m.group(3), h, flags=re.S)
    files = collections.defaultdict(dict); lang = l
    for i, a in enumerate(arts, 1):
        a['html'] = f'<div lang="{lang}" dir="auto">' + '<hr>'.join(fix(b) + f'<p class="lic">{CREDIT[k]}</p>' for k, b in a['p']) + '</div>'
        files[i // 100][str(i)] = {'h': a['h'], 'html': a['html']}
    os.makedirs(base + '/links', exist_ok=True)
    for n, d in files.items(): json.dump(d, open(f'{base}/{n}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump([[i, a['h']] for i, a in enumerate(arts, 1)], open(f'{base}/index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # words in the Bible text: only where the article itself cites the verse
    cites = collections.defaultdict(list)
    for i, a in enumerate(arts, 1):
        vs = set()
        for b, c1, v1, c2, v2 in a['r']:
            if not v1 or c1 != c2 or v2 - v1 > 12: 
                if v1: vs.add((b, c1, v1))
                continue
            for v in range(v1, v2 + 1): vs.add((b, c1, v))
        a['n'] = len(vs)
        for x in vs: cites[x].append(i)
    rx, nl, nv = finder(l), 0, 0
    # articles with no references of their own (Biblica's key terms): their headword, spelled the same, wherever it is not too common
    bare = [i for i, a in enumerate(arts, 1) if not a['r'] and a['k'] == {'BiblicaStudyNotesKeyTerms'}]
    if bare:
        VV = [(b, int(c), int(v), re.sub('<[^>]+>', '', str(x))) for b in IDS for d in BIBLES[l][:2] for c, vs in json.load(open(f'{BIB}/{d}/{b}.json', encoding='utf-8')).items() if c.isdigit() for v, x in vs.items() if v.isdigit()]
        if l == 'ar': VV = [(b, c, v, MARKS.sub('', x)) for b, c, v, x in VV]
        for i in bare:
            ss = [s for s in surfaces(arts[i - 1]['h'], l)[:1] if len(s) >= (2 if l.startswith('zh') else 4)]
            got = set()
            for s in ss:
                k = re.sub('^ال', '', MARKS.sub('', s))[1:5] if l == 'ar' else s
                for b, c, v, x in VV:
                    if k not in x: continue
                    if rx(s).search(x): got.add((b, c, v))
            arts[i - 1]['n'] = 999
            if len(got) <= 250:
                for x in got: cites[x].append(i)
    for b in IDS:
        T = [json.load(open(f'{BIB}/{d}/{b}.json', encoding='utf-8')) for d in BIBLES[l]]
        L = {}
        for (bb, c, v), ids in cites.items():
            if bb != b: continue
            txt = [re.sub('<[^>]+>', '', str((t.get(str(c)) or {}).get(str(v)) or '')) for t in T]
            hit, rest = [], []
            for i in ids:
                a, found = arts[i - 1], set()
                for s in surfaces(a['h'], l):
                    for t in txt:
                        m = rx(s).search(t)
                        if m: found.add(m.group(1))
                if found: hit += [[w, i, a['h']] for w in sorted(found, key=len, reverse=True)]
                elif a['n'] <= 40: rest.append((a['n'], i))
            nh = len({x[1] for x in hit})
            row = hit + [['', i, arts[i - 1]['h']] for _, i in sorted(rest)[:max(0, 8 - nh)]]
            if row: L.setdefault(str(c), {})[str(v)] = row; nl += len(hit); nv += 1
        if L: json.dump(L, open(f'{base}/links/{SLUG[b]}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{did}: {len(arts)} articles', {k: len(v) for k, v in sources}, f'{nl} linked words, {nv} verses')

def aq_items(code, l, cut=False):
    out, skipped = [], 0
    keyof = lambda c, i, lab: f'<a href="#" class="dict" data-u="{c}|{i}">{lab}</a>'
    for cid, title, ix, c in load_aq(code, l):
        if english(c, l): skipped += 1; continue
        refs = []
        full = tidy(c, keyof, refs)           # every reference, for the links
        body = re.sub(r'^\s*<h1[^>]*>.*?</h1>', '', c, count=1, flags=re.S)
        if cut:
            body = cut_sections(body)
            body = re.sub(r'<p>\s*[\(（](?:(?!</p>).)*[\)）]\s*</p>', lambda m: m.group(0) if 'resource-ref' in m.group(0) else '', body, flags=re.S)
        body = tidy(body, keyof)
        body = re.sub(r'<h[456]>[^<]*</h[456]>(?=<h4>|$)', '', body)
        if re.sub('<[^>]+>', '', body).strip(): out.append((cid, re.sub(r'<[^>]+>', '', html.unescape(title)), body, refs))
    if skipped: print('  ', code, l, 'left out, still in English:', skipped)
    return out
REFSRC = {}
def d43_tw(l):
    fs = {os.path.basename(f)[:-3]: f for d in ('kt', 'names', 'other') for f in glob.glob(f'{D43}/{l}-tw/*/bible/{d}/*.md')}
    out, skipped = [], 0
    for k, f in sorted(fs.items()):
        t = open(f, encoding='utf-8').read().strip(); ls = t.split('\n', 1)
        title = re.sub(r'^#+\s*', '', ls[0]).strip(); body = ls[1] if len(ls) > 1 else ''
        if english(t, l): skipped += 1; continue
        secs = re.split(r'(?m)^(?=##+ )', body)
        kept = ''.join(s for s in secs if not (s.startswith('##') and DROP.search(s.split('\n', 1)[0])))
        kept = re.sub(r'(?m)^\s*[\(（].*[\)）]\s*$', lambda m: m.group(0) if re.search(r'(?:kt|names|other)/', m.group(0)) else '', kept)
        refs = []; h = md(kept, {}, refs)
        h = re.sub(r'<p>[\(（][^<]*[\)）]</p>', '', h)
        h = re.sub(r'<h[456]>[^<]*</h[456]>(?=<h[45]>|$)', '', h)
        if not refs:   # Tagalog and Vietnamese lack the reference list: the same article in Russian or Ukrainian has it
            for o in ('ru', 'uk'):
                g = glob.glob(f'{D43}/{o}-tw/*/bible/*/{k}.md')
                if g and not refs: md(open(g[0], encoding='utf-8').read(), {}, refs)
        if h: out.append((k, title, h, refs))
    if skipped: print('   tw', l, 'left out, still in English:', skipped)
    return out

# ---------- commentaries ----------
def write_nc(cid, D):
    base = f'{OUT}/data/nc/{cid}'; ix = {}; n = 0
    for (b, c), d in D.items():
        d = {k: v for k, v in d.items() if v}
        if not d: continue
        os.makedirs(f'{base}/{SLUG[b]}', exist_ok=True); n += len(d.get('v', {}))
        json.dump(d, open(f'{base}/{SLUG[b]}/{c}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); ix.setdefault(SLUG[b], []).append(c)
    for s in ix: ix[s].sort()
    json.dump(ix, open(f'{base}/index.json', 'w', encoding='utf-8'), separators=(',', ':'))
    print(f'{cid}: {len(ix)} books, {sum(map(len, ix.values()))} chapters, {n} notes')
def aq_comm(cid, code, intro, l):
    D = collections.defaultdict(lambda: {'bi': '', 'ci': '', 'v': {}, 'r': {}}); skipped = 0
    did = 'd-' + l.lower(); drop = lambda c, i, lab: lab
    parts = collections.defaultdict(list)
    for _, title, ix, c in load_aq(code, l):
        m = re.fullmatch(r'(\d{8})(?:-(\d{8}))?', ix.strip())
        if not m: continue
        if english(c, l): skipped += 1; continue
        a, z = m.group(1), m.group(2) or m.group(1); b = IDS[int(a[:2]) - 1]
        c1, v1, c2, v2 = int(a[2:5]), int(a[5:]), int(z[2:5]), int(z[5:])
        h = tidy(c, drop)
        if c1 == 0: D[(b, 1)]['bi'] += h; continue
        if v1 == 0: D[(b, c1)]['ci'] += h; continue
        parts[(b, c1, v1)].append((c2, v2, h))
        if c2 > c1 and code.startswith('Biblica'):
            for k in range(c1 + 1, c2 + 1): D[(b, k)]['ci'] += f'<h5>{c1}:{v1}–{c2}:{v2}</h5>{h}'
    for (b, c, v), ps in parts.items():
        ps.sort(key=lambda p: (-p[0], -p[1])); last = KJV[b].get(c, 200)
        end = max(p[1] if p[0] == c else last for p in ps)
        lab = lambda p: f'{c}:{v}' + (f'–{p[0]}:{p[1]}' if p[0] != c else f'–{p[1]}' if p[1] != v else '')
        D[(b, c)]['v'][str(v)] = ps[0][2] if len(ps) == 1 and ps[0][0] == c else ''.join(f'<p class="nc-l"><b>{lab(p)}</b></p>{p[2]}' for p in ps)
        if end > v: D[(b, c)]['r'][str(v)] = f'{c}:{v}–{end}'
    if intro:
        for _, title, ix, c in load_aq(intro, l):
            if re.fullmatch(r'\d{8}', ix.strip()) and not english(c, l): D[(IDS[int(ix[:2]) - 1], 1)]['bi'] += tidy(c, drop)
    if skipped: print('  ', code, l, 'left out, still in English:', skipped)
    write_nc(cid, D)
QH = {'sw': 'Maswali', 'tl': 'Mga tanong', 'vi': 'Câu hỏi', 'bn': 'প্রশ্ন', 'ru': 'Вопросы'}
# One Vietnamese note says the opposite of its English source ("the world" in John 3:16 as believers only); left out.
SKIP = {('vi', 'Jhn', 3, 16): '“thế gian” ở đây nói đến tất cả những người tin'}
def d43_comm(cid, l):
    N, Q = collections.defaultdict(list), collections.defaultdict(list); D = collections.defaultdict(lambda: {'bi': '', 'ci': '', 'v': {}, 'r': {}}); sk = 0
    def pairs(t):
        for s in re.split(r'(?m)^(?=#+ )', t):
            m = re.match(r'#+\s*(.*?)\s*\n(.*)', s, re.S)
            if m and not re.search(r'\[\[rc:', m.group(1)): yield m.group(1), m.group(2).strip()
    for kind, store in (('tn', N), ('tq', Q)):
        for f in sorted(glob.glob(f'{D43}/{l}-{kind}/**/*.md', recursive=True)):
            m = re.search(r'/([0-9A-Za-z]{3})/(\d+|front)/(\d+|intro)\.md$', f)
            if not m or m.group(1).upper() not in UP: continue
            b = UP[m.group(1).upper()]; t = open(f, encoding='utf-8').read()
            if m.group(3) == 'intro' or m.group(2) == 'front':
                if kind == 'tn' and not english(t, l):
                    c = 1 if m.group(2) == 'front' else int(m.group(2)); D[(b, c)]['bi' if m.group(2) == 'front' else 'ci'] += md(t, {}, [])
                continue
            c, v = int(m.group(2)), int(m.group(3))
            if v == 0: continue
            for h, body in pairs(t): store[(b, c, v)].append((h, body))
        for f in sorted(glob.glob(f'{D43}/{l}-{kind}/**/*.tsv', recursive=True)):
            b = UP.get(re.search(r'([0-9A-Z]{3})\.tsv$', f).group(1))
            for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
                ref = r.get('Reference') or f"{r.get('Chapter')}:{r.get('Verse')}"; m = re.match(r'(\d+|front):(\d+|intro)', ref)
                if not m: continue
                body = (r.get('Note') or r.get('OccurrenceNote') or r.get('Response') or '').replace('\\n', '\n')
                if m.group(2) == 'intro' or m.group(1) == 'front':
                    if kind == 'tn' and not english(body, l): D[(b, 1 if m.group(1) == 'front' else int(m.group(1)))]['bi' if m.group(1) == 'front' else 'ci'] += md(body, {}, [])
                    continue
                store[(b, int(m.group(1)), int(m.group(2)))].append(((r.get('Question') or r.get('GLQuote') or '').replace('\\n', ' ').strip(), body))
    for k in sorted(set(N) | set(Q)):
        b, c, v = k; out = ''
        if v > KJV[b].get(c, 0) + 3: continue
        for h, body in N[k]:
            if k in {(x[1], x[2], x[3]) for x in SKIP if x[0] == l} and SKIP[(l,) + k] in body: continue
            x = md(body, {}, [])
            if not re.sub('<[^>]+>', '', x).strip(): continue
            if english(h + ' ' + body, l): sk += 1; continue
            out += (f'<p class="nc-l"><b>{md_inline(h, {}, [])}</b></p>' if h else '') + x
        seen, qs = set(), ''
        for h, body in Q[k]:
            a = md(body, {}, [])
            if not h or not a or h in seen: continue
            if english(h + ' ' + body, l): sk += 1; continue
            seen.add(h); qs += f'<details><summary>{md_inline(h, {}, [])}</summary>{a}</details>'
        if qs: out += f'<div class="hin-tq"><p class="hin-tq-h">{QH[l]}</p>{qs}</div>'
        if out: D[(b, c)]['v'][str(v)] = out
    if sk: print('   d43', l, 'left out, still in English:', sk)
    write_nc(cid, D)

if __name__ == '__main__':
    only = set(sys.argv[6:])
    A = ['AquiferOpenBibleDictionary', 'BiblicaStudyNotesKeyTerms', 'AquiferOpenStudyNotesProfiles', 'UWTranslationWords', 'AquiferOpenStudyNotesThemes']
    for l in ('ar', 'fr', 'es', 'pt', 'hi', 'sw', 'zh-TW', 'zh', 'ru', 'nl', 'vi', 'tl', 'bn', 'uk'):
        if only and l not in only: continue
        src = [(k, aq_items(k, l, k == 'UWTranslationWords')) for k in A] if l in AQL else []
        if l in ('ru', 'vi', 'tl', 'bn', 'uk'): src.append(('tw', d43_tw(l)))
        build_dict(l, [(k, v) for k, v in src if v])
        x = l.lower()
        if l in ('ar', 'fr', 'es', 'pt', 'hi', 'sw', 'zh-TW', 'zh', 'ru'): aq_comm('aosn-' + x, 'AquiferOpenStudyNotes', 'AquiferOpenStudyNotesBookIntros', l)
        if l in ('ar', 'fr', 'es', 'pt', 'hi', 'sw', 'zh-TW', 'zh', 'ru', 'nl'): aq_comm('bib-' + x, 'BiblicaStudyNotes', 'BiblicaStudyNotesBookIntros', l)
        if l in QH: d43_comm('tn-' + x, l)
