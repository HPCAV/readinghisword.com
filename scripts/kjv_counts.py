"""KJV translation counts per Strong's number ("AV translation" line), from the CrossWire KJV module's
Strong's tagging (dumped by kjv_raw_dump.py). Each <w lemma="strong:..."> phrase counts once for each
Strong's number it carries; the article G3588 and object marker H0853 are credited only when alone.
Leading English words supplied by Hebrew prefixes / Greek case and verb endings (the, of, in, I, shall...)
are trimmed when something remains. "partial":1 marks numbers whose KJV-tagged total is under
half their occurrences in our Hebrew/Greek data (the OT tagging often folds particles like kol, asher, al into a neighbor). Untagged text (italics) is ignored; an empty tag counts as "(untranslated)".
Usage: python3 -I kjv_counts.py KJVRAW.json OUTDIR"""
import sys, json, re, os, html
from collections import defaultdict, Counter
raw = json.load(open(sys.argv[1])); out = sys.argv[2]
os.makedirs(out, exist_ok=True)
LEAD = set('''the a an of in into to unto for with from by on upon at and but or that which who whom whose
i he she it we ye you they thou me him her us them thee my his its our your their thy
shall will should would shalt wilt hath have has had hast hadst is was be were are am art did do doth dost been being let may might must can could
o then so therefore because when if as against behold now according all no not there more also even yea before between toward
among above through after over under neither nor yet lest how what where why this these those every any some'''.split())
TRAIL = {'also', 'even', 'too', 'not'}
WRE = re.compile(r'<w\b([^>]*?)(/>|>(.*?)</w>)', re.S)
def norm(s):
    return 'H%04d' % int(s[1:]) if s[0] == 'H' else 'G%04d' % int(s[1:])
def text(inner):
    inner = re.sub(r'<note\b.*?</note>', '', inner, flags=re.S)
    inner = re.sub(r'<transChange\b.*?</transChange>', '', inner, flags=re.S)
    inner = re.sub(r'<divineName>(.*?)</divineName>', lambda m: m.group(1).upper(), inner)
    t = html.unescape(re.sub(r'<[^>]+>', '', inner))
    t = re.sub(r"(\w)['\u2019][sS]\b", r'\1', t).replace('\u2019', "'")
    t = re.sub(r"[^\w' -]", ' ', t)
    return ' '.join(t.split()).strip("'")
def trim(p, core):
    w = p.split()
    while len(w) > 1 and w[0].lower() in LEAD and w[0].lower() not in core: w.pop(0)
    while len(w) > 1 and w[-1].lower() in TRAIL and w[-1].lower() not in core: w.pop()
    if len(w) > 1 and ' '.join(w).lower() not in core:   # "Afterwards the spirit" -> "spirit" when spirit is a usual rendering
        last = w[-1].lower()
        if last in core or any(last.endswith(x) and last[:-len(x)] + r in core for x, r in (('ies', 'y'), ('es', ''), ('s', ''))):
            w = w[-1:]
    return ' '.join(w)
def tags():
  for ref, v in raw.items():
    v = re.sub(r'<note\b.*?</note>', '', v, flags=re.S)
    v = re.sub(r'<title\b.*?</title>', '', v, flags=re.S)
    for m in WRE.finditer(v):
        before = re.sub(r'<[^>]+>', '', v[:m.start()]).rstrip()
        yield m, (not before or before[-1] in '.?!')
# pass 1: one-word renderings of each number (never trimmed away)
single = defaultdict(Counter)
for m, ini in tags():
    nums = list(dict.fromkeys(norm(x) for x in re.findall(r'strong:([HG]\d+)', m.group(1))))
    t = text(m.group(3) or '')
    if len(nums) == 1 and t and ' ' not in t: single[nums[0]][t.lower()] += 1
core = {n: {w for w, k in c.items() if k >= max(2, 0.02 * sum(c.values()))} for n, c in single.items()}
cnt = defaultdict(Counter); cini = defaultdict(Counter)
for m, ini in tags():
    if 1:
        nums = [norm(x) for x in re.findall(r'strong:([HG]\d+)', m.group(1))]
        if not nums: continue
        nums = list(dict.fromkeys(nums))
        if len(nums) > 1: nums = [n for n in nums if n not in ('G3588', 'H0853')] or nums
        p = text(m.group(3) or '')
        for n in nums:
            q = trim(p, core.get(n, ())) if p else '(untranslated)'
            if ini and q == p and p[:1].isupper(): cini[n][q] += 1   # capital may be sentence-initial only
            else: cnt[n][q] += 1
for n, c in cini.items():   # sentence-initial: join the lower-case form if the word occurs lower-case elsewhere
    for q, k in c.items():
        lq = q[:1].lower() + q[1:]
        cnt[n][lq if cnt[n][lq] > cnt[n][q] else q] += k
def plural_base(w, have):
    for suf, rep in (('ies', 'y'), ('es', ''), ('s', '')):
        if w.endswith(suf) and w[:-len(suf)] + rep in have: return w[:-len(suf)] + rep
    return w
src = Counter()   # occurrences in the site's own Hebrew/Greek word data
for b in json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']:
    for c in range(1, b['chapters'] + 1):
        for v in json.load(open(f"/home/claude/rhw/demo/data/{b['slug']}/{c}.json"))['verses']:
            for w in v.get('words', []):
                if w.get('s'): src[w['s']] += 1
buckets = defaultdict(dict)
for n, c in cnt.items():
    merged = Counter()
    for p, k in c.items():
        if k: merged[plural_base(p, c)] += k
    for p in [p for p in merged if ' ' in p]:   # "own goodness" -> "goodness" when goodness is itself a rendering here
        last = plural_base(p.split()[-1], merged)
        if last in merged and ' ' not in last:
            merged[last] += merged.pop(p)
    for p in sorted(merged, key=merged.get):   # stray first-letter case variants (e.g. "Mercy" x1) join the main form
        alt = (p[:1].lower() if p[:1].isupper() else p[:1].upper()) + p[1:]
        if alt != p and merged.get(alt, 0) and merged[p] <= 2 and merged[p] <= 0.1 * merged[alt]:
            merged[alt] += merged.pop(p)
    rows = [[p, k] for p, k in merged.items()]
    rows.sort(key=lambda r: (-r[1], r[0].lower()))
    e = {'t': sum(r[1] for r in rows), 'av': rows}
    if src[n] >= 20 and e['t'] < 0.5 * src[n]: e['partial'] = 1   # KJV tagging covers under half the occurrences
    buckets[n[:3]][n] = e
for b, d in buckets.items():
    json.dump(dict(sorted(d.items())), open(f'{out}/{b}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(cnt), 'numbers,', len(buckets), 'buckets')
