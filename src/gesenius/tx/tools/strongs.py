# usage: python3 strongs.py <headword> [...]   -> candidate Strong's numbers
import sys, re, json, os, unicodedata
import xml.etree.ElementTree as ET
CACHE='/tmp/strongs_idx.json'
NS='{http://openscriptures.github.com/morphhb/namespace}'
def cons(s):
    s=unicodedata.normalize('NFD',s)
    s=''.join(c for c in s if 'א'<=c<='ת')
    return s.translate(str.maketrans('ךםןףץ','כמנפצ'))
def pts(s):  # pointed form without cantillation/maqaf/meteg; qamets-hatuf -> qamets
    s=unicodedata.normalize('NFC',s).replace('\u05c7','\u05b8')
    return ''.join(c for c in s if ('ְ'<=c<='ּ') or c in 'ׇׁׂ' or 'א'<=c<='ת')
def build():
    idx=[]
    root=ET.parse('/home/claude/rhw/src/hebrewlexicon/repo/HebrewStrong.xml').getroot()
    for e in root.iter(NS+'entry'):
        w=e.find(NS+'w'); n=int(e.get('id')[1:])
        if w is None or not w.text: continue
        m=e.find(NS+'meaning'); u=e.find(NS+'usage')
        gl=(''.join(m.itertext()) if m is not None else '')+' | '+(''.join(u.itertext()) if u is not None else '')
        idx.append(dict(n='H%04d'%n,lemma=w.text,lang=w.get('{http://www.w3.org/XML/1998/namespace}lang'),pos=w.get('pos'),gloss=re.sub(r'\s+',' ',gl)[:110]))
    json.dump(idx,open(CACHE,'w'),ensure_ascii=False)
    return idx
idx=json.load(open(CACHE)) if os.path.exists(CACHE) else build()
def find(h):
    c=cons(h); p=pts(h); out=[]
    for e in idx:
        if cons(e['lemma'])==c:
            out.append(('EXACT' if pts(e['lemma'])==p else 'cons',e))
    return out
if __name__=='__main__':
    for h in sys.argv[1:]:
        print('==',h,cons(h))
        for k,e in find(h): print(' ',k,e['n'],e['lemma'],e['lang'],e['pos'],e['gloss'])
