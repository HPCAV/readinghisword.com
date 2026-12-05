# usage: WORK=/home/claude/w<leaf> [GUTTER=x] python3 crop.py <leaf> [bands=4] [scale=2]
# WORK: private output folder (default /home/claude/crops; use your own when agents run in parallel).
# GUTTER: x of the column gap in the scan, if layout.py finds the wrong one (check that both columns are whole).
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from layout import layout
from PIL import Image, ImageFilter, ImageOps
leaf=int(sys.argv[1]); nb=int(sys.argv[2]) if len(sys.argv)>2 else 4; sc=float(sys.argv[3]) if len(sys.argv)>3 else 2
src=f'/home/claude/scans/n{leaf}.jpg'; L=layout(src)
im=Image.open(src).convert('L')
gm=int(os.environ['GUTTER']) if os.environ.get('GUTTER') else (L['g0']+L['g1'])//2
WORK=os.environ.get('WORK','/home/claude/crops')
cols={'L':(max(0,L['x0']-12),gm+6),'R':(gm-6,min(L['W'],L['x1']+12))}
y0=max(0,L['y0']-10); y1=min(L['H'],L['y1']+12); ov=70
h=(y1-y0)/nb
os.makedirs(WORK,exist_ok=True)
import json
mp=WORK+'/meta.json'
meta=json.load(open(mp)) if os.path.exists(mp) else {}
for c,(a,b) in cols.items():
    for i in range(nb):
        t=int(y0+i*h-(ov if i else 0)); u=int(y0+(i+1)*h+(ov if i<nb-1 else 0))
        cr=im.crop((a,t,b,u)); cr=ImageOps.autocontrast(cr,cutoff=1)
        cr=cr.resize((int(cr.width*sc),int(cr.height*sc)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,80,2))
        p=f'{WORK}/{leaf}{c}{i+1}.png'; cr.save(p); print(p,cr.size,(a,t,b,u)); meta[f'{leaf}{c}{i+1}']=dict(box=(a,t,b,u),scale=sc,size=cr.size)

json.dump(meta,open(mp,'w'))
