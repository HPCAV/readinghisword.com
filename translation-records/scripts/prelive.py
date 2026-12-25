import sys,os,json,subprocess
from concurrent.futures import ThreadPoolExecutor
l=sys.argv[1];K=f'/home/claude/agents/bible-{l}/';d=f'/home/claude/agents/live-{l}-now/';os.makedirs(d,exist_ok=True)
bs=json.load(open('/home/claude/agents/order66.json'))+['notes']
def g(b):
    for i in range(6):
        if subprocess.run(['curl','-sf','-m','60','--compressed','-o',d+b+'.json',f'https://readinghisword.com/study/{l}lv/{b}.json?z={31+i}']).returncode==0:return
    print('FAIL',b)
list(ThreadPoolExecutor(2).map(g,bs))
for b in bs:
    L=json.load(open(d+b+'.json'))
    for w in ('before_listen','out/'+l):
        p=K+w+'/'+b+'.json'
        if not os.path.exists(p):print('no',p);continue
        if json.load(open(p))!=L:print('differs',w,b)
print('compared',len(bs))
