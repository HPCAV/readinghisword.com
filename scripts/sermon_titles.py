# titles, preachers' names and numbers for the Study Tools' Sermons box, from the published index pages
import re,json,html,subprocess,os,sys
D='/home/claude/rhw/demo/';L=sys.argv[1:] or 'hi te ko ta es ar ug de fr it nl pl pt ht ln ha am bn ru uk zh zh-tw sw vi tl yo my'.split()
os.makedirs(D+'data/sermons/t',exist_ok=True);un=lambda x:html.unescape(re.sub('<[^>]+>','',x)).strip()
for l in L:
    f=D+f'sermons/{l}/index.html'
    if l in('hi','te','ko','ta'): t=subprocess.run(['curl','-sf','--compressed',f'https://readinghisword.com/study/sermons/{l}/index.html'],capture_output=True,text=True).stdout
    else: t=open(f).read()
    P={m[1]:un(m[2]) for m in re.finditer(r'<h2 id="([\w-]+)">(.*?)<span',t,re.S)}
    T={};N={};no=None
    for m in re.finditer(r'<li><a href="([^"]+)\.html">(.*?)</a>\s*<span class="r">(.*?)</span>',t,re.S):
        i=m[1];r=un(m[3]).split(' · ',1);T[i]=un(m[2])
        if len(r)>1:
            if i.startswith('spurgeon-'):
                q=re.sub(r'\d[\d,.٬]*','{0}',r[1],count=1)
                no=no or q
                if q!=no: N[i]=r[1]
            else: N[i]=r[1]
    ids=json.load(open(D+f'data/sermons/{l}.json')) if os.path.exists(D+f'data/sermons/{l}.json') else []
    live=json.loads(subprocess.run(['curl','-sf','--compressed',f'https://readinghisword.com/study/data/sermons/{l}.json'],capture_output=True,text=True).stdout or '[]')
    print(l,len(T),len(live),'missing',sorted(set(live)-set(T))[:4],'extra',sorted(set(T)-set(live))[:4],no,list(P.values())[:2],list(N.items())[:1],'digits-only titles',[k for k,v in T.items() if re.fullmatch(r'\W*\w{0,8}\W*[\d.,]+\W*\w*',v)][:5])
    json.dump({'p':P,'no':no or '{0}','t':T,'n':N},open(D+f'data/sermons/t/{l}.json','w'),ensure_ascii=False,separators=(',',':'))
