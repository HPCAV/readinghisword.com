import json,re,html,os,glob,collections,random
H='/home/claude/';O=json.load(open('rows.json'));e=html.escape
PAR={'hi':('दिखाएँ:','अनुवाद और अंग्रेज़ी','केवल अनुवाद','हिन्दी (हमारा अनुवाद)','अंग्रेज़ी पाठ'),
'te':('చూపించు:','అనువాదం, ఇంగ్లీషు','అనువాదం మాత్రమే','తెలుగు (మా అనువాదం)','ఇంగ్లీషు పాఠం'),
'ta':('காட்டு:','மொழிபெயர்ப்பும் ஆங்கிலமும்','மொழிபெயர்ப்பு மட்டும்','தமிழ் (எங்கள் மொழிபெயர்ப்பு)','ஆங்கில உரை'),
'ko':('보기:','번역과 영어','번역만','한국어 (우리 번역)','영어 본문')}
def one(q):
    l=[y.strip() for y in q.split('\n') if y.strip()]
    if len(l)>1 and max(map(len,l))<130:return '<p class="verse">'+'<br>'.join(map(e,l))+'</p>'
    return ''.join('<p>'+re.sub(r'^(I{1,3}V?|IV|V|VI{0,3})\. ',r'<b>\1.</b> ',e(x))+'</p>' for x in l)
W=re.compile(r'[£{}<>^~|\\§•■►*]|\w[&%$#@!?;:/(]\w|[a-z][A-Z][a-z]|\d[a-z]{3}')
def garble(E):
    t=' '.join(E);n=len(t.split());return 1000*len(W.findall(t))/max(n,1)
out=[];skip=collections.defaultdict(list)
for l in O:
    s=dict(zip(('show','both','only','h_tr','h_en'),PAR[l]))
    for i,R in O[l].items():
        sl=i if '-' in i else 'spurgeon-'+i;f=H+f'{l}srm/site/{l}/{sl}.html';pg=open(f).read()
        E=[x for r in R for x in r[2]]
        g=garble(E)
        if i in('1006','1024','1199','1234') or g>4:skip[l].append((i,round(g,1)));continue
        a=pg.index('<div class="sermon-body">');b=pg.index('</div>',a);body=pg[a+25:b]
        ps=re.findall(r'<p[ >].*?</p>',body,re.S)
        assert len(ps)==R[-1][1] if R[-1][1] else 1,(l,i,len(ps),R[-1])
        assert ''.join(ps)==re.sub(r'\s*\n\s*','',body) or ''.join(re.sub(r'\n','',p) for p in ps)==body.replace('\n',''),(l,i)
        o=['<input type="checkbox" id="tr-only" class="par-chk">',f'<p class="par-bar"><span>{e(s["show"])}</span> <label for="tr-only" class="par-both">{e(s["both"])}</label> <label for="tr-only" class="par-only">{e(s["only"])}</label></p>','<div class="sermon-body par">',f'<div class="par-row par-head" aria-hidden="true"><div>{e(s["h_tr"])}</div><div>{e(s["h_en"])}</div></div>']
        for t0,t1,en in R:o.append(f'<div class="par-row"><div>{"".join(ps[t0:t1])}</div><div lang="en">{"".join(map(one,en))}</div></div>')
        o.append('</div>');pg=pg[:a]+'\n'.join(o)+pg[b+6:]
        pg=re.sub(r'sermons\.css\?v=\w+','sermons.css?v=20261225pt1',pg)
        q=f'sermons/{l}/{sl}.html';open(H+'rhw/demo/'+q,'w').write(pg);out.append(q)
open('slist','w').write('\n'.join(out)+'\n');print(len(out),{k:v for k,v in skip.items()})
random.seed(8)
for l in('ko','hi'):
    for i in random.sample([k for k in O[l] if '-' not in k],3):
        R=O[l][i];n=len(R)
        for k in(n//4,n//2,3*n//4):
            t0,t1,en=R[k];ps=re.findall(r'<p[ >].*?</p>',open(H+f'{l}srm/site/{l}/spurgeon-{i}.html').read().split('class="sermon-body">')[1],re.S)
            print(l,i,k,'|',re.sub('<[^>]+>','',' '.join(ps[t0:t1]))[:110],'||',' '.join(en)[:130].replace('\n','/'))
