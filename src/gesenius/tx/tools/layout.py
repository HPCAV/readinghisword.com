import sys
from PIL import Image
import numpy as np
def layout(path):
    im=Image.open(path).convert('L'); a=np.array(im)<128
    H,W=a.shape
    rows=a.sum(1); cols=a.sum(0)
    # text block: rows/cols with ink
    ys=np.where(rows>W*0.01)[0]; xs=np.where(cols>H*0.01)[0]
    y0,y1=ys[0],ys[-1]; x0,x1=xs[0],xs[-1]
    # gutter: min ink column in middle region
    mid=cols[int(W*0.4):int(W*0.6)]
    # find widest run of low-ink columns
    low=mid<H*0.003
    best=(0,0);s=None
    for i,v in enumerate(list(low)+[False]):
        if v and s is None: s=i
        if not v and s is not None:
            if i-s>best[1]-best[0]: best=(s,i)
            s=None
    g0=best[0]+int(W*0.4); g1=best[1]+int(W*0.4)
    return dict(W=W,H=H,x0=int(x0),x1=int(x1),y0=int(y0),y1=int(y1),g0=g0,g1=g1)
if __name__=='__main__':
    for p in sys.argv[1:]: print(p,layout(p))
