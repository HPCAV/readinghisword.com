import unicodedata
exec(open('/home/claude/audit/st2.py').read().split('for k,sub in')[0])
TR={}
def pairs(l,k):
  e=EN[k];t=al(l,k)
  if len(t)==len(e): return list(zip(range(len(e)),e,t))
  # drop figure-only extras: align by digits/Hebrew signature
  o=json.load(open('/home/claude/audit/OLDSEG.json')).get(k)
  if not o or len(o)!=len(t): return None
  n=lambda x:re.sub(r'\s+','',x)
  m=difflib.SequenceMatcher(None,[n(x) for x in o],[n(x) for x in e],autojunk=False)
  r=[]
  for tg,a,b,c,d in m.get_opcodes():
    if tg=='equal' or b-a==d-c: r+=[(c+i,e[c+i],t[a+i]) for i in range(b-a)]
  return r
dg=lambda s:''.join(str(unicodedata.digit(c)) if c.isdigit() and unicodedata.digit(c,None) is not None else c for c in s)
REF=re.compile(r'(?<!\d)(\d{1,3})\s*[:：፥፡,፣]\s*(\d{1,3})(?!\d)')
def refs(s): return [f'{a}:{b}' for a,b in re.findall(r'(?<!\d)(\d{1,3})\s*[:：፥፡]\s*(\d{1,3})(?!\d)',dg(s))]
if __name__=='__main__':
  miss=collections.defaultdict(list);lab=collections.defaultdict(lambda:collections.Counter());un=0
  for l in LS:
    for k in EN:
      if not os.path.exists(f'{B}trl/{l}/{k}.html'): continue
      p=pairs(l,k)
      if p is None: un+=1;continue
      for i,a,b in p:
        m=collections.Counter(refs(a))-collections.Counter(refs(b))
        if m: miss[(k,i)].append((l,sorted(m),sorted(collections.Counter(refs(b))-collections.Counter(refs(a)))))
        for L_ in ('This time:','Last time:','Next time:'):
          if a==L_: lab[(l,L_)][b]+=1
  print('unaligned',un)
  tot=sum(map(len,miss.values()));print(len(miss),tot)
  for k,v in sorted(miss.items(),key=lambda x:-len(x[1]))[:45]: print(k,len(v),EN[k[0]][k[1]][:80],v[:3])
  for l in LS: print(l,{b:dict(lab[(l,b)].most_common(4)) for b in ('This time:','Last time:')})
  json.dump([[*k,v] for k,v in miss.items()],open(B+'miss.json','w'),ensure_ascii=False)
