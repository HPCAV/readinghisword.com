# final touches for sw vi tl yo my: review fixes, dropped "—" paragraphs, the opening of No. 1896
import glob,os,re,json,shutil,sys
K='/home/claude/sermkit/';N='/home/claude/agents/new5/p1896/'
for l in sys.argv[1:] or 'sw vi tl yo my'.split():
    S=f'/home/claude/srmgen/in29/{l}-src';shutil.rmtree(S,ignore_errors=True);shutil.copytree(K+f'sermons-{l}-pack1/source/en',S)
    en=open(N+'en.txt').read().strip();f=S+'/spurgeon-1896.txt';t=open(f).read();t=t.replace('\n¶2',f'\n¶1 {en}\n\n¶2',1);open(f,'w').write(t)
    f=S+'/spurgeon-0411.txt';t=open(f).read().replace('advice to Omit','advice to Knox');open(f,'w').write(t)
    o=f'/home/claude/srmgen/in29/{l}';shutil.rmtree(o,ignore_errors=True);os.makedirs(o)
    fx={}
    p=f'/home/claude/srmgen/rev/{l}-fix.json'
    for a,b,r in (json.load(open(p)) if os.path.exists(p) else print('NO FIX FILE',l) or []): fx.setdefault(a.replace('spurgeon-',''),[]).append((b,r))
    n=0
    for f in glob.glob(K+f'sermons-{l}-pack1/out/{l}/*.txt'):
        b=os.path.basename(f);i=b[:-4].replace('spurgeon-','');t=open(f).read()
        if b[0]=='_': continue
        for x,y in fx.pop(i,[]):
            if x in t: t=t.replace(x,y);n+=1
            else: print('not found',l,i,x[:50])
        t=re.sub(r'(?m)^¶\d+ —\s*$\n?','',t)
        if i=='1896' and os.path.exists(N+l+'.txt'): t=t.replace('\n¶2',f'\n¶1 {open(N+l+".txt").read().strip()}\n\n¶2',1)
        if i=='1024':
            e={'sw':' Ndugu zangu—','vi':' Thưa anh em,','tl':' Mga kapatid,','yo':' Ẹ̀yin ará,','my':' ညီအစ်ကိုတို့၊'}[l];q=t.rstrip();assert q.endswith(e),(l,q[-30:]);t=q[:-len(e)]+'\n'
        open(o+'/'+b,'w').write(t)
    print(l,len(os.listdir(o)),'fixes',n,'left over',list(fx))
