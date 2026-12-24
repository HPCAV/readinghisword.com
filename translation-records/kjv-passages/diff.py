import re,json,difflib,unicodedata,glob
B='MT Mat,MR Mrk,LU Luk,JOH Jhn,AC Act,RO Rom,1CO 1Co,2CO 2Co,GA Gal,EPH Eph,PHP Php,COL Col,1TH 1Th,2TH 2Th,1TI 1Ti,2TI 2Ti,TIT Tit,PHM Phm,HEB Heb,JAS Jas,1PE 1Pe,2PE 2Pe,1JO 1Jn,2JO 2Jn,3JO 3Jn,JUDE Jud,RE Rev'.split(',')
M=dict(zip('abgdezhyiklmnxoprstufcqwv','αβγδεζηθικλμνξοπρστυφχψως'))
nz=lambda s:re.sub(r'[^α-ω ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c)).replace('ς','σ').replace('’',''))
nun=lambda w:re.sub(r'(σι|ε|τι)ν$',r'\1',w)
out=[]
for x in B:
    f,b=x.split(); t=open(f'/home/claude/tr/greektext-scrivener/textonly/{f}.SCV',encoding='latin1').read()
    t=re.sub(r'\[[^\]]*\]','',t); P=re.split(r'(\d+):(\d+)',t); V={(int(P[i]),int(P[i+1])):[''.join(M.get(c,'') for c in w).replace('ς','σ') for w in P[i+2].split() if re.fullmatch('[a-z]+',w)] for i in range(1,len(P),3)}
    T=json.load(open(f'/home/claude/tr/tisch/{b}.json'))
    A=[(w,k) for k in V for w in V[k]]; C=[w for c in T for v in T[c] for w in nz(T[c][v]).split()]
    sm=difflib.SequenceMatcher(None,[nun(a[0]) for a in A],[nun(c) for c in C],autojunk=False)
    for op,i,j,k,l in sm.get_opcodes():
        if op in('delete','replace') and (j-i)-(l-k)>=3:
            out.append((b,A[i][1],A[j-1][1],' '.join(a[0] for a in A[i:j]),' '.join(C[k:l])))
K='/home/claude/agents/bible-sw/source/'
for b,p,q,s,r in out:
    src=open(K+f'{b}/{p[0]}.txt').read(); m=re.search(rf'^#{p[1]}\n(.*?)(?=^#|\Z)',src,re.M|re.S); kj=re.search('^KJV: (.*)$',m[1],re.M) if m else None; bs=re.search('^BSB: (.*)$',m[1],re.M) if m else None
    print(f'{b} {p[0]}:{p[1]}'+(f'-{q[1]}' if q!=p else ''),len(s.split()),'|',s,'|',r,'\n   K',kj and kj[1],'\n   B',bs and bs[1])
print(len(out))
