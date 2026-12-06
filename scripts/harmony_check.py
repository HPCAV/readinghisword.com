"""Check harmony.json against Robertson's own "Table for finding any passage" (same Gutenberg text):
every (gospel, chapter, first verse) -> section row must fall inside that section's refs for that gospel.
Usage: python3 -I harmony_check.py PG36264.txt harmony.json"""
import sys, json, re
txt = open(sys.argv[1], encoding='utf-8').read().replace('\r', '')
tab = txt[txt.index('TABLE FOR FINDING ANY PASSAGE IN THE HARMONY', txt.index('ANALYTICAL OUTLINE OF THE HARMONY\n')):]
G = {'MARK': 'Mrk', 'MATTHEW': 'Mat', 'LUKE': 'Luk', 'JOHN': 'Jhn'}
h = {s['n']: s for s in json.load(open(sys.argv[2]))['sections']}
def inside(ref, c, v):
    for r in ref.split(','):
        m = re.fullmatch(r'\w+\.(\d+)(?:-(\d+))?|\w+\.(\d+)\.(\d+)(?:-(?:(\d+)\.)?(\d+))?', r)
        if m[1]:
            if int(m[1]) <= c <= int(m[2] or m[1]): return True
        else:
            a = (int(m[3]), int(m[4])); b = (int(m[5] or m[3]), int(m[6] or m[4]))
            if a <= (c, v) <= b: return True
    return False
book = None; rows = bad = 0
for line in tab.split('\n'):
    if line.strip() in G: book = G[line.strip()]; continue
    if line.startswith('END OF') or 'GUTENBERG' in line: break
    for chunk in line.split('||'):
        m = re.fullmatch(r'\s*(\d+)\s*\|\s*(\d+)(?:-\d+)?[a-z]?\s*\|\s*(\d+[ab]?)\s*', chunk)
        if m and book:
            rows += 1; s = h.get(m[3])
            if not s or not inside(s['refs'].get(book, ''), int(m[1]), int(m[2])):
                bad += 1; print('mismatch', book, m[1], m[2], '-> sect', m[3], s and s['refs'].get(book))
print('table rows', rows, 'mismatches', bad)
