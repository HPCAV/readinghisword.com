#!/usr/bin/env python3
"""Find the two text columns of each Gesenius scan (leaves FIRST..LAST) and their grey levels:
src/gesenius/cols.json {leaf: {"L": [x0,y0,x1,y1], "R": [...], "gm": gutter, "lv": {"L": [lo, hi], "R": [...]}}} in scan px.
The server (study/ges-img.php) cuts, levels and scales the columns from the archive.org scans. PREVIEW=1 also writes local WebPs.
Run: python3 -I scripts/gesenius_cols.py [first] [last]"""
import sys, json, os
sys.path.insert(0, '/home/claude/rhw/src/gesenius/tx/tools')
from layout import layout
from PIL import Image, ImageOps
from concurrent.futures import ProcessPoolExecutor
FIRST, LAST = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (20, 895)
OUTW = 720
def one(leaf):
    src = f'/home/claude/scans/n{leaf}.jpg'
    L = layout(src)
    gm = (L['g0'] + L['g1']) // 2
    if not (0.4 * L['W'] < gm < 0.6 * L['W']): gm = L['W'] // 2
    im = Image.open(src).convert('L')
    y0, y1 = max(0, L['y0'] - 10), min(L['H'], L['y1'] + 12)
    boxes = {'L': (max(0, L['x0'] - 12), y0, gm + 6, y1), 'R': (gm - 6, y0, min(L['W'], L['x1'] + 12), y1)}
    lv = {}
    for c, b in boxes.items():
        cr = im.crop(b)
        h = cr.histogram(); n = sum(h); acc = 0; lo = 0
        while acc + h[lo] <= n * 0.01: acc += h[lo]; lo += 1
        acc = 0; hi = 255
        while acc + h[hi] <= n * 0.01: acc += h[hi]; hi -= 1
        lv[c] = [lo, hi]
        if os.environ.get('PREVIEW'):
            cr = cr.point(lambda v: max(0, min(255, round((v - lo) * 255 / max(1, hi - lo)))))
            cr.resize((OUTW, round(cr.height * OUTW / cr.width)), Image.LANCZOS).save(f'/home/claude/gimg/n{leaf}{c}.webp', 'WEBP', quality=40, method=6)
    return leaf, {'L': boxes['L'], 'R': boxes['R'], 'gm': gm, 'lv': lv}
if __name__ == '__main__':
    os.makedirs('/home/claude/gimg', exist_ok=True)
    fn = '/home/claude/rhw/src/gesenius/cols.json'
    cols = json.load(open(fn)) if os.path.exists(fn) else {}
    with ProcessPoolExecutor() as ex:
        for leaf, d in ex.map(one, range(FIRST, LAST + 1)):
            cols[str(leaf)] = d
    json.dump(cols, open(fn, 'w'))
    print(len(cols))
