import json,re,sys,random
L=sys.argv[1]; K=f'/home/claude/agents/bible-{L}/'; Q=f'/home/claude/agents/caps/{L}_before/'
A=[];M=[];same=0;tot=0
src=open('/home/claude/agents/caps/prep.py').read(); ns={}; exec("import re\nL=%r\n"%L+src[src.index("P={'uz'"):src.index('def kind')],ns); RX=ns['RX']
for b in [x.split()[0] for x in open(K+'order.txt') if x.strip()]:
    n=json.load(open(K+f'out/{L}/{b}.json')); o=json.load(open(Q+b+'.json'))
    for c in n:
        B=dict(re.findall(r'^#(\d+)\nBSB: (.*)$',open(K+f'source/{b}/{c}.txt').read(),re.M))
        for v in n[c]:
            assert n[c][v].lower()==o[c][v].lower() or (b,c,v)==('Hos','2','14'),(b,c,v)
            e=B.get(v,''); mid=re.search(r'[a-z,;’] (?:He|Him|His|Me|My|Mine|You|Your|Yours|Himself|Myself|Yourself)\b',e)
            ch=n[c][v]!=o[c][v]; low=len(RX.findall(n[c][v]))
            if ch: tot+=1
            if mid and not ch and low: M.append((b,c,v,n[c][v],e))
            if ch and not mid and not re.search(r'\bI\b|^(He|You|His|My|Your)\b|“(He|You|My|Your)\b',e): A.append((b,c,v,n[c][v],e))
print(L,'changed',tot,'| BSB has capitals, ours none:',len(M),'| ours has, BSB none:',len(A)); random.seed(7)
for T in (M,A):
    print('---'); [print(x[0],x[1]+':'+x[2],x[3][:230],'||',x[4][:200]) for x in random.sample(T,min(18,len(T)))]
