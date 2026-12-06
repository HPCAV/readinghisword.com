"""Dump raw OSIS of the CrossWire KJV module (Strong's-tagged) to JSON {"Gen.1.1": "<osis>"}.
Usage: /usr/bin/python3.12 -I kjv_raw_dump.py MODROOT OUT.json"""
import sys, json
sys.path.insert(0, '/usr/lib/python3/dist-packages')
import Sword
root, out = sys.argv[1], sys.argv[2]
OSIS = {'Gen':'Gen','Exo':'Exod','Lev':'Lev','Num':'Num','Deu':'Deut','Jos':'Josh','Jdg':'Judg','Rut':'Ruth','1Sa':'1Sam','2Sa':'2Sam','1Ki':'1Kgs','2Ki':'2Kgs','1Ch':'1Chr','2Ch':'2Chr','Ezr':'Ezra','Neh':'Neh','Est':'Esth','Job':'Job','Psa':'Ps','Pro':'Prov','Ecc':'Eccl','Sng':'Song','Isa':'Isa','Jer':'Jer','Lam':'Lam','Ezk':'Ezek','Dan':'Dan','Hos':'Hos','Jol':'Joel','Amo':'Amos','Oba':'Obad','Jon':'Jonah','Mic':'Mic','Nam':'Nah','Hab':'Hab','Zep':'Zeph','Hag':'Hag','Zec':'Zech','Mal':'Mal','Mat':'Matt','Mrk':'Mark','Luk':'Luke','Jhn':'John','Act':'Acts','Rom':'Rom','1Co':'1Cor','2Co':'2Cor','Gal':'Gal','Eph':'Eph','Php':'Phil','Col':'Col','1Th':'1Thess','2Th':'2Thess','1Ti':'1Tim','2Ti':'2Tim','Tit':'Titus','Phm':'Phlm','Heb':'Heb','Jas':'Jas','1Pe':'1Pet','2Pe':'2Pet','1Jn':'1John','2Jn':'2John','3Jn':'3John','Jud':'Jude','Rev':'Rev'}
meta = json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']
mgr = Sword.SWMgr(root if root.endswith('/') else root + '/'); mod = mgr.getModule('KJV')
res = {}
for b in meta:
    k = Sword.VerseKey(); k.setVersificationSystem('KJV')
    for c in range(1, b['chapters'] + 1):
        k.setText(f'{OSIS[b["id"]]} {c}:1')
        for v in range(1, k.getVerseMax() + 1):
            k.setText(f'{OSIS[b["id"]]} {c}:{v}'); mod.setKey(k)
            res[f'{b["id"]}.{c}.{v}'] = mod.getRawEntry()
json.dump(res, open(out, 'w'), ensure_ascii=False)
print(len(res))
