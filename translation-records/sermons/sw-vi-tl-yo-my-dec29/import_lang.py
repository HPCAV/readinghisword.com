import json,re,os,sys,glob
L,R=sys.argv[1:3]; B=f'/home/claude/srmgen/{L}'; os.makedirs(B+'/out',exist_ok=True)
S=json.load(open(f'/home/claude/srmgen/strings_{L}.json'))['T']
EN={"Genesis":"Gen","Exodus":"Exo","Leviticus":"Lev","Numbers":"Num","Deuteronomy":"Deu","Joshua":"Jos","Judges":"Jdg","Ruth":"Rut","1 Samuel":"1Sa","2 Samuel":"2Sa","1 Kings":"1Ki","2 Kings":"2Ki","1 Chronicles":"1Ch","2 Chronicles":"2Ch","Ezra":"Ezr","Nehemiah":"Neh","Esther":"Est","Job":"Job","Psalm":"Psa","Psalms":"Psa","Proverbs":"Pro","Ecclesiastes":"Ecc","Song of Solomon":"Sng","Song of Songs":"Sng","Isaiah":"Isa","Jeremiah":"Jer","Lamentations":"Lam","Ezekiel":"Ezk","Daniel":"Dan","Hosea":"Hos","Joel":"Jol","Amos":"Amo","Obadiah":"Oba","Jonah":"Jon","Micah":"Mic","Nahum":"Nam","Habakkuk":"Hab","Zephaniah":"Zep","Haggai":"Hag","Zechariah":"Zec","Malachi":"Mal","Matthew":"Mat","Mark":"Mrk","Luke":"Luk","John":"Jhn","Acts":"Act","Romans":"Rom","1 Corinthians":"1Co","2 Corinthians":"2Co","Galatians":"Gal","Ephesians":"Eph","Philippians":"Php","Colossians":"Col","1 Thessalonians":"1Th","2 Thessalonians":"2Th","1 Timothy":"1Ti","2 Timothy":"2Ti","Titus":"Tit","Philemon":"Phm","Hebrews":"Heb","James":"Jas","1 Peter":"1Pe","2 Peter":"2Pe","1 John":"1Jn","2 John":"2Jn","3 John":"3Jn","Jude":"Jud","Revelation":"Rev"}
TE=json.load(open('/home/claude/tesrm/list_te.json'))
TEM={x['no']:x for x in TE}
JS=re.compile(r'serviceWorker|navigator\.|function\s*\(|=>\s*\{|document\.|addEventListener|localStorage')
LIST=[]; n=0; dropped=[]
KIT=sys.argv[3] if len(sys.argv)>3 else f'/home/claude/sermkit/sermons-{L}-pack1/source/en'
def enparas(sid):
    f=f'{KIT}/{sid}.txt'
    if not os.path.exists(f): return {}
    return {int(m[1]):m[2].strip() for m in re.finditer(r'(?m)^¶(\d+) ?(.*(?:\n(?!¶).*)*)',open(f,encoding='utf-8').read())}
DROP={'spurgeon-1064':{1,2,3,4},'spurgeon-1234':{1,2,3,4,5},'spurgeon-0460':{2,4,8,14,15,16,17,18},'spurgeon-1896':{1},'spurgeon-0003':{25},'whitefield-0002':{8,25,26},'whitefield-0049':{13,31}}
if L in ('sw','vi','tl','yo','my'): DROP.pop('spurgeon-1064'); DROP.pop('spurgeon-0460',None); DROP.pop('spurgeon-1896',None)
TAG=re.compile(r'\[/?(?:p|div|blockquote|sermon-\w+|delivered|pager)(?: [^\]]*)?\] ?')
FOOT=re.compile(r"^(?:\[[^\]]*\] ?)?(?:Text: (?=[A-Z]).{0,400}?(?:1[789]|c\. )|←|This site's own code|“Thy word is a lamp unto my feet, and a light unto my path\.”(?:\s+Psalm 119:105.*)?$|Psalm 119:105 \(KJV\)$)")
LONE=re.compile(r'^(?:\d+|[IVX]+)\.$')
for x in TE:
    no=x['no']; sid=f'spurgeon-{no}' if '-' not in no else no
    f=f'{R}/{sid}.txt'
    if not os.path.exists(f): continue
    h={};paras=[];nums=[];pre=[];cur=None;EP=enparas(sid)
    for l in open(f,encoding='utf-8').read().split('\n'):
        m=re.match(r'^@(\w+) ?(.*)$',l)
        if m and cur is None and not pre and not paras: h[m.group(1)]=m.group(2); continue
        m=re.match(r'^¶(\d+) ?(.*)$',l)
        if m: paras.append(m.group(2)); nums.append(int(m.group(1))); cur=len(paras)-1; continue
        if not l.strip(): continue
        if cur is None: pre.append(l.strip())
        else: paras[cur]+='\n'+l
    body=[]
    pairs=[(p,'') for p in pre]+[(p,EP.get(k,'')) for p,k in zip(paras,nums) if k not in DROP.get(sid,())]
    # lines: a paragraph that holds several long lines is several paragraphs; short lines are verse
    ex=[]
    for p,q in pairs:
        pl=[y.strip() for y in p.split('\n') if y.strip()]; ql=[y.strip() for y in q.split('\n') if y.strip()]
        if len(ql)>1 and max(map(len,ql))>130:
            if len(pl)==len(ql): ex+=list(zip(pl,ql))
            else: ex.append((' '.join(pl),' '.join(ql)))
        else: ex.append((p,q))
    # everything from the page footer on (source line, pager, Psalm verse, CC0 line) is not sermon
    cut=next((i for i,(p,q) in enumerate(ex) if FOOT.search(q.strip())),None)
    if cut is not None: ex=ex[:cut]
    keep=[]
    for p,q in ex:
        if JS.search(p): dropped.append(sid); continue
        p=re.sub(r'\s*SermonIndex\.net \| (?:\w+\.? \d+|\d+-\w+)\s*',' ',TAG.sub('',p)).strip(); q=re.sub(r'\s*SermonIndex\.net \| Page \d+\s*',' ',TAG.sub('',q)).strip()
        if not p.strip(): continue
        if sid=='spurgeon-1239' and 'the bud of perfection' in q and len(q)>2500: q=q[:q.index('the bud of perfection')+len('the bud of perfection')]+'.'
        if sid=='spurgeon-2033' and q.endswith('in the latter day upon the'): q+=' earth.'
        if keep and (LONE.match(keep[-1][0].strip()) or (sid=='spurgeon-0460' and re.match(r'^(only\?|the elect to make)',q))):
            a,b=keep.pop(); p=a.strip()+' '+p; q=(b.strip()+' '+q) if (LONE.match(b.strip()) or sid=='spurgeon-0460') else (b+'\n'+q).strip()
        keep.append((p,q))
    body=[p for p,q in keep]; eng=[q for p,q in keep]
    _old=open(sorted(glob.glob(f'/home/claude/tesrm/out/{no}.p*.txt'))[0],encoding='utf-8').read(); r=re.search(r'^@ref (\S+)',_old,re.M).group(1)
    t=None
    if False:
      t=x['text']

    if t is None: pass
    elif '.' in t and ':' not in t: r=t
    else:
        t=t.split(';')[0].strip(); mm=re.match(r'^(.*?) (\d+):(\d+(?:[-–]\d+)?)',t); r=f"{EN.get(mm.group(1),mm.group(1))}.{mm.group(2)}.{mm.group(3).replace('–','-')}"
    out=[f"# {h.get('title','')}",f"@no {int(no) if '-' not in no else no}",f"@delivered {h.get('delivered','')}",f"> {h.get('text','')}",f"@ref {r}",'']
    for p in body:
        ls=[y for y in p.split('\n') if y.strip()]
        if not ls: continue
        out.append('\n'.join('| '+y.strip() for y in ls) if len(ls)>1 else ls[0].strip()); out.append('')
    json.dump(eng,open(f'{B}/out/{no}.en.json','w',encoding='utf-8'),ensure_ascii=False)
    open(f'{B}/out/{no}.p1.txt','w',encoding='utf-8').write('\n'.join(out)); n+=1
    meta=dict(x['meta']); meta.pop('series_te',None); lt=meta.pop('label_te',None)
    if lt:
        num=re.search(r'\d+',lt).group(0)
        meta['label']=(S['lab_essay'] if 'వ్యాసం' in lt else S['lab_chapter'] if 'అధ్యాయం' in lt else S['lab_sermon']).format(num)
    LIST.append({'no':no,'preacher':x['preacher'],'meta':meta})
json.dump(LIST,open(f'{B}/list_{L}.json','w'),ensure_ascii=False,indent=1)
print(L,'converted',n,'dropped JS paragraphs in',sorted(set(dropped)))
