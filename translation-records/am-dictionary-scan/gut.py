import numpy as np,json
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
def g(n):
    a=np.array(Image.open(f'pg/p-{n:03d}.png').convert('L'))<128; H,W=a.shape
    m=a[int(H*.085):int(H*.79),int(W*.42):int(W*.58)]
    k=np.convolve(m.sum(0),np.ones(9),'same')
    b=np.convolve(m.sum(0),np.ones(12),'same')
    return n,int(W*.42)+int(k.argmin()),int(k.min()),W
r=list(P(2).map(g,range(10,277))); med=np.median([x[1] for x in r]); print(med,r[0][3])
G={}
bad=[]
for n,x,m,W in r:
    par=[y[1] for y in r if y[0]%2==n%2 and abs(y[0]-n)<=8 and y[2]<60]; mm=int(np.median(par)) if par else int(med)
    if m>100 and abs(x-mm)>10: bad.append((n,x,mm,m)); x=mm
    G[n]=x
print(len(bad),' '.join(str(b[0]) for b in bad)); json.dump(G,open('gut.json','w'))
