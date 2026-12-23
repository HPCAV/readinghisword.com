#!/usr/bin/env python3
"""quotes.py <l> [--write]: carry the Bible's new capitals for God into its quotations in the outlines and Henry.
A word is changed only inside a run of N words identical (apart from case) to the Bible text, where every Bible
occurrence of that run agrees, and only words whose case the capitals pass changed."""
import json,re,sys,glob,os,collections
L=sys.argv[1]; W='--write' in sys.argv; N=5; D='/home/claude/rhw/demo/'
A=f'/home/claude/agents/caps/{L}_before/'; B=f'/home/claude/agents/bible-{L}/out/{L}/'
tok=re.compile(r"[^\W\d_]+(?:[ʻʼ’'‘\-][^\W\d_]+)*[ʻʼ]?")
idx=collections.defaultdict(set)
for f in sorted(glob.glob(B+'*.json')):
    n=os.path.basename(f)
    if n[0]=='_': continue
    new=json.load(open(f)); old=json.load(open(A+n))
    for c in new:
        for v,t in new[c].items():
            o=old[c].get(v,'')
            if not t or len(o)!=len(t) : 
                if t: print('len',n,c,v)
                continue
            m=[(x.start(),x.end()) for x in tok.finditer(t)]
            ch=[ (t[a:b] if (o[a:b]!=t[a:b]) else None) for a,b in m]; w=[t[a:b].lower() for a,b in m]
            for i in range(len(w)-N+1): idx[tuple(w[i:i+N])].add(tuple(ch[i:i+N]))
samples=[]; tot=0
def fix(s,where):
    global tot
    # blank out tags, keep offsets
    p=re.sub(r'<[^>]*>|&[a-z#0-9]+;',lambda m:' '*len(m.group()),s)
    m=[(x.start(),x.end()) for x in tok.finditer(p)]; w=[p[a:b].lower() for a,b in m]; ed={}
    for i in range(len(w)-N+1):
        g=idx.get(tuple(w[i:i+N]))
        if g and len(g)==1:
            for j,x in enumerate(next(iter(g))):
                if x and s[m[i+j][0]:m[i+j][1]]!=x: ed[i+j]=x
    for j,x in ed.items():
        a,b=m[j]
        if s[a:b].isupper() and len(x)>1: continue
        s=s[:a]+x+s[b:]; tot+=1; samples.append((where,p[max(0,a-50):b+30].strip(),x))
    return s
chg=[]
for f in sorted(glob.glob(D+f'data/outlines/{L}/*.html')):
    s=open(f,encoding='utf-8').read(); t=fix(s,os.path.basename(f)[8:18])
    if t!=s:
        assert t.lower()==s.lower(); chg.append(f[len(D):]); W and open(f,'w',encoding='utf-8').write(t)
no=len(chg); to=tot
def walk(x,wh):
    if isinstance(x,str): return fix(x,wh)
    if isinstance(x,list): return [walk(y,wh) for y in x]
    if isinstance(x,dict): return {k:walk(y,wh) for k,y in x.items()}
    return x
for f in sorted(glob.glob(D+f'data/mh/{L}/*/*.json')):
    s=open(f,encoding='utf-8').read(); d=json.loads(s); e=walk(d,'MH '+f.split('/')[-2]+f.split('/')[-1][:-5])
    if e!=d: chg.append(f[len(D):]); W and open(f,'w',encoding='utf-8').write(json.dumps(e,ensure_ascii=False,separators=(',',':')))
print(L,'outlines',no,'words',to,'| Henry files',len(chg)-no,'words',tot-to)
open(f'/home/claude/agents/caps/q/{L}.list','w').write('\n'.join(chg)+'\n')
import random; random.seed(4)
for x in random.sample(samples,min(12,len(samples))): print('  ',*x,sep=' | ')
