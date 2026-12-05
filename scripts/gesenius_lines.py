#!/usr/bin/env python3
"""Line boxes from the Gesenius djvu.xml, in the same line order as pages.json.
Writes src/gesenius/lines.json: list (index = leaf) of {"w": page width, "h": page height, "lines": [[x0,y0,x1,y1,first-word height], ...]}."""
import xml.etree.ElementTree as ET, json
SRC = '/home/claude/rhw/src/gesenius/djvu.xml'
out = []
for ev, el in ET.iterparse(SRC, events=('end',)):
    if el.tag == 'OBJECT':
        lines = []
        for ln in el.iter('LINE'):
            boxes = []
            for w in ln.iter('WORD'):
                c = [int(v) for v in w.get('coords').split(',')[:4]]
                boxes.append((c[0], c[3], c[2], c[1]))   # left, top, right, bottom
            if boxes:
                lines.append([min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes),
                              boxes[0][3] - boxes[0][1]])   # height of the first word (headwords are set large)
        out.append({'w': int(el.get('width')), 'h': int(el.get('height')), 'lines': lines})
        el.clear()
json.dump(out, open('/home/claude/rhw/src/gesenius/lines.json', 'w'), separators=(',', ':'))
print(len(out))
