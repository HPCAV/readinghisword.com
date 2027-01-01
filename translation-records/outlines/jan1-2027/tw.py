import json,sys
sys.path.insert(0,'/home/claude/zhtw_tools');sys.argv=['x'];import convert as C
B='/home/claude/audit/';z=json.load(open(B+'out/zh.json'));o={'gen44':{},'gen45':{},'fix':{}}
for nm,pf in(('gen44',{'Gen 44'}),('gen45',{'Gen 45'})):
  for i,x in z[nm].items():
    l=[];o[nm][i]=C.convert_seg(x,pf if i=='9' else set(),l)
    if l: print(nm,i,l)
for j,x in z['fix'].items(): o['fix'][j]=C.convert_seg(x,set(),[])
exec(open(B+'st3.py').read().split("if __name__")[0])
H=lambda h:[''.join(map(str,r)).strip() for r in prep.segments(S(h,'html.parser').article)]
zf={str(f[0]):f for f in json.load(open(B+'kit/zh.fix.json'))};fx=[]
for j,f in zf.items():
  a=al('zh',f[1]);i=a.index(f[2]);raw=open(f'{B}trl/zh-TW/{f[1]}.html').read();fx.append([int(j),f[1],al('zh-TW',f[1])[i],H(raw)[i]])
json.dump(fx,open(B+'kit/zh-TW.fix.json','w'),ensure_ascii=False);json.dump(o,open(B+'out/zh-TW.json','w'),ensure_ascii=False)
t={str(f[0]):f[3] for f in fx}
for j,x in o['fix'].items(): print(j,t[j][:120],'\n  =>',x[:160])
for i in '9 11 12 24 31 47'.split(): print(o['gen44'][i])
for i in '9 11 14 16 24 45'.split(): print(o['gen45'][i])
