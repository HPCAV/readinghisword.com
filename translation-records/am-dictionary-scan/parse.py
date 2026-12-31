import re,glob,statistics as S,collections
def lines(n):
    out=[]
    for col,t in enumerate(open(f'o3b/{n:03d}.txt').read().split('@@COL')[:2]):
        L=collections.OrderedDict()
        for r in t.strip().split('\n')[1:]:
            c=r.split('\t')
            if len(c)<12 or c[0]!='5' or not c[11].strip(): continue
            k=tuple(map(int,c[2:5])); L.setdefault(k,[]).append((int(c[6]),int(c[7]),int(c[8]),int(c[9]),float(c[10]),c[11]))
        ls=[]
        for w in L.values():
            ls.append(dict(p=n,c=col,x=w[0][0],y=S.median(a[1] for a in w),x2=max(a[0]+a[2] for a in w),h=w[0][3],hm=S.median(a[3] for a in w),cf=S.mean(a[4] for a in w),w=[a[5] for a in w],cw=[a[4] for a in w],h0=[a[3] for a in w]))
        ls.sort(key=lambda l:l['y'])
        full=[l for l in ls if len(l['w'])>=4]
        if full:
            x0=S.median(l['x'] for l in full); x1=S.median(l['x2'] for l in full)
            for l in ls: l['in']=l['x']-x0; l['out']=x1-l['x2']
        else:
            for l in ls: l['in']=l['out']=0
        out+=ls
    return out
if __name__=='__main__':
    import sys
    for n in map(int,sys.argv[1:]):
        for l in lines(n): print(l['c'],int(l['in']),int(l['out']),l['h'],int(l['hm']),int(l['cf']),' '.join(l['w'])[:90])
