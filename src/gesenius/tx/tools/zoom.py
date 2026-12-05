# usage: WORK=<same folder as crop.py> python3 zoom.py BAND[@DW] x0 y0 x1 y1 [BAND[@DW] x0 y0 x1 y1 ...]
# BAND@DW gives that band's display width; otherwise env DW or the default below. Output: $WORK/zoom.png
# coords = as displayed by Read for that band image (display width = min(width,2000)-ish; we compute from the
# reported display size: pass DISPLAY WIDTH via env DW if not default). Crops from the ORIGINAL scan at 3x and stacks.
import sys, json, os
from PIL import Image, ImageOps
WORK=os.environ.get('WORK','/home/claude/crops')
meta=json.load(open(WORK+'/meta.json'))
args=sys.argv[1:]; parts=[]
while args:
    band,x0,y0,x1,y1=args[:5]; args=args[5:]
    band,_,bdw=band.partition('@')
    m=meta[band]; a,t,b,u=m['box']; sc=m['scale']; W=m['size'][0]
    dw=float(bdw or os.environ.get('DW', min(W,2000) if W<=2000 else 2000)); f=W/dw/sc
    leaf=int(''.join(ch for ch in band if ch.isdigit())[:-1])
    im=Image.open(f'/home/claude/scans/n{leaf}.jpg').convert('L')
    c=im.crop((int(a+float(x0)*f),int(t+float(y0)*f),int(a+float(x1)*f),int(t+float(y1)*f)))
    c=ImageOps.autocontrast(c,cutoff=1); parts.append(c.resize((c.width*3,c.height*3),Image.LANCZOS))
Wd=max(p.width for p in parts); H=sum(p.height for p in parts)+10*len(parts)
out=Image.new('L',(Wd,H),255); y=0
for p in parts: out.paste(p,(0,y)); y+=p.height+10
out.save(WORK+'/zoom.png'); print(out.size)
