#!/usr/bin/env python3
"""apply.py <l> [--write]: apply the readers' decisions; only letter case may change."""
import json,re,sys,glob,importlib.util
L=sys.argv[1]; W='--write' in sys.argv; K=f'/home/claude/agents/bible-{L}/out/{L}/'; O=f'/home/claude/agents/caps/{L}'
src=open('/home/claude/agents/caps/prep.py').read(); ns={}
i=src.index("P={'uz'"); j=src.index('def kind'); exec("import re\nL=%r\n"%L+src[i:j],ns); RX=ns['RX']
D={k:v for k,v in json.load(open(O+'/auto.json')).items()}; bad=[]; seen=set()
for f in sorted(glob.glob(O+'/out/a*.txt'))+sorted(glob.glob(O+'/out/p*.txt')):
    for x in open(f):
        x=x.strip()
        if not x: continue
        m=re.fullmatch(r'(\w+ \d+:\d+)\s*\|\s*([\d, ]*)',x)
        if not m: bad.append((f[-6:],x)); continue
        ns_=[int(q) for q in re.findall(r'\d+',m[2])]
        if ns_: D[m[1]]=ns_
        else: D.pop(m[1],None)
B={}; n=v=0
for r,ys in D.items():
    b,cv=r.split(); c,vv=cv.split(':')
    if b not in B: B[b]=json.load(open(K+b+'.json'))
    t=B[b].get(c,{}).get(vv)
    if t is None: bad.append(('noverse',r)); continue
    k=[0]; tot=len(RX.findall(t))
    if max(ys)>tot: bad.append(('range',r,ys,tot)); continue
    def cap(m):
        k[0]+=1; return m[0][0].upper()+m[0][1:] if k[0] in ys else m[0]
    u=RX.sub(cap,t); assert u.lower()==t.lower() and len(u)==len(t); B[b][c][vv]=u; n+=sum(a!=q for a,q in zip(t,u)); v+=1
print(L,'verses',v,'capitals',n,'bad',len(bad),bad[:10])
if W:
    for b,d in B.items(): json.dump(d,open(K+b+'.json','w'),ensure_ascii=False,indent=1)
