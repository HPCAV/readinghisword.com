"""Download an eBible.org VPL text and write langpacks/bibles/<dir>/<bookId>.json ({chapter:{verse:text}}),
reporting chapters whose verse counts differ from the KJV (via the Statenvertaling files, which use KJV numbering)."""
import json, collections, subprocess, sys, os, zipfile, io
eid, out = sys.argv[1], sys.argv[2]
ids = [b['id'] for b in json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']]
z = f'/home/claude/dl/pd/{eid}_vpl.zip'
if not os.path.exists(z):
    subprocess.run(['curl', '-s', '-m', '180', '-o', z, f'https://ebible.org/Scriptures/{eid}_vpl.zip'], check=True)
zf = zipfile.ZipFile(z)
name = [n for n in zf.namelist() if n.endswith('_vpl.txt')][0]
data = collections.OrderedDict()
for line in io.TextIOWrapper(zf.open(name), encoding='utf-8-sig'):
    line = line.rstrip('\n')
    if not line.strip() or ' ' not in line: continue
    code, rest = line.split(' ', 1)
    cv, text = (rest.split(' ', 1) + [''])[:2]
    if ':' not in cv: continue
    c, v = cv.split(':')
    data.setdefault(code, {}).setdefault(c, {})[v] = text.strip()
codes = [c for c in data if c not in ('PRA','PRM','PSX','4ES','DNG','TOB','JDT','ESG','WIS','SIR','BAR','1MA','2MA','1ES','2ES','MAN','PS2','3MA','4MA','DAG','LJE','S3Y','SUS','BEL','PSS','ODA','EZA','5EZ','6EZ','LAO','JUB','ENO')]
CANON = 'GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SOL ISA JER LAM EZE DAN HOS JOE AMO OBA JON MIC NAH HAB ZEP HAG ZEC MAL MAT MAR LUK JOH ACT ROM 1CO 2CO GAL EPH PHI COL 1TH 2TH 1TI 2TI TIT PHM HEB JAM 1PE 2PE 1JO 2JO 3JO JUD REV'.split()  # eBible VPL codes
# Partial Bibles (a New Testament, NT + Psalms) are fine: map each book by its USFM code (Dec 5, 2026)
codes = [c for c in codes if c in CANON]
if len(codes) != 66: print(eid, 'partial:', len(codes), 'books')
os.makedirs(out, exist_ok=True)
diff = []; verses = 0
for code in codes:
    id = ids[CANON.index(code)]
    sv = json.load(open(f'/home/claude/rhw/demo/sv/{id}.json'))
    for c in set(sv) | set(data[code]):
        a, b = len(sv.get(c, {})), len(data[code].get(c, {}))
        if a != b: diff.append(f'{id}{c}:{a}/{b}')
    verses += sum(len(x) for x in data[code].values())
    json.dump(data[code], open(f'{out}/{id}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
psa = sum(1 for d in diff if d.startswith('Psa'))
print(f'{eid}: {verses} verses; {len(diff)} chapters differ from KJV ({psa} in Psalms) {diff[:8]}')
