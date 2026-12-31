import html, re, os
STUDY = '/home/claude/fhub/live'
def d(code): return code.lower()
def bio_url(code, pid): return f'/study/preachers/{pid}.html' if code == 'en' else f'/study/preachers/{d(code)}/{pid}.html'
e = lambda s: html.escape(s, quote=True)
def chrome(code, pid, title, desc, canon=None):
    """bio chrome, as scripts/preachers_i18n.py (plus canonical fix)"""
    t = open(os.path.join(STUDY, 'commentators', '' if code == 'en' else d(code), 'henry.html'), encoding='utf-8').read()
    head, tail = t[:t.index('<main')], t[t.index('</main>'):]
    head = re.sub(r'<title>.*? — ', lambda m: f'<title>{html.escape(title)} — ', head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(desc), head, count=1)
    head = re.sub(r'/study/commentators/(?:([a-z]{2,3}(?:-[a-z]+)?)/)?henry\.html', lambda m: bio_url('en', pid) if m.group(1) is None else f'/study/preachers/{m.group(1)}/{pid}.html', head)
    head = head.replace(' class="active" aria-current="page"', '')
    pre = '' if code == 'en' else '/' + d(code)
    head, n = re.subn(r'<a href="(?:/[a-z]{2,3}(?:-[a-z]+)?)?/sermons/">', f'<a href="{pre}/sermons/" class="active" aria-current="page">', head, count=1)
    assert n == 1, (code, 'sermons tab')
    return head, tail
