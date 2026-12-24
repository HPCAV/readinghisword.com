#!/usr/bin/env python3
"""apply.py <lang> <bible folder>: puts out/<lang>.json into the Bible files and writes notes.json"""
import json,sys,os
l,D=sys.argv[1:3]; O=json.load(open(f'/home/claude/tr/out/{l}.json')); I=json.load(open('/home/claude/tr/items.json')); W={i['ref']:i for i in json.load(open(f'/home/claude/tr/work-{l}.json'))}
Q='“”' if l=='sw' else '«»'; IN=str.maketrans('“”','‘’') if l=='sw' else str.maketrans('«»','„“'); T=O['templates']; N={}; B={}; ch=0
for i in I:
    b,cv=i['ref'].split(); 
    if i['kind']=='S':
        t={'Mrk':'Mrk16','Jhn':'Jhn8','Luk':'Luk22'}[b]; N.setdefault(b,{})[cv.split('-')[0]]=T[t]; continue
    c,v=cv.split(':'); d=B.setdefault(b,json.load(open(f'{D}/{b}.json')) if b not in B else B[b]); x=O['verses'][i['ref']]
    assert d[c][v] in (W[i['ref']]['current'],x['text']),i['ref']
    ch+=d[c][v]!=x['text']; d[c][v]=x['text']
    n=T[i['kind']+'_'+i['grade']]
    if i['kind']=='W': n=n.replace('{X}',Q[0]+' … '.join(a.strip(' ,;.:') for a in x['added']).translate(IN)+Q[1])
    N.setdefault(b,{})[cv]=n
for b,d in B.items(): json.dump(d,open(f'{D}/{b}.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(N,open(f'{D}/notes.json','w'),ensure_ascii=False,separators=(',',':'))
z='/home/claude/sw_stage/data/sizes.json'; s=json.load(open(z)); k=os.path.basename(D.rstrip('/'))
for b in B: s['local'][k][b]=os.path.getsize(f'{D}/{b}.json')
json.dump(s,open(z,'w'),ensure_ascii=False,separators=(',',':'))
print(l,ch,'verses changed,',sum(len(x) for x in N.values()),'notes')
