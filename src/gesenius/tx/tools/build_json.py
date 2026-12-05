# usage: python3 build_json.py <leaf>   drafts/NNN.txt -> rhw/src/gesenius/tx/leaf-NNN.json
# draft format: lines "@@ cont|new | H0001,H0002 or - | exact|probable|none | <head>" followed by html lines
import sys, json, re, unicodedata
leaf=int(sys.argv[1]); src=open(f'/home/claude/rhw/src/gesenius/tx/drafts/{leaf:03d}.txt',encoding='utf-8').read()
src=unicodedata.normalize('NFC',src)
entries=[]; cur=None
for line in src.splitlines():
    if line.startswith('@@'):
        kind,st,match,head=[x.strip() for x in line[2:].split('|')]
        assert kind in('cont','new') and match in('exact','probable','none'),line
        sl=[] if st in('-','') else [s.strip() for s in st.split(',')]
        assert all(re.fullmatch(r'H\d{4}[a-z]?',s) for s in sl),line
        if not sl: assert match=='none',line
        cur=dict(head=head,strongs=sl,match=match,cont=(kind=='cont'),html=''); entries.append(cur)
    elif line.strip():
        cur['html']+=('' if not cur['html'] else '\n')+line.strip()
for e in entries:
    h=e['html']
    for t in ('p','i','b','span','table','tr','td'):
        o=len(re.findall(r'<%s[ >]'%t,h)); c=h.count('</%s>'%t)
        assert o==c,(e['head'],t,o,c)
out=dict(leaf=leaf,page=leaf-19,entries=entries)
p=f'/home/claude/rhw/src/gesenius/tx/leaf-{leaf:03d}.json'
json.dump(out,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(p,len(entries),'entries',sum(len(e['html']) for e in entries),'chars')
