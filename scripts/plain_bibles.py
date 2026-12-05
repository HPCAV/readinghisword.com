"""Write the eight Bibles built into the chapter data (KJV, BSB, WEB, ASV, YLT, Darby, Geneva, DRC) as plain per-book
files, study/<dir>/<Book>.json ({chapter: {verse: text}}), so a reader can download one version on its own for
offline reading (Dick, Dec 5, 2026). Run from rhw/ after build.py has refreshed demo/data."""
import json, os
os.chdir('/home/claude/rhw/demo')
meta = json.load(open('data/meta.json'))
B = {'KJV': 'kjv', 'BSB': 'bsb', 'WEB': 'web', 'ASV': 'asv', 'YLT': 'ylt', 'Darby': 'darby', 'Geneva': 'geneva', 'DRC': 'drc'}
names = {t['id']: t['name'] for t in meta['translations']}
for tid, d in B.items():
    os.makedirs(d, exist_ok=True)
    for b in meta['books']:
        book = {}
        for c in range(1, b['chapters'] + 1):
            ch = json.load(open(f"data/{b['slug']}/{c}.json"))
            vv = {str(x['v']): x['texts'][tid] for x in ch['verses'] if (x.get('texts') or {}).get(tid)}
            if vv: book[str(c)] = vv
        if book: json.dump(book, open(f"{d}/{b['id']}.json", 'w'), ensure_ascii=False, separators=(',', ':'))
    open(f'{d}/README.txt', 'w').write(f"{names[tid]}, public domain. Extracted from the Study Tools chapter data (scripts/plain_bibles.py) "
                                      "so a reader can download this version on its own. One JSON per book: {chapter: {verse: text}}.\n")
    print(tid, d)
