"""Cross-check mcheyne.json against the ESV tract list (esv.org rp.one.year.tract.pdf -> pdftotext -layout).
Compares the set of chapters touched by each day. Usage: python3 -I mcheyne_crosscheck.py ESV.txt PLAN.json"""
import sys, json, re
AB = {'Gen':'Gen','Ex':'Exo','Lev':'Lev','Num':'Num','Deut':'Deu','Josh':'Jos','Judg':'Jdg','Ruth':'Rut','1 Sam':'1Sa','2 Sam':'2Sa','1 Kings':'1Ki','2 Kings':'2Ki','1 Chron':'1Ch','2 Chron':'2Ch','Ezra':'Ezr','Neh':'Neh','Est':'Est','Job':'Job','Ps':'Psa','Prov':'Pro','Eccl':'Ecc','Sng':'Sng','Song':'Sng','Isa':'Isa','Jer':'Jer','Lam':'Lam','Ezek':'Ezk','Dan':'Dan','Hos':'Hos','Joel':'Jol','Amos':'Amo','Obad':'Oba','Jonah':'Jon','Mic':'Mic','Nah':'Nam','Hab':'Hab','Zeph':'Zep','Hag':'Hag','Zech':'Zec','Mal':'Mal','Matt':'Mat','Mark':'Mrk','Luke':'Luk','John':'Jhn','Acts':'Act','Rom':'Rom','1 Cor':'1Co','2 Cor':'2Co','Gal':'Gal','Eph':'Eph','Phil':'Php','Col':'Col','1 Thes':'1Th','2 Thes':'2Th','1 Tim':'1Ti','2 Tim':'2Ti','Titus':'Tit','Phm':'Phm','Heb':'Heb','Jas':'Jas','1 Pet':'1Pe','2 Pet':'2Pe','1 Jn':'1Jn','2 Jn':'2Jn','3 Jn':'3Jn','Jude':'Jud','Rev':'Rev'}
txt = open(sys.argv[1], encoding='utf-8').read().replace('‐', '-').replace('‑', '-').replace('–', '-')
txt = re.sub(r'\s+', ' ', txt)
parts = re.split(r'\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2})\b', txt)
esv = {}
for i in range(1, len(parts), 2):
    esv[parts[i]] = parts[i + 1].strip().rstrip(',')
def chaps_esv(s):
    out = set(); book = None
    for ref in s.split(','):
        ref = ref.strip()
        m = re.match(r'((?:[123] )?[A-Za-z]+)\s+(.*)', ref)
        if m and m[1] in AB: book = AB[m[1]]; ref = m[2]
        m = re.fullmatch(r'(\d+)(?::\d+)?(?:-(\d+)(?::\d+)?)?', ref.strip())
        if not m: out.add(('?', ref)); continue
        a, b = int(m[1]), int(m[2] or m[1])
        if ':' in ref and '-' in ref and ':' not in ref.split('-')[1]: b = a
        for c in range(a, b + 1): out.add((book, c))
    return out
def chaps_plan(r):
    out = set()
    for x in r:
        for part in x.split(','):
            bid, rest = part.split('.', 1)
            m = re.fullmatch(r'(\d+)(?:-(\d+))?|(\d+)\.\d+-(?:(\d+)\.)?\d+', rest)
            a, b = (int(m[1]), int(m[2] or m[1])) if m[1] else (int(m[3]), int(m[4] or m[3]))
            for c in range(a, b + 1): out.add((bid, c))
    return out
plan = json.load(open(sys.argv[2]))
n = 0
for d in plan['days']:
    e = chaps_esv(esv.get(d['d'], ''))
    p = chaps_plan(d['r'])
    if e != p: n += 1; print(d['d'], 'plan', d['r'], '| esv', esv.get(d['d']))
print('days differing:', n, 'esv days parsed:', len(esv))
