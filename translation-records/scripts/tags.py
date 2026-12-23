"""tags.json: "strongs\\tEnglish gloss" -> tag: 'sg'/'pl' for second person, 'imv sg'/'imv pl' for imperatives (most frequent; '/' if mixed)."""
import json,glob,re
from collections import Counter,defaultdict
D=defaultdict(Counter); ms=Counter()
B=[b['slug'] if 'slug' in b else b['id'] for b in json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']]
for f in [x for b in B for x in glob.glob(f'/home/claude/rhw/demo/data/{b}/[0-9]*.json')]:
    try: ch=json.load(open(f))
    except: continue
    if not isinstance(ch,dict): continue
    if 'verses' not in ch or not ch['verses'] or not isinstance(ch['verses'][0],dict): continue
    for v in ch['verses']:
        for w in [q for q in (v.get('words') or []) if isinstance(q,dict)]:
            m=w.get('m') or ''; gl=w.get('gl') or ''; k=(w.get('s') or '')+'\t'+gl
            t=''
            if (w.get('s') or 'G')[0]=='H':
                seg=m[1:].split('/')
                imv=[x for x in seg if re.match(r'V.v2[mfbc][sp]',x)]
                two=re.findall(r'2[mfbc]([sp])',m)
                if imv: t='imv '+('pl' if imv[0].endswith('p') else 'sg')
                elif two and re.search(r'\byou',gl,re.I): t={'s':'sg','p':'pl'}[two[-1]] if len(set(two))==1 else ''
            else:
                x=re.search(r'V-\d?[A-Z]{2}M-2([SP])',m)
                if x: t='imv '+('pl' if x[1]=='P' else 'sg')
                elif re.search(r'\byou',gl,re.I):
                    y=re.search(r'-2(?:[A-Z])?([SP])\b|2([SP])',m) or re.search(r'P-2[NGDA]([SP])',m)
                    if y: t={'S':'sg','P':'pl'}[(y[1] if y[1] else y[2] if y.lastindex and y.lastindex>1 else '')]
            D[k][t]+=1; 
            if gl and re.search(r'\byou',gl,re.I) and not t: ms[m]+=1
out={}
for k,c in D.items():
    c2={t:n for t,n in c.items() if t}
    if c2 and sum(c2.values())*2>=sum(c.values()):
        s=sorted(c2,key=c2.get,reverse=True); out[k]=s[0] if len(s)==1 or c2[s[0]]>=3*c2[s[1]] else '/'.join(s[:2])
json.dump(out,open('/home/claude/agents/glx/tags.json','w'),ensure_ascii=False)
print(len(D),len(out),Counter(out.values()).most_common(8),ms.most_common(12))
