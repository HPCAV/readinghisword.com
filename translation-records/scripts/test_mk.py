import sys,json,random,os
l,lang,seed=sys.argv[1],sys.argv[2],int(sys.argv[3])
B=f'bible-{l}';o=f'{B}/out/{l}';NT="Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev".split()
bk=[f[:-5] for f in os.listdir(o) if f.endswith('.json') and len(f)==8]
assert len(bk)==66,len(bk)
order=[x for x in json.load(open('order66.json'))]
R=random.Random(seed);bk=order
def pick(bs,n):
    ch=[(b,c,len(v)) for b in bs for c,v in json.load(open(f'{o}/{b}.json')).items()];R.shuffle(ch);out=[];t=0
    for x in ch:
        if t>=n:break
        out.append(x);t+=x[2]
    return out
s=pick([b for b in bk if b not in NT],1100)+pick(NT,500)
g=[[],[],[],[]];w=[0]*4
for x in sorted(s,key=lambda x:-x[2]):
    i=w.index(min(w));g[i].append(x);w[i]+=x[2]
os.makedirs(f'{B}/tools/listentest',exist_ok=True)
for i in range(4):open(f'{B}/tools/listentest/sample{i+1}.txt','w').write(''.join(f'{b} {c}\n' for b,c,_ in sorted(g[i],key=lambda x:bk.index(x[0]))))
print(w,sum(w))
t=open('bible-am/LISTEN-TEST.md').read()
t=t.replace('an Amharic','a Amharic').replace(', and tools/like.py on changed chapters,',' on changed books,').replace('(Amharic)',f'({lang})').replace('LISTENER2.md ("How to hear", questions 1-8, and the severity scale)','HEAR.md (how to hear, its questions, the severity scale)').replace('out/am/_glossary.md, _ot-terms.md',f'out/{l}/_glossary*.md, tools/hearfinal/_patterns.md').replace('tools/listen, tools/listen2)','tools/listen, the logs in tools/hearfinal)').replace('Amharic',lang).replace('out/am/',f'out/{l}/')
open(f'{B}/LISTEN-TEST.md','w').write(t)
