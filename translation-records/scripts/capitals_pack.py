#!/usr/bin/env python3
"""pack.py <l>: compact site files <l>lv/ from out/<l>/; prints whether structure matches the old files"""
import json,sys,glob,os
L=sys.argv[1]; S=f'/home/claude/agents/bible-{L}/out/{L}/'; T=f'/home/claude/rhw/demo/{L}lv/'; n=0; sz={}
for f in sorted(glob.glob(T+'*.json')):
    b=os.path.basename(f); o=json.load(open(f)); d=json.load(open(S+b)); assert o.keys()==d.keys(),b
    for c in o:
        if o[c].keys()!=d[c].keys(): print('keys',b,c,set(o[c])^set(d[c]))
        for v in o[c]:
            x=d[c].get(v) or '-'; 
            if o[c][v].lower()!=x.lower(): print('text differs',b,c,v,'|',o[c][v][:80],'|',x[:80])
            if o[c][v]!=x: n+=1; o[c][v]=x
    open(f,'w',encoding='utf-8').write(json.dumps(o,ensure_ascii=False,separators=(',',':'))); sz[b[:-5]]=os.path.getsize(f)
s=json.load(open('/home/claude/rhw/demo/data/sizes.json')); k=L+'lv'; old=s['local'][k]; print(L,'verses changed',n,type(old).__name__, str(old)[:90], sum(sz.values()))
if isinstance(old,dict): print('size changes',sum(old.get(b)!=sz[b] for b in sz))
