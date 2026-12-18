# usage: python3 finish.py LEAF [fixes.json]
# fixes.json: {"<word no.>": "corrected word", ...} numbering as on the proof sheets
# Applies fixes to the Gemini draft, fills Strong's, writes tx/drafts/NNN.txt, runs build_json. Prints the Strong's picks that need a look.
import sys, json, re, unicodedata as u, subprocess, os
sys.path.insert(0, '/home/claude/repo/src/gesenius/tx/tools')
from strongs import find
leaf = int(sys.argv[1]); fixes = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
TX = '/home/claude/repo/src/gesenius/tx'
src = u.normalize('NFC', open(os.environ.get('DRAFT', f'/tmp/gb/src/gesenius/gemini/out/{leaf}.txt'), encoding='utf-8').read())
lines = [l for l in src.splitlines() if not l.startswith('===') and not l.startswith('```')]
HEB = re.compile(r'[֐-׿]+(?:־[֐-׿]+)*')
cons = lambda s: re.sub(r'[^א-ת]', '', u.normalize('NFD', s))
keep = lambda w: len(cons(w)) >= 1 and not re.fullmatch(r'[א-ת]׳?', w)
# number the Hebrew words in body lines exactly as sheet.py does, and apply fixes
n = 0; out = []
for l in lines:
    if l.startswith('@@'): out.append(l); continue
    def rep(m):
        global n
        w = m.group()
        if not keep(w): return w
        n += 1
        return fixes.get(str(n), w)
    out.append(HEB.sub(rep, l))
# previous leaf's last entry, for a 'cont' block
# (if that leaf is not proofread yet, look the continued head up instead; fix the 'cont' line when it is)
pp = f'{TX}/leaf-{leaf-1:03d}.json'
if os.path.exists(pp): prev = json.load(open(pp))['entries'][-1]
else:
    ch = next((re.sub(r'^[IVX]+\.\s*', '', l[2:].split('|')[3].strip()) for l in out if l.startswith('@@ cont')), '?')
    ce = [e for k, e in (find(ch) if ch != '?' else []) if k == 'EXACT']
    prev = {'head': ch, 'strongs': [ce[0]['n']] if len(ce) == 1 else [], 'match': 'exact' if len(ce) == 1 else 'none'}
    print(f'note: leaf-{leaf-1:03d}.json missing; cont head {ch} -> {prev["strongs"] or "no single exact match"}')
last = int(prev['strongs'][-1][1:5]) if prev['strongs'] else 0
res = []; notes = []
for l in out:
    if not l.startswith('@@'): res.append(l); continue
    kind, _, _, head = [x.strip() for x in l[2:].split('|')]
    head = re.sub(r'^[IVX]+\.\s*', '', head)
    if kind == 'cont':
        res.append(f"@@ cont | {','.join(prev['strongs']) or '-'} | {prev['match']} | {prev['head']}"); continue
    # headword: the bold word in the next html line if the field is '?'
    c = find(head) if head != '?' else []
    ex = [e for k, e in c if k == 'EXACT']; co = [e for k, e in c if k != 'EXACT']
    near = lambda L: min(L, key=lambda e: abs(int(e['n'][1:5]) - last - 1))
    if len(ex) == 1: pick, m = ex[0], 'exact'
    elif ex: pick, m = near(ex), 'exact'; notes.append(f"{head}: several exact {[e['n'] for e in ex]} -> {pick['n']}")
    elif co: pick, m = near(co), 'probable'; notes.append(f"{head}: consonants only {[e['n']+' '+e['lemma'] for e in co][:4]} -> {pick['n']}")
    else: pick, m = None, 'none'; notes.append(f"{head}: no match")
    if pick:
        k = int(pick['n'][1:5])
        if abs(k - last) > 40 and last: notes.append(f"   ^ far from previous H{last:04d}")
        last = max(last, k)
    res.append(f"@@ new | {pick['n'] if pick else '-'} | {m} | {head}")
os.makedirs(f'{TX}/drafts', exist_ok=True)
open(f'{TX}/drafts/{leaf:03d}.txt', 'w', encoding='utf-8').write('\n'.join(res) + '\n')
print(subprocess.run(['python3', f'{TX}/tools/build_json.py', str(leaf)], capture_output=True, text=True).stdout.strip() or 'BUILD FAILED')
for x in notes: print(' ', x)
