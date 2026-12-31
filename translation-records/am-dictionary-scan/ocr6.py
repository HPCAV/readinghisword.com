import subprocess,sys,os,json
from PIL import Image
os.environ['OMP_THREAD_LIMIT']='1'
S=json.load(open('skew.json')); GG=json.load(open('gut.json'))
def run(n):
    v,ang,dx=S[str(n)]; im=Image.open(f'pg/p-{n:03d}.png').convert('L'); W,H=im.size; g=GG[str(n)]
    im=im.rotate(ang,center=(g,H*.44),fillcolor=255,resample=Image.BICUBIC); g+=dx if v<=110 else 0; out=''
    for j,b in enumerate(((int(W*.14),int(H*.078),g+1,int(H*.80)),(g-1,int(H*.078),int(W*.87),int(H*.80)))):
        c=im.crop(b); c=c.resize((c.width*2,c.height*2),Image.LANCZOS); f=f'tmp/s{n}-{j}.png'; c.save(f)
        out+=subprocess.run(['tesseract',f,'-','--tessdata-dir','td','-l','amh','--psm','4','-c','tessedit_create_tsv=1','-c','tessedit_create_txt=0'],capture_output=True,text=True).stdout+'@@COL\n'; os.remove(f)
    open(f'o6/{n:03d}.txt','w').write(out)
for n in map(int,sys.argv[1:]): run(n)
