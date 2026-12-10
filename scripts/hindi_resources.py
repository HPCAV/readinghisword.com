"""Hindi study resources for the Study Tools (Dick, Dec 9, 2026: Hindi is a priority, for a new seminary in New Delhi).
Converts three open-licensed Hindi resources by Bridge Connectivity Solutions (Door43, CC BY-SA 4.0) into
the Study Tools' data/hi/ folder:
  translationNotes  (hi_tn)  -> data/hi/tn/<book slug>/<chapter>.json  verse notes, book and chapter introductions
  translationQuestions (hi_tq) -> the same files, key "q"           study questions with answers
  translationWords  (hi_tw)  -> data/hi/tw/<id>.json + data/hi/tw/strongs.json   a Hindi dictionary of key terms
  data/hi/index.json lists the chapters that have notes or questions.
Usage: python3 scripts/hindi_resources.py <folder with the cloned hi_tn, hi_tq, hi_tw repos> <study dir>
Generated files go to the server through cPanel and are not committed. Public domain (CC0) for this script.
"""
import csv, glob, html, json, os, re, sys
SRC, STUDY = sys.argv[1], sys.argv[2]
B = 'translationCore-Create-BCS_'
meta = json.load(open(f'{STUDY}/data/meta.json', encoding='utf-8'))
SLUG = {b['id']: b['slug'] for b in meta['books']}
def site_id(usfm): return usfm[0] + usfm[1:].lower()
csv.field_size_limit(10**8)

def ref_code(path):   # rc://hi/tn/help/1jn/01/07 -> "1Jn.1.7"
    m = re.search(r'tn/help/([0-9a-z]{3})/(\d+)/(\d+)', path)
    if not m: return None
    bid = site_id(m.group(1).upper())
    return f'{bid}.{int(m.group(2))}.{int(m.group(3))}' if bid in SLUG else None

def inline(t):
    t = html.escape(t, quote=False)
    def link(m):
        label, url = m.group(1), m.group(2)
        r = ref_code(url)
        if r:
            b, c, v = r.split('.')
            return f'<a class="ref" data-r="{r}" href="#/{SLUG[b]}/{c}/{v}">{label}</a>'
        tw = re.search(r'(?:tw/dict/bible/|\.\./)(kt|names|other)/([a-z0-9_-]+)', url)
        if tw: return f'<a class="hw" data-hw="{tw.group(2)}" href="#">{label}</a>'
        return label
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, t)
    t = re.sub(r'\[\[rc://[^\]]+\]\]', '', t)
    t = re.sub(r'(\*\*|__)(.+?)\1', r'<b>\2</b>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', t)
    return t.strip()

def md(text, h=4):
    """Small Markdown to HTML: headings, bullet and numbered lists, paragraphs, bold, links."""
    out, lst = [], None
    for line in text.replace('\\n', '\n').replace('<br>', '\n').split('\n'):
        s = line.rstrip()
        if not s.strip():
            if lst: out.append(f'</{lst}>'); lst = None
            continue
        m = re.match(r'^(#{1,6})\s*(.*?)\s*#*\s*$', s)
        if m:
            if lst: out.append(f'</{lst}>'); lst = None
            lvl = min(6, h + len(m.group(1)) - 1)
            out.append(f'<h{lvl}>{inline(m.group(2))}</h{lvl}>'); continue
        m = re.match(r'^\s*(?:[*-]|(\d+)\.)\s+(.*)$', s)
        if m:
            kind = 'ol' if m.group(1) else 'ul'
            if lst != kind:
                if lst: out.append(f'</{lst}>')
                out.append(f'<{kind}>'); lst = kind
            out.append(f'<li>{inline(m.group(2))}</li>'); continue
        if lst: out.append(f'</{lst}>'); lst = None
        out.append(f'<p>{inline(s)}</p>')
    if lst: out.append(f'</{lst}>')
    return ''.join(out)

def tidy_note(t):   # drop the "(See: [[rc://…/ta/…]])" pointers to the translators' manual
    t = re.sub(r'\(\s*(?:देखें|देखे|See)\s*:?\s*(?:\[\[rc://[^\]]+\]\][,\s]*)+\)', '', t)
    return re.sub(r'\[\[rc://[^\]]+\]\]', '', t).strip()

chapters = {}   # (id, c) -> {...}
def ch(bid, c): return chapters.setdefault((bid, c), {'n': [], 'q': []})

for f in sorted(glob.glob(f'{SRC}/{B}hi_tn/tn_*.tsv')):
    bid = site_id(os.path.basename(f)[3:6])
    if bid not in SLUG: continue
    for row in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        ref, note = row.get('Reference', ''), tidy_note(row.get('Note') or '')
        if not note: continue
        c, _, v = ref.partition(':')
        if c == 'front':
            ch(bid, 1)['bi'] = md(note, 4); continue
        if not c.isdigit(): continue
        c = int(c)
        if v == 'intro': ch(bid, c)['ci'] = md(note, 4); continue
        m = re.match(r'(\d+)', v)
        if not m: continue
        q = (row.get('Quote') or '').strip()
        ch(bid, c)['n'].append([int(m.group(1)), html.escape(q.replace('&', '…')), md(note, 5)])

for f in sorted(glob.glob(f'{SRC}/{B}hi_tq/tq_*.tsv')):
    bid = site_id(os.path.basename(f)[3:6])
    if bid not in SLUG: continue
    for row in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        c, _, v = (row.get('Reference') or '').partition(':')
        m = re.match(r'(\d+)', v)
        if not c.isdigit() or not m or not row.get('Question'): continue
        ch(bid, int(c))['q'].append([int(m.group(1)), inline(row['Question']), inline(row.get('Response') or '')])

index = {}
for (bid, c), d in sorted(chapters.items()):
    slug = SLUG[bid]
    os.makedirs(f'{STUDY}/data/hi/tn/{slug}', exist_ok=True)
    d['n'].sort(key=lambda x: x[0]); d['q'].sort(key=lambda x: x[0])
    json.dump(d, open(f'{STUDY}/data/hi/tn/{slug}/{c}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    e = index.setdefault(slug, {'n': [], 'q': []})
    if d['n'] or d.get('ci') or d.get('bi'): e['n'].append(c)
    if d['q']: e['q'].append(c)
json.dump(index, open(f'{STUDY}/data/hi/index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# translationWords: keep the facts, the cross-references and the Bible references; leave out the translators' advice
os.makedirs(f'{STUDY}/data/hi/tw', exist_ok=True)
strongs, titles = {}, {}
for f in sorted(glob.glob(f'{SRC}/{B}hi_tw/bible/*/*.md')):
    wid = os.path.basename(f)[:-3]
    txt = open(f, encoding='utf-8').read()
    nums = re.findall(r'\b([GH])0*(\d{1,5})\b', (re.search(r'(?:Strong|स्ट्रोंग)[^\n]*(?:\n[^\n#]*)*', txt) or [''])[0] if re.search(r'(?:Strong|स्ट्रोंग)', txt) else '')
    keys = []
    for L, n in nums:
        if len(n) == 5: n = n[1:] if (L == 'H' and n[0] == '0') else n[:4]   # G00260 -> G26 (an extra final digit); H01893 -> H1893
        keys.append(f'{L}{int(n)}')
    parts = re.split(r'\n(?=##\s)', txt)
    title = re.sub(r'^#\s*', '', parts[0].strip().split('\n')[0]).strip()
    keep = []
    for p in parts[1:]:
        head = p.split('\n')[0]
        if re.search(r'अनुवाद के सुझाव|Translation Suggestions|शब्द तथ्य|Word Data|बाइबल की कहानियों|कहानियों से उदाहरण|Examples from the Bible Stories', head): continue
        keep.append(re.sub(r'\(अनुवाद के सुझाव[^)]*\)', '', p))
    body = '\n'.join([parts[0].split('\n', 1)[1] if '\n' in parts[0] else ''] + keep)
    titles[wid] = title
    json.dump({'t': title, 'h': md(body, 5)}, open(f'{STUDY}/data/hi/tw/{wid}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for k in dict.fromkeys(keys): strongs.setdefault(k, []).append(wid)

# Order each Strong's number's articles by how often the translators linked that word to each article (hi_twl,
# matched to the interlinear's words verse by verse), so "G2316" opens with परमेश्‍वर, not "kingdom of God".
import unicodedata
def norm(w): return unicodedata.normalize('NFC', re.sub(r'[^\w\u0590-\u05FF]', '', w)).lower()
count = {}
for f in sorted(glob.glob(f'{SRC}/{B}hi_twl/twl_*.tsv')):
    bid = site_id(os.path.basename(f)[4:7])
    if bid not in SLUG: continue
    cache = {}
    for row in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        c, _, v = (row.get('Reference') or '').partition(':')
        m = re.search(r'/(kt|names|other)/([a-z0-9_-]+)', row.get('TWLink') or '')
        if not c.isdigit() or not v.isdigit() or not m: continue
        if c not in cache:
            try: cache[c] = {x['v']: x.get('words') or [] for x in json.load(open(f'{STUDY}/data/{SLUG[bid]}/{c}.json', encoding='utf-8'))['verses']}
            except Exception: cache[c] = {}
        want = {norm(w) for w in (row.get('OrigWords') or '').split()}
        for w in cache[c].get(int(v), []):
            if w.get('s') and norm(w.get('g', '')) in want:
                k = re.match(r'([GH])0*(\d+)', w['s'])
                if k: count[(f'{k.group(1)}{int(k.group(2))}', m.group(2))] = count.get((f'{k.group(1)}{int(k.group(2))}', m.group(2)), 0) + 1
strongs = {k: sorted(v, key=lambda wid: -count.get((k, wid), 0)) for k, v in strongs.items()}
json.dump({'s': strongs, 't': titles}, open(f'{STUDY}/data/hi/tw/strongs.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(chapters), 'chapters;', sum(len(d['n']) for d in chapters.values()), 'notes;', sum(len(d['q']) for d in chapters.values()), 'questions;', len(titles), 'dictionary articles;', len(strongs), "Strong's numbers")
