"""Check translated outlines. Usage: python3 check.py <lang> [key ...]  (no keys = all done files)"""
import json, re, sys, glob, os
from html.parser import HTMLParser
LANG = sys.argv[1]; O = '/home/claude/otr'
keys = sys.argv[2:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob(f'{O}/done/{LANG}/*.json'))]
VOID = {'br', 'img', 'hr', 'wbr'}
class Bal(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.ok = True
    def handle_starttag(s, t, a):
        if t not in VOID: s.st.append(t)
    def handle_endtag(s, t):
        if t in VOID: return
        if not s.st or s.st[-1] != t: s.ok = False
        else: s.st.pop()
def nums(t): return sorted(re.findall(r'\d+', re.sub(r'<[^>]+>', '', t)))
def heb(t): return sorted(re.findall(r'[֐-׿Ͱ-Ͽἀ-῿]+', t))
bad = 0
for k in keys:
    w = json.load(open(f'{O}/work/{LANG}/{k}.json', encoding='utf-8'))
    try: tr = json.load(open(f'{O}/done/{LANG}/{k}.json', encoding='utf-8'))
    except Exception as e: print(k, 'JSON ERROR', e); bad += 1; continue
    errs = []
    if set(tr) != {str(s['i']) for s in w['segs']}: errs.append('segment numbers differ')
    for s in w['segs']:
        t = tr.get(str(s['i']))
        if t is None: continue
        b = Bal(); b.feed(t); b.close()
        if not b.ok or b.st: errs.append(f"{s['i']}: unbalanced tags")
        if heb(t) != heb(s['t']): errs.append(f"{s['i']}: Hebrew/Greek changed")
        en, x = nums(s['t']), nums(t)
        if en and not set(en) <= set(x) and not s.get('v'): errs.append(f"{s['i']}: numbers {en} -> {x}")
        if not re.sub(r'<[^>]+>|\s', '', t) and re.sub(r'<[^>]+>|\s', '', s['t']): errs.append(f"{s['i']}: empty")
    if errs: bad += 1; print(k, '; '.join(errs[:6]))
print(LANG, 'checked', len(keys), 'with problems', bad)
