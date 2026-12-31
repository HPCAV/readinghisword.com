import pickle,re,json
from PIL import Image,ImageDraw,ImageFont
F=pickle.load(open('final.pkl','rb')); auto,sus=pickle.load(open('sus.pkl','rb')); A=pickle.load(open('arts.pkl','rb'))
from heads2 import key
LN={key(l):l for a in A for l in a['l']}; S={w:v for w,v,_ in sus}; AU=dict(auto); res={}; T=[]; n=0
FXW={}
for a in F:
    for l in a['l']:
        ln=LN[l['k']]; 
        for w in re.findall('[\u1200-\u135a]+',l['t']):
            if w in AU: FXW[(l['k'],w)]=AU[w]
            elif w in S:
                op=' '.join(x for r in ln['r'] if len(r)>2 for x in r[2])
                if S[w] in re.findall('[\u1200-\u135a]+',op): FXW[(l['k'],w)]=S[w]; n+=1
                else: res.setdefault(l['k'],[]).append(w)
print(len(AU),n,len(res)); pickle.dump(FXW,open('fxw.pkl','wb'))
GG=json.load(open('gut.json')); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15); per=96; im=None; cache={}; txt={l['k']:l['t'] for a in F for l in a['l']}; ks=sorted(res)
for i,k in enumerate(ks):
    l=LN[k]; p=l['p']; m=cache.get(p) or Image.open(f'pg/p-{p:03d}.png').convert('L'); cache={p:m}; W,H=m.size; g=GG[str(p)]; x0=int(W*.15) if l['c']==0 else g; x1=g if l['c']==0 else int(W*.86); y=int(H*.078)+l['y']/2
    s,j=divmod(i,per)
    if j==0:
        if im: im.save(f'sh/w{s-1:02d}.png')
        im=Image.new('L',(1400,48*31+4),255); dr=ImageDraw.Draw(im)
    col,row=divmod(j,48); im.paste(m.crop((x0+10,int(y-6),x1,int(y+24))).crop((0,0,652,30)),(col*702+46,row*31+2)); dr.text((col*702+2,row*31+8),str(i),font=f,fill=0)
    t=txt[k]
    for w in set(res[k]): t=re.sub(rf'(?<![\u1200-\u135a]){w}(?![\u1200-\u135a])',f'⟦{w}⟧',t)
    T.append(f'{i}\t{t}\t{" ".join(S[w] for w in res[k])}')
im.save(f'sh/w{(len(ks)-1)//per:02d}.png'); open('words.txt','w').write('\n'.join(T)+'\n'); pickle.dump(ks,open('wk.pkl','wb'))
