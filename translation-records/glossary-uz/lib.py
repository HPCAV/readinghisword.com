import json,re,os,glob
D=os.path.dirname(os.path.abspath(__file__))
BK=json.load(open(D+'/books.json')); B={b:json.load(open(f'{D}/uzlv/{b}.json')) for b in BK}
def vs(b,c,v): return re.sub('<[^>]+>','',str((B[b].get(str(c)) or {}).get(str(v)) or ''))
def last(b,c): return max((int(x) for x in B[b][str(c)] if x.isdigit()),default=0)
def parse(s):
    out=[];b=None
    for p in [x.strip() for x in s.split(';')]:
        m=re.fullmatch(r'(?:([1-3]?[A-Za-z]{2,3}) )?(\d+)(?::([\d,\- :]+))?(?:-(\d+))?',p)
        if m and m[3] is None and m[4] is None and False: pass
        m=re.fullmatch(r'(?:([1-3]?[A-Za-z]{2,3}) )?(.+)',p)
        if not m: raise ValueError(p)
        if m[1]: b=m[1]
        if b not in BK: raise ValueError('book '+p)
        r=m[2]; c=None
        for q in [x.strip() for x in r.split(',')]:
            m2=re.fullmatch(r'(\d+):(\d+)-(\d+):(\d+)',q)
            if m2: c1,v1,c2,v2=map(int,m2.groups()); c=c2
            elif (m2:=re.fullmatch(r'(\d+):(\d+)-(\d+)',q)): c1,v1,v2=map(int,m2.groups()); c2=c=c1
            elif (m2:=re.fullmatch(r'(\d+):(\d+)',q)): c1,v1=map(int,m2.groups()); c2=c=c1; v2=v1
            elif c and (m2:=re.fullmatch(r'(\d+)-(\d+)',q)): c1=c2=c; v1,v2=map(int,m2.groups())
            elif c and q.isdigit(): c1=c2=c; v1=v2=int(q)
            elif (m2:=re.fullmatch(r'(\d+)-(\d+)',q)): c1,c2=map(int,m2.groups()); v1=v2=0
            elif q.isdigit(): c1=c2=int(q); v1=v2=0
            else: raise ValueError('cannot read '+q)
            for cc,vv in ((c1,v1),(c2,v2)):
                if str(cc) not in B[b] or (vv and not vs(b,cc,vv)): raise ValueError(f'no such verse {b} {cc}:{vv}')
            if (c2,v2)<(c1,v1): raise ValueError('backwards '+q)
            out.append((b,c1,v1,c2,v2,q))
    return out
def text(r):
    b,c1,v1,c2,v2,_=r;o=[]
    for c in range(c1,c2+1):
        for v in range(v1 if c==c1 and v1 else 1,(v2 if c==c2 and v2 else last(b,c))+1): o.append(vs(b,c,v))
    return ' '.join(o)
HEAD={}
for l in open(D+'/heads.tsv'):
    n,s,h,e=l.rstrip('\n').split('\t'); HEAD[int(n)]=(s,h,e)
def load(f):
    out=[]
    for blk in re.split(r'(?m)^=== ',open(f,encoding='utf-8').read())[1:]:
        h,_,t=blk.partition('\n'); p=[x.strip() for x in h.split('|')]
        out.append({'id':int(p[0]),'h':p[1],'also':[x.strip() for x in (p[2] if len(p)>2 else '').split(',') if x.strip()],'t':t.strip()})
    return out
