#!/usr/bin/env python3
"""prep.py <uz|kk|ky>: capital pronouns for God. Uses the BSB's capitals to settle clear verses; the rest go to parts/ for a reader."""
import json,re,sys,os,glob
from collections import Counter
L=sys.argv[1]; K=f'/home/claude/agents/bible-{L}'; O=f'/home/claude/agents/caps/{L}'; os.makedirs(O+'/parts',exist_ok=True)
P={'uz':(r'(?:u|uni|unga|uning|undan|unda|uniki)',r'(?:sen|seni|senga|sening|sendan|senda|seniki|sensan)',r'(?:men|meni|menga|mening|mendan|menda|meniki|menman)',r'oʻz\w*',r'(?:biz|bizni|bizga|bizning|bizdan)'),
'kk':(r'(?:ол|оны|оған|оның|одан|онда|онымен|онікі\w*|онсыз)',r'(?:сен|сені|саған|сенің|сенен|сенде|сенімен|сенікі\w*|сенсің|сендей|сендегі|сенсіз)',r'(?:мен|мені|маған|менің|менен|менде|менімен|менікі\w*|менмін|мендей|мендегі|менсіз)',r'өз\w*(?:-өз\w*)?',r'(?:біз|бізді|бізге|біздің|бізден|бізде|бізбен|біздікі\w*|біздей)'),
'ky':(r'(?:ал|аны|ага|анын|андан|анда|аныкы\w*|ансыз)',r'(?:сен|сени|сага|сенин|сенден|сенде|сеники\w*|сенсиң|сенсиңби|сендей|сендеги|сенсиз)',r'(?:мен|мени|мага|менин|менден|менде|меники\w*|менмин|мендей|мендеги|менсиз)',r'өз\w*',r'(?:биз|бизди|бизге|биздин|бизден|бизде|биздики\w*|биздей)'),
'tg':(r'(?:(?:ӯ|вай)(?:ро|ст|ву|янд|ям|е|яш)?|ваяшон|он(?= ки\b))',r'ту(?:ро|ст|ву|ӣ|е|ят)?',r'(?:ман(?:ам|у|ро|ӣ|ву|е)?|маро|манаш)',r'худ(?:и|ро|е|у|ӣ|аш|ат|ам|ашро|атро|амро|ашу|аму|ату|ашон|атон|амон|амонро|ашонро|атонро)?',r'мо(?:ро|ст|ву|ем|и)?')}[L]
RX=re.compile(r'(?<![\w’ʻʼ-])('+'|'.join(P)+r')(?![\wʻʼ-])')
def kind(w):
    if w in('он','ваяшон'): return 0
    for i,p in enumerate(P):
        if re.fullmatch(p,w): return i
order=[x.split()[0] for x in open(K+'/order.txt') if x.strip()]
auto={}; todo=[]; c=Counter()
for b in order:
    d=json.load(open(f'{K}/out/{L}/{b}.json'))
    for ch in d:
        src=open(f'{K}/source/{b}/{ch}.txt',encoding='utf-8').read(); B=dict(re.findall(r'^#(\d+)\nBSB: (.*)$',src,re.M))
        for v,t in d[ch].items():
            m=list(RX.finditer(t))
            if not m: continue
            e=B.get(v,''); mid=re.sub(r'(^|[.!?:;][”’"\')]*\s+|[“‘"\'(]\s*|—\s*)([A-Z])',lambda q:q[1]+'\0',e)
            cap3=len(re.findall(r'\b(He|Him|His|Himself|Who|Whom|Whose|One)\b',mid)); low3=len(re.findall(r'\b(he|him|his|himself|she|her|it|its|they|them|their)\b',e)); amb3=len(re.findall(r'\0(e|is|im)\b',mid))
            cap2=len(re.findall(r'\b(You|Your|Yours|Yourself)\b',mid)); low2=len(re.findall(r'\b(you|your|yours|yourself|yourselves)\b',e)); amb2=len(re.findall(r'\0ou(r|rs)?\b',mid))
            cap1=len(re.findall(r'\b(Me|My|Mine|Myself)\b',mid)); low1=len(re.findall(r'\b(me|my|mine|myself)\b',e)); I=len(re.findall(r"\bI\b",e))+len(re.findall(r'\0(y|e)\b',mid))
            yes=[]; unk=False
            for i,x in enumerate(m,1):
                k=kind(x[1])
                if k==0: C,Lo,A=cap3,low3,amb3
                elif k==1: C,Lo,A=cap2,low2,amb2
                elif k==2: C,Lo,A=cap1,low1,I
                elif k==3: C,Lo,A=cap3+cap2+cap1,low3+low2+low1,amb3+amb2+I
                else: C,Lo,A=(0,1,0) if not re.search(r'\bOur\b|\bUs\b',mid) else (1,1,1)
                if k==3 and re.search(r'(лар|лер|дер|дар|тар|тер|lar|дор|дөр|ашон|атон|ашонро|атонро)',x[1]): continue   # themselves
                if C and not Lo: yes.append(i)
                elif not C and not A: pass
                elif not C and Lo and k!=2 and k!=3 and not A: pass
                else: unk=True
            if unk: todo.append((b,ch,v,t,e)); c['read']+=1
            else:
                c['auto']+=1; c['autocaps']+=len(yes)
                if yes: auto[f'{b} {ch}:{v}']=yes
json.dump(auto,open(O+'/auto.json','w'))
n=int(sys.argv[2]) if len(sys.argv)>2 else 6; sz=len(todo)//n+1
for i in range(n):
    with open(f'{O}/parts/p{i+1}.txt','w') as f:
        for b,ch,v,t,e in todo[i*sz:(i+1)*sz]:
            j=[0]
            def num(x): j[0]+=1; return f'{x[1]}[{j[0]}]'
            f.write(f'{b} {ch}:{v}\n{RX.sub(num,t)}\nBSB {e}\n')
A=list(auto.items()); za=len(A)//n+1
for i in range(n):
    with open(f'{O}/parts/a{i+1}.txt','w') as f:
        for r,ys in A[i*za:(i+1)*za]:
            b,cv=r.split(); ch,v=cv.split(':'); t=json.load(open(f'{K}/out/{L}/{b}.json'))[ch][v] if (b!=globals().get('_b')) else _d[ch][v]
            if b!=globals().get('_b'): _b=b; _d=json.load(open(f'{K}/out/{L}/{b}.json'))
            j=[0]
            def num(x): j[0]+=1; return f'{x[1]}[{j[0]}{"+" if j[0] in ys else ""}]'
            f.write(f'{r} {RX.sub(num,t)}\n')
print(L,dict(c),[os.path.getsize(f'{O}/parts/p{i+1}.txt') for i in range(n)])
