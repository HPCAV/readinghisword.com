import sys,random,subprocess,urllib.parse
from concurrent.futures import ThreadPoolExecutor
L=[x for x in open(sys.argv[1]).read().split('\n') if x];n=int(sys.argv[2]);random.seed(4);S=random.sample(L,min(n,len(L)))+[x for x in L if x in('app.js','index.html','data/lex/index.json')]
def g(f):
    for i in range(4):
        r=subprocess.run(['curl','-sf','-m','40','--compressed','-H','Accept-Encoding: gzip, br','https://readinghisword.com/study/'+urllib.parse.quote(f)],capture_output=True)
        if r.returncode==0:return None if r.stdout==open('/home/claude/rhw/demo/'+f,'rb').read() else 'DIFF '+f
    return 'FAIL '+f
b=[x for x in ThreadPoolExecutor(3).map(g,S) if x];print(len(S),'bad',len(b),b[:5])
