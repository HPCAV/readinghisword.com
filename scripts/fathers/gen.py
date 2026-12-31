# Early-church writers on the Sermons hubs (Dec 18, 2026): translated bios, localized indexes, English bios with
# alternates, Augustine's letters link, Uyghur pages for the nine English-language preachers, hub data.
# Usage: python3 gen.py [codes...]   (default: every language that has tr/<code>.json)
import html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome import chrome, d, e, STUDY
from src_en import F, AUG_LETTERS

FHUB = '/home/claude/fhub'
OUT='/home/claude/fhub/out'
REPO='/home/claude/readinghisword.com'
FST = '/home/claude/fstage'
OLD = f'{REPO}/scripts/preachers-i18n'
LANGS = [l['code'] for l in json.load(open(f'{REPO}/build/langs.json', encoding='utf-8'))['langs']]
RTL = ('ar', 'ug')
SITE = 'https://readinghisword.com'
FIDS = [f['id'] for f in F]
FX = {f['id']: f for f in F}
OLD9 = ['spurgeon', 'maclaren', 'whitefield', 'wesley', 'moody', 'mcheyne', 'ryle', 'chrysostom', 'augustine']
strip = lambda s: re.sub(r'<[^>]+>', '', s)
H = lambda s: html.escape(s, quote=False)

def lrm(s): return re.sub(r'(\d+)–(\d)', '\u200e\\1\u200e–\u200e\\2', s)
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)

def load(code):
    T = json.load(open(f'{FHUB}/tr/{code}.json', encoding='utf-8'))
    old = json.load(open(f'{OLD}/{code}.json', encoding='utf-8')) if os.path.exists(f'{OLD}/{code}.json') else {}
    U = dict(old.get('ui', {})); U.update(T.get('ui', {}))
    return T, U, old

# ---------- book names (as scripts/localize_sermon_index.py) ----------
def js_obj(t, start):
    i = t.index('{', start); depth = 0
    for j in range(i, len(t)):
        depth += {'{': 1, '}': -1}.get(t[j], 0)
        if depth == 0: return t[i:j + 1]
_t = open(os.path.join(STUDY, 'i18n.js'), encoding='utf-8').read()
BOOKS = {k: v['books'] for k, v in json.loads(js_obj(_t, _t.index('/*PACKS*/'))).items() if 'books' in v}
BOOKS.update(json.loads(subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify(eval("(" + process.argv[1] + ")")))', js_obj(_t, _t.index('var BOOKS = {'))], capture_output=True, text=True, check=True).stdout))
META = json.load(open('/home/claude/rhw/demo/data/meta.json', encoding='utf-8'))['books']
SLUG = {b['slug']: b['id'] for b in META}
EN_NAME = {b['name']: b['id'] for b in META}; EN_NAME['Psalm'] = 'Psa'
BOOK_RE = re.compile(r'\b(' + '|'.join(sorted(map(re.escape, EN_NAME), key=len, reverse=True)) + r') (?=\d)')

# Russian psalm numbers (Synodal first), from the existing script
_ls = open(f'{REPO}/scripts/localize_sermon_index.py', encoding='utf-8').read()
_ns = {'re': re}
exec(_ls[_ls.index('SYN_PSA = '):_ls.index('def roman(s):')], _ns)
syn_ref = _ns['syn_ref']
def roman(s):
    v = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}; n = 0
    for a, b in zip(s, s[1:] + ' '): n += -v[a] if b != ' ' and v[a] < v[b] else v[a]
    return n

# ---------- the language menu names (for the English bios' "bio-langs" line) ----------
_en_henry = open(f'{STUDY}/commentators/henry.html', encoding='utf-8').read()
MENU = re.findall(r'<a href="/study/commentators/(?:([a-z-]+)/)?henry\.html" lang="([^"]+)" hreflang="[^"]+" data-setlang="([^"]+)"[^>]*>.*?<span>([^<]+)</span></a>', _en_henry)
print('menu',len(MENU),len(LANGS))

def bio_langs(pid, cur):
    parts = []
    for dirn, hl, code, name in MENU:
        if code == cur: parts.append(f'<span>{name}</span>'); continue
        href = f'/study/preachers/{pid}.html' if code == 'en' else f'/study/preachers/{d(code)}/{pid}.html'
        parts.append(f'<a href="{href}" lang="{hl}" hreflang="{hl}">{name}</a>')
    return '<p class="bio-langs">' + ' · '.join(parts) + '</p>'

def locidx(code, idx): return f'/study/sermons/{idx}.html' if code == 'en' else f'/study/sermons/{d(code)}/{idx}-en.html'

# ---------- translated bios of the twelve ----------
def bio(code, pid, b, U, T):
    f = FX[pid]
    en = open(f'{FST}/preachers/{pid}.html', encoding='utf-8').read()
    img, commons = re.search(r'<img src="(/study/preachers/[^"]+)"', en).group(1), re.search(r'<figcaption>.*?<a href="([^"]+)">', en).group(1)
    commonsTxt = U['archive'] if 'archive.org' in commons else U['commons']
    pre = '/' + d(code)
    head, tail = chrome(code, pid, strip(b['name']), strip(b['lede']))
    main = ('<main class="wrap bio-page">\n'
      f'<p class="crumbs"><a href="/study/">{U["study"]}</a> › <a href="{pre}/sermons/">{U["sermons"]}</a></p>'
      f'<h1>{H(b["name"])}</h1><p class="dates">{H(b["years"])}</p>'
      f'<figure class="bio-title"><img src="{img}" alt="{e(b["alt"])}" width="480"><figcaption>{b["cap"]} <a href="{e(commons)}">{commonsTxt}</a>{U.get("capEnd", ".")}</figcaption></figure>'
      f'<p><strong>{b["lede"]}</strong></p>' + ''.join(f'<p>{x}</p>' for x in b['body']) +
      f'<dl class="facts"><dt>{U["trad"]}</dt><dd>{b["trad"]}</dd><dt>{U["writings"]}</dt><dd>{b["onsite"]}</dd>'
      f'<dt>{U["read"]}</dt><dd><a href="{locidx(code, f["idx"])}">{b["read"]}</a></dd>'
      f'<dt>{U["lic"]}</dt><dd>{U["pd"]}</dd></dl>'
      f'<p><a href="{pre}/sermons/">{U["back"]}</a></p>\n')
    if code in RTL: main = lrm(main)
    return head + main + tail

# ---------- English bios: chrome with alternates and the language line ----------
def en_bio(pid):
    t = open(f'{FST}/preachers/{pid}.html', encoding='utf-8').read()
    main = t[t.index('<main'):t.index('</main>')]
    desc = re.search(r'<meta name="description" content="([^"]*)"', t).group(1)
    title = re.search(r'<title>(.*?) — ', t).group(1)
    head, tail = chrome('en', pid, html.unescape(title), html.unescape(desc))
    main = re.sub(r'<p class="bio-langs">.*?</p>', '', main)
    main = main.replace('</dl>', '</dl>' + bio_langs(pid, 'en'), 1)
    return head + main + tail

# ---------- Augustine's letters in his translated bios ----------
def add_aug_letters(code, U, T, src):
    t = src
    if 'augustine-letters' in t: return t
    dl = t.index('<dl class="facts">'); end = t.index('</dl>', dl)
    last = t.rindex('<dt>', dl, end)
    ins = f'<dt>{U["letters"]}</dt><dd>{T["p"]["augustine"]["letters"].replace("{href}", locidx(code, "augustine-letters"))}</dd>'
    if code in RTL: ins = lrm(ins)
    return t[:last] + ins + t[last:]

# ---------- the Uyghur menu item on existing pages: point it at the page in Uyghur, add the alternate ----------
def add_ug(t, ug_href):
    t = t.replace('<a href="/ug/sermons/" lang="ug" hreflang="ug" data-setlang="ug">', f'<a href="{ug_href}" lang="ug" hreflang="ug" data-setlang="ug">')
    if 'rel="alternate" hreflang="ug"' not in t:
        t = re.sub(r'(<link rel="alternate" hreflang="ar" href="[^"]*">)', lambda m: m.group(1) + f'<link rel="alternate" hreflang="ug" href="{SITE}{ug_href}">', t, count=1)
    if '<p class="bio-langs">' in t and 'hreflang="ug">' not in t[t.index('<p class="bio-langs">'):]:
        t = re.sub(r'(<a href="[^"]*" lang="ar" hreflang="ar">العربية</a>|<span>العربية</span>)', lambda m: m.group(1) + f' · <a href="{ug_href}" lang="ug" hreflang="ug">ئۇيغۇرچە</a>', t, count=1)
    return t

# ---------- localized indexes of the thirteen letter/writing indexes ----------
LABEL = re.compile(r'^(?:(Book) ([IVXLC]+), (?:Epistle|Letter) ([IVXLC]+)|(?:Epistle|Letter) ([IVXLC]+)|Letters ([IVXLC]+)\. to ([IVXLC]+))$')
def num(code, r): return str(roman(r)) if code in ('zh', 'zh-TW', 'ko') else r
def label(code, X, m):
    if m.group(1): return X['bookLetter'].replace('{0}', num(code, m.group(2))).replace('{1}', num(code, m.group(3)))
    if m.group(4): return X['letter'].replace('{0}', num(code, m.group(4)))
    return X['lettersRange'].replace('{0}', num(code, m.group(5))).replace('{1}', num(code, m.group(6)))

def idx_chrome(code, idx, title, desc, en):
    t = open(f'{STUDY}/commentators/{d(code)}/henry.html', encoding='utf-8').read()
    head, tail = t[:t.index('<main')], t[t.index('</main>'):]
    head = re.sub(r'<title>.*?</title>', lambda m: f'<title>{html.escape(title)} — ' + re.search(r'<title>.*? — (.*?)</title>', t).group(1) + '</title>', head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(desc), head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + SITE + locidx(code, idx), head, count=1)
    head = re.sub(r'/study/commentators/(?:([a-z]{2,3}(?:-[a-z]+)?)/)?henry\.html',
                  lambda m: locidx(next((x for x in LANGS if d(x) == m.group(1)), 'en') if m.group(1) else 'en', idx), head)
    head = head.replace(' class="active" aria-current="page"', '')
    head, n = re.subn(r'<a href="(?:/[a-z]{2,3}(?:-[a-z]+)?)?/sermons/">', f'<a href="/{d(code)}/sermons/" class="active" aria-current="page">', head, count=1)
    assert n == 1
    css = re.search(r'<link rel="stylesheet" href="/study/sermons/sermons\.css[^"]*">', en).group(0)
    if code in RTL: css += '\n<style>.sermon-index ul.sermons li { padding-left: 0; padding-right: 1.2em; }</style>'
    return head.replace('</head>', css + '\n</head>'), tail

def ref(code, X, s):
    if code == 'ru': s = re.sub(r'\bPsalm (\d+(?::\d+)?(?:-(?:\d+:)?\d+)?(?:, ?\d+)*)', lambda k: 'Psalm ' + syn_ref(k.group(1)), s)
    B = BOOKS[code]
    s = BOOK_RE.sub(lambda b: (X['psalm'] if b.group(1) == 'Psalm' else B[EN_NAME[b.group(1)]]) + ' ', s)
    if X.get('sep') == ',': s = re.sub(r'(\d):(\d)', r'\1,\2', s)
    return s

def loc_index(code, idx, pid, p, X, U, about):
    en = open(f'{FST}/sermons/{idx}.html', encoding='utf-8').read()
    main = en[en.index('<main'):en.index('</main>')]
    B = BOOKS[code]
    letters_page = idx.endswith('-letters')
    h1 = (p.get('lt') or X['lettersTitle'].replace('{0}', p['name'])) if letters_page else p['name']
    blurb = p['lblurb'] if pid == 'augustine' else p['blurb']
    main = re.sub(r'<p class="crumbs" id="top">.*?</p>', f'<p class="crumbs" id="top"><a href="/study/">{U["study"]}</a> › <a href="/{d(code)}/sermons/">{U["sermons"]}</a></p>', main, count=1, flags=re.S)
    main = re.sub(r'<h1>.*?</h1>', f'<h1>{H(h1)}</h1>', main, count=1)
    main = re.sub(r'href="/study/preachers/[a-z-]+\.html"', f'href="/study/preachers/{d(code)}/{pid}.html"', main, count=1)
    main = re.sub(r'(<b style="color:#1f3a5f">)[^<]*(</b> <small style="color:#8a6d2c">)[^<]*(</small>)', lambda m: m.group(1) + H(p['name']) + m.group(2) + H(p['years']) + m.group(3), main, count=1)
    main = re.sub(r'About the [a-z]+ →', lambda m: H(about) + ' →', main)
    main = re.sub(r'(</a>)<p>Here .*?</p>', lambda m: m.group(1) + f'<p>{blurb}</p><p>{X["note"]}</p>', main, count=1, flags=re.S)
    for en_h, k in (('The writings', 'writingsH'), ('The letters', 'lettersH'), ('The letter', 'letterH'), ('By Bible passage', 'byPassage')):
        main = main.replace(f'<h2>{en_h}</h2>', f'<h2>{X[k]}</h2>')
    main = main.replace('<p>Every chapter of Scripture quoted or cited.</p>', f'<p>{X["byPassageP"]}</p>')
    a = main.index('<h2>'); b = main.index('<ul class="book-list">')
    top, rest = main[:a], main[a:b]
    def item(m):   # the list of the writings: label (translated), English title, sender
        href, lab, tail = m.group(1), m.group(2), m.group(3)
        k = tail.find('<span class="r">')
        t_txt, span = (tail[:k], tail[k:]) if k >= 0 else (tail, '')
        t_txt = t_txt.strip()
        if span:
            sm = re.match(r'<span class="r">(\d+) chapters? of Scripture cited</span>$', span)
            span = ' ' + (f'<span class="r">{X["cited"].replace("{0}", sm.group(1))}</span>' if sm else span.replace('<span class="r">', '<span class="r" lang="en">'))
        lm = LABEL.match(lab)
        if lm: return f'<li><a href="/study/sermons/{href}">{label(code, X, lm)}</a>' + (f' <span lang="en">{t_txt}</span>' if t_txt else '') + span + '</li>'
        return f'<li><a href="/study/sermons/{href}" lang="en">{lab or t_txt}</a>' + (f' <span lang="en">{t_txt}</span>' if lab and t_txt else '') + span + '</li>'
    rest = re.sub(r'<li><a href="([a-z-]+-\d+\.html)">([^<]*)</a>(.*?)</li>', item, rest)
    tail = main[b:]
    tail = re.sub(r'(<a href="#([a-z0-9-]+)">)([^<]+)(</a>)', lambda m: m.group(1) + (B[SLUG[m.group(2)]] if m.group(2) in SLUG else m.group(3)) + m.group(4), tail)
    tail = re.sub(r'(<h3 id="([a-z0-9-]+)">)([^<]+)(</h3>)', lambda m: m.group(1) + (B[SLUG[m.group(2)]] if m.group(2) in SLUG else m.group(3)) + m.group(4), tail)
    def pitem(m):
        href, txt = m.group(1), m.group(2)
        mm = re.match(r'^((?:Book [IVXLC]+, )?(?:Epistle|Letter) [IVXLC]+|Letters [IVXLC]+\. to [IVXLC]+), (.*)$', txt)
        if mm and LABEL.match(mm.group(1)):
            inner = f'{label(code, X, LABEL.match(mm.group(1)))}, <span lang="en">{mm.group(2)}</span>'
            return f'<li><a href="/study/sermons/{href}">{inner}</a>'
        return f'<li><a href="/study/sermons/{href}" lang="en">{txt}</a>'
    tail = re.sub(r'<li><a href="([a-z-]+-\d+\.html)">([^<]*)</a>', pitem, tail)
    tail = re.sub(r'(<span class="r">)([^<]*)(</span>)', lambda m: m.group(1) + ref(code, X, m.group(2)) + m.group(3), tail)
    tail = tail.replace('<p class="top"><a href="#top">↑ Top</a></p>', f'<p class="top"><a href="#top">{X["top"]}</a></p>')
    main = top + rest + tail
    if code in RTL: main = lrm(main)
    head, ft = idx_chrome(code, idx, h1, strip(blurb), en)
    return head + main + ft

def main_run(codes):
    hub = json.load(open(f'{REPO}/build/preachers-i18n.json', encoding='utf-8'))
    n = {'bios': 0, 'idx': 0, 'aug': 0}
    for code in codes:
        T, U, old = load(code)
        X = {**old.get('idx', {}), **T['idx']}; about = T['hub']['aboutAuthor']
        hub.setdefault(code, {})
        for pid in FIDS:
            b = T['p'][pid]
            hub[code][pid] = {k: b[k] for k in ('name', 'years', 'blurb')}
            if code not in ('bn','ha','ln'): write(f'{OUT}/preachers/{d(code)}/{pid}.html', bio(code, pid, b, U, T)); n['bios'] += 1
            write(f'{OUT}/sermons/{d(code)}/{FX[pid]["idx"]}-en.html', loc_index(code, FX[pid]['idx'], pid, b, X, U, about)); n['idx'] += 1
        # Augustine's letters: localized index, and the link in his bio
        aug = dict(T['p']['augustine']); aug.setdefault('name', hub[code]['augustine']['name'] if 'augustine' in hub[code] else None)
        if code != 'ug' or 'years' in aug:
            base = hub[code].get('augustine', {})
            a2 = {'name': aug.get('name') or base['name'], 'years': aug.get('years') or base['years'], 'lt': aug.get('lt'), 'lblurb': aug['lblurb']}
            write(f'{OUT}/sermons/{d(code)}/augustine-letters-en.html', loc_index(code, 'augustine-letters', 'augustine', a2, X, U, about)); n['idx'] += 1
        src = f'{OUT}/preachers/{d(code)}/augustine.html'
        src = src if os.path.exists(src) else f'{STUDY}/preachers/{d(code)}/augustine.html'
        if os.path.exists(src):
            write(f'{OUT}/preachers/{d(code)}/augustine.html', add_aug_letters(code, U, T, open(src, encoding='utf-8').read())); n['aug'] += 1
    json.dump(hub, open(f'{REPO}/build/preachers-i18n.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(n)

if __name__ == '__main__':
    codes = sys.argv[1:] or [c for c in LANGS if c != 'en' and os.path.exists(f'{FHUB}/tr/{c}.json')]
    if codes == ['en']:
        for pid in FIDS: write(f'{OUT}/preachers/{pid}.html', en_bio(pid))
        print('english bios')
    else:
        main_run(codes)
