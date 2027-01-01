exec(open('/home/claude/audit/st3.py').read().split("if __name__")[0])
import subprocess
H=lambda h:[''.join(map(str,r)).strip() for r in prep.segments(S(h if '<article' in h else '<article>'+h+'</article>','html.parser').article)]
ids={l[1]+l[2]:l[0] for s in lib['series'] for l in s['lessons']}
def enh(k): return json.load(open(B+'en/'+ids[k]+'.json'))['html']
N={}
for nm,k in(('gen44','2027-01-10Gen 44'),('gen45','2027-01-17Gen 45')):
  h=enh(k).replace('as the one’ to be','as the one to be').replace('(“Then Joseph','“Then Joseph').replace('Egypt!’”(Gen','Egypt!’” (Gen').replace('the problems that there will','the problem that there will')
  N[nm]=h;open(B+nm+'.html','w').write(h)
BD={'es':'rv1909','zh':'cuvs','pt':'alm','fr':'lsg','de':'lut1912','it':'riv','nl':'sv','pl':'polgdanska','uk':'ogi','vi':'vi1934','sw':'onen','ht':'bibla','hi':'irv','ar':'avd','ta':'tairv','te':'teirv','ko':'krv','am':'oab','ru':'syn','yo':'oycb','ug':'umk','tl':'asd','bn':'benirv','ha':'hausa','ln':'lingala','my':'judson','uz':'uzlv','kk':'kklv','ky':'kylv','tg':'tglv','tk':'tklv'}
def bib(d,b):
  p=f'{B}bib/{d}-{b}.json';os.makedirs(B+'bib',exist_ok=True)
  if not os.path.exists(p): subprocess.run(['curl','-s','--compressed','--retry','3','-o',p,f'https://readinghisword.com/study/{d}/{b}.json'])
  return json.load(open(p))
D=json.load(open('/home/claude/otr/live_diff.json'));n_=lambda s:re.sub(r'[^\w]','',s.lower())
TT=lambda h:re.sub(r'\s+',' ',S(h,'html.parser').get_text()).strip()
CORR=[]
for k,v in D.items():
  o=json.load(open(B+'OLDSEG.json')) if 0 else None
  for i,new in v['d'].items():
    a,b=TT(v['old'][i]),TT(new);x,y=[re.sub(r'\bweek(\(s\))?','time\\1',n_z) for n_z in (a,b)]
    if n_(re.sub(r'\d','',x))==n_(re.sub(r'\d','',y)): continue
    CORR.append((k,a,b))
print(len(CORR))
os.makedirs(B+'kit',exist_ok=True);os.makedirs(B+'out',exist_ok=True)
for l in BD:
  o=[f'# KIT {l}\n\n## A. BIBLE TEXT ({BD[l]}), the only source for quoted Scripture\n']
  for b,c,vs in(('Gen','44',None),('Gen','45',None),('Rom','8',['28']),('Rom','9',['17','18']),('Jas','1',['13','14','15','16','17']),('Act','2',['23'])):
    t=bib(BD[l],b)[c]
    o+= [f'{b} {c}:{v} {t[v]}' for v in (vs or sorted(t,key=lambda z:int(re.sub(r"\D","",z) or 0))) if v in t]
  o.append('\n## B. MODEL: how two recent lessons were translated (English => published translation)\n')
  for k in('lessons~2026-12-20-gen-42-43','lessons~2026-12-06-gen-41'):
    for i,a,b in (pairs(l,k) or [])[:None if '12-20' in k else 30]: o.append(f'{a}\n   => {b}')
  o.append('\n## C. TRANSLATE: gen44 then gen45 (number|HTML)\n')
  for nm in N:
    o.append('### '+nm);o+=[f'{i}|{x}' for i,x in enumerate(H(N[nm]))]
  o.append('\n## D. CHECK: English corrected after translation. number | OLD ENGLISH | CURRENT ENGLISH | PUBLISHED TRANSLATION (HTML)\n')
  fx=[]
  for j,(k,a,b) in enumerate(CORR):
    p=pairs(l,k);hh=H(open(f'{B}trl/{l}/{k}.html').read());tt=al(l,k)
    hit=[z for z in p if n_(z[1])==n_(b)]
    if not hit: print(l,'nohit',k,b[:50]);continue
    g=hh[tt.index(hit[0][2])];fx.append([j,k,hit[0][2],g])
    o.append(f'{j}|OLD: {a}\n  NOW: {b}\n  TRANSLATION: {g}')
  json.dump(fx,open(f'{B}kit/{l}.fix.json','w'),ensure_ascii=False)
  open(f'{B}kit/{l}.md','w').write('\n'.join(o))
