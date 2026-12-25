import json,re,sys,os
l,name,a,z=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
K=f'/home/claude/agents/bible-{l}/';o66=json.load(open('/home/claude/agents/order66.json'));out=[]
for b in o66[a:z]:
    A=json.load(open(K+f'before_listen/{b}.json'));x=json.load(open(K+f'out/{l}/{b}.json'))
    for c in A:
        src=None
        for v in A[c]:
            if A[c][v].lower()!=x[c][v].lower():
                src=src or open(K+f'source/{b}/{c}.txt').read()
                m=re.search(rf'^#{v}\n(.*?)(?=^#|\Z)',src,re.M|re.S);s='\n'.join(q for q in (m[1] if m else '').split('\n') if q.startswith(('BSB','ORIG')))
                out.append(f'## {b} {c}:{v}\nOLD {A[c][v]}\nNEW {x[c][v]}\n{s}\n')
f=K+f'tools/hearfinal/check-{name}.txt';open(f,'w').write('\n'.join(out));print(len(out),os.path.getsize(f))
