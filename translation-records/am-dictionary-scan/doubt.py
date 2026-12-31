import pickle,re,collections,json
from refs import *
import merge2lex as ML
A=pickle.load(open('arts.pkl','rb')); n=0; D=[]; st=collections.Counter()
G='[\u1200-\u135a]'
strip=lambda x:re.sub(r'[\s.\-፤፥።,:]','',x)
for ai,a in enumerate(A):
    for li,l in enumerate(a['l']):
        sus=[]
        for ri,r in enumerate(l['r']):
            if r[1] not in '?~': continue
            o=r[2] if len(r)>2 else [r[0]]
            if len({strip(x) for x in o})==1: st['punct']+=1; continue
            w=F=re.findall(G+'+',r[0])
            b=[book(re.sub(r'^[(«]','',x)) for x in o]
            if all(b) and len(set(b))==1: st['book']+=1; continue
            fr=[min([ML.lex[f] for f in re.findall(G+'+',x)] or [0]) for x in o]
            if max(fr)>=40 and all(y*40<max(fr) or strip(x)==strip(o[fr.index(max(fr))]) for x,y in zip(o,fr)) and not re.search(r'\d',' '.join(o)):
                r_=list(r); r_[0]=o[fr.index(max(fr))]; l['r'][ri]=tuple(r_); st['freq']+=1; continue
            sus.append(ri)
        t=' '.join(r[0] for r in l['r'])
        for m in re.finditer(r'(?:(?<=[\s(«፤])|^)((?:[123ገፐ]\s?)?[\u1200-\u135a+][\u1200-\u135a+.\-]{0,7})\s*(\d{1,3})\s*፥\s*(\d+)',t):
            bk=book(re.sub(r'^[በከለየ](?=..)','',m[1].strip('.'))) or book(m[1].strip('.'))
            if (bk and not ok(bk,int(m[2]),int(m[3]))) or (not bk and len(m[1])<=5 and not re.search(r'[፤።]',m[1])): sus.append('ref'); break
        if sus: D.append((ai,li)); l['sus']=sus; st['lines']+=1
print(st); pickle.dump((A,D),open('doubt.pkl','wb'))
