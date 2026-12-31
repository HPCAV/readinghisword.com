import pickle,re,collections,json
from heads2 import HEADS,NOTK,key,body
P=pickle.load(open('merged.pkl','rb'))
G='[\u1200-\u135a]'
FAM={}
order='ሀለሐመሠረሰሸቀበተቸኀነኘአከኸወዐዘዠየደጀገጠጨጰጸፀፈፐ'
mer={'ሐ':'ሀ','ኀ':'ሀ','ኸ':'ከ','ሠ':'ሰ','ዐ':'አ','ፀ':'ጸ'}
def fam(c):
    o=ord(c)-0x1200; b=chr(0x1200+o//8*8)
    b={'ኈ':'ኀ','ቈ':'ቀ','ኰ':'ከ','ጐ':'ገ','ዀ':'ኸ'}.get(b,b); b=mer.get(b,b); return order.find(b)
arts=[];cur=None;drop=[];outl=0;last=0
for L in P:
    # columns: left block then right
    cols=collections.defaultdict(list)
    for l in L: cols[l['c']].append(l)
    for c in sorted(cols):
        prev=None
        for l in cols[c]:
            t=' '.join(r[0] for r in l['r']).strip()
            fl=sum(r[1] in '?~' for r in l['r']); short=len(re.findall(G,t))
            if key(l) in HEADS: pass
            elif not t or (l.get('n',0)==0 and (l['cf']<62 or short<3) and not re.search(r'\d፥\d|ይመ',t)): drop.append((l['p'],t)); continue
            cent=l['in']>28 and l['out']>28 and abs(l['in']-l['out'])<max(60,.45*(l['in']+l['out']))
            ind=78<=l['in']<=150
            m=re.match(rf'^(?:\(?{G}[^፤።\d«]{{0,46}}?)(?:፤|\)፤)',t)
            head=ind and m and l['h0'][0]>=44
            if key(l) in HEADS: head=True
            if cent and not head and short<45 and not re.search(r'\d፥\d|ይመ\.',t): drop.append((l['p'],'CAP '+t)); continue
            if key(l) in NOTK: head=False
            if key(l) in HEADS: head=True; l['title']=HEADS[key(l)]
            if head:
                cur={'p':l['p'],'l':[l],'h':l.get('title') or m[0].rstrip('፤').strip()}; arts.append(cur)
            elif cur: cur['l'].append(l)
            l['para']=bool(head or (l['in']>60) or re.match(r'^\(?(?:\d{1,2}|[ሀለሐመሠረሰሸቀበተ])[.)]\s',t))
            prev=l
seq=[]
bad=[]
for i,a in enumerate(arts):
    h=re.sub(r'^የ(?=\S)','',a['h']); f=fam(h[0]); f2=fam(a['h'][0]); a['f']=f
import statistics
for i,a in enumerate(arts):
    w=[b['f'] for b in arts[max(0,i-6):i+7]]; md=statistics.median(w)
    if a['f']!=md and fam(a['h'][0])!=md: bad.append((a['p'],a['h']))
print(len(arts),'articles;',len(drop),'dropped lines;',len(bad),'out of order')
print(bad[:60]); print(drop[:80])
pickle.dump(arts,open('arts.pkl','wb')); pickle.dump(drop,open('drop.pkl','wb'))
