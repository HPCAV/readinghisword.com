import pickle,re,os
from PIL import Image,ImageDraw,ImageFont
A,D=pickle.load(open('doubt.pkl','rb')); GG=__import__('json').load(open('gut.json')); os.makedirs('sh',exist_ok=True)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15); per=64; im=None; cache={}
def page(p):
    if p not in cache: cache.clear(); cache[p]=Image.open(f'pg/p-{p:03d}.png').convert('L')
    return cache[p]
T=[]
for k,(ai,li) in enumerate(D):
    l=A[ai]['l'][li]; p=l['p']; m=page(p); W,H=m.size; g=GG[str(p)]; x0=int(W*.15) if l['c']==0 else g; x1=g if l['c']==0 else int(W*.86)
    y=int(H*.078)+l['y']/2; c=m.crop((x0+10,int(y-7),x1,int(y+27)))
    s,i=divmod(k,per)
    if i==0:
        if im: im.save(f'sh/{s-1:02d}.png')
        im=Image.new('L',(1400,32*36+4),255); dr=ImageDraw.Draw(im)
    col,row=divmod(i,32); im.paste(c.crop((0,0,652,34)),(col*702+46,row*36+2)); dr.text((col*702+2,row*36+10),str(k),font=f,fill=0)
    T.append(f"{k}\t"+' '.join(('⟦'+r[0]+'⟧' if j in l['sus'] else r[0]) for j,r in enumerate(l['r']))+('\t(ref)' if 'ref' in l['sus'] else ''))
im.save(f'sh/{(len(D)-1)//per:02d}.png'); open('doubt.txt','w').write('\n'.join(T)+'\n'); print(len(D),'lines')
