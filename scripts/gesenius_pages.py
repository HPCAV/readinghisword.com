#!/usr/bin/env python3
"""Extract per-leaf OCR text from the Gesenius djvu.xml -> src/gesenius/pages.json (list, index = leaf-1)."""
import xml.etree.ElementTree as ET, json
SRC='/home/claude/rhw/src/gesenius/djvu.xml'
pages=[]
for ev,el in ET.iterparse(SRC, events=('end',)):
    if el.tag=='LINE':
        pass
    if el.tag=='OBJECT':
        lines=[]
        for ln in el.iter('LINE'):
            ws=[w.text or '' for w in ln.iter('WORD')]
            if ws: lines.append(' '.join(ws))
        pages.append('\n'.join(lines))
        el.clear()
json.dump(pages, open('/home/claude/rhw/src/gesenius/pages.json','w'), ensure_ascii=False)
print(len(pages))
