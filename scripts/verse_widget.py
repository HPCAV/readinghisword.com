"""Writes build/verse-widget.json for the home page's "a verse in another language" card (Dick, Dec 9, 2026).
Reads the Study Tools' plain public-domain (and open-licence) Bible files and the Greek and Hebrew from the chapter
data, so every text is quoted exactly as those Bibles have it. Usage: python3 scripts/verse_widget.py <study dir>
Public domain (CC0)."""
import json, os, re, sys
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/rhw/demo'
REPO = os.path.join(os.path.dirname(__file__), '..')
REFS = [('Jhn', 11, 35, 'john'), ('1Th', 5, 16, '1-thessalonians'), ('Gen', 1, 1, 'genesis'), ('1Jn', 4, 19, '1-john')]
# one Bible per language: code, folder, label (CC BY-SA ones carry their licence)
BIBLES = [('tk', 'tklv', 'RHW Liberty Version'), ('tg', 'tglv', 'RHW Liberty Version'), ('ky', 'kylv', 'RHW Liberty Version'), ('kk', 'kklv', 'RHW Liberty Version'), ('uz', 'uzlv', 'RHW Liberty Version'), ('en', 'kjv', 'KJV'), ('es', 'rv1909', 'RVR 1909'), ('fr', 'lsg', 'Louis Segond 1910'), ('de', 'lut1912', 'Luther 1912'),
          ('zh', 'cuvs', '和合本'), ('zh-TW', 'cuvt', '和合本'), ('pt', 'alm', 'Almeida 1911'), ('it', 'riv', 'Riveduta 1927'), ('nl', 'sv', 'Statenvertaling'),
          ('pl', 'ubg', 'UBG'), ('uk', 'ogi', 'Огієнко'), ('vi', 'vi1934', 'Kinh Thánh 1934'), ('sw', 'onen', 'Neno, CC BY-SA 4.0'),
          ('ht', 'bsa', 'Bib Sen An'), ('hi', 'irv', 'IRV, CC BY-SA 4.0'),
          ('ta', 'tairv', 'IRV, CC BY-SA 4.0'), ('te', 'teirv', 'IRV, CC BY-SA 4.0'), ('ko', 'krv', '개역한글'), ('am', 'oab', 'ULB (የተሻሻለ), CC BY-SA 4.0'), ('yo', 'oycb', 'OYCB, CC BY-SA 4.0'), ('ar', 'avd', 'فاندايك'), ('tl', 'asd', 'ASD, CC BY-SA 4.0'), ('ru', 'syn', 'Синодальный перевод'), ('ug', 'umk', 'كالام، CC BY-SA 4.0'), ('bn', 'benirv', 'IRV, CC BY-SA 4.0'), ('ha', 'hausa', 'HCB, CC BY-SA 4.0'), ('ln', 'lingala', 'OLCB, CC BY-SA 4.0'), ('my', 'judson', 'Judson Bible, public domain')]
out = []
for code, d, label in BIBLES:
    for b, c, v, _ in REFS:
        try: t = json.load(open(f'{S}/{d}/{b}.json', encoding='utf-8'))[str(c)][str(v)]
        except Exception: continue
        t = re.sub(r'\s+', ' ', t).strip()
        if t.count('“') > t.count('”'): t = t.replace('“', '', 1)   # a quotation that opens in this verse and closes later
        if t.count('«') > t.count('»'): t = t.replace('«', '', 1).strip()
        t = re.sub(r'\s*\([^()]*\d[^()]*\)\s*$', '', t)            # the IRV's cross-references at the end of a verse
        t = re.sub(r'^(\w)(\w+)', lambda m: m.group(1) + m.group(2).lower() if m.group(0).isupper() and len(m.group(0)) > 1 else m.group(0), t)   # RV 1909's "EN el principio"
        t = re.sub(r'\s*[;:,·，；：]$', '', t)                              # a verse that runs on into the next (Lingala puts a space before ;)
        if code == 'uk': t = re.sub(r'(?<![A-Za-z])I(?![A-Za-z])', 'І', t)   # the file has a Latin I for the Cyrillic І
        out.append({'l': code, 'b': label, 'r': [b, c, v], 't': t})
def orig(slug, c, v, ed=None):
    ch = json.load(open(f'{S}/data/{slug}/{c}.json', encoding='utf-8'))
    w = [x for x in ch['verses'] if x['v'] == v][0]['words']
    return re.sub(r'[;:,·]$', '', ' '.join(x['g'] for x in w if not ed or ed in (x.get('ed') or [ed])))
out.append({'l': 'grc', 'b': 'SBLGNT', 'r': ['Jhn', 11, 35], 't': orig('john', 11, 35, 'SBL')})
out.append({'l': 'grc', 'b': 'SBLGNT', 'r': ['1Th', 5, 16], 't': orig('1-thessalonians', 5, 16, 'SBL')})
out.append({'l': 'he', 'b': 'WLC', 'r': ['Gen', 1, 1], 't': orig('genesis', 1, 1)})
# book names for each page language (from the Study Tools' language packs)
src = open(f'{REPO}/study/i18n.js', encoding='utf-8').read()
i0 = src.index('/*PACKS*/') + 9
packs, _ = json.JSONDecoder().raw_decode(src[i0:])
ids = sorted({x['r'][0] for x in out})
books = {'en': {'Jhn': 'John', '1Th': '1 Thessalonians', 'Gen': 'Genesis', '1Jn': '1 John'}}
es = src[src.index('var BOOKS = {'):][:3000]
books['es'] = {i: re.search(r'"?%s"?: "([^"]+)"' % re.escape(i), es).group(1) for i in ids}
for code, p in packs.items():
    books[code] = {i: p['books'][i] for i in ids}
json.dump({'verses': out, 'books': books}, open(f'{REPO}/build/verse-widget.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), 'verses,', len(books), 'page languages')
