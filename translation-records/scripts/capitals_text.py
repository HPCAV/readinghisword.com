#!/usr/bin/env python3
"""text.py <l> prep [n] | apply [--write]: capitals for God in the outlines and Henry (after quotes.py)."""
import json,re,sys,glob,os,shutil,random
L,cmd=sys.argv[1:3]; D='/home/claude/rhw/demo/'; O=f'/home/claude/agents/caps/t-{L}/'
P={'uz':r"(?:u|usiz|(?:uni|unga|uning|undan|unda|sen|seni|senga|sening|sendan|senda|sensan|men|meni|menga|mening|mendan|menda|menman|biz|bizni|bizga|bizning|bizdan)(?:gina|ki\w*|gi\w*|mi|dir|day|dek)?|oʻz\w*)",
'kk':r"(?:ол|оны|оған|оның|одан|онда|онымен|онікі\w*|онсыз|ондағы\w*|сен|сені|саған|сенің|сенен|сенде|сенімен|сенікі\w*|сенсің|сендей|сендегі|сенсіз|мен|мені|маған|менің|менен|менде|менімен|менікі\w*|менмін|мендей|мендегі|менсіз|өз\w*(?:-өз\w*)?|біз|бізді|бізге|біздің|бізден)",
'ky':r"(?:ал|аны|ага|анын|андан|анда|аныкы\w*|ансыз|андагы\w*|сен|сени|сага|сенин|сенден|сенде|сеники\w*|сенсиң\w*|сендей|сендеги|сенсиз|мен|мени|мага|менин|менден|менде|меники\w*|менмин|мендей|мендеги|менсиз|өз\w*|биз|бизди|бизге|биздин|бизден)",
'tg':r"(?:(?:ӯ|вай)(?:ро|ст|ву|янд|ям|е|яш)?|он(?= ки\b)|ту(?:ро|ст|ву|ӣ|е|ят)?|ман(?:ам|у|ро|ӣ|ву|е)?|маро|худ(?:и|ро|е|у|ӣ|аш|ат|ам|ашро|атро|амро|ашу|аму|ату)?|мо(?:ро|ст|ву|ем|и)?)"}[L]
RX=re.compile(r'(?<![\w’ʻʼ-])('+P+r')(?![\wʻʼ-])')
BL=re.compile(r'</?(?:p|li|ol|ul|h\d|br|div|blockquote|table|tr|td)\b[^>]*>')
def units(s):
    """[(start,end)] text blocks of a raw string"""
    o=[];a=0
    for m in BL.finditer(s):
        o.append((a,m.start())); a=m.end()
    o.append((a,len(s))); return [(a,b) for a,b in o if re.sub(r'<[^>]*>','',s[a:b]).strip()]
def mask(t): return re.sub(r'<[^>]*>|&[a-z#0-9]+;',lambda m:' '*len(m[0]),t)
def strings(x,p=()):
    if isinstance(x,str): yield p,x
    elif isinstance(x,list):
        for i,y in enumerate(x): yield from strings(y,p+(i,))
    elif isinstance(x,dict):
        for k,y in x.items(): yield from strings(y,p+(k,))
def docs(root):
    for f in sorted(glob.glob(root+f'data/outlines/{L}/*.html')): yield f[len(root):],'O'+os.path.basename(f)[8:-5],[((),open(f,encoding='utf-8').read())]
    for f in sorted(glob.glob(root+f'data/mh/{L}/*/*.json'),key=lambda f:(f.split('/')[-2],int(f.split('/')[-1][:-5]))): yield f[len(root):],'H'+f.split('/')[-2]+'-'+f.split('/')[-1][:-5],list(strings(json.load(open(f,encoding='utf-8'))))
if cmd=='prep':
    n=int(sys.argv[3]) if len(sys.argv)>3 else 6
    os.makedirs(O+'parts',exist_ok=True); os.makedirs(O+'out',exist_ok=True)
    for k in('outlines','mh'): shutil.rmtree(O+f'src/data/{k}/{L}',ignore_errors=True); shutil.copytree(D+f'data/{k}/{L}',O+f'src/data/{k}/{L}')
    out=[];cnt=0
    for f,i,ss in docs(O+'src/'):
        t=[];j=0
        for p,s in ss:
            for a,b in units(s):
                j+=1; m=mask(s[a:b]); k=[0]
                def num(x): k[0]+=1; return f'{x[1]}[{k[0]}]'
                r=re.sub(r'\s+',' ',RX.sub(num,m)).strip()
                if k[0]: t.append(f'{j}| {r}'); cnt+=k[0]
                else: t.append('   ~ '+r[:70])
        # drop runs of context lines longer than 2
        u=[]
        for z,x in enumerate(t):
            if x.startswith('   ~') and not any(not y.startswith('   ~') for y in t[z+1:z+3]): continue
            u.append(x)
        if any(not x.startswith('   ~') for x in u): out.append(f'## {i}\n'+'\n'.join(u)+'\n')
    tot=sum(map(len,out)); c=0; H=[open(O+f'parts/t{q+1}.txt','w') for q in range(n)]
    for x in out: H[min(n-1,c*n//tot)].write(x); c+=len(x)
    print(L,len(out),'docs',cnt,'pronouns',tot,'chars')
else:
    W='--write' in sys.argv; ans={};bad=[]
    for g in sorted(glob.glob(O+'out/t*.txt')):
        for ln in open(g,encoding='utf-8'):
            ln=ln.strip()
            if not ln or ln[0]=='#': continue
            m=re.fullmatch(r'([OH]\S+) (\d+)\|([\d,]+)',ln)
            if not m: bad.append((g[-6:],ln)); continue
            ans[m[1],int(m[2])]={int(x) for x in m[3].split(',') if x}
    used=set();tot=0;ch=0;sm=[]
    for f,i,ss in docs(O+'src/'):
        new={};j=0
        for p,s in ss:
            e=[]
            for a,b in units(s):
                j+=1; w=ans.get((i,j))
                if not w: continue
                used.add((i,j)); ms=list(RX.finditer(mask(s[a:b])))
                if max(w)>len(ms): bad.append((i,j,w,len(ms))); continue
                for q in w: e.append(a+ms[q-1].start()); sm.append((i,re.sub(r'<[^>]*>','',s[max(a,e[-1]-60):e[-1]])+'»'+re.sub(r'<[^>]*>','',s[e[-1]:min(b,e[-1]+50)])))
            if e:
                z=list(s)
                for x in e: z[x]=z[x].upper()
                new[p]=''.join(z); assert new[p].lower()==s.lower() and len(new[p])==len(s); tot+=len(e)
        if new:
            ch+=1
            assert open(D+f,'rb').read()==open(O+'src/'+f,'rb').read(),f
            if W:
                if f.endswith('.html'): t=new[()]
                else:
                    d=json.load(open(O+'src/'+f,encoding='utf-8'))
                    for p,v in new.items():
                        x=d
                        for k in p[:-1]: x=x[k]
                        x[p[-1]]=v
                    t=json.dumps(d,ensure_ascii=False,separators=(',',':'))
                assert t.lower()==open(O+'src/'+f,encoding='utf-8').read().lower(); open(D+f,'w',encoding='utf-8').write(t)
    print(L,'files changed',ch,'capitals',tot,'bad',len(bad),bad[:8],'unknown ids',list(ans.keys()-used)[:8])
    random.seed(5)
    for x in random.sample(sm,min(30,len(sm))): print('  ',*x)
