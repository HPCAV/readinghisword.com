#!/usr/bin/env python3
"""check.py <lang>: problems in out/<lang>.json"""
import json,sys,re
l=sys.argv[1]; W={i['ref']:i for i in json.load(open(f'/home/claude/tr/work-{l}.json'))}; O=json.load(open(f'/home/claude/tr/out/{l}.json')); n=0
T='V_early V_most W_early W_most Mrk16 Jhn8 Luk22'.split()
for t in T:
    s=O['templates'].get(t,''); 
    if not s or (t[0]=='W')!=('{X}' in s): print('template',t,repr(s)); n+=1
wd=lambda s:re.findall(r"[\w’ʻʼ'-]+",s.lower())
for r,i in W.items():
    v=O['verses'].get(r)
    if not v: print('missing',r); n+=1; continue
    if '-'==v['text'].strip() or not v['text']: print('empty',r); n+=1
    if i['kind']=='V': continue
    if not v['added']: print('no added words',r); n+=1
    rest=v['text']
    for a in v['added']:
        if a not in rest: print(r,'added words not found exactly:',a); n+=1
        rest=rest.replace(a,' ',1)
    if wd(rest)!=wd(i['current']):
        print(r,'rest of the verse changed (say why in "why" if needed)' if not v.get('why') else 'changed, with reason: '+v['why'],'\n   now :',i['current'],'\n   new :',v['text']); n+= not v.get('why')
print('problems:',n)
