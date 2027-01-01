import json,re,sys,os,collections,difflib
exec(open('/home/claude/audit/st.py').read().split('heb=lambda')[0])
def al(l,k): return seg(open(f'{B}trl/{l}/{k}.html').read())
LS=sorted(os.listdir(B+'trl'))
def fi(k,sub):
  return [i for i,x in enumerate(EN[k]) if sub in x]
for k,sub in (('lessons~2026-07-12-gen-27','Isaac makes a request of Esau'),('lessons~2026-08-30-gen-30','asked Jacob to stay'),('lessons~2026-12-06-gen-41','gave Asenath')):
  i=fi(k,sub);print('##',k,i,[EN[k][j] for j in i])
  for l in LS:
    t=al(l,k); off=len(t)-len(EN[k]); print(l,t[i[0]][:150] if i and off==0 else ('off',off))
c=collections.Counter()
for l in LS:
  for k,e in EN.items():
    if not os.path.exists(f'{B}trl/{l}/{k}.html'): continue
    es=set(x for x in e if len(re.findall(r'[A-Za-z]{2,}',x))>4)
    for x in al(l,k):
      if x in es: c[(k,x[:90])]+=1
for a,b in c.most_common(40): print(b,a)
