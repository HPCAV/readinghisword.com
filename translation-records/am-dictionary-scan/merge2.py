import re,json,glob,collections,difflib,pickle
import parse
from parse import lines
IA=[l.strip() for l in open('src/Amharic_Bible_Dictionary_djvu.txt') if l.strip()]
F=re.compile(r'[\u1200-\u135a]+')
lex=collections.Counter()
for f in glob.glob('/home/claude/openres/bibles/oab/*.json')+glob.glob('/home/claude/openres/bibles/amlv/*.json')+glob.glob('/home/claude/btt/u/am/**/*.*',recursive=True)+glob.glob('/home/claude/openres/bibles/../amlv/*.json'):
    try: lex.update(F.findall(open(f,encoding='utf-8').read()))
    except Exception: pass
print('lexicon',len(lex))
def nz(w):
    w=w.replace('፣','፤').replace('፡፡','።').replace('፡።','።').replace('።፡','።').replace('ቸ፡','ቸ')
    w=re.sub(r'[|#‹›\'"*_{}\[\]\\~^`]','',w)
    w=re.sub(r'(?<=[፥፤።፡,])[-–.:»]*[-–:]+$','',w); w=re.sub(r'^[-–:.፡፤፥]+(?=[\u1200-\u135a0-9«(])','',w)
    w=re.sub(r'(?<=[\u1200-\u135a])[-–]+$','',w); w=re.sub(r'፤+','፤',w); w=re.sub(r'፥+','፥',w); w=re.sub(r'።+','።',w)
    return w
def L2(ls):
    for l in ls: l['w']=[x for x in map(nz,l['w']) if x and re.search('[\u1200-\u135a0-9]|^[።፤፥=-]$',x)]
    return [l for l in ls if l['w']]
import builtins
pages=[L2(lines(n)) for n in range(10,277)]
o=builtins.open; parse.open=lambda f,*k:o(f.replace('o3b/','o5/'),*k)
third=[L2(lines(n)) for n in range(10,277)]
IA=[' '.join(x for x in map(nz,l.split()) if x) for l in IA]; IA=[l for l in IA if l]
allw=collections.Counter(w for L in pages for l in L for w in F.findall(' '.join(l['w']))); iaw=collections.Counter(w for l in IA for w in F.findall(l)); th=collections.Counter(w for L in third for l in L for w in F.findall(' '.join(l['w'])))
for w in set(allw)|set(iaw)|set(th):
    if (allw[w]>0)+(iaw[w]>0)+(th[w]>0)>=2 and allw[w]+iaw[w]+th[w]>=4: lex[w]+=1
def good(w):
    fs=F.findall(w)
    return bool(fs) and all(lex[f]>0 or (allw[f]>=2 and iaw[f]>=2) or min(allw[f],iaw[f])>=1 for f in fs)
BK='ዘፍ ዘጸ ዘሌ ዘኁ ዘዳ ኢያሱ መሳ ሩት 1ሳሙ 2ሳሙ 1ነገ 2ነገ 1ዜ.መ 2ዜ.መ ዕዝ ነህ አስ ኢዮብ መዝ ምሳ መክ መ.መ ኢሳ ኤር ሰቆ ሕዝ ዳን ሆሴዕ ኢዩ አሞጽ አብ ዮናስ ሚክ ናሆም ዕን ሶፎ ሐጌ ዘካ ሚል ማቴ ማር ሉቃ ዮሐ ሐ.ሥ ሮም 1ቆሮ 2ቆሮ ገላ ኤፌ ፊል ቆላ 1ተሰ 2ተሰ 1ጢሞ 2ጢሞ ቲቶ ፊልሞና ዕብ ያዕ 1ጴጥ 2ጴጥ 1ዮሐ 2ዮሐ 3ዮሐ ይሁዳ ራእ'.split()
idx=collections.defaultdict(set)
for i,l in enumerate(IA):
    for w in set(re.findall(r'\S{3,}',l)): idx[w].add(i)
REF=re.compile(r'^[(«]?\d+(?:፥\d+(?:[-:]\d+)*)?[)፤፥።,»]*$')
def score(w,cf=80):
    if REF.match(w): return 3
    b=re.sub(r'[()«»፤፥።፣:.\-]+$','',w).lstrip('(«')
    if b in BK: return 4
    if good(w): return 3+(re.search(r'[A-Za-z|\'"‹›_\[\]{}]',w) is None)*.5
    return (1 if not re.search(r'[A-Za-z|\'"‹›_\[\]{}#*]',w) else 0)
def cand(w,v):
    """for each token of w: the token(s) of v beside it; and tokens of v before each gap"""
    C=[None]*len(w); I=collections.defaultdict(list)
    for tag,a,b,x,y in difflib.SequenceMatcher(None,w,v,autojunk=False).get_opcodes():
        if tag=='equal':
            for i in range(a,b): C[i]=w[i]
        elif tag=='insert': I[a]+=v[x:y]
        elif tag=='delete':
            for i in range(a,b): C[i]=''
        elif b-a==y-x:
            for i in range(a,b): C[i]=v[x+i-a]
        else: C[a]=' '.join(v[x:y]); 
        if tag=='replace' and b-a!=y-x:
            C[a]=('G',b,' '.join(v[x:y]))
            for i in range(a+1,b): C[i]=('S',)
    return C,I
st=collections.Counter(); pos=0; out=[]
for L,T3 in zip(pages,third):
    P=[]
    for l in L:
        w=l['w']; c=collections.Counter()
        for x in set(w):
            if len(x)>2 and len(idx.get(x,()))<60:
                for i in idx[x]:
                    if abs(i-pos)<400 or not out: c[i]+=1
        m=None
        for i,k in c.most_common(4):
            r=difflib.SequenceMatcher(None,' '.join(w),IA[i],autojunk=False).ratio()
            if r>.6 and (m is None or r>m[0]): m=(r,i)
        vs=[]
        if m: pos=m[1]; vs.append(cand(w,IA[m[1]].split()))
        t=[q for q in T3 if q['c']==l['c'] and abs(q['y']*4/3-l['y'])<26]
        t=[(difflib.SequenceMatcher(None,' '.join(w),' '.join(q['w']),autojunk=False).ratio(),k,q) for k,q in enumerate(t)]
        if t and max(t)[0]>.5: vs.append(cand(w,max(t)[2]['w']))
        res=[]; i=0
        l['n']=len(vs)
        while i<=len(w):
            ins=[' '.join(v[1].get(i,[])) for v in vs]
            if len(ins)==2 and ins[0] and ins[0]==ins[1]: res.append((ins[0],'='))
            elif any(len(x)>2 and score(x.split()[0])>=3 for x in ins): res.append((max(ins,key=len),'+'))
            if i==len(w): break
            j=i+1
            for v in vs:
                if isinstance(v[0][i],tuple) and v[0][i][0]=='G': j=max(j,v[0][i][1])
            me=' '.join(w[i:j]); ops=[me]
            for v in vs:
                q=[]
                for k in range(i,j):
                    x=v[0][k]
                    if x is None: q.append(w[k])
                    elif isinstance(x,tuple):
                        if x[0]=='G': q.append(x[2])
                    elif x: q.append(x)
                ops.append(' '.join(q))
            cnt=collections.Counter(x.replace(' ','') for x in ops); top,n=cnt.most_common(1)[0]
            sc=lambda x:sum(map(score,x.split()))/max(1,len(x.split())) if x else 0
            if n>=2:
                b=max((x for x in ops if x.replace(' ','')==top),key=sc); alt=max(ops,key=sc)
                f='=' if n==len(ops) or sc(b)>=3 or sc(alt)<3 else '~'
                if f=='=' and sc(b)<3 and n<3: f='?'
            else:
                b=max(ops,key=sc); f='1' if sc(b)>=3 and sum(sc(x)>=3 for x in set(ops))==1 else ('~' if sc(b)>=3 else '?')
            if b: res.append((b,f,ops)); st[f]+=1
            i=j
        l['r']=res; P.append(l)
    out.append(P)
print(st); pickle.dump(out,open('merged.pkl','wb'))
