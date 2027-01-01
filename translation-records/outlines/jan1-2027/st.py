import json,re,sys,os,glob,collections
sys.argv=['x','es'];sys.path.insert(0,'/home/claude/otr/tools');import prep
from bs4 import BeautifulSoup as S
B='/home/claude/audit/';lib=json.load(open(B+'lib.json'))
slug=lambda s:re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',s.lower())).strip('-')
T=lambda r:re.sub(r'\s+',' ',S(''.join(map(str,r)),'html.parser').get_text()).strip()
seg=lambda h:[T(r) for r in prep.segments(S(h if '<article' in h else '<article>'+h+'</article>','html.parser').article)]
EN={}
for s in lib['series']:
  for l in s['lessons']: EN['lessons~'+slug(((l[1]+' ') if l[1] else '')+l[2])]=seg(json.load(open(B+'en/'+l[0]+'.json'))['html'])
json.dump(EN,open(B+'EN.json','w'),ensure_ascii=False)
heb=lambda t:re.findall(r'[\u0590-\u05ff]+',t)
enw=re.compile(r"[A-Za-z][a-z']+(?: [A-Za-z][a-z']+){5,}")
tot=collections.Counter()
for l in sorted(os.listdir(B+'trl')):
  bad=[];eng=0;hb=0;ex=[];same=0
  for k,e in EN.items():
    p=f'{B}trl/{l}/{k}.html'
    if not os.path.exists(p): continue
    t=seg(open(p).read())
    if len(t)!=len(e): bad.append((k,len(e),len(t)));continue
    for i,(a,b) in enumerate(zip(e,t)):
      if a==b and len(a.split())>4: same+=1;ex.append((k,i,a[:70]))
      if sorted(heb(a))!=sorted(heb(b)): hb+=1;(len(ex)<60) and ex.append((k,i,'HEB',a[:50],b[:50]))
  print(l,'structure',bad[:4],len(bad),'untranslated',same,'hebrew',hb,ex[:3])
