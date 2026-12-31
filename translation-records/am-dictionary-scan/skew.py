import numpy as np,json
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
GG=json.load(open('gut.json'))
def f(n):
    im=Image.open(f'pg/p-{n:03d}.png').convert('L'); W,H=im.size; g=GG[str(n)]
    s=im.crop((g-90,int(H*.08),g+90,int(H*.80))); best=None
    a0=np.array(s)<128; base=None
    for ang in np.arange(-1.6,1.61,.1):
        a=np.array(s.rotate(ang,fillcolor=255))<128; k=np.convolve(a.sum(0),np.ones(13),'same')[25:155]; v=int(k.min())
        if abs(ang)<.01: base=v
        if best is None or v<best[0]: best=(v,round(float(ang),2),int(k.argmin())+25-90)
    # ink cut by the present straight cut
    cut=int(a0[:,88:93].sum()); return n,cut,base,best
r=list(P(2).map(f,range(10,277))); bad=[x for x in r if x[1]>60]
print(len(bad)); print(bad[:70]); json.dump({x[0]:x[3] for x in r},open('skew.json','w'))
