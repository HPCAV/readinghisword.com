#!/usr/bin/env python3
"""For each Strong's number, choose the stretch of its Gesenius page scan to show while the letter is not yet transcribed:
src/gesenius/scanwin.json {"H1234": {"leaf": n, "segs": [["L"|"R", y0, y1], ...], "prev": bool}} (scan px).
Method: gesenius_align.py picked a page and an OCR text window for each number. The window's anchor line is located on the
page (djvu line boxes, lines.json); the entry is taken to start at the nearest headword line at or before the anchor
(headwords are indented and set large) and to run to the next headword. "prev" = no headword before the anchor on this
page, so the entry probably began on the previous page."""
import json, statistics
G = '/home/claude/rhw/src/gesenius'
align = json.load(open(G + '/align.json')); pages = json.load(open(G + '/pages.json'))
lines = json.load(open(G + '/lines.json')); cols = json.load(open(G + '/cols.json'))
MIN_H, MAX_H, PAD = 500, 1600, 24
page_cache = {}
def page_info(leaf):
    if leaf in page_cache: return page_cache[leaf]
    c = cols[str(leaf)]; g = c['gm']; top = c['L'][1]; bot = c['L'][3]
    items = []
    for i, b in enumerate(lines[leaf]['lines']):
        if b[2] - b[0] < 60 or b[1] < top + 70: continue      # specks and the running head
        col = 'L' if (b[0] + b[2]) / 2 < g else 'R'
        items.append({'i': i, 'col': col, 'x0': b[0], 'y0': b[1], 'y1': b[3], 'h': b[4]})
    for col in 'LR':
        xs = [it['x0'] for it in items if it['col'] == col]
        m = statistics.median(xs) if xs else 0
        for it in items:
            if it['col'] == col: it['head'] = it['x0'] - m >= 35 and it['h'] >= 55
    items.sort(key=lambda it: (it['col'], it['y0']))
    page_cache[leaf] = (c, items)
    return page_cache[leaf]
def window(leaf, anchor_idx, last_idx=None):
    c, items = page_info(leaf)
    top = c['L'][1]; bot = c['L'][3]
    if not items: return [['L', top, bot]], True
    pos = 0
    if anchor_idx is not None:
        cand = [k for k, it in enumerate(items) if it['i'] <= anchor_idx]
        pos = cand[-1] if cand else 0
        # anchor index is in djvu order; map to reading order by the anchor line itself when present
        same = [k for k, it in enumerate(items) if it['i'] == anchor_idx]
        if same: pos = same[0]
    heads = [k for k, it in enumerate(items) if it['head']]
    before = [k for k in heads if k <= pos]
    prev = not before
    s = before[-1] if before else 0
    after = [k for k in heads if k > s]
    e = after[0] if after else None
    # run at least to the end of the matched text window (the anchor may sit in the entry before)
    if last_idx is not None:
        lk = [k for k, it in enumerate(items) if it['i'] <= last_idx]
        if lk and e is not None and lk[-1] > e:
            nxt = [k for k in heads if k > lk[-1]]
            e = nxt[0] if nxt else None
    st = items[s]
    y_start = (st['y0'] - PAD) if not prev else top
    if e is None:
        end_col, y_end = 'R', bot
    else:
        end_col, y_end = items[e]['col'], items[e]['y0'] - 6
    segs = []
    if end_col == st['col']:
        segs.append([st['col'], y_start, y_end])
    else:
        first = [it['y0'] for it in items if it['col'] == end_col]
        segs.append([st['col'], y_start, bot]); segs.append([end_col, (min(first) - PAD) if first else top, y_end])
    # limit the total height; keep at least MIN_H in the first segment
    total = 0; out = []
    for col, y0, y1 in segs:
        y1 = max(y1, y0 + (MIN_H if not out else 0))
        h = min(y1 - y0, MAX_H - total)
        if h <= 80: break
        out.append([col, max(top, y0), min(bot, y0 + h)]); total += h
    return out, prev
out = {}
for s, a in align.items():
    leaf = a['leaf']
    if str(leaf) not in cols: continue
    pl = pages[leaf].split('\n'); anchor = last = None
    t = a.get('text')
    if t:
        tl = t.split('\n')
        for i in range(len(pl) - len(tl) + 1):
            if pl[i:i + len(tl)] == tl:
                anchor = min(i + 6, i + len(tl) - 1) if i > 0 else i
                last = i + len(tl) - 1 - 12 if len(tl) > 18 else i + len(tl) - 1
                break
    segs, prev = window(leaf, anchor, last)
    out[s] = {'leaf': leaf, 'segs': segs, 'prev': prev}
json.dump(out, open(G + '/scanwin.json', 'w'), separators=(',', ':'))
from collections import Counter
print(len(out), Counter(len(v['segs']) for v in out.values()), 'prev', sum(v['prev'] for v in out.values()))
