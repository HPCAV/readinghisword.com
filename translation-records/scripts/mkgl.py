#!/usr/bin/env python3
"""mkgl.py <uz|kk|ky|tg|tk> [parts]: compact gloss kit agents/gl-<l>: first/ (morph + b001) for the style-setter, parts/pNN.txt grouped by lemma."""
import sys,os,csv,json,glob,re,shutil
L=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 14
A='/home/claude/agents/'; K=A+'gl-'+L; B='/home/claude/gx/bnk/gloss-bn/batches/'; D='/home/claude/rhw/demo/'
for d in('first','parts','out','tools','scratch'): os.makedirs(K+'/'+d,exist_ok=True)
rows=[]
for f in sorted(glob.glob(B+'b0*.tsv')): rows+=list(csv.DictReader(open(f),delimiter='\t',quoting=csv.QUOTE_NONE))
bib={}
def verse(ref):
    b,cv=ref.rsplit(' ',1); c,v=cv.split(':')
    if b not in bib:
        p=f'{D}{L}lv/{b}.json'; bib[b]=json.load(open(p)) if os.path.exists(p) else {}
    return bib[b].get(c,{}).get(v,'')
shutil.copy(B+'morph.tsv',K+'/first/morph.tsv')
with open(K+'/first/b001.txt','w') as o:
    for r in rows[:2000]: o.write(f"{r['i']} {r['strongs']} {r['original']} ({r['lemma']}) {r['sample_ref']}: {r['english_gloss']}\n")
G={}
for r in rows[2000:]: G.setdefault((r['strongs'],r['lemma']),[]).append(r)
TAG=json.load(open(A+'glx/tags.json'))
NOT=set('God Lord Yahweh He Him His You Your I Spirit Holy Christ And The My Me Himself Yourself Yah Most High Almighty O Adonai Father Son Who One'.split())
def isname(rs):
    k=0
    for r in rs:
        w=[x for x in re.findall(r"[A-Za-z’'-]+",re.sub(r'\[.*?\]|<.*?>','',r['english_gloss'])) if x[0].isupper() and x not in NOT]
        k+=bool(w)
    return k*2>len(rs)
def key(s): return (s[0][0],int(re.sub(r'\D','',s[0]) or 0),s[1])
keys=sorted(G,key=key); blocks=[]; SAME={}
for k in keys:
    rs=G[k]; nm=isname(rs); h=f"# {k[0]} {k[1]} {rs[0]['sample_ref']}"
    if nm: h+=' = '+verse(rs[0]['sample_ref'])
    t=[h]
    seen={}; nr=0
    for r in rs:
        e=re.sub(r'\s+',' ',r['english_gloss']).strip(); e=re.sub(r'[\s,;:.—–-]+$','',e) or e; tg=TAG.get(r['strongs']+'\t'+r['english_gloss'],''); y=re.search(r'\b[Yy]ou',e); mk=tg or (r['original'] if y else ''); q=(e,mk)
        if q in seen: SAME[r['i']]=seen[q]; continue
        seen[q]=r['i']; r=dict(r,english_gloss=e); nr+=1
        t.append(f"{r['i']} {r['english_gloss']}"+(f"  {{{mk}}}" if mk else ''))
    blocks.append((nr,'\n'.join(t)))
tot=sum(n for n,_ in blocks); P=[[] for _ in range(N)]; c=0
for n,t in blocks: P[min(N-1,c*N//tot)].append(t); c+=n
for i,p in enumerate(P): open(f'{K}/parts/p{i+1:02d}.txt','w').write('\n'.join(p)+'\n')
json.dump(SAME,open(K+'/same.json','w'))
print('same',len(SAME)); print(L,len(rows),len(keys),'names',sum(isname(G[k]) for k in keys),[ (sum(t.count('\n') for t in p), sum(map(len,p))//1000) for p in P])

X=A+'glx/'
for t in('v.py','w.py','f.py'): shutil.copy(X+'tools/'+t,K+'/tools/'+t)
if not os.path.exists(K+'/bible'): shutil.copytree(D+L+'lv',K+'/bible/'+L+'lv')
t=open(A+'outl-uz-b/tools/l.py').read(); open(K+'/tools/l.py','w').write(re.sub(r"B=\{.*?\}\.get\(.*?\)",repr(L+'lv'),t,flags=re.S).replace(repr(L+'lv')+'\nD=',repr(L+'lv')+'\nD=') if 0 else "import json,sys,os\nD=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'bible','"+L+"lv')+'/'\nfor a in sys.argv[1:]:\n  b,cv=a.split(' '); c,v=cv.split(':'); d=json.load(open(D+b+'.json'))[c]\n  x,y=(v.split('-')+[v])[:2]; print(a,' '.join(d.get(str(i),'') for i in range(int(x),int(y)+1)))\n")
G0=A+f'bible-{L}/out/{L}/'
open(K+'/glossary.md','w').write('\n\n'.join(open(f).read() for f in (G0+'_glossary.md',G0+'_glossary_B.md',G0+'_glossary_C.md') if os.path.exists(f)))
NAME={'uz':'Uzbek','kk':'Kazakh','ky':'Kyrgyz','tg':'Tajik','tk':'Turkmen'}[L]
SC={'uz':'Uzbek is written in the 1995 Latin alphabet (oʻ, gʻ with ʻ; ʼ for the tutuq belgisi).','kk':'Kazakh is written in Cyrillic.','ky':'Kyrgyz is written in Cyrillic.','tg':'Tajik is written in Cyrillic.','tk':'Turkmen is written in the Latin alphabet of Turkmenistan.'}[L]
open(K+'/README.md','w').write(open(X+'README.in').read().replace('{NAME}',NAME).replace('{L}',L).replace('{SCRIPT}',SC))
shutil.copy('/home/claude/gx/res/ru/'+[d for d in os.listdir('/home/claude/gx/res/ru')][0]+'/_style.md',K+'/first/model-style-russian.md') if os.path.exists('/home/claude/gx/res/ru/'+os.listdir('/home/claude/gx/res/ru')[0]+'/_style.md') else print('no model style')
