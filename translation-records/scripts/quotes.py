# usage: quotes.py <l>: where outlines/mh (fresh live copies in rhw/demo) quote the OLD wording of a changed verse. Writes bible-<l>/tools/quotes.tsv
import sys,json,re,os,glob,html
l=sys.argv[1];K=f'/home/claude/agents/bible-{l}/';D='/home/claude/rhw/demo/data/'
N=lambda s:re.sub(r'\W+',' ',html.unescape(re.sub(r'<[^>]+>','',s))).strip().lower()
fs=glob.glob(D+f'outlines/{l}/*.html')+glob.glob(D+f'mh/{l}/**/*.json',recursive=True)
T={f:N(open(f).read() if f.endswith('html') else json.dumps(json.load(open(f)),ensure_ascii=False)) for f in fs}
idx={}
W=5
for f,t in T.items():
    w=t.split()
    for i in range(len(w)-W+1): idx.setdefault(' '.join(w[i:i+W]),set()).add(f)
out=[];cv=0
for p in sorted(glob.glob(K+'before_listen/???.json')):
    b=p[-8:-5];o=json.load(open(p));n=json.load(open(K+f'out/{l}/{b}.json'))
    for c in o:
        for v in o[c]:
            if o[c][v]==n[c][v]:continue
            cv+=1;w=N(o[c][v]).split();nn=' '+N(n[c][v])+' '
            hit={}
            for i in range(len(w)-W+1):
                g=' '.join(w[i:i+W])
                if ' '+g+' ' in nn:continue
                for f in idx.get(g,()):hit[f]=hit.get(f,0)+1
            for f,k in hit.items():out.append((b,c,v,f.split('data/')[1],k))
open(K+'tools/quotes.tsv','w').write('\n'.join('\t'.join(map(str,x)) for x in out))
print('files',len(fs),'changed verses',cv,'hits',len(out),'verses',len({x[:3] for x in out}),'files hit',len({x[3] for x in out}))
