import re,json,html,glob,os,sys
LANG=sys.argv[1]
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),LANG)
D='/home/claude/rhw/demo'
SITE='https://readinghisword.com'
e=html.escape
DIR=LANG.lower()
_s=open('/home/claude/rhw/demo/i18n.js',encoding='utf-8').read(); _a=_s.index('/*PACKS*/')+9; _d=0; _i=_a
while True:
    if _s[_i]=='{': _d+=1
    elif _s[_i]=='}':
        _d-=1
        if not _d: break
    _i+=1
_P=json.loads(_s[_a:_i+1])
if LANG in _P: PACK=_P[LANG]; TB=PACK['books']; PSALM1=PACK.get('psalm',TB['Psa'])
else:
    _b=_s.index('es: {',_s.index('var BOOKS = {')); _e=_s.index('}',_b)
    TB=dict(re.findall(r'"?(\w+)"?: "([^"]+)"',_s[_b+5:_e])); PSALM1='Salmo'
EN={"Gen":"Genesis","Exo":"Exodus","Lev":"Leviticus","Num":"Numbers","Deu":"Deuteronomy","Jos":"Joshua","Jdg":"Judges","Rut":"Ruth","1Sa":"1 Samuel","2Sa":"2 Samuel","1Ki":"1 Kings","2Ki":"2 Kings","1Ch":"1 Chronicles","2Ch":"2 Chronicles","Ezr":"Ezra","Neh":"Nehemiah","Est":"Esther","Job":"Job","Psa":"Psalms","Pro":"Proverbs","Ecc":"Ecclesiastes","Sng":"Song of Songs","Isa":"Isaiah","Jer":"Jeremiah","Lam":"Lamentations","Ezk":"Ezekiel","Dan":"Daniel","Hos":"Hosea","Jol":"Joel","Amo":"Amos","Oba":"Obadiah","Jon":"Jonah","Mic":"Micah","Nam":"Nahum","Hab":"Habakkuk","Zep":"Zephaniah","Hag":"Haggai","Zec":"Zechariah","Mal":"Malachi","Mat":"Matthew","Mrk":"Mark","Luk":"Luke","Jhn":"John","Act":"Acts","Rom":"Romans","1Co":"1 Corinthians","2Co":"2 Corinthians","Gal":"Galatians","Eph":"Ephesians","Php":"Philippians","Col":"Colossians","1Th":"1 Thessalonians","2Th":"2 Thessalonians","1Ti":"1 Timothy","2Ti":"2 Timothy","Tit":"Titus","Phm":"Philemon","Heb":"Hebrews","Jas":"James","1Pe":"1 Peter","2Pe":"2 Peter","1Jn":"1 John","2Jn":"2 John","3Jn":"3 John","Jud":"Jude","Rev":"Revelation"}
ALIAS={'Nah':'Nam','Joe':'Jol','Eze':'Ezk','Mar':'Mrk','Joh':'Jhn','Phi':'Php','Jam':'Jas','Son':'Sng','Sol':'Sng'}
_S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'strings_{LANG}.json'),encoding='utf-8'))
T=_S['T']
SEP='、' if LANG[:2]=='zh' else '، ' if LANG in ('ar','ug') else ', '
ARW=('→','←') if LANG in ('ar','ug') else ('←','→')
tpl=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'tpl_{LANG}.html'),encoding='utf-8').read()
PAR=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'parallel.json'),encoding='utf-8'))[LANG]
TFIX=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'titles_fix.json'),encoding='utf-8'))
STOP={'my':'။','am':'።','bn':'।','zh':'。','zh-TW':'。'}.get(LANG,'.')
RTL=LANG in('ar','ug')
BRAND=html.unescape(re.search(r'<title>(.*?)</title>',tpl).group(1)).split(' — ')[-1].strip()
BIO=lambda p,t:'' if LANG=='my' else f'<a href="/study/preachers/{DIR}/{p}.html">{t}</a> · '
NAVS=re.search(r'<a [^>]*href="/%s/sermons/"[^>]*>(.*?)</a>'%DIR,tpl).group(1)
HEAD=tpl[:tpl.index('<main')]; FOOT=tpl[tpl.index('</main>'):]
HEAD=re.sub(r'<link rel="alternate"[^\n]*\n','',HEAD)
HEAD=HEAD.replace('</head>','<link rel="stylesheet" href="/study/sermons/sermons.css?v=20261225pt1">\n<style>.sermon-page .sermon-body p{hyphens:manual}.sermon-page .study-links{margin-bottom:1.2em}</style>\n</head>',1)
def head(title,desc,canon,alt_en=None,noindex=False):
    h=re.sub(r'<title>.*?</title>',f'<title>{e(title)} — {e(BRAND)}</title>',HEAD)
    h=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{e(desc)}">',h)
    alt=f'\n<link rel="alternate" hreflang="{LANG}" href="{canon}">'+(f'\n<link rel="alternate" hreflang="en" href="{alt_en}">' if alt_en else '')
    h=re.sub(r'<link rel="canonical" href="[^"]*">',('<meta name="robots" content="noindex">\n' if noindex else '')+f'<link rel="canonical" href="{canon}">'+alt,h)
    return h

# ---- data ----
LIST=json.load(open(os.path.join(HERE,f'list_{LANG}.json'),encoding='utf-8'))
META={x['no']:x['meta'] for x in LIST}
ORDER={x['no']:i for i,x in enumerate(LIST)}
PR=_S['PR']
def preacher(sid): return META[sid].get('preacher') or ('spurgeon' if '-' not in sid else sid.rsplit('-',1)[0])
def slug(sid): return f'spurgeon-{sid}' if '-' not in sid else sid
def teref(r):
    b,_,cv=r.partition('.'); b=ALIAS.get(b,b); cv=cv.replace('.',':')
    tb=PSALM1 if b=='Psa' else TB[b]
    return f'{tb} {cv}', f'{EN[b]} {cv}'
def parts(sid): return sorted(glob.glob(os.path.join(HERE,f'out/{sid}.p*.txt')),key=lambda f:int(re.search(r'\.p(\d+)\.txt$',f).group(1)))
def parse(sid):
    txt='\n'.join(open(f).read() for f in parts(sid))
    d={'paras':[]}
    for blk in re.split(r'\n\s*\n',txt.strip()):
        lines=blk.strip().split('\n')
        if lines[0].startswith('# '):
            d['title']=lines[0][2:].strip()
            for l in lines[1:]:
                if l.startswith('@'): k,_,v=l[1:].partition(' '); d[k]=v.strip()
                elif l.startswith('> '): d['text']=l[2:].strip()
            continue
        if all(l.startswith('| ') for l in lines): d['paras'].append(('verse',[l[2:] for l in lines])); continue
        if lines[0].startswith('[note] '): d['paras'].append(('note',[blk.strip()[7:]])); continue
        d['paras'].append(('p',[' '.join(lines)]))
    for k in ('title','text','ref'):
        if k not in d: raise SystemExit(f'{sid}: header block is missing "{k}"')
    if sid in TFIX and LANG in TFIX[sid]: d['title']=TFIX[sid][LANG]
    teref(d['ref'])   # fail early on a bad @ref
    return d
def one(kind,ls):
    if kind=='verse': return '<p class="verse">'+'<br>'.join(e(l) for l in ls)+'</p>'
    if kind=='note': return f'<p><i>{e(ls[0])}</i></p>'
    t=e(ls[0]); t=re.sub(r'^(I{1,3}V?|IV|V|VI{0,3})\. ',r'<b>\1.</b> ',t); return f'<p>{t}</p>'
def body_html(d,sid):
    f=os.path.join(HERE,f'out/{sid}.en.json'); en=json.load(open(f,encoding='utf-8')) if os.path.exists(f) else []
    if sid in ('1006','1024','1199','1234'): en=[]   # the scan's English is too badly read to stand beside the translation
    if len(en)!=len(d['paras']) or not any(en):
        print('no parallel text:',sid,len(en),len(d['paras'])); return ['<div class="sermon-body">']+[one(k,ls) for k,ls in d['paras']]+['</div>']
    out=['<input type="checkbox" id="tr-only" class="par-chk">',f'<p class="par-bar"><span>{e(PAR["show"])}</span> <label for="tr-only" class="par-both">{e(PAR["both"])}</label> <label for="tr-only" class="par-only">{e(PAR["only"])}</label></p>','<div class="sermon-body par">',f'<div class="par-row par-head" aria-hidden="true"><div>{e(PAR["h_tr"])}</div><div>{e(PAR["h_en"])}</div></div>']
    for (k,ls),q in zip(d['paras'],en):
        l=[y.strip() for y in q.split('\n') if y.strip()]
        r=one('verse' if len(l)>1 else 'p',l) if l else ''
        out.append(f'<div class="par-row"><div>{one(k,ls)}</div><div lang="en"'+(' dir="ltr"' if RTL else '')+f'>{r}</div></div>')
    out.append('</div>')
    return out
def site_path(u): return u[len(SITE):] if u.startswith(SITE+'/') else u

# ---- pages ----
def page(sid,d,prev,nxt):
    M=META[sid]; p=preacher(sid); P=PR[p]; sp=(p=='spurgeon')
    tr,er=teref(d['ref'])
    canon=f'{SITE}/study/sermons/{DIR}/{slug(sid)}.html'
    en_path=site_path(M['en']); en_full=SITE+en_path if en_path.startswith('/') else M['en']
    label=T['sermon_no'].format(int(sid)) if sp else M.get('label','')
    vol=f", {T['vol'].format(M['vol'])}" if M.get('vol') else ''
    if sp: title=f"{d['title']} ({P['short']}{SEP}{label})"; desc=T['sp_desc'].format(int(sid),tr)
    else: title=f"{d['title']} ({P['short']}{SEP}{label})" if label else f"{d['title']} ({P['short']})"; desc=T['sermon_desc'].format(P['name'],tr)
    out=[head(title,desc,canon,en_full)]
    out.append('<main class="wrap bio-page sermon-page">\n')
    out.append(f'<p class="crumbs"><a href="/study/">{T["study"]}</a> › <a href="./">{T["all"]}</a> › <a href="{p}.html">{e(P["list_title"])}</a></p>')
    out.append(f'<h1>{e(d["title"])}</h1>')
    dl=f'<br><span class="delivered">{e(d["delivered"])}</span>' if d.get('delivered') else ''
    if sp: out.append(f'<p class="sermon-meta"><b>{e(label)}</b> · {e(M["series_en"])}{vol}{dl}</p>')
    else: out.append(f'<p class="sermon-meta"><b>{e(P["name"])}</b>'+(f' · {e(label)}' if label else '')+f' · {e(M["series_en"])}{vol}{dl}</p>')
    out.append(f'<blockquote class="sermon-text"><p>{e(d["text"])}</p></blockquote>')
    out.append(f'<p class="study-links">{T["study_verse"]} <a href="/study/?ref={e(er)}">{e(tr)}</a> · <a href="{e(en_path)}" hreflang="en" lang="en">{T["read_en"]}</a></p>')
    out+=body_html(d,sid)
    if sp:
        u=e(en_path)
        src=T['en_local'].format(u) if (en_path.startswith('/')) else T['en_sc'].format(u) if 'spurgeon.org/' in en_path else T['en_ccel'].format(u)
        orig=T['sp_src'].format(e(M['series_en']),M['vol'])+' '+P['pd']+' '+src+STOP
    else:
        via=(' '+P['via']) if P.get('via') else ''
        orig=f'{e(P["name"])}, <cite lang="en">{e(M["series_en"])}</cite>{vol}{STOP} {P["pd"]} '+T['en_other'].format(e(en_path),P.get('en_text',T['en_other_default']))+STOP+via
    out.append(f'<p class="sermon-source">{T["source"]} {orig}<br>{T["ai"]}<br>{T["bible"]}</p>')
    lab=lambda x: T['no'].format(int(x[0])) if sp else x[1]
    pg=[f'<nav class="pager" aria-label="{T["pager_aria"]}">']
    pg.append(f'<a href="{slug(prev[0])}.html" rel="prev">{ARW[0]} {e(lab(prev))}</a>' if prev else '<span></span>')
    pg.append(f'<a href="{p}.html">{e(T["all_of"].format(P["list_title"]))}</a>')
    pg.append(f'<a href="{slug(nxt[0])}.html" rel="next">{e(lab(nxt))} {ARW[1]}</a>' if nxt else '<span></span>')
    out.append(''.join(pg)+'</nav>\n')
    out.append(FOOT)
    return '\n'.join(out)
def li(sid,d):
    tr,_=teref(d['ref'])
    if '-' not in sid:
        return f'<li><a href="spurgeon-{sid}.html">{e(d["title"])}</a> <span class="r">{e(tr)} · {T["no"].format(int(sid))}</span></li>'
    lab=META[sid].get('label')
    return f'<li><a href="{sid}.html">{e(d["title"])}</a> <span class="r">{e(tr)}'+(f' · {e(lab)}' if lab else '')+'</span></li>'
def index(groups):
    out=[head(T['idx_title'],T['idx_desc'],f'{SITE}/study/sermons/{DIR}/',noindex=not groups)]
    out.append(f'<main class="wrap bio-page sermon-index">\n<p class="crumbs"><a href="/study/">{T["study"]}</a> › <a href="/{DIR}/sermons/">{NAVS}</a></p>')
    out.append(f'<h1>{T["idx_title"]}</h1>')
    out.append(f'<p class="lede">{T["idx_lede"]}</p>')
    if not groups: out.append(f'<p class="r">{T["none_yet"]}</p>')
    else: out.append(f'<p class="r">{T["ai_short"]} {T["more"]}</p>')
    for p,items in groups:
        P=PR[p]
        out.append(f'<h2 id="{p}">{e(P["name"])} <span class="r">{e(P["dates"])}</span></h2>')
        out.append(f'<p class="r">{BIO(p,T["intro"])}<a href="{p}.html">{e(T["all_of"].format(P["list_title"]))}</a></p>')
        out.append('<ul class="sermons">'+''.join(li(s,d) for s,d in items)+'</ul>')
    out.append('\n'); out.append(FOOT)
    return '\n'.join(out)
def author_page(p,items):
    P=PR[p]
    eng='/study/sermons/' if p=='spurgeon' else f'/study/sermons/{p}.html'
    out=[head(T['in_lang'].format(P['list_title']),T['auth_desc'].format(P['name'],P['dates']),f'{SITE}/study/sermons/{DIR}/{p}.html',SITE+eng,noindex=not items)]
    out.append(f'<main class="wrap bio-page sermon-index">\n<p class="crumbs"><a href="/study/">{T["study"]}</a> › <a href="./">{T["all"]}</a></p>')
    out.append(f'<h1>{e(T["in_lang"].format(P["list_title"]))}</h1>')
    out.append(f'<p class="lede">{P["lede"]} {BIO(p,e(T["intro_of"].format(P["short"])))}<a href="{eng}" hreflang="en" lang="en">English</a></p>')
    if items:
        out.append(f'<p class="r">{T["ai_short"]}</p>')
        out.append('<ul class="sermons">'+''.join(li(s,d) for s,d in items)+'</ul>')
    else:
        out.append(f'<p class="r">{T["none_yet"]}</p>')
    out.append(f'<p><a href="./">{T["back_all"]}</a></p>\n')
    out.append(FOOT)
    return '\n'.join(out)

if __name__=='__main__':
    os.chdir(HERE)
    have={re.sub(r'\.p1\.txt$','',os.path.basename(f)) for f in glob.glob('out/*.p1.txt')}
    unknown=sorted(have-set(META))
    if unknown: print('WARNING: not in list_te.json, skipped:',unknown)
    ids=[i for i in have if i in META]
    byp={p:[] for p in PR}
    for s in ids: byp[preacher(s)].append(s)
    os.makedirs(f'site/{LANG}',exist_ok=True)
    for p in PR:
        # Spurgeon in number order (as in Hindi); others in list order
        byp[p].sort(key=(lambda s:int(s)) if p=='spurgeon' else (lambda s:ORDER[s]))
        its=[(s,parse(s)) for s in byp[p]]; byp[p]=its
        for i,(s,d) in enumerate(its):
            prev=(its[i-1][0],its[i-1][1]['title']) if i else None
            nxt=(its[i+1][0],its[i+1][1]['title']) if i+1<len(its) else None
            open(f'site/{LANG}/{slug(s)}.html','w').write(page(s,d,prev,nxt))
        open(f'site/{LANG}/{p}.html','w').write(author_page(p,its))
    open(f'site/{LANG}/index.html','w').write(index([(p,byp[p]) for p in PR if byp[p]]))
    print({p:[s for s,_ in v] for p,v in byp.items() if v} or 'no sermons yet')
