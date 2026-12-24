import csv,re,json,unicodedata,glob
nz=lambda s:re.sub(r'[^α-ω ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c)).replace('ς','σ'))
F=dict(Mat='MAT',Mrk='MAR',Luk='LUK',Jhn='JOH',Act='ACT',Rom='ROM',Gal='GAL',Eph='EPH',Php='PHP',Col='COL',Heb='HEB',Rev='REV',**{'1Co':'1CO','1Th':'1TH','1Ti':'1TI','1Pe':'1PE','1Jn':'1JO'})
D='/home/claude/tr/byzantine-majority-text/editions/rp2018-2023/csv/unaccented/'
import os
def rp(b,c,v):
    for r in csv.reader(open(D+F[b]+'.csv')):
        if r[:2]==[c,v]: return nz(r[2]).split()
    return []
nn=lambda w:re.sub(r'(σι|ε|τι)ν$',r'\1',w)
out=[]
for l in open('/home/claude/tr/items.txt'):
    ref,en,gr=l.rstrip('\n').split('|'); b,cv=ref.split(); c,v=cv.split(':',1)
    if en=='S': k='S';g='early'
    elif en=='V':
        k='V'; w=rp(b,c,v); g='early' if len(w)>3 else 'most'
    else:
        k='W'; W=[nn(x) for x in rp(b,c,v)]; G=[nn(x) for x in nz(gr).split()]
        G=[x for x in G if len(x)>3] or G; a=sum(x in W for x in G)/len(G); g='early' if a>=.75 else 'most'
        if .3<a<1: print(ref,round(a,2),gr,'||',' '.join(W))
    src=open(f'/home/claude/agents/bible-sw/source/{b}/{c}.txt').read(); m=re.search(rf'^#{v.split("-")[0]}\n(.*?)(?=^#|\Z)',src,re.M|re.S)[1]
    q=lambda t:(re.search(f'^{t}: (.*)$',m,re.M) or [0,''])[1]
    out.append(dict(ref=ref,kind=k,grade=g,add_kjv=en if k=='W' else '',add_greek=gr,kjv=q('KJV') if k!='S' else ''))
json.dump(out,open('/home/claude/tr/items.json','w'),ensure_ascii=False,indent=1)
print(len(out),[o['ref'] for o in out if o['grade']=='most'])
