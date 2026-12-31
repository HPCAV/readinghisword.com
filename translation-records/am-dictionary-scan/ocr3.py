import subprocess,sys,os
from PIL import Image
import numpy as np
os.environ['OMP_THREAD_LIMIT']='1'
def cols(n):
    im=Image.open(f'pg/p-{n:03d}.png').convert('L'); a=np.array(im)<128; H,W=a.shape
    x0,x1=int(W*.15),int(W*.86); band=a[int(H*.085):int(H*.79)]
    mid=band[:,int(W*.42):int(W*.58)].sum(0)
    # gutter: quietest 14 px run or the rule between the columns
    k=np.convolve(mid,np.ones(9),'same'); g=int(W*.42)+int(k.argmin()); return im,g
def run(n):
    im,g=cols(n); W,H=im.size; out=''
    head=im.crop((int(W*.15),int(H*.045),int(W*.86),int(H*.08)))
    for j,b in enumerate(((int(W*.15),int(H*.078),g,int(H*.80)),(g,int(H*.078),int(W*.86),int(H*.80)))):
        c=im.crop(b); c=c.resize((c.width*2,c.height*2),Image.LANCZOS); f=f'tmp/t{n}-{j}.png'; c.save(f)
        t=subprocess.run(['tesseract',f,'-','--tessdata-dir','td','-l','amh','--psm','4','-c','tessedit_create_tsv=1','-c','tessedit_create_txt=0'],capture_output=True,text=True).stdout
        out+=t+'@@COL\n'; os.remove(f)
    open(f'o3b/{n:03d}.txt','w').write(out)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        if not os.path.exists(f'o3b/{n:03d}.txt'): run(n)
