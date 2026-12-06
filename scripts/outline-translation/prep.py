"""Split each English outline into numbered text segments (inline HTML kept), and attach the target-language
verse text for every Scripture reference made in a segment that quotes something.
Usage: python3 prep.py <lang>   -> /home/claude/otr/work/<lang>/<key>.json"""
import json, re, sys, os, glob
from bs4 import BeautifulSoup, NavigableString, Tag
LANG = sys.argv[1]
BIBLE = {'es': 'rv1909', 'zh': 'cuvs', 'pt': 'alm', 'pt-PT': 'alm', 'fr': 'lsg', 'de': 'lut1912', 'it': 'riv', 'nl': 'sv',
         'pl': 'ubg', 'uk': 'onpu', 'vi': 'vi1934', 'sw': 'onen', 'ht': 'hcv', 'hi': 'irv', 'ar': 'avd'}.get(LANG)
D = '/home/claude/rhw/demo'; O = '/home/claude/otr'
meta = json.load(open(D + '/data/meta.json'))
books = [(b.get('en') or b['name'], b['id']) for b in meta['books']]
alias = {}
for n, i in books:
    k = re.sub(r'[^a-z0-9]', '', n.lower()); alias[k] = i
alias.update({'psalm': 'Psa', 'songofsolomon': 'Sng', 'song': 'Sng'})
def book_id(tok):
    k = re.sub(r'[^a-z0-9]', '', tok.lower())
    if k in alias: return alias[k]
    hits = [i for kk, i in alias.items() if kk.startswith(k) and len(k) >= 3]
    return hits[0] if len(set(hits)) == 1 else None
cache = {}
def verse(bid, c, v):
    if not BIBLE: return None
    if bid not in cache:
        p = f'{D}/{BIBLE}/{bid}.json'; cache[bid] = json.load(open(p)) if os.path.exists(p) else {}
    return cache[bid].get(str(c), {}).get(str(v))
BLOCK = {'ol', 'ul', 'p', 'div', 'table', 'figure', 'blockquote', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}
REF = re.compile(r'(?:\b((?:[1-3]\s*)?[A-Z][a-z]+(?:\s+of\s+[A-Z][a-z]+)?)\.?\s+)?(\d+):(\d+)(?:\s*[–—-]\s*(?:(\d+):)?(\d+))?|\bvv?\.\s*(\d+)(?:\s*[–—-]\s*(\d+))?')
def segments(art):
    """yield lists of consecutive inline nodes inside block elements, in document order"""
    out = []
    def walk(el):
        run = []
        for ch in list(el.children):
            if isinstance(ch, Tag) and ch.name in BLOCK:
                if run: out.append(run); run = []
                walk(ch)
            else: run.append(ch)
        if run: out.append(run)
    walk(art)
    return [r for r in out if ''.join(str(x) for x in r).strip() and re.search(r'\w', BeautifulSoup(''.join(str(x) for x in r), 'html.parser').get_text())]
def main():
    L = json.load(open(O + '/search.json'))
    os.makedirs(f'{O}/work/{LANG}', exist_ok=True)
    tot = 0
    for l in L:
        key = l['u'].strip('/').replace('/', '~')
        s = open(f'{O}/en/{key}.html', encoding='utf-8').read()
        art = BeautifulSoup(re.search(r'<article class="card outline".*?</article>', s, re.S).group(0), 'html.parser').article
        m = re.match(r'((?:[1-3]\s*)?[A-Za-z][A-Za-z .]*?)\s*(\d+)?', l['p'] or ''); bid = book_id(m.group(1)) if m else None; ch = int(m.group(2)) if m and m.group(2) else 1
        segs = []
        for run in segments(art):
            h = ''.join(str(x) for x in run).strip(); t = BeautifulSoup(h, 'html.parser').get_text()
            vv = {}
            for mm in REF.finditer(t):
                if mm.group(3):
                    b2 = book_id(mm.group(1)) if mm.group(1) else bid
                    if mm.group(1) and not b2: continue
                    bid = b2 or bid; ch = int(mm.group(2)); v1 = int(mm.group(3))
                    c2 = int(mm.group(4)) if mm.group(4) else ch; v2 = int(mm.group(5)) if mm.group(5) else v1
                    if c2 != ch: v2 = v1
                else:
                    v1 = int(mm.group(6)); v2 = int(mm.group(7)) if mm.group(7) else v1
                if '“' in t or '"' in t or '‘' in t:
                    for v in range(v1, min(v2, v1 + 5) + 1):
                        x = verse(bid, ch, v) if bid else None
                        if x: vv[f'{bid} {ch}:{v}'] = x
            seg = {'i': len(segs), 't': h}
            if vv: seg['v'] = vv
            segs.append(seg)
        json.dump({'u': l['u'], 'p': l['p'], 'bible': BIBLE, 'segs': segs}, open(f'{O}/work/{LANG}/{key}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        tot += len(segs)
    print(LANG, BIBLE, 'lessons', len(L), 'segments', tot)
if __name__ == '__main__': main()
