# stage_l.py <pubdir> <l>[:before] ... : before = folder of the text that must equal live (default: rhw/demo/<l>lv copy for a second upload)
import json,os,subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
P='/home/claude/'+sys.argv[1]+'/study/';os.chdir(P);U='https://readinghisword.com/study/';S='/home/claude/agents/order66.json'
bs=json.load(open(S));Z=lambda s:re.sub('[«»‹›„“”‘’]','',s)
def g(f):
    for i in range(6):
        if subprocess.run(['curl','-sf','-m','60','--compressed','-o',f,U+f+'?z=%d'%(int.from_bytes(os.urandom(3),'big'))]).returncode==0:return
    print('FAIL',f)
g('data/sizes.json');sz=json.load(open('data/sizes.json'));lst=['data/sizes.json']
for a in sys.argv[2:]:
    l,_,bf=a.partition(':');L=l+'lv';O=f'/home/claude/agents/bible-{l}/';BF=(O+bf+'/') if bf else f'/home/claude/rhw/demo/{L}/'
    os.makedirs(L,exist_ok=True)
    list(ThreadPoolExecutor(2).map(g,[f'{L}/{b}.json' for b in bs+['notes']]));tot=0;ch=[]
    for b in bs:
        x=json.load(open(f'{L}/{b}.json'));B=json.load(open(BF+b+'.json'));N=json.load(open(O+f'out/{l}/{b}.json'))
        if x!=B:print('LIVE!=BEFORE',l,b)
        if {(c,v) for c in x for v in x[c]}!={(c,v) for c in N for v in N[c]}:print('VERSES',l,b)
        d=[(c,v) for c in x for v in x[c] if N[c].get(v)!=x[c][v]];tot+=len(d)
        for c,v in d:
            t=N[c][v]
            if len(t)<8 or re.search(r'  |[<>\[\]{}]| [,.;:!?]|^\s|\s$',t):print('ODD',l,b,c,v,t[:90])
        if d:ch.append(b);json.dump(N,open(f'{L}/{b}.json','w'),ensure_ascii=False,separators=(',',':'));sz['local'][L][b]=os.path.getsize(f'{L}/{b}.json')
    ln=json.load(open(f'{L}/notes.json'));on=json.load(open(O+f'out/{l}/notes.json'));c0=0
    for b in ln:
        B=json.load(open(f'{L}/{b}.json'))
        for k in ln[b]:
            x=on.get(b,{}).get(k)
            if x and x!=ln[b][k]:c0+=1;print('note',l,b,k,ln[b][k],'->',x);ln[b][k]=x
            t=ln[b][k];c,v=k.split(':');m=re.search('«(.*)»',t)
            if m:
                for p in re.split(r'…',m[1]):
                    if Z(p).strip(' .,;') not in Z(B[c][v]):print('NOTE?',l,b,k,p,'|',B[c][v][:200])
    if c0:json.dump(ln,open(f'{L}/notes.json','w'),ensure_ascii=False,separators=(',',':'));lst.append(f'{L}/notes.json')
    print(l,'verses',tot,'books',len(ch),'notes',c0,sum(map(len,ln.values())));lst+=[f'{L}/{b}.json' for b in ch]
json.dump(sz,open('data/sizes.json','w'),ensure_ascii=False,separators=(',',':'));open('/tmp/bliblist','w').write('\n'.join(lst)+'\n')
