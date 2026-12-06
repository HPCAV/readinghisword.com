"""Put the original-wording Spurgeon pages on the site: copy published pages, point links to unpublished sermons at CCEL,
build sermons/index.html, and drop the CCEL url for published sermons in data/sermons. Idempotent."""
import json, glob, os, re, shutil
D = '/home/claude/rhw/demo'; O = '/home/claude/sermons/orig/out'; ST = '/home/claude/sermons/out/sermons'
P = set(json.load(open(O + '/published.json')))
url = {}
for f in glob.glob(D + '/data/sermons/*.json'):
    for lst in json.load(open(f)).values():
        for e in lst:
            if e['id'].startswith('spurgeon-') and e.get('url'): url[e['id']] = e['url']
# also from the staging index (in case data was already stripped on an earlier run)
for f in glob.glob('/home/claude/sermons/out/data/sermons/*.json'):
    for lst in json.load(open(f)).values():
        for e in lst:
            if e.get('url'): url.setdefault(e['id'], e['url'])
def fix(s):
    def r(m):
        i = m.group(1)
        if i in P: return m.group(0)
        return 'href="%s" rel="external"' % url[i] if i in url else m.group(0)
    return re.sub(r'href="(spurgeon-\d+[ab]?)\.html"', r, s)
n = 0; miss = set()
for i in sorted(P):
    s = open(f'{O}/sermons/{i}.html', encoding='utf-8').read()
    t = fix(s)
    for m in re.findall(r'href="(spurgeon-\d+[ab]?)\.html"', t):
        if m not in P: miss.add(m)
    open(f'{D}/sermons/{i}.html', 'w', encoding='utf-8').write(t); n += 1
s = open(ST + '/index.html', encoding='utf-8').read()
s = s.replace('A sermon on more than one text is listed under each.</p>',
  'A sermon on more than one text is listed under each. %s of them are here in the wording of the original printing, read from scans of the Victorian volumes; the rest open at the Christian Classics Ethereal Library (ccel.org), whose edition modernizes some wording.</p>' % format(len(P), ','), 1)
s = fix(s)
open(D + '/sermons/index.html', 'w', encoding='utf-8').write(s)
for f in glob.glob(D + '/data/sermons/*.json'):
    d = json.load(open(f)); ch = 0
    for lst in d.values():
        for e in lst:
            if e['id'] in P and 'url' in e: del e['url']; ch += 1
    if ch: json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
print('pages', n, 'unresolved links', sorted(miss)[:5], len(miss), 'index local links', len(set(re.findall(r'href="(spurgeon-\d+[ab]?)\.html"', s))))
# sermons with no page and no CCEL link (not tied to a passage): drop them from the index
s = open(D + '/sermons/index.html', encoding='utf-8').read()
bad = set(re.findall(r'href="(spurgeon-\d+[ab]?)\.html"', s)) - P
s2 = re.sub(r'<li>(?:(?!</li>).)*?href="(%s)\.html"(?:(?!</li>).)*?</li>' % '|'.join(sorted(bad)), '', s) if bad else s
open(D + '/sermons/index.html', 'w', encoding='utf-8').write(s2)
print('dropped from index', len(bad), 'left', set(re.findall(r'href="(spurgeon-\d+[ab]?)\.html"', s2)) - P)
