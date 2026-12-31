import pickle,re,os,collections
KIND=re.compile('ወንጌል|ትንቢት|መጽሐፈ|ኦሪት|መልእክት|ሰቆቃወ|መኃልየ|የሐዋርያት ሥራ|ራእይ')
F=pickle.load(open('final.pkl','rb')); FX=pickle.load(open('fxw.pkl','rb')); ks=pickle.load(open('wk.pkl','rb')); C=collections.defaultdict(list); import merge2lex as ML
def rare(w):
    if w in LAST: return LAST[w]
    if w[0]=='ክ' and len(w)>3 and ML.lex[w]<3 and (ML.lex['ከ'+w[1:]] or ML.lex[w[1:]]): return 'ከ'+w[1:]
    if 'ፅብራ' in w: return w.replace('ፅብራ','ዕብራ')
    if ML.lex[w]: return w
    for a,b in (('ቄ','ቈ'),('ቂ','ቈ'),('ቁ','ቍ'),('ፅ','ዕ'),('ፀ','ዐ'),('ኾ','ጐ')):
        v=w.replace(a,b)
        if v!=w and ML.lex[v]: return v
    if w.startswith('ፅ') and len(w)>2: return 'ዕ'+w[1:]
    return w
LAST={'በእርሉ':'በእርሱ','የሊሣራን':'የሲሣራን','አፈለሰች':'አፈሰሰች','አፈለሱ':'አፈሰሱ','ደልታ':'ደስታ','ሆሌዕ':'ሆሴዕ','ተእምራት':'ተአምራት','ላለና':'ሳለና','መሚሕ':'መሲሕ','ክክርስቶ':'ከክርስቶስ','የክርስቶ':'የክርስቶስ'}
HX={'የሆሴዕ ትንቢችት':'የሆሴዕ ትንቢት','ቅዱስ ቀነርባን':'ቅዱስ ቍርባን','ቅዱስ ቁርባን':'ቅዱስ ቍርባን','አዳኘ':'አዳኝ'}
miss=0; done=0
for f in ('fix/w1.txt','fix/w2.txt'):
    if os.path.exists(f):
        for l in open(f,encoding='utf-8'):
            p=[x.strip() for x in l.rstrip('\n').split('\t')]
            if len(p)>=3 and p[0].isdigit(): C[ks[int(p[0])]].append((p[1],p[2]))
PAR='''ከዕንቅብ በታች ያለ መብራት|ማቴ. 5፥14-15፤ ማር. 4፥21-22፤ ሉቃ. 8፥16፤ 11፥33
ልባምና ሰነፍ አናጺዎች|ማቴ. 7፥24-27፤ ሉቃ. 6፥47-49
በአረጀ ልብስ ላይ አዲስ እራፊ|ማቴ. 9፥16፤ ማር. 2፥21፤ ሉቃ. 5፥36
በአረጀ አቁማዳ አዲስ ወይን|ማቴ. 9፥17፤ ማር. 2፥22፤ ሉቃ. 5፥37-38
ዘሪና የመሬት ዓይነቶች|ማቴ. 13፥3-8፤ 13፥18-23፤ ማር. 4፥3-8፤ 4፥14-20፤ ሉቃ. 8፥5-8፤ 8፥11-15
ስንዴና እንክርዳድ|ማቴ. 13፥24-30፤ 13፥36-43
የሰናፍጭ ቅንጣት|ማቴ. 13፥31-32፤ ማር. 4፥30-32፤ ሉቃ. 13፥18-19
የተሸሸገ እርሾ|ማቴ. 13፥33፤ ሉቃ. 13፥20-21
የተሰወረ ሀብት|ማቴ. 13፥44
መልካም ዕንቍ|ማቴ. 13፥45-46
በባሕር ላይ የተጣለ መረብ|ማቴ. 13፥47-50
የቤት ባለቤት|ማቴ. 13፥52
የጠፋ በግ|ማቴ. 18፥12-14፤ ሉቃ. 15፥4-7
ምሕረት የማያደርግ ባሪያ|ማቴ. 18፥23-34
የወይን አትክልት ሠራተኞች|ማቴ. 20፥1-16
ሁለት ልጆች|ማቴ. 21፥28-32
የወይን አትክልት ተከራዮች|ማቴ. 21፥33-44፤ ማር. 12፥1-11፤ ሉቃ. 20፥9-18
የሰርግ ግብዣ|ማቴ. 22፥2-14
የበለስ ዛፍ ምልክቶች|ማቴ. 24፥32-35፤ ማር. 13፥28-31፤ ሉቃ. 21፥29-31
ታማኝና ልባም ባሪያዎች|ማቴ. 24፥45-51፤ ሉቃ. 12፥42-48
ዐሥር ቈነጃጅት|ማቴ. 25፥1-13
ለሦስት ባሪያዎች የተሰጡ መክሊቶች|ማቴ. 25፥14-30
በጎችና ፍየሎች|ማቴ. 25፥31-46
የሚያድግ ዘር|ማር. 4፥26-29
ጌታቸውን የሚጠባበቁ ባሪያዎች|ማር. 13፥33-37፤ ሉቃ. 12፥35-40
አበዳሪና ተበዳሪዎች|ሉቃ. 7፥41-43
ደጉ ሳምራዊ|ሉቃ. 10፥30-37
ሦስት ወዳጆች|ሉቃ. 11፥5-8
ሞኝ ሀብታም|ሉቃ. 12፥16-21
የማታፈራ የበለስ ዛፍ|ሉቃ. 13፥6-9
የግብዣ ስፍራ|ሉቃ. 14፥7-14
ትልቁ ግብዣ|ሉቃ. 14፥16-24
የጠፋ ድሪም|ሉቃ. 15፥8-10
የጠፋ ልጅ|ሉቃ. 15፥11-32
ልባም መጋቢ|ሉቃ. 16፥1-8
ሀብታሙና አልዓዛር|ሉቃ. 16፥19-31
አሠሪ ጌታና ባሪያ|ሉቃ. 17፥7-10
ነዝናዢ መበለት|ሉቃ. 18፥2-8
ፈሪሳዊውና ቀራጩ|ሉቃ. 18፥10-14
ለዐሥር ባሪያዎች የተሰጡ ምናኖች|ሉቃ. 19፥12-27'''.split('\n')
for a in F:
    L=[]; put=False
    for l in a['l']:
        p=int(l['k']//10**6); k=l['k']; t=l['t']
        if p in (116,220): continue                       # printed charts of dates
        if p==57:
            if not put: put=True; L.append({'t':'የኢየሱስ ምሳሌዎች፦','para':True,'k':k}); L+=[{'t':x.replace('|','፤ ')+'።','para':True,'k':k} for x in PAR]
            continue
        for w in set(re.findall('[\u1200-\u135a]+',t)):
            if (k,w) in FX: t=re.sub(rf'(?<![\u1200-\u135a]){w}(?![\u1200-\u135a])',FX[(k,w)],t)
        for x,y in C.get(k,[]):
            if x in t: t=t.replace(x,y,1); done+=1
            else: miss+=1
        for x,y in ((r'(?<=\d)ነ[7፲1፤](?=[. ]*\d)','ነገ.'),(r'(?<![\u1200-\u135a])ነ7\.','ነገ.'),('፡፦','፦'),(r'፡(?!፡)','፥'),(r'፥፥','፥'),(r'[=|<>_*]',''),('፥:|:፥','፥'),(r'(?<=\d)ፉ(?=\d)','፥'),(r'(?<![\u1200-\u135a])ዘ፥','ዘፍ.')): t=re.sub(x,y,t)
        t=re.sub('[\u1200-\u135a]+',lambda m:rare(m[0]),t); t=re.sub(r'\)[\u1200-\u135a](?=[፤።፥ ]|$)',')',t)
        L.append({'t':t,'para':l['para'],'k':k})
    a['l']=L; a['h']=HX.get(a['h'],re.sub('[\u1200-\u135a]+',lambda m:rare(m[0]),a['h']))
F=[a for a in F if a['l']]
order='ሀለሐመሠረሰሸቀበተቸኀነኘአከኸወዐዘዠየደጀገጠጨጰጸፀፈፐ'; mer={'ሐ':'ሀ','ኀ':'ሀ','ኸ':'ከ','ሠ':'ሰ','ዐ':'አ','ፀ':'ጸ'}
def ck(c):
    o=ord(c)-0x1200; b=chr(0x1200+o//8*8); b={'ኈ':'ኀ','ቈ':'ቀ','ኰ':'ከ','ጐ':'ገ'}.get(b,b); v=o%8
    return order.find(mer.get(b,b)),v
def hk(h):
    h=re.sub('^የ(?=[\u1200-\u135a])','',h); h=re.sub('[^\u1200-\u135a]','',h); return [ck(c) for c in h]
N=[]; sp=0
for i,a in enumerate(F):
    nx=next((b['h'] for b in F[i+1:i+4] if hk(b['h'])),None); cur=a; N.append(a); L=a['l']; a['l']=[]
    if '56' == str(a['p']) or KIND.search(a['h']): a['l']=L; continue
    for j,l in enumerate(L):
        m=re.match(r'^[- ]*([\u1200-\u135a]{2,12}(?: [\u1200-\u135a]{2,12})?) ?፤',l['t']) if j else None
        if m and nx and hk(cur['h'])[:2]<=hk(m[1])[:2]<=hk(nx)[:2] and hk(cur['h'])[0][0]==hk(m[1])[0][0] and hk(m[1])!=hk(cur['h']) and re.search(r'[።.»)]\s*$',cur['l'][-1]['t']) and not re.search('(ነበር|አገባ|ነው|ጀመረ)$',m[1]):
            cur={'p':a['p'],'h':m[1],'l':[]}; N.append(cur); sp+=1; print('split',a['h'],'>',m[1])
        cur['l'].append(l)
F=N
for a in F:
    for l in a['l']:
        t=re.sub(r'(?<![\S])[\u1200-\u135a](?=\s|$)','',l['t']); t=re.sub(r'(?<!\S)[-–.፤፥:]+(?=\s|$)','',t) if not re.search('፦',t) else t
        l['t']=re.sub(r'\s+',' ',t).strip()
    a['l']=[l for l in a['l'] if l['t']]
F=[a for a in F if a['l']]
for a in F: a['h']=HX.get(a['h'],a['h'])
import html
print(len(F),'articles; corrections',done,'not found',miss); pickle.dump(F,open('bse.pkl','wb'))
