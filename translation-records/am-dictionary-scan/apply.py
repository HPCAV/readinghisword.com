import pickle,re,glob,collections
from heads2 import key,body
OA,D=pickle.load(open('doubt_v1.pkl','rb')); A=pickle.load(open('arts.pkl','rb')); OL={key(l):l for a in OA for l in a['l']}; fx={}; q=[]
for f in glob.glob('fix/*.tsv'):
    for l in open(f,encoding='utf-8'):
        p=l.rstrip('\n').split('\t')
        if len(p)>1 and p[0].isdigit(): fx[int(p[0])]=p[1].replace('⟦','').replace('⟧','').strip(); 
        if len(p)>2 and '?' in p[2]: q.append(int(p[0]))
print(len(fx),'of',len(D),'lines read;',len(q),'uncertain'); ch=0
E='\u1200-\u135a'
OPP=collections.defaultdict(list)
for a in A:
    for l in a['l']: OPP[(l['p'],1-l['c'])].append((l['y'],' '.join(r[0] for r in l['r'] if r[1]!='+')))
nd=collections.Counter()
def plain(l):
    o=[]
    for r in l['r']:
        if r[1]=='+':
            near=' '.join(t for y,t in OPP[(l['p'],l['c'])] if abs(y-l['y'])<70)
            if len(r[0].split())>1 or r[0] in near.split(): nd['dropped']+=1; continue
            nd['kept']+=1
        o.append(r[0])
    return ' '.join(o)
BOOKF=[('ዮሒ','ዮሐ'),('ዮሔ','ዮሐ'),('ዮሖ','ዮሐ')]
def norm(t):
    # book names before a reference, misread the same way in every pass
    import refs
    def r(m):
        w=m[1].strip('.'); b=refs.book(w)
        if b and b!=w and len(w)<=6:
            nd=b in ('ኢያሱ','ሩት','ኢዮብ','ሆሴዕ','አሞጽ','ዮናስ','ናሆም','ሐጌ','ሮም','ቲቶ','ፊልሞና','ይሁዳ')
            return b+('' if nd else '.')+' '+m[2]
        return m[0]
    t=re.sub(rf'(?:(?<=[\s(«፤])|^)((?:[123ገፐ] ?)?[{E}+][{E}+.\-]{{0,7}}) *(\d{{1,3}} ?፥)',r,t)
    return t
out=[];heads=collections.Counter()
FIX={key(OA[ai]['l'][li]):fx[k] for k,(ai,li) in enumerate(D) if k in fx}
for a in A:
    L=[]
    for l in a['l']:
        t=FIX.get(key(l)) or plain(OL.get(key(l),l))
        if t=='DROP' or not t.strip(): continue
        if l is a['l'][0] and l.get('title'): t=l['title']+'፤ '+body(t,l['title'])
        L.append({'t':norm(t),'para':l['para'],'k':key(l)})
    if not L: continue
    m=re.match(r'^(.{1,60}?)\s*፤',L[0]['t']); h=(a['l'][0].get('title') or (m[1] if m else a['h'])).strip(' -.')
    out.append({'h':h,'l':L,'p':a['p']}); heads[h]+=1
print(len(out),'articles; repeated headwords',[h for h,c in heads.items() if c>1][:40])
pickle.dump(out,open('final.pkl','wb'))

print(nd)
