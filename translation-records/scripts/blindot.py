import json,random,re,os
O='/home/claude/agents/bible-sw/'; order=[x.split()[0] for x in open(O+'order.txt') if x.strip()][27:]
os.makedirs(O+'tools/blindot',exist_ok=True); allv=[]
for b in order:
    d=json.load(open(O+f'out/sw/{b}.json'))
    for c in d:
        for v,t in d[c].items():
            if t: allv.append((b,c,v,t))
random.seed(20261225); s=random.sample(allv,1000); random.shuffle(s)
for n in range(5):
    with open(O+f'tools/blindot/judge-{n+1}.txt','w') as f:
        for b,c,v,t in sorted(s[n*200:n*200+200],key=lambda x:(order.index(x[0]),int(x[1]),int(x[2]))):
            m=re.search(rf'^#{v}\nBSB: (.*)$',open(O+f'source/{b}/{c}.txt').read(),re.M); f.write(f'{b} {c}:{v}\nSW  {t}\nBSB {m[1] if m else "-"}\n\n')
print(len(allv),len(s))
