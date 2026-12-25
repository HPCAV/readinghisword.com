import sys,glob,re,os,collections,json;from align import *;from multiprocessing import Pool
def job(k):
    l,i=k
    t='\n'.join(open(x).read() for x in sorted(glob.glob(H+f'{l}srm/out/{i}.p*.txt'),key=lambda f:int(re.search(r'\.p(\d+)\.txt',f)[1])))
    T=[re.sub(r'(?m)^\| ','',b) for b in re.split(r'\n\s*\n',t.strip()) if not b.startswith('# ')]
    E,pk=english(l,i)
    if not E:return l,i,None,'noen'
    try:R,w,r=align(T,E)
    except KeyError:return l,i,None,'band'
    return l,i,[(a,b,E[c:d]) for a,b,c,d in R],[x for x in w if x[0]>.6][:6]
if __name__=='__main__':
    K=[(l,i) for l in 'hi te ta ko'.split() for i in sorted({os.path.basename(f).split('.p')[0] for f in glob.glob(H+f'{l}srm/out/*.p*.txt')})]
    O={l:{} for l in 'hi te ta ko'.split()};C=collections.Counter();bad=[]
    with Pool(2) as p:
        for l,i,R,w in p.imap_unordered(job,K,8):
            if R is None or len(w)>2:C[l,'off']+=1;bad.append((l,i,w if R is None else len(w)));continue
            O[l][i]=R;C[l,'flag' if w else 'ok']+=1
    json.dump(O,open('rows.json','w'),ensure_ascii=False);print(dict(C));print(bad)
