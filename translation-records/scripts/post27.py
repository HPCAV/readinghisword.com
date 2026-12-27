# final touches on the helpers' texts, and Traditional Chinese (Taiwan) from Simplified
import glob,os,re,json,opencc,collections
K='/home/claude/sermkit/'
FIX={'ru':[('Уитфилд','Уайтфилд'),('Дж. Ч. Райл','Дж. К. Райл'),('Иппонийск','Гиппонск')],'uk':[],'zh':[('麦克谢恩','麦琴'),('麦克拉伦','麦拉伦')]}
os.makedirs('/home/claude/srmgen/in27',exist_ok=True)
FX={l:json.load(open(f'/home/claude/srmgen/rev/{l}-fix.json')) for l in FIX};cnt=collections.Counter();TWX=json.load(open('/home/claude/srmgen/rev/zhTW-fix.json'))
for l in FIX:
    o=f'/home/claude/srmgen/in27/{l}';os.makedirs(o,exist_ok=True)
    for f in glob.glob(K+f'sermons-{l}-pack1/out/{l}/*.txt'):
        t=open(f).read()
        for a,b in FIX[l]: t=t.replace(a,b)
        no=os.path.basename(f)[:-4].replace('spurgeon-','')
        for a,b,r in FX[l]:
            if a.replace('spurgeon-','')==no:
                if b in t: t=t.replace(b,r);cnt[l]+=1
                else: print('not found',l,a,b[:40])
        t=re.sub(r'(?m)^¶\d+ —\s*$\n?','',t)
        if no=='1024': t=t.replace(' Братья, молитесь!','').replace('弟兄们——','')
        if l=='uk': t=t.replace('\u0301','')
        open(o+'/'+os.path.basename(f),'w').write(t)
c=opencc.OpenCC('s2tw');D='/home/claude/rhw/demo/';SEG={}
sp=re.compile(r'[，。；：！？、「」『』（）\s―─“”‘’]+')
for f in glob.glob(D+'cuvs/*.json'):
    p=D+'cuvt/'+os.path.basename(f)
    if 'notes' in f or not os.path.exists(p): continue
    a=json.load(open(f));b=json.load(open(p))
    for ch in a:
        for v in a[ch]:
            x=[y for y in sp.split(a[ch][v]) if y];z=[y for y in sp.split(b.get(ch,{}).get(v,'')) if y]
            if len(x)==len(z):
                for i,j in zip(x,z):
                    if len(i)==len(j)>=5 and c.convert(i)!=j: SEG[i]=j
print('segments',len(SEG))
TW=[('怀特菲尔德','懷特腓'),('希波的奥古斯丁','希坡的奧古斯丁')]
o='/home/claude/srmgen/in27/zh-TW';os.makedirs(o,exist_ok=True);n=0
for f in glob.glob('/home/claude/srmgen/in27/zh/*.txt'):
    t=open(f).read();out=[]
    for a,b in TW: t=t.replace(a,b)
    for part in re.split(r'([，。；：！？、「」『』（）\s“”‘’—…《》]+)',t):
        if part in SEG: out.append(SEG[part]);n+=1
        else: out.append(c.convert(part))
    t=''.join(out).replace('“','「').replace('”','」').replace('‘','『').replace('’','』')
    t=re.sub(r"(?<=[A-Za-z])』(?=[A-Za-z])","’",t).replace('·','‧').replace('裏','裡')
    for a,b in TWX: t=t.replace(a,b)
    # keep the English header lines as they were
    src=open(f).read()
    for k in('id','preacher','series'):
        m=re.search(rf'^@{k} .*$',src,re.M)
        if m: t=re.sub(rf'^@{k} .*$',lambda _:m.group(0),t,count=1,flags=re.M)
    open(o+'/'+os.path.basename(f),'w').write(t)
print('zh-TW',len(os.listdir(o)),'verse segments',n)

print(cnt)
