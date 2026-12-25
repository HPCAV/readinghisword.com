import re,json,os,glob,math,collections,html
H='/home/claude/'
FOOT=re.compile(r"^(?:\[[^\]]*\] ?)?(?:Text: (?=[A-Z])|←|This site's own code|Psalm 119:105 \(KJV\)$)")
TAG=re.compile(r'\[/?(?:p|div|blockquote|sermon-\w+|delivered|pager)(?: [^\]]*)?\] ?')
def english(l,i):
    sid=i if '-' in i else 'spurgeon-'+i
    for p in(2,3):
        f=H+f'sermkit/sermons-{l}-pack{p}/source/en/{sid}.txt'
        if os.path.exists(f):
            P=[m[2].strip() for m in re.finditer(r'(?m)^¶(\d+) ?(.*(?:\n(?!¶).*)*)',open(f).read())]
            c=next((k for k,x in enumerate(P) if FOOT.match(x)),len(P));P=P[:c]
            if i=='1054':P=P[1:]
            return [TAG.sub('',x) for x in P if TAG.sub('',x).strip()],True
    f=H+f'srmgen/de/out/{i}.en.json'
    return (json.load(open(f)),False) if os.path.exists(f) else ([],False)
def dig(s):return set(re.findall(r'\d+',s))
def align(T,E):
    """T,E lists of strings -> rows [(t0,t1,e0,e1)] and the worst z"""
    lt=[max(1,len(x)) for x in T];le=[max(1,len(x)) for x in E];r=sum(lt)/sum(le)
    n,m=len(T),len(E);INF=1e18;D=[[INF]*(m+1) for _ in range(n+1)];B={};D[0][0]=0
    sh=lambda L:sum(1 for x in L if x>220)
    PT=[0];PE=[0]
    for x in lt:PT.append(PT[-1]+x)
    for x in le:PE.append(PE[-1]+x)
    GT=[dig(x) for x in T];GE=[dig(x) for x in E];NT=[re.match(r'([IVX]+|\d+)\.',x) for x in T];NE=[re.match(r'([IVX]+|\d+)\.',x) for x in E]
    W=.16*PT[-1]+900
    ST=[0];SE=[0]
    for x in lt:ST.append(ST[-1]+(x>220))
    for x in le:SE.append(SE[-1]+(x>220))
    for a in range(n+1):
        for b in range(m+1):
            if abs(PT[a]-r*PE[b])>W:continue
            d=D[a][b]
            if d>=INF:continue
            for x,y in [(1,1)]+[(1,k) for k in range(2,13)]+[(k,1) for k in range(2,9)]+[(2,2),(0,1),(1,0)]:
                if a+x>n or b+y>m:continue
                A=PT[a+x]-PT[a];Bq=PE[b+y]-PE[b]
                if x and y:
                    ex=r*Bq;z=(A-ex)/math.sqrt(3.5*(ex+A)/2+60);c=min(z*z,80)
                    if (x,y)!=(1,1):c+=2.2+.5*(x+y-2)+3*max(0,(ST[a+x]-ST[a])-1)+3*max(0,(SE[b+y]-SE[b])-1)
                    g=set().union(*GT[a:a+x]) if x>1 else GT[a];h=set().union(*GE[b:b+y]) if y>1 else GE[b]
                    if g or h:c+=(-1.5 if g==h else 1.2 if not g&h else 0)
                    ra=NT[a];rb=NE[b]
                    if ra and rb:c+=-6 if ra[1]==rb[1] else 8
                    elif bool(ra)!=bool(rb):c+=1.5
                else:c=14+min(A or Bq,600)/25
                if d+c<D[a+x][b+y]:D[a+x][b+y]=d+c;B[a+x,b+y]=(x,y)
    R=[];a,b=n,m
    while a or b:
        x,y=B[a,b];R.append((a-x,a,b-y,b));a-=x;b-=y
    R.reverse();w=[]
    for t0,t1,e0,e1 in R:
        A=sum(lt[t0:t1]);Bq=sum(le[e0:e1])
        if not A or not Bq:w.append((99 if max(A,Bq)>150 else 1,(t0,t1,e0,e1)));continue
        q=A/(r*Bq);w.append((abs(math.log(q)) if max(A,r*Bq)>160 else 0,(t0,t1,e0,e1)))
    return R,sorted(w,reverse=True),r
