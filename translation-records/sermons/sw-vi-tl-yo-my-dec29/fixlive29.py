# repairs in published sermons: 0066 advert, 0411 Knox, 1896 opening paragraph (starts from live copies)
import re,os,html
P='/home/claude/agents/new5/pages/';N='/home/claude/agents/new5/p1896/';D='/home/claude/rhw/demo/sermons/'
e=lambda s:html.escape(s,quote=False);out=[]
en=open(N+'en.txt').read().strip()
AD=re.compile(r'<p>Just Published, Price Twopence.*?1856\.</p>',re.S)
for l in 'am ar bn de es fr ha ht it ln nl pl pt ug ru uk zh zh-tw hi te ta ko'.split():
    # 66
    t=open(P+f'{l}-0066.html').read();a=t
    i=t.index('Just Published');s=t.rindex('<div class="par-row">',0,i)
    if l in('hi','te','ko'): t=AD.sub('',t)
    else:
        m=re.compile(r'<div class="par-row">.*?</div></div>\n?',re.S).match(t,s);assert 'Just Published' in m[0];t=t[:s]+t[m.end():]
    assert 'Just Published' not in t and len(a)-len(t)<1500,(l,len(a)-len(t))
    open(D+f'{l}/spurgeon-0066.html','w').write(t);out.append(f'sermons/{l}/spurgeon-0066.html')
    # 411
    t=open(P+f'{l}-0411.html').read();assert t.count('advice to Omit')==1;t=t.replace('advice to Omit','advice to Knox')
    for x,y in {'ru':[('наставлении Омиту','наставлении Ноксу')],'zh':[('奥米特','诺克斯')],'zh-tw':[('奧米特','諾克斯')]}.get(l,[]): assert x in t,(l,x);t=t.replace(x,y)
    open(D+f'{l}/spurgeon-0411.html','w').write(t);out.append(f'sermons/{l}/spurgeon-0411.html')
    # 1896
    if l in('hi','te','ta','ko'): continue
    t=open(P+f'{l}-1896.html').read();tr=open(N+l+'.txt').read().strip();assert '\n' not in tr and 'From nine till noon' not in t
    m=re.search(r'<div class="par-row"><div>.*?<div lang="en"( dir="ltr")?>',t,re.S)
    t=t[:m.start()]+f'<div class="par-row"><div><p>{e(tr)}</p></div><div lang="en"{m[1] or ""}><p>{e(en)}</p></div></div>\n'+t[m.start():]
    open(D+f'{l}/spurgeon-1896.html','w').write(t);out.append(f'sermons/{l}/spurgeon-1896.html')
open('/home/claude/srmgen/list29_fix','w').write('\n'.join(out)+'\n');print(len(out))
