import json,subprocess,sys,os,concurrent.futures as cf
B='/home/claude/audit/'
API=subprocess.run("grep -rhoE 'https://script.google.com/macros/s/[A-Za-z0-9_-]+/exec' /home/claude/readinghisword.com/build /home/claude/readinghisword.com/*.js /home/claude/readinghisword.com/.github | head -1",shell=True,capture_output=True,text=True).stdout.strip()
def g(u):
  for i in range(4):
    r=subprocess.run(['curl','-sL','--compressed','-m','60',u],capture_output=True,text=True).stdout
    if r.strip().startswith('{'): return json.loads(r)
  raise Exception(u+r[:200])
lib=g(API+'?action=library');json.dump(lib,open(B+'lib.json','w'),ensure_ascii=False)
L=[(s['title'],*l) for s in lib['series'] for l in s['lessons']]
print(len(L),'lessons; updated',lib.get('updated'),[k for k in lib])
for s in lib['series']: print(s['slug'],len(s['lessons']))
def f(l):
  d=g(API+'?action=lesson&id='+l[1]);json.dump(d,open(B+'en/'+l[1]+'.json','w'),ensure_ascii=False)
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(f,L))
for l in sorted(L,key=lambda x:x[5] or '')[-25:]: print(l[2:4],l[5])
for l in sorted(L,key=lambda x:x[2] or '')[-5:]: print('NEWEST',l[2:])
