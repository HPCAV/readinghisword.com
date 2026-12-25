import json,re,sys,collections
src=open('prep.py').read().split("order=[x")[0]
L=sys.argv[1]; exec(src)
order=[x.split()[0] for x in open(K+'/order.txt') if x.strip()]
seen=set()
import glob
for f in glob.glob(O+'/parts/p*.txt'):
    for l in open(f):
        m=re.fullmatch(r'(\w{3} \d+:\d+)\n',l)
        if m: seen.add(m[1])
seen|=set(json.load(open(O+'/auto.json')))
G={'uz':r'Xudo|Egamiz|Rabbiy|Iso\b|Masih|Ruh|Ota\b|Yaratuvchi','kk':r'Құдай|Ие\b|Ием|Иса|Мәсіх|Рух|Әке|Құдір','tg':r'Худо|Худованд|ХУДОВАНД|Исо|Масеҳ|Рӯҳ|Падар|Қодир','ky':r'Кудай|Теңир|ТЕҢИР|Иса|Машаяк|Рух|Ата\b|Кудур'}[L]
W=[r'\b(he|him|his|himself|she|her|it|its|they|them|their|who|whom|whose|one|this|that|those|these)\b',r'\b(you|your|yours|yourself|yourselves)\b',r'\b(I|me|my|mine|myself)\b',r'\b(own|himself|themselves|yourself|yourselves|his|her|their|its|your|my|our)\b',r'\b(we|us|our|ourselves)\b']
out=[];tot=0
for b in order:
    d=json.load(open(f'{K}/out/{L}/{b}.json'))
    for ch in d:
        B=dict(re.findall(r'^#(\d+)\nBSB: (.*)$',open(f'{K}/source/{b}/{ch}.txt',encoding='utf-8').read(),re.M)); vs=d[ch]
        for v,t in vs.items():
            if f'{b} {ch}:{v}' in seen: continue
            m=[x for x in RX.finditer(t)]
            if not m: continue
            tot+=1; e=B.get(v,''); 
            near=' '.join(vs.get(str(int(v)+i),'') for i in(-1,0))
            if not re.search(G,near): continue
            miss=[x for x in m if not re.search(W[kind(x[1])],re.sub(r'\b(who|whom|whose|this|that|those|these|one)\b','',e,flags=re.I),re.I)]
            who=re.search(r'\b(whom|whose|who|One)\b',e) and re.search(G,t) and any(kind(x[1])in(0,3) for x in m)
            if miss or who: out.append((b,ch,v,t,e))
print(L,'skipped verses',tot,'to read',len(out),sum(len(x[3]) for x in out))
with open(O+'/parts/m1.txt','w') as f:
    for b,ch,v,t,e in out:
        j=[0]
        def num(x): j[0]+=1; return f'{x[1]}[{j[0]}]'
        f.write(f'{b} {ch}:{v}\n{RX.sub(num,t)}\nBSB {e}\n')
