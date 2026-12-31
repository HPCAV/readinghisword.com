import pickle,re,glob,os,difflib,collections,parse,builtins
import merge2lex as ML
exec(open('merge2.py').read().split("def nz(w):")[0].split('pages=')[0].split("lex=collections")[0].split("IA=")[0]) if 0 else None
src=open('merge2.py').read(); a=src.index('def nz(w)'); b=src.index('import builtins'); exec(src[a:b])
F=pickle.load(open('final.pkl','rb')); from heads2 import key
OA,D=pickle.load(open('doubt_v1.pkl','rb')); hand={key(OA[x]['l'][y]) for x,y in D}
o=builtins.open; parse.open=lambda f,*k:o(f.replace('o3b/','o6/'),*k)
byp=collections.defaultdict(list)
for A in F:
    for l in A['l']: byp[int(l['k']//10**6)].append(l)
G='[\u1200-\u135a]+'; good=lambda t:all(ML.lex[w]>0 for w in re.findall(G,t)); ch=[]; st=collections.Counter()
for f in sorted(glob.glob('o6/*.txt')):
    n=int(os.path.basename(f)[:3]); N=L2(parse.lines(n))
    for l in byp[n]:
        c=int((l['k']%10**6)//10**5); 
        if l['k'] in hand: st['hand']+=1; continue
        w=l['t'].split(); best=max(((difflib.SequenceMatcher(None,l['t'],' '.join(q['w']),autojunk=False).ratio(),i) for i,q in enumerate(N) if q['c']==c),default=(0,0))
        if best[0]<.62: st['nomatch']+=1; continue
        v=N[best[1]]['w']; B=[m for m in difflib.SequenceMatcher(None,w,v,autojunk=False).get_matching_blocks() if m.size]
        if not B: st['noblock']+=1; continue
        if c==0:
            m=B[-1]; x=w[m.a+m.size:]; y=v[m.b+m.size:]
        else:
            m=B[0]; x=w[:m.a]; y=v[:m.b]
        X=''.join(x);Y=''.join(y)
        if X==Y or not Y or len(y)>4 or len(x)>4: continue
        lx,ly=len(re.sub(r'[^\u1200-\u135a0-9]','',X)),len(re.sub(r'[^\u1200-\u135a0-9]','',Y))
        y=[re.sub(r'(?<=[\u1200-\u135a])ጉ?ጐ\.','ኍ.',z) for z in y]; y=[z for z in y if z not in ('.','-')]
        dx,dy=re.sub(r'[^0-9]','',X),re.sub(r'[^0-9]','',Y); sx=re.sub(r'[^\u1200-\u135a0-9]','',X); sy=re.sub(r'[^\u1200-\u135a0-9]','',Y)
        if dy!=dx and not (dx and dy.startswith(dx) and sy.startswith(sx) and len(dy)-len(dx)==1 and c==0): continue
        if not re.search('[\u1200-\u135a]{2}|\\d፥|[\u1200-\u135a]\\.',Y) : continue
        if (ly>lx and good(' '.join(y))) or (ly>=lx and good(' '.join(y)) and not good(' '.join(x))):
            new=(w[:len(w)-len(x)]+y) if c==0 else y+w[len(x):]
            if l is not None: ch.append((n,' '.join(x),' '.join(y))); l['t']=' '.join(new); st['fixed']+=1
        else: st['kept']+=1
print(st); 
import random; random.seed(2); print(random.sample(ch,min(60,len(ch))))
pickle.dump(F,open('final.pkl','wb'))
