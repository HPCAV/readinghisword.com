#!/usr/bin/env python3
"""overlap.py: how close is our text to the open Swahili Bible (ONEN)? Only for proving independence; prints references, never its text."""
import json,re,glob,os,sys,difflib,statistics
O='/home/claude/agents/bible-sw/out/sw/'; N='/home/claude/rhw/demo/onen/'
w=lambda s:re.findall(r"\w+",s.lower()); rows=[];per={}
for b in [x.split()[0] for x in open('/home/claude/agents/bible-sw/order.txt') if x.strip() and (len(sys.argv)<2 or x.split()[0] in sys.argv[1:])]:
    if not(os.path.exists(O+b+'.json') and os.path.exists(N+b+'.json')): continue
    a=json.load(open(O+b+'.json')); n=json.load(open(N+b+'.json')); r=[]
    for c in a:
        for v,t in a[c].items():
            x,y=w(t),w(n.get(c,{}).get(v,'') if isinstance(n.get(c),dict) else '')
            if not x or not y: continue
            s=difflib.SequenceMatcher(None,x,y,autojunk=False); q=s.ratio(); m=max(k.size for k in s.get_matching_blocks()); r.append(q); rows.append((q,m,len(x),f'{b} {c}:{v}'))
    per[b]=(len(r),round(statistics.median(r),2) if r else 0)
print(per); hi=[x for x in rows if (x[0]>=.8 and x[2]>=7) or x[1]>=12]
print(len(rows),'verses; median',round(statistics.median(x[0] for x in rows),2),'| near-identical (>=.8, 7+ words, or 12 words running):',len(hi))
open(O+('_overlap.tsv' if len(sys.argv)<2 else '_overlap_'+'-'.join(sys.argv[1:3])+'.tsv'),'w').write('ref\tlikeness\tlongest run\twords\n'+''.join(f'{x[3]}\t{x[0]:.2f}\t{x[1]}\t{x[2]}\n' for x in sorted(hi,key=lambda z:-z[0])))
