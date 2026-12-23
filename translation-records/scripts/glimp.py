#!/usr/bin/env python3
"""glimp.py <l>: gl-<l>/out -> demo/data/gloss/<l>/<book>.json + _morph.json; prints upload list to agents/gl-<l>.list"""
import json,glob,csv,sys,os
l=sys.argv[1]; K=f'/home/claude/agents/gl-{l}'; O=f'/home/claude/rhw/demo/data/gloss/'
S=json.load(open(K+'/same.json')); D={}
for f in sorted(glob.glob(K+'/out/p*.tsv')): D.update(x.rstrip('\n').split('\t',1) for x in open(f) if '\t' in x)
M={}
for f in sorted(glob.glob('/home/claude/gx/bnk/gloss-bn/batches/b0*.tsv')):
    for r in csv.DictReader(open(f),delimiter='\t',quoting=csv.QUOTE_NONE): M[r['strongs']+'\t'+r['english_gloss']]=D.get(r['i']) or D[S[r['i']]]
mo={r['i']:r['english'] for r in csv.DictReader(open(K+'/first/morph.tsv'),delimiter='\t')}
G=dict(x.rstrip('\n').split('\t',1) for x in open(K+'/out/morph.tsv') if '\t' in x)
os.makedirs(O+l,exist_ok=True); n=m=0; L=[]
for p in sorted(glob.glob(O+'bn/*.json')):
    b=os.path.basename(p); ref=json.load(open(p))
    if b=='_morph.json': o={k:G[i] for i,k in mo.items() if k in ref}; mm=[k for k in ref if k not in o]; print('morph',len(o),'missing',mm)
    else: o={k:M[k] for k in ref if k in M}; n+=len(o); m+=len(ref)-len(o)
    json.dump(o,open(O+l+'/'+b,'w'),ensure_ascii=False,separators=(',',':')); L.append(f'data/gloss/{l}/{b}')
open(f'/home/claude/agents/gl-{l}.list','w').write('\n'.join(L)+'\n'); print(l,len(L),n,'missing',m)
