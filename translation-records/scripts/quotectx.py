import sys,json,re,html,collections
l=sys.argv[1];K=f'/home/claude/agents/bible-{l}/';D='/home/claude/rhw/demo/data/'
for L in open(K+'tools/quotes.tsv'):
    b,c,v,f,k=L.rstrip('\n').split('\t')
    o=json.load(open(K+f'before_listen/{b}.json'))[c][v];n=json.load(open(K+f'out/{l}/{b}.json'))[c][v]
    raw=open(D+f).read()
    toks=[(m.group(0).lower(),m.start(),m.end()) for m in re.finditer(r'\w+(?![^<>]*>)',raw)]
    w=re.findall(r'\w+',o.lower());nn=' '+' '.join(re.findall(r'\w+',n.lower()))+' '
    G={' '.join(w[i:i+5]) for i in range(len(w)-4)}
    G={g for g in G if ' '+g+' ' not in nn}
    hit=[i for i in range(len(toks)-4) if ' '.join(t[0] for t in toks[i:i+5]) in G]
    print(f'## {b} {c}:{v} | {f}\nOLD {o}\nNEW {n}')
    # clusters
    cl=[]
    for i in hit:
        if cl and i-cl[-1][1]<12: cl[-1][1]=i
        else: cl.append([i,i])
    for a,z in cl:
        s=toks[max(0,a-12)][1];e=toks[min(len(toks)-1,z+16)][2];print('   HAS',raw[s:e].replace('\n',' '))
