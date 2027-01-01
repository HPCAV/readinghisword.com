import json,re,sys
sys.argv,LL=['x','es'],sys.argv[1:]
sys.path.insert(0,'/home/claude/otr/tools');import prep
from bs4 import BeautifulSoup as S
import unicodedata
B='/home/claude/audit/'
H=lambda h:[''.join(map(str,r)).strip() for r in prep.segments(S('<article>'+h+'</article>','html.parser').article)]
dg=lambda s:''.join(str(unicodedata.digit(c)) if c.isdigit() and unicodedata.digit(c,None) is not None else c for c in s)
heb=lambda t:sorted(re.findall(r'[\u0590-\u05ff\u0370-\u03ff\u1f00-\u1fff]+',t))
tags=lambda t:sorted(re.findall(r'</?[a-z]+\d?',t)); tx=lambda t:S(t,'html.parser').get_text()
num=lambda t:sorted(re.findall(r'\d+',dg(tx(t))))
A={'gen44':'44','gen45':'45'}
for l in LL:
  o=json.load(open(f'{B}out/{l}.json'));e=[]
  for nm in A:
    en=H(open(B+nm+'.html').read());t=o[nm]
    if set(t)!={str(i) for i in range(len(en))}: e.append(f'{nm}: segments {len(t)} of {len(en)}')
    for i,x in enumerate(en):
      y=t.get(str(i),'')
      if not y.strip(): e.append(f'{nm} {i}: empty');continue
      if str(S(y,'html.parser')).count('<')!=y.count('<'): e.append(f'{nm} {i}: unbalanced')
      if sorted(z for z in tags(x) if 'br' not in z)!=sorted(z for z in tags(y) if 'br' not in z): e.append(f'{nm} {i}: tags {tags(x)} {tags(y)}')
      if heb(x)!=heb(y): e.append(f'{nm} {i}: Hebrew')
      if num(x)!=num(y): e.append(f'{nm} {i}: numbers {num(x)} {num(y)}')
      if len(tx(x).split())>4 and tx(x)==tx(y): e.append(f'{nm} {i}: English')
  kf={str(f[0]):f for f in json.load(open(f'{B}kit/{l}.fix.json'))}
  for j,y in o.get('fix',{}).items():
    if j not in kf: e.append('fix '+j+': no such number');continue
    if tags(kf[j][3])!=tags(y): e.append(f'fix {j}: tags changed')
  print(l,'OK' if not e else e,'fixes',len(o.get('fix',{})))
