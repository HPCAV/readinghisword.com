import json,glob,re,sys,os
sys.path.insert(0,'.'); from extract import extract
D='/home/claude/rhw/demo'
KJV={};IRV={}
for f in glob.glob(D+'/kjv/*.json'):
    b=os.path.basename(f)[:-5]; KJV[b]=json.load(open(f)); IRV[b]=json.load(open(D+'/irv/'+b+'.json'))
norm=lambda s: re.sub(r'[^a-z ]','',s.lower().replace('-',' '))
idx={}
for b,ch in KJV.items():
    for c,vs in ch.items():
        for v,t in vs.items():
            w=norm(t).split()
            for i in range(len(w)-4): idx.setdefault(' '.join(w[i:i+5]),set()).add((b,c,v))
def irv(b,c,v):
    t=IRV.get(b,{}).get(c,{}).get(v,'')
    return re.sub(r'\s*\([^)]*\d+:\d+[^)]*\)','',t).strip()
def find(sid):
    paras=extract(f'src/{sid}.html'); txt=' '.join(p[2] for p in paras)
    hits={}
    for q in re.findall(r'[“"]([^”"]{15,400})[”"]',txt):
        w=norm(q).split(); cnt={}
        for i in range(len(w)-4):
            for r in idx.get(' '.join(w[i:i+5]),()): cnt[r]=cnt.get(r,0)+1
        for r,n in cnt.items():
            if n>=2 or (n>=1 and len(w)<9): hits[r]=hits.get(r,0)+n
    return sorted(hits)
if __name__=='__main__':
    sid=sys.argv[1]; out=[]
    for b,c,v in find(sid):
        out.append(f'{b} {c}:{v} | KJV: {KJV[b][c][v]} | IRV: {irv(b,c,v)}')
    open(f'work/{sid}.verses.txt','w').write('\n'.join(out)); print(len(out))
