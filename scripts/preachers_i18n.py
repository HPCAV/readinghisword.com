# The preacher bios in every interface language (Dick, Dec 17, 2026: every page of a language version is in that
# language), at study/preachers/<dir>/<id>.html, <dir> as for the commentators (es, pt-pt, zh-tw …), plus the names,
# dates and blurbs the /sermons/ hubs use (build/preachers-i18n.json).
# Text: scripts/preachers-i18n/<code>.json, translated from the English bios in scripts/preachers.py (facts kept exactly):
#   { "ui": { labels }, "p": { "<id>": { name, years, blurb, lede, alt, cap, body: [paragraphs], trad, onsite } } }
# A language whose file has only name, years and blurb (hi, ta, te, ko: their bios were built with their translated
# sermons) gets no pages here. Page chrome (header, language menu, footer) comes from that language's Matthew Henry page.
# Usage: python3 scripts/preachers_i18n.py <study dir with commentators/<dir>/henry.html> <study dir to write into>
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
SRC, OUT = sys.argv[1], sys.argv[2]
LANGS = [l['code'] for l in json.load(open(os.path.join(ROOT, 'build', 'langs.json'), encoding='utf-8'))['langs']]
# the English bios' portraits and Commons links (the P list of preachers.py)
src = open(os.path.join(HERE, 'preachers.py'), encoding='utf-8').read()
ns = {'CM': 'https://commons.wikimedia.org/wiki/File:'}
exec(src[src.index('\nP = [') + 1:src.index('\n]\n') + 3], ns)
EN = {p['id']: p for p in ns['P']}

def d(code): return code.lower()
def bio_url(code, pid): return f'/study/preachers/{pid}.html' if code == 'en' else f'/study/preachers/{d(code)}/{pid}.html'
def strip(s): return re.sub(r'<[^>]+>', '', s)
e = lambda s: html.escape(s, quote=True)

def chrome(code, pid, title, desc):
    t = open(os.path.join(SRC, 'commentators', d(code), 'henry.html'), encoding='utf-8').read()
    head, tail = t[:t.index('<main')], t[t.index('</main>'):]
    head = re.sub(r'<title>.*? — ', lambda m: f'<title>{html.escape(title)} — ', head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(desc), head, count=1)
    # every link to Henry's page in another language (alternates, language menu) → this preacher's bio in it
    head = re.sub(r'/study/commentators/(?:([a-z]{2,3}(?:-[a-z]+)?)/)?henry\.html', lambda m: bio_url(m.group(1) or 'en', pid) if m.group(1) is None else f'/study/preachers/{m.group(1)}/{pid}.html', head)
    # the Sermons tab is the current section
    head = head.replace(' class="active" aria-current="page"', '')
    pre = '' if code == 'en' else '/' + d(code)
    # (the Swahili Henry page's Sermons tab points at /sermons/; every bio's points at its own language's hub)
    head, n = re.subn(r'<a href="(?:/[a-z]{2,3}(?:-[a-z]+)?)?/sermons/">', f'<a href="{pre}/sermons/" class="active" aria-current="page">', head, count=1)
    assert n == 1, (code, 'sermons tab')
    return head, tail

def render(code, pid, b, U):
    p = EN[pid]; f, _alt, _cap, commons = p['img']
    pre = '' if code == 'en' else '/' + d(code)
    head, tail = chrome(code, pid, b['name'], strip(b['lede']))
    main = ('<main class="wrap bio-page">\n'
      f'<p class="crumbs"><a href="/study/">{U["study"]}</a> › <a href="{pre}/sermons/">{U["sermons"]}</a></p>'
      f'<h1>{html.escape(b["name"])}</h1><p class="dates">{html.escape(b["years"])}</p>'
      f'<figure class="bio-title"><img src="/study/preachers/{f}" alt="{e(b["alt"])}" width="480"><figcaption>{b["cap"]} <a href="{e(commons)}">{U["commons"]}</a>{U.get("capEnd", ".")}</figcaption></figure>'
      f'<p><strong>{b["lede"]}</strong></p>' + ''.join(f'<p>{x}</p>' for x in b['body']) +
      f'<dl class="facts"><dt>{U["trad"]}</dt><dd>{b["trad"]}</dd><dt>{U["onsite"]}</dt><dd>{b["onsite"]}</dd>'
      f'<dt>{U["read"]}</dt><dd><a href="/study/sermons/{d(code)}/{pid}-en.html">{U["readLink"].replace("{0}", html.escape(b["name"]))}</a></dd>'
      f'<dt>{U["lic"]}</dt><dd>{U["pd"]}</dd></dl>'
      f'<p><a href="{pre}/sermons/">{U["back"]}</a></p>\n')
    if code in ('ar', 'ug'):   # keep number ranges (354–430) in reading order inside right-to-left text
        main = re.sub(r'(\d)–(\d)', '\\1\u200e–\u200e\\2', main)
    return head + main + tail

hub, n = {}, 0
for code in LANGS:
    fn = os.path.join(HERE, 'preachers-i18n', code + '.json')
    if code == 'en' or not os.path.exists(fn): continue
    D = json.load(open(fn, encoding='utf-8'))
    assert set(D['p']) == set(EN), (code, set(D['p']) ^ set(EN))
    hub[code] = {pid: {k: b[k] for k in ('name', 'years', 'blurb')} for pid, b in D['p'].items()}
    if 'body' not in next(iter(D['p'].values())): continue
    os.makedirs(os.path.join(OUT, 'preachers', d(code)), exist_ok=True)
    for pid, b in D['p'].items():
        open(os.path.join(OUT, 'preachers', d(code), pid + '.html'), 'w', encoding='utf-8').write(render(code, pid, b, D['ui']))
        n += 1
# keep what this script doesn't write: the early-church authors, and languages whose bios were built another way (bn, ha, ln)
J = os.path.join(ROOT, 'build', 'preachers-i18n.json')
old = json.load(open(J, encoding='utf-8')) if os.path.exists(J) else {}
for c, v in hub.items(): old.setdefault(c, {}).update(v)
hub = old
json.dump(hub, open(os.path.join(ROOT, 'build', 'preachers-i18n.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'bios;', len(hub), 'languages in build/preachers-i18n.json')
