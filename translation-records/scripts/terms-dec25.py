import json,re,glob,os
D='/home/claude/rhw/demo/';n={};out=set()
import subprocess
def live(f):
    for i in range(6):
        r=subprocess.run(['curl','-sf','-m','40','--compressed','https://readinghisword.com/study/'+f],capture_output=True)
        if r.returncode==0:return r.stdout.decode()
        __import__('time').sleep(6)
    raise SystemExit('no live '+f)
def put(f,raw,new):
    json.loads(new) if f.endswith('.json') else None
    open(D+f,'w').write(new);out.add(f)
A={
'kk':[('Lev','жандарыңды қинаңдар','өздеріңді кішірейтіңдер'),('Lev','жандарыңды қинап,','өздеріңді кішірейтіп,'),('Lev','өзін қинамаған әр жан','өзін кішірейтпеген әр жан'),('Num','Жандарыңды қинаңдар','Өздеріңді кішірейтіңдер'),('Num','Әйелдің жанын қинау туралы','Әйелдің өзін кішірейту туралы'),('Psa','оразамен жанымды қинадым','оразамен өзімді кішірейттім'),('Isa','жандарымызды қинадық','өзімізді кішірейттік'),('Isa','адам жанын қинайтын күн','адам өзін кішірейтетін күн')],
'ky':[('Lev','жаныңарды кыйнагыла','өзүңөрдү төмөндөткүлө'),('Lev','жанын кыйнабаган ар бир жан','өзүн төмөндөтпөгөн ар бир жан'),('Num','жаныңарды кыйнагыла','өзүңөрдү төмөндөткүлө'),('Num','Жанын кыйноо үчүн','Өзүн төмөндөтүү үчүн'),('Psa','жанымды орозо менен кыйнадым','өзүмдү орозо менен төмөндөттүм'),('Isa','жаныбызды кыйнадык','өзүбүздү төмөндөттүк'),('Isa','адам жанын кыйнаган күн','адам өзүн төмөндөткөн күн')],
'tg':[('Lev','ҷонҳои худро ранҷ диҳед','худро фурӯтан созед'),('Lev','худро ранҷ надиҳад','худро фурӯтан насозад'),('Num','ҷонҳои худро ранҷ диҳед','худро фурӯтан созед'),('Num','барои ранҷ додани ҷон аст','барои фурӯтан сохтани худ аст'),('Psa','ҷони худро бо рӯза ранҷ медодам','худро бо рӯза фурӯтан месохтам'),('Isa','Ҷонҳои худро ранҷ додем','Худро фурӯтан сохтем'),('Isa','одам ҷони худро ранҷ диҳад','одам худро фурӯтан созад')],
'tk':[('Lev','janlaryňyzy kiçeldiň','özüňizi kiçeldiň'),('Lev','Janlaryňyzy kiçeldiň','Özüňizi kiçeldiň'),('Num','Janlaryňyzy kiçeldiň','Özüňizi kiçeldiň'),('Num','Janyny kiçeltmek','Özüni kiçeltmek'),('Psa','janymy agyz beklemek bilen kiçeltdim','özümi agyz beklemek bilen kiçeltdim'),('Isa','janymyzy kiçeltdik','özümizi kiçeltdik'),('Isa','adamyň janyny kiçeldýän güni','adamyň özüni kiçeldýän güni')]}
J={
'kk':[(r'мерейтой жыл','азаттық жыл'),(r'Мерейтой жыл','Азаттық жыл'),(r'мерейтойдан','азаттық жылынан'),(r'мерейтойда','азаттық жылында'),(r'Мерейтойда','Азаттық жылында'),(r'мерейтойы','азаттық жылы'),(r'мерейтой(?!\w)','азаттық жылы')],
'ky':[('Юбилей жыл','эркиндик жыл'),('Юбилейден','эркиндик жылынан'),('Юбилейде','эркиндик жылында'),('Юбилейи','эркиндик жылы'),(r'Юбилей(?!\w)','эркиндик жылы')],
'tg':[('дар ин соли юбил','дар ин соли озодӣ'),('соли юбил','соли озодӣ'),('юбили банӣ','соли озодии банӣ'),(r'юбил(?!\w)','соли озодӣ')],
'tk':[('ýubileý ýyl','azatlyk ýyl'),('Ýubileý ýyl','Azatlyk ýyl'),('ýubileýden','azatlyk ýylyndan'),('ýubileýdir','azatlyk ýylydyr'),('ýubileýde','azatlyk ýylynda'),('Ýubileýde','Azatlyk ýylynda'),('ýubileýi','azatlyk ýyly'),(r'ýubileý(?!\w)','azatlyk ýyly')]}
def cap(t):  # sentence starts
    return re.sub(r'(^|[.!?»”]\s+|«|„)(эркиндик жыл)',lambda m:m[1]+m[2][0].upper()+m[2][1:],t)
C=[(r'kuşlylardan','efiopiýalylardan'),(r'kuşlylaryň','efiopiýalylaryň'),(r'kuşlylary','efiopiýalylary'),(r'kuşlylar','efiopiýalylar'),(r'kuşlular','efiopiýalylar'),(r'kuşlynyň','efiopiýalynyň'),(r'kuşlyny','efiopiýalyny'),(r'kuşla(?!\w)','efiopiýala'),(r'kuşly(?!\w)','efiopiýaly')]
def cush(t):
    for a,b in C:
        t=re.sub(r'(?<!\w)'+a,b,t);t=re.sub(r'(?<!\w)'+a[0].upper()+a[1:],b[0].upper()+b[1:],t)
    return t
CY={'Ezr','Dan','2Ch','Isa'}
def cyrus(b,c,v,t):
    if b=='Isa':
        if (c,v) not in(('44','28'),('45','1'),('45','13')):return t
        t=t.replace('Patyşa Kir hakda','Kiros hakda').replace('patyşa Kire','Kirosa').replace('patyşa Kiri','Kirosy')
        return t
    return re.sub(r'(?<!\w)Kir(iň|e|i)?(?!\w|-)',lambda m:'Kiros'+{'iň':'yň','e':'a','i':'y',None:''}[m[1]],t)
log=[]
for l in('kk','ky','tg','tk'):
    bs={'Lev','Num','Psa','Isa'}|({f.split('/')[-1][:-5] for f in glob.glob(D+'tklv/*.json') if 'notes' not in f and re.search(r'[Kk]uş|Kir',open(f).read())} if l=='tk' else set())
    used=[0]*len(A[l])
    for b in sorted(bs):
        f=f'{l}lv/{b}.json';raw=live(f);d=json.loads(raw)
        fmt=next(s for s in((',',':'),(', ',': ')) if json.dumps(d,ensure_ascii=False,separators=s)==raw.strip())
        ch=0
        for c in d:
            for v,t in d[c].items():
                o=t
                for i,(bk,x,y) in enumerate(A[l]):
                    if bk==b and x in t:t=t.replace(x,y);used[i]+=1
                if b in('Lev','Num'):
                    p=t
                    for x,y in J[l]:t=re.sub(r'(?<!\w)'+x,y,t)
                    if l=='ky' and p!=t:t=cap(t)
                if l=='tk':
                    t=cush(t)
                    if b in CY:t=cyrus(b,c,v,t)
                    if (b,c,v)==('Jer','38','7'):t=t.replace('Kuş ýurdundan bolan agta','efiopiýaly agta')
                if t!=o:d[c][v]=t;ch+=1;log.append((l,b,c+':'+v,o,t))
        if ch:put(f,raw,json.dumps(d,ensure_ascii=False,separators=fmt))
    print(l,'unused',[A[l][i] for i,u in enumerate(used) if not u])
W={'2022-12-18-2-kings-16-2-chronicles-28':{'ky':[('Юбилей жылы','эркиндик жылы')],'tg':[('соли юбил','соли озодӣ')],'tk':[('ýubileý','azatlyk ýyly')]},
 '2021-07-04-2-samuel-17-18':{'tk':'cush'}}
for s in('2019-03-31-haggai-1-2','2024-11-17-john-2','2019-01-13-micah-2-7','2019-01-20-micah-4-7'):W[s]={'tk':'kir'}
for s,q in W.items():
    for l,r in q.items():
        f=f'data/outlines/{l}/lessons~{s}.html';raw=live(f);t=raw
        if r=='cush':t=cush(t)
        elif r=='kir':t=re.sub(r'(?<!\w)Kir(iň)?(?!\w|-)',lambda m:'Kiros'+('yň' if m[1] else ''),t)
        else:
            for a,b in r:t=t.replace(a,b)
        print(f,t!=raw);put(f,raw,t) if t!=raw else None
json.dump(log,open('/home/claude/ch26/log.json','w'),ensure_ascii=False)
open('/home/claude/ch26/list','w').write('\n'.join(sorted(out))+'\n')
print(len(log),len(out))
def win(o,t):
    i=0
    while o[i:i+1]==t[i:i+1] and i<len(o):i+=1
    j=0
    while j<min(len(o),len(t))-i and o[-1-j]==t[-1-j]:j+=1
    return t[max(0,i-22):len(t)-j+22]
for x in log:print(x[0],x[1],x[2],win(x[3],x[4])[:150])
