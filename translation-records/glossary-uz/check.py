import sys,re,unicodedata
from lib import *
N=lambda s:re.sub(r'[^\w]+',' ',s.replace('„','').replace('“','')).strip().lower()
E=load(sys.argv[1]); names={h for _,h,_ in HEAD.values()}|{e['h'] for e in E}; low={x.lower() for x in names}
err=0;w=[];seen=set()
def bad(e,m):
    global err; err+=1; print(e['id'],e['h'],':',m)
for e in E:
    t=e['t']
    if e['id'] in seen: bad(e,'id twice')
    seen.add(e['id'])
    if e['id'] not in HEAD: bad(e,'unknown id')
    refs=re.findall(r'\{([^}]*)\}',t)
    if len(refs)<2 and e['id'] in HEAD and HEAD[e['id']][0]!='H': bad(e,'fewer than 2 references')
    for r in refs:
        try: parse(r)
        except ValueError as x: bad(e,f'reference {{{r}}}: {x}')
    for m in re.finditer(r'«([^»]*)»(\s*\{([^}]*)\})?',t):
        q=m[1]
        if m[3]:
            try: T=N(' '.join(text(x) for x in parse(m[3])))
            except ValueError: continue
            if N(q) not in T: bad(e,f'quotation differs from the Bible text: «{q}» {{{m[3]}}}')
        elif len(q.split())>4: bad(e,f'long « » without a reference right after: {q[:60]}')
    for l in re.findall(r'\[\[([^\]|]*)',t):
        if l.lower() not in low: bad(e,f'link to no headword: {l}')
        if l==e['h']: bad(e,'links to itself')
    c=set(re.findall(r"['`‘’´—–\"*#<>_]",t+e['h']))
    if c: bad(e,'forbidden characters '+' '.join(c))
    if re.search(r'[а-яёА-ЯЁ]',t): bad(e,'Cyrillic')
    if re.search(r'\b(Alloh|Tangri|Xudovand)',t): bad(e,'forbidden name for God')
    if re.search(r'[oOgG]ʼ|(?<![oOgG])ʻ',t): bad(e,'wrong apostrophe: '+str(re.findall(r'\w*(?:[oOgG]ʼ|(?<![oOgG])ʻ)\w*',t)[:3]))
    if '(' in t and re.search(r'\(\s*\{',t): bad(e,'no parentheses around references')
    k=len(re.sub(r'\{[^}]*\}','',t).split()); w.append(k)
    if k<35: bad(e,f'too short, {k} words')
print(len(E),'entries;',sum(w),'words; average',sum(w)//max(1,len(w)),';',err,'errors')
