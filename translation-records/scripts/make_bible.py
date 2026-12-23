#!/usr/bin/env python3
"""python3 make_bible.py <lang>  -> kit rhw-bible-<lang>/ (whole Bible, NT first)"""
import json,os,sys,shutil
L=sys.argv[1]; D='/home/claude/rhw/demo'
INFO={
 'uz':('Uzbek','Latin script (official 1995 alphabet: oʻ gʻ sh ch ng, with the proper ʻ and ʼ characters)','Xudo','Uzbek evangelical/Baptist churches (Uzbekistan)'),
 'kk':('Kazakh','Cyrillic script (the alphabet in everyday church use)','Құдай','Kazakh evangelical/Baptist churches (Kazakhstan)'),
 'ky':('Kyrgyz','Cyrillic script','Кудай','Kyrgyz evangelical/Baptist churches (Kyrgyzstan)'),
 'tg':('Tajik','Cyrillic script','Худо','Tajik evangelical/Baptist churches (Tajikistan)'),
 'tk':('Turkmen','Latin script (official 1993 alphabet: ä ç ž ň ö ş ü ý)','Hudaý','Turkmen evangelical/Baptist churches (Turkmenistan)'),
}
name,script,god,church=INFO[L]
K=f'/home/claude/biblekit/rhw-bible-{L}'; shutil.rmtree(K,ignore_errors=True)
meta=json.load(open(D+'/data/meta.json'))['books']
order=[b for b in meta if b['t']=='nt']+[b for b in meta if b['t']!='nt']
os.makedirs(K+'/source'); os.makedirs(f'{K}/out/{L}'); os.makedirs(K+'/tools')
syn={}; nv=0; plan=[]
for b in order:
    s=json.load(open(f"{D}/syn/{b['id']}.json")) if os.path.exists(f"{D}/syn/{b['id']}.json") else {}
    os.makedirs(f"{K}/source/{b['id']}")
    for c in range(1,b['chapters']+1):
        p=f"{D}/data/{b['slug']}/{c}.json"
        if not os.path.exists(p): continue
        x=json.load(open(p)); out=[f"@{b['id']} {c}"]
        for v in x['verses']:
            n=v['v']; t=v.get('texts',{}); nv+=1
            out.append(f"#{n}")
            if t.get('BSB'): out.append('BSB: '+t['BSB'])
            if t.get('KJV'): out.append('KJV: '+t['KJV'])
            r=s.get(str(c),{}).get(str(n))
            if r: out.append('SYN: '+r)
            w=v.get('words') or []
            if w: out.append('ORIG: '+' '.join(f"{q.get('g','')}[{q.get('gl','')}|{q.get('s','')}]" for q in w))
        open(f"{K}/source/{b['id']}/{c}.txt",'w',encoding='utf-8').write('\n'.join(out)+'\n')
    plan.append(f"{b['id']} ({b.get('en') or b['name']}, {b['chapters']} ch)")
open(K+'/order.txt','w').write('\n'.join(plan)+'\n')
json.dump({'lang':L},open(K+'/job.json','w'))
open(K+'/tools/check.py','w').write(r'''#!/usr/bin/env python3
"""python3 tools/check.py [Book]  — checks out/<lang>/<Book>.json against source/"""
import json,os,re,glob,sys
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L=json.load(open(K+'/job.json'))['lang']
CYR=L in ('kk','ky','tg'); bad=0; tot=0
for f in sorted(glob.glob(f'{K}/out/{L}/*.json')):
    B=os.path.basename(f)[:-5]
    if len(sys.argv)>1 and B not in sys.argv[1:]: continue
    try: d=json.load(open(f,encoding='utf-8'))
    except Exception as e: print(B,'invalid JSON',e); bad+=1; continue
    P=[]
    for sf in sorted(glob.glob(f'{K}/source/{B}/*.txt'),key=lambda s:int(os.path.basename(s)[:-4])):
        c=os.path.basename(sf)[:-4]; src=open(sf,encoding='utf-8').read()
        vs=re.findall(r'^#(\d+)$',src,re.M); syn=dict(re.findall(r'^#(\d+)\n(?:BSB: .*\n)?(?:KJV: .*\n)?SYN: (.*)$',src,re.M))
        if c not in d: continue
        for v in vs:
            tot+=1; t=d[c].get(v)
            if t is None: P.append(f'{c}:{v} missing'); continue
            if not t.strip() and len(src)>0: P.append(f'{c}:{v} empty')
            if re.search(r'\b(the|and|of|LORD|which)\b',t): P.append(f'{c}:{v} English left')
            if re.search(r'[\[\]{}]|\b(note|TODO|TBD)\b|\(\?',t,re.I): P.append(f'{c}:{v} brackets/note')
            if CYR and syn.get(v) and t.strip()==syn[v].strip(): P.append(f'{c}:{v} identical to Russian')
            if not CYR and re.search(r'[\u0400-\u04ff]',t): P.append(f'{c}:{v} Cyrillic in Latin-script text')
        for v in d[c]:
            if v not in vs: P.append(f'{c}:{v} extra verse')
    if P: bad+=1; print(B+': '+'; '.join(P[:10])+(f' (+{len(P)-10})' if len(P)>10 else ''))
print(f'checked {tot} verses, books with problems: {bad}')
''')
R=f"""# Kit: a new, free {name} Bible (`{L}`)

ReadingHisWord.com (Dick Clark's free Bible-study site) has no free {name} Bible: every existing one is copyrighted. Dick wants a new translation of the whole Bible into {name}, released to the public domain (CC0). You translate; you hand back a zip; you publish nothing.

## Sources (all public domain), one file per chapter: `source/<Book>/<ch>.txt`
Each verse: `#n`, then `BSB:` Berean Standard Bible, `KJV:` King James, `SYN:` Russian Synodal (for familiar regional terms), and `ORIG:` the Hebrew/Aramaic or Greek words with English gloss and Strong's number in brackets.
**Translate from the original (ORIG)**, using the BSB as your main guide to meaning and the KJV for traditional readings. Use the Russian Synodal only to see which terms readers in the region know.

## Output
`out/{L}/<Book>.json` (Book = the id in the source folder, e.g. `Mat`, `Gen`): `{{"1": {{"1": "verse text", "2": "..."}}, "2": {{...}}}}` — every verse number in the source, no extra ones, UTF-8. Write a whole chapter at a time; a book may be saved partly done.

## Rules
1. **A fresh translation.** Never reproduce or adapt any existing {name} Bible (Institute for Bible Translation, Bible Society or other) from memory; they are copyrighted. Do not copy the Russian Synodal either. Write your own text from the original.
2. Faithful and readable, close to the BSB's balance of accuracy and clarity: every clause of the original rendered, nothing added or explained. No footnotes, brackets, alternatives, notes or headings in the verse text.
3. {script}. Natural modern literary {name}, dignified, suitable for reading aloud in {church}. Terms friendly to evangelical Baptists.
4. God = {god} (record your choice of LORD/YHWH, Lord, Christ, Messiah, Holy Spirit, grace, faith, covenant, sin, repentance, baptism, church etc. in the glossary and keep it consistent across the whole Bible). Names of people and places: one consistent spelling each, recorded in the glossary.
5. Keep KJV verse numbering exactly as the source gives it.
6. Poetry and lists: plain sentences, no line breaks inside a verse.

## How to work
- Order: `order.txt` (New Testament first, Matthew → Revelation, then Genesis → Malachi). Finish books in order.
- Keep `out/{L}/_glossary.md` (key terms and every proper name decided) and `out/{L}/_progress.md` (books/chapters done). Read both before you start if they exist.
- Run `python3 tools/check.py` after each book and fix what it reports.
- When you stop (done, or low on context — stop after a finished chapter), zip the whole `out/` folder as `rhw-bible-{L}-results.zip` and give it to the user. To continue later, unzip the latest results into `out/` and carry on.

## Starter prompt
> Unzip this kit and read README.md in its top folder. Follow it exactly: translate the Bible into {name} book by book in the order given, checking with tools/check.py, until you run low on context; then zip out/ as rhw-bible-{L}-results.zip. If out/ already has books from an earlier session, read the glossary and progress files and continue where it stopped.
"""
open(K+'/README.md','w',encoding='utf-8').write(R)
print(L,nv,'verses')
