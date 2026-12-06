"""Static pages for the Harmony of the Gospels (Robertson 1922) and M'Cheyne's reading plan (1842).
Reads demo/data/extra/harmony.json and plans/mcheyne.json; uses a commentator page as the page shell.
Writes demo/harmony.html and demo/plans/mcheyne.html. Usage: python3 scripts/extra_pages.py"""
import json, re, html, os
D = '/home/claude/rhw/demo'
shell = open(D + '/commentators/calvin.html', encoding='utf-8').read()
meta = json.load(open(D + '/data/meta.json'))
BK = {b['id']: b for b in meta['books']}

def label(r):
    p = r.split('.')
    b = BK[p[0]]['name']
    rest = ':'.join(p[1:])
    return b + ' ' + re.sub(r'-(\d+):', r'–\1:', rest).replace('-', '–')

def link(r):
    p = r.split('.')
    b = BK[p[0]]
    c = p[1].split('-')[0]
    v = p[2].split('-')[0] if len(p) > 2 else '1'
    return f'<a href="/study/#/{b["slug"]}/{c}/{v}">{html.escape(label(r))}</a>'

def page(title, desc, canonical, main):
    s = shell
    s = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)} — Reading His Word</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://readinghisword.com/study/{canonical}">', s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang[^\n]*\n', '', s, count=1)
    s = re.sub(r'<main class="wrap bio-page">.*?</main>', '<main class="wrap bio-page extra-page">' + main + '</main>', s, count=1, flags=re.S)
    return s

# Harmony
h = json.load(open(D + '/data/extra/harmony.json'))
G = [('Mat', 'Matthew'), ('Mrk', 'Mark'), ('Luk', 'Luke'), ('Jhn', 'John')]
out = [f'<h1>{html.escape(h["name"])}</h1>', f'<p class="lede">{html.escape(h.get("about", ""))}</p>',
       '<p class="note">Sections follow A. T. Robertson, <i>A Harmony of the Gospels for Students of the Life of Christ</i> (1922), public domain. Click a passage to study it.</p>']
parts = {p['no']: p for p in h['parts']}
cur = None
for sec in h['sections']:
    if sec.get('partNo') != cur:
        if cur is not None: out.append('</tbody></table></div>')
        cur = sec.get('partNo'); p = parts.get(cur, {})
        out.append(f'<h2>Part {cur}. {html.escape(p.get("title", sec.get("part", "")))}</h2>' + (f'<p class="note">{html.escape(p["note"])}</p>' if p.get('note') else ''))
        out.append('<div class="harm-wrap"><table class="harm"><thead><tr><th>§</th><th>Section</th>' + ''.join(f'<th>{n}</th>' for _, n in G) + '</tr></thead><tbody>')
    cells = ''.join('<td>' + ('<br>'.join(link(x) for x in sec['refs'][k].split(',')) if k in sec.get('refs', {}) else '') + '</td>' for k, _ in G)
    other = ('<br><small>' + '; '.join(link(x) for x in sec['other'].split(',')) + '</small>') if isinstance(sec.get('other'), str) and sec['other'] else ''
    out.append(f'<tr id="s{html.escape(sec["n"])}"><td>{html.escape(sec["n"])}</td><td>{html.escape(sec["title"])}{other}</td>{cells}</tr>')
out.append('</tbody></table></div>')
open(D + '/harmony.html', 'w', encoding='utf-8').write(page(h['name'], 'The four Gospels side by side, section by section (A. T. Robertson, 1922).', 'harmony.html', '\n'.join(out)))

# M'Cheyne
m = json.load(open(D + '/data/extra/plans/mcheyne.json'))
rows = []
for d in m['days']:
    rs = ''.join('<td>' + ', '.join(link(x) for x in r.split(',')) + '</td>' for r in d['r'])
    rows.append(f'<tr id="d{d["n"]}" data-n="{d["n"]}"><td>{html.escape(d["d"])}</td>{rs}</tr>')
cols = ''.join(f'<th>{html.escape(c)}</th>' for c in m['cols'])
main = (f'<h1>{html.escape(m["name"])}</h1><p class="lede">{html.escape(m.get("about", ""))}</p>'
        '<p class="note">Robert Murray M’Cheyne’s calendar (1842, public domain): the Old Testament once and the New Testament and Psalms twice in a year. '
        'Two readings for the family, two for private reading. <a href="#today" id="todayLink">Go to today</a>.</p>'
        f'<div class="harm-wrap"><table class="harm plan"><thead><tr><th>Day</th>{cols}</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'
        '<script>(function(){var n=new Date(),s=new Date(n.getFullYear(),0,0),d=Math.floor((n-s)/864e5);'
        'if(n.getFullYear()%4===0&&n.getMonth()>1)d--;var r=document.getElementById("d"+Math.min(365,Math.max(1,d)));'
        'if(r){r.classList.add("today");r.id="today";}})();</script>')
os.makedirs(D + '/plans', exist_ok=True)
open(D + '/plans/mcheyne.html', 'w', encoding='utf-8').write(page(m['name'], "M'Cheyne's one-year Bible reading plan (1842), with links to each reading.", 'plans/mcheyne.html', main))
print('ok')
