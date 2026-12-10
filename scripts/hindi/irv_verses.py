import json,re,sys
D='/home/claude/rhw/demo/irv/'
C={}
def g(b,c,v):
    if b not in C: C[b]=json.load(open(D+b+'.json'))
    return re.sub(r'\s*\([^)]*\d+:\d+[^)]*\)','',C[b][str(c)][str(v)]).strip()
for r in sys.argv[1:]:
    b,cv=r.split('.',1); c,vs=cv.split(':'); a,_,z=vs.partition('-'); z=z or a
    print(r,' '.join(g(b,c,v) for v in range(int(a),int(z)+1)))
