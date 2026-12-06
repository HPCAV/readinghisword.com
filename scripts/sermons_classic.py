# Builds George Whitefield's and John Wesley's sermons from Project Gutenberg's transcriptions of their 18th-century Works
# (/home/claude/sermons2/src/other/pg<N>.html; untrusted input):
#   Whitefield, Works (London: Dilly, 1771-72), vols 5-6 = Sermons I-LIX   (PG 77034, 77041)
#   Wesley, Works (Bristol: Pine, 1771-74), vols 1-3 = Sermons I-XLVII     (PG 59743, 63452, 63909)
#
#   python3 -I scripts/sermons_classic.py
#
# Writes demo/sermons/<author>-<nnnn>.html, demo/sermons/<author>.html (index),
# demo/data/sermons2/<author>/<book-slug>.json and /home/claude/sermons2/work/<author>-report.json.
import sys, os, re, json, html, shutil
sys.path.insert(0, '/home/claude/rhw/scripts')
import sermons as S
import sermons_maclaren as M   # arabize/refs_of, inline(), titlecase(), index writer pieces

SRC = '/home/claude/sermons2/src/other'
OUTP = '/home/claude/rhw/demo/sermons'
OUTD = '/home/claude/rhw/demo/data/sermons2'
WORK = '/home/claude/sermons2/work'

AUTHORS = {
    'whitefield': dict(name='George Whitefield', dates='1714–1770', short='Whitefield’s Sermons',
                       vols=[(77034, 5), (77041, 6)],
                       work='<cite>The Works of the Reverend George Whitefield, M.A.</cite>, vol. {vol} (London: Edward and Charles Dilly, 1772)',
                       about='by George Whitefield (1714–1770), the evangelist of the Great Awakening, from volumes 5 and 6 of his <cite>Works</cite> (1772)'),
    'wesley': dict(name='John Wesley', dates='1703–1791', short='Wesley’s Sermons',
                   vols=[(59743, 1), (63452, 2), (63909, 3)],
                   work='<cite>The Works of the Rev. John Wesley, M.A.</cite>, vol. {vol} (Bristol: William Pine, 1771)',
                   about='by John Wesley (1703–1791), from the <cite>Sermons on Several Occasions</cite> in volumes 1–3 of his <cite>Works</cite> (1771), the edition Wesley himself prepared'),
}
SOURCE = ('Text: {name} ({dates}), Sermon {roman}, in {work}. {name} died in {died}; the sermons are in the public domain. '
          'Digital text from <a href="https://www.gutenberg.org/ebooks/{no}">Project Gutenberg eBook #{no}</a>, which keeps the original wording and spelling '
          '(its transcriber standardized some punctuation and quotation marks and expanded printers’ abbreviations). Footnotes are omitted.')

def prep(t):
    t = t[t.find('*** START'):t.find('*** END')]
    t = re.sub(r'<a\b[^>]*\bpginternal\b[^>]*>.*?</a>', '', t, flags=re.S)          # footnote / page anchors
    t = re.sub(r'<span class="pagenum">.*?</span>', '', t, flags=re.S)
    t = re.sub(r'<abbr\b[^>]*>(.*?)</abbr>', r'\1', t, flags=re.S)
    t = re.sub(r'<small>(.*?)</small>', lambda m: m.group(1).upper(), t, flags=re.S)  # A<small>CTS</small> -> ACTS
    t = re.sub(r'<span class="smcap">(.*?)</span>', r'\1', t, flags=re.S)
    t = re.sub(r'<span class="dropcap">(.*?)</span>', r'\1', t, flags=re.S)
    # verse: <div class="metered"><p>line</p><p>line</p></div> -> one <p class="verse"> with <br>
    def met(m):
        lines = re.findall(r'<p\b[^>]*>(.*?)</p>', m.group(1), re.S)
        return '<p class="verse">' + '<br>'.join(lines) + '</p>'
    t = re.sub(r'<div class="metered[^"]*">(.*?)</div>', met, t, flags=re.S)
    return t

def blocks(path):
    t = prep(open(path, encoding='utf-8').read())
    out = []
    for m in re.finditer(r'<(h[1-6]|p)\b([^>]*)>(.*?)</\1>', t, re.S | re.I):
        tg, attr, inner = m.group(1).lower(), m.group(2), m.group(3)
        h = M.inline(inner)
        if not h: continue
        kind = tg if tg[0] == 'h' else ('verse' if 'verse' in attr else ('ind' if re.search(r'blk_|padl_|quotectn', attr) else 'p'))
        out.append((kind, attr, h))
    return out

REFLINE = re.compile(r"^\s*((?:[123]|I{1,3})\s*)?[A-Z][A-Za-z]+\.?(?:\s+of\s+[A-Z][a-z]+)?[.,]?\s+[ivxlcIVXLC]+\.?\s*[\dI]")
def refs_from(s):
    r, a = M.refs_of(s)
    return r

def parse(author, no, vol):
    B = blocks(f'{SRC}/pg{no}.html')
    starts = [k for k, b in enumerate(B) if b[0] == 'h2' and re.match(r'SERMON\s+[IVXLC]+', M.plain(b[2]))]
    stop = next((k for k, b in enumerate(B) if b[0] == 'h2' and re.match(r'(?i)Footnotes|Transcriber', M.plain(b[2]))), len(B))
    out = []
    for n, k in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else stop
        head = M.plain(B[k][2])
        roman = re.match(r'SERMON\s+([IVXLC]+)', head).group(1)
        rest = head[len('SERMON ' + roman):].strip(' .\n')
        title = ''; refs = []; text = []; body = list(B[k + 1:end])
        # Wesley puts the title (and sometimes the text reference) in the heading
        if rest:
            mref = re.search(r"((?:[123]|I{1,3})\s*)?[A-Z][a-z]+\.?\s+[ivxlc]+\.\s*\d[\d,\s\-–—‒]*\.?\s*$", rest)
            if mref: refs = refs_from(mref.group(0)); rest = rest[:mref.start()].strip(' .')
            title = rest.strip(' .:')
        # leading short lines: title (Whitefield), occasion ("Preached at ..."), "DISCOURSE I.", reference line, then the text
        i = 0; occasion = []
        while i < len(body) and i < 8:
            kind, attr, h = body[i]; pt = M.plain(h)
            if kind[0] == 'h': i += 1; continue
            if REFLINE.match(pt) and len(pt) < 120 and not text:
                refs = refs or refs_from(pt); i += 1; continue
            if not refs and not text and len(pt) < 400 and ('align_ctr' in attr or kind == 'ind'):
                if re.match(r'(?i)discourse\s+[IVXLC]+\.?$', pt) and title: title = title.rstrip(' .') + '. Discourse ' + pt.split()[1].strip('.')
                elif not title and not re.match(r'(?i)discourse|preached|a farewel', pt): title = pt.strip(' .')
                else: occasion.append(h)
                i += 1; continue
            if not refs and not text and not title and kind == 'ind' and len(pt) < 300:
                title = pt.strip(' .'); i += 1; continue
            dc = next((j for j in range(i, min(i + 10, len(body))) if 'dropcap' in body[j][1]), None)
            if refs and dc is not None and i < dc and kind in ('p', 'ind') and len(pt) < 600 and len(text) < 8:
                text.append(h); i += 1; continue
            if refs and (kind == 'ind' or h.startswith('<em>')) and len(pt) < 1500 and len(text) < 3:
                text.append(h); i += 1; continue
            break
        if not refs:   # e.g. a dedication before the sermon: take the first reference line further on
            for kind, attr, h in body[i:i + 40]:
                pt = M.plain(h)
                if 'align_ctr' in attr and REFLINE.match(pt) and len(pt) < 120: refs = refs_from(pt); break
        body = body[i:]
        words = sum(len(M.plain(b[2]).split()) for b in body)
        refs = S.merge_refs(refs)
        if not title: title = f'Sermon {roman}' + (f' on {S.refs_label(refs)}' if refs else '')
        out.append(dict(author=author, no=no, vol=vol, roman=roman, num=M.rom(roman), title=title, refs=refs, occasion=occasion,
                        text=text, body=body, words=words))
    return out

def render(a, s, prev, nxt):
    A = AUTHORS[a]
    t = s['title']
    up = sum(ch.isupper() for ch in t) / max(1, sum(ch.isalpha() for ch in t))
    title = '. '.join(M.titlecase(x) if sum(c.isupper() for c in x) > 0.7 * max(1, sum(c.isalpha() for c in x)) else x for x in t.split('. ')) if up > 0.5 else t
    s['dtitle'] = title
    refs_txt = S.refs_label(s['refs']) if s['refs'] else ''
    meta = f'<p class="sermon-meta"><b>{A["name"]}</b> · Sermon {s["roman"]} · <cite>Works</cite>, vol. {s["vol"]}' + \
           ''.join(f'<br><span class="delivered">{h}</span>' for h in s['occasion']) + '</p>'
    text = ''
    if s['text'] or refs_txt:
        text = '<blockquote class="sermon-text">' + ''.join(f'<p>{h.replace(chr(10), "<br>")}</p>' for h in s['text']) + \
               (f'<span class="ref">{html.escape(refs_txt)}</span>' if refs_txt else '') + '</blockquote>'
    links = ''
    if s['refs']:
        links = '<p class="study-links">Study the text: ' + ' · '.join(f'<a href="/study/{S.ref_hash(r)}">{html.escape(S.ref_label(r))}</a>' for r in s['refs']) + '</p>'
    body = []
    for kind, attr, h in s['body']:
        h2 = h.replace('\n', '<br>')
        if kind[0] == 'h': body.append(f'<h2>{h2}</h2>')
        elif kind == 'verse': body.append(f'<p class="verse">{h2}</p>')
        elif kind == 'ind': body.append(f'<blockquote><p>{h2}</p></blockquote>')
        elif 'align_ctr' in attr and len(M.plain(h)) < 120: body.append(f'<h2>{h2}</h2>')
        else: body.append(f'<p>{h2}</p>')
    pager = '<nav class="pager" aria-label="Sermons">' + (f'<a href="{prev["id"]}.html" rel="prev">← Sermon {prev["roman"]}</a>' if prev else '<span></span>') + \
            f'<a href="{a}.html">All of {A["name"].split()[-1]}</a>' + (f'<a href="{nxt["id"]}.html" rel="next">Sermon {nxt["roman"]} →</a>' if nxt else '<span></span>') + '</nav>'
    src = SOURCE.format(name=A['name'], dates=A['dates'], roman=s['roman'], work=A['work'].format(vol=s['vol']), died=A['dates'][-4:], no=s['no'])
    main = (f'<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/study/sermons/{a}.html">{A["short"]}</a></p>'
            f'<h1>{html.escape(title)}</h1>{meta}{text}{links}<div class="sermon-body">{"".join(body)}</div>'
            f'<p class="sermon-source">{src}</p>{pager}')
    desc = f'{A["name"]}, Sermon {s["roman"]}' + (f', on {refs_txt}' if refs_txt else '') + '.'
    return S.page(f'{title} ({A["name"].split()[-1]}, Sermon {s["roman"]})', desc, f'/study/sermons/{s["id"]}.html', main)

def build(a):
    A = AUTHORS[a]
    allS = []
    for no, vol in A['vols']: allS += parse(a, no, vol)
    allS.sort(key=lambda s: s['num'])
    for s in allS: s['id'] = f'{a}-{s["num"]:04d}'
    for f in os.listdir(OUTP):
        if f.startswith(a + '-') or f == a + '.html': os.remove(f'{OUTP}/{f}')
    dd = f'{OUTD}/{a}'
    if os.path.isdir(dd): shutil.rmtree(dd)
    os.makedirs(dd)
    index = {}
    for n, s in enumerate(allS):
        open(f'{OUTP}/{s["id"]}.html', 'w').write(render(a, s, allS[n - 1] if n else None, allS[n + 1] if n + 1 < len(allS) else None))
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
                     vol=s['vol'], no=s['roman'], by=A['name'])
            index.setdefault(S.BY_ID[bid]['slug'], {}).setdefault(str(c), []).append(e)
    for slug, chs in index.items():
        for c in chs: chs[c].sort(key=lambda e: (e['v1'], e['v2'], e['id']))
        json.dump(dict(sorted(chs.items(), key=lambda kv: int(kv[0]))), open(f'{dd}/{slug}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    # index page: in sermon order, with passage
    items = ''.join(f'<li><a href="{s["id"]}.html">{html.escape(s["dtitle"])}</a> <span class="r">Sermon {s["roman"]}'
                    + (f' · {html.escape(S.refs_label(s["refs"]))}' if s['refs'] else '') + '</span></li>' for s in allS)
    main_html = (f'<div class="sermon-index"><p class="crumbs" id="top"><a href="/study/">Bible study</a></p><h1>{A["short"]}</h1>'
                 f'<p>{len(allS)} sermons {A["about"]}, in their original wording. Each sermon also appears in the Study Tools beside the passage it preaches on.</p>'
                 f'<ul class="sermons">{items}</ul></div>')
    open(f'{OUTP}/{a}.html', 'w').write(S.page(A['short'], f'{A["name"]}’s sermons in their original wording.', f'/study/sermons/{a}.html', main_html)
                                        .replace('bio-page sermon-page', 'bio-page sermon-page sermon-index-page'))
    rep = dict(total=len(allS), with_refs=sum(1 for s in allS if s['refs']),
               numbers=[s['num'] for s in allS], no_refs=[(s['id'], s['title']) for s in allS if not s['refs']],
               no_text=[s['id'] for s in allS if not s['text']], untitled=[s['id'] for s in allS if s['title'].startswith('Sermon ')],
               words=dict(min=min(s['words'] for s in allS), max=max(s['words'] for s in allS)),
               list=[(s['id'], s['dtitle'], S.refs_label(s['refs'])) for s in allS])
    json.dump(rep, open(f'{WORK}/{a}-report.json', 'w'), indent=1, ensure_ascii=False)
    print(a, json.dumps({k: v for k, v in rep.items() if k != 'list'}, ensure_ascii=False))

if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    for a in (sys.argv[1:] or AUTHORS): build(a)
