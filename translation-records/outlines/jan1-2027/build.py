"""build.py: stage/<lang>/ = changed outline files: week->time labels, 'fix' corrections, two new lessons (out/<l>.json)."""
exec(open('/home/claude/audit/st3.py').read().split("if __name__")[0])
import shutil,datetime
from bs4 import NavigableString
SUB={
'bn':[('এই সপ্তাহে','এবার'),('এই সপ্তাহের','এবারের'),('গত সপ্তাহগুলি','গত বারগুলি'),('গত সপ্তাহের','গতবারের'),('গত সপ্তাহে','গতবার'),('গত সপ্তাহ','গতবার'),('আগামী সপ্তাহে','পরের বার')],
'ha':[('A wannan makon','A wannan karon'),('a wannan makon','a wannan karon'),('wannan makon','wannan karon'),('Makon/makonnin da ya wuce','Karon/karorin da ya gabata'),('Makon da ya wuce','A karon da ya gabata'),('a makon da ya wuce','a karon da ya gabata'),('makon da ya wuce','karon da ya gabata'),('A wannan lokaci:','A wannan karon:'),('A lokaci na ƙarshe','A karon da ya gabata'),('mako mai zuwa','karo na gaba')],
'ht':[('Semèn sa a','Fwa sa a'),('semèn sa a','fwa sa a'),('Semèn ki sot pase yo','Dènye fwa yo'),('Semèn pase','Dènye fwa'),('semèn pase','dènye fwa'),('Semèn pwochèn','Pwochen fwa'),('semèn pwochèn','pwochen fwa')],
'ln':[('Poso oyo','Mbala oyo'),('poso oyo','mbala oyo'),('Poso eleki','Mbala oyo eleki'),('poso eleki','mbala oyo eleki'),('Poso (baposo) eleki','Mbala (bambala) oyo eleki'),('Poso ekoya','Mbala ekoya')],
'my':[('ဤအပတ်','ဤအကြိမ်'),('ပြီးခဲ့သောအပတ်','ပြီးခဲ့သောအကြိမ်'),('လာမည့်အပတ်','နောက်တစ်ကြိမ်'),('နောက်အပတ်','နောက်တစ်ကြိမ်')],
'ru':[('стих этой недели','стих на этот раз'),('На этой неделе','На этот раз'),('на этой неделе','на этот раз'),('На прошлой неделе (неделях)','В прошлый раз (разы)'),('На прошлой неделе','В прошлый раз'),('на прошлой неделе','в прошлый раз'),('На следующей неделе','В следующий раз'),('на следующей неделе','в следующий раз')],
'tl':[('Ngayong linggo','Ngayon'),('ngayong linggo','ngayon'),('Noong nakaraang (mga) linggo','Noong nakaraan'),('Noong nakaraang linggo','Noong nakaraan'),('noong nakaraang linggo','noong nakaraan'),('Sa susunod na linggo','Sa susunod'),('sa susunod na linggo','sa susunod')],
'ug':[('بۇ ھەپتىمۇ','بۇ قېتىممۇ'),('بۇ ھەپتىنىڭ','بۇ قېتىمقى'),('بۇ ھەپتە','بۇ قېتىم'),('ئۆتكەن ھەپتە','ئالدىنقى قېتىم'),('كېلەر ھەپتە','كېيىنكى قېتىم')],
'yo':[('Ọ̀sẹ̀ yìí','Ìgbà yìí'),('ọ̀sẹ̀ yìí','ìgbà yìí'),('Àwọn ọ̀sẹ̀ tó kọjá','Àwọn ìgbà tó kọjá'),('Ọ̀sẹ̀ tó kọjá','Ìgbà tó kọjá'),('ọ̀sẹ̀ tó kọjá','ìgbà tó kọjá'),('ọ̀sẹ̀ tó ń bọ̀','ìgbà tó ń bọ̀'),('Ọ̀sẹ̀ tó ń bọ̀','Ìgbà tó ń bọ̀')],
'vi':[('Tuần này:','Lần này:')]}
WK={'bn':'সপ্তাহ','ha':r'\bmako[n\b]','ht':'[Ss]emèn','ln':r'\b[Pp]oso (oyo|eleki|ekoya)','my':'အပတ်','ru':'недел','tl':'linggo','ug':'ھەپت','yo':'[Ọọ]̀sẹ̀ (yìí|tó)'}
TIME=re.compile(r"\b(last|this|next|previous)\s+time|^time",re.I)
ST=B+'stage/'
def main(langs,only_labels=False):
  shutil.rmtree(ST,ignore_errors=True);rep=collections.Counter();left=[];sc={}
  for l in langs:
    os.makedirs(ST+l,exist_ok=True)
    o={} if only_labels else json.load(open(f'{B}out/{l}.json'));kf={str(f[0]):f for f in json.load(open(f'{B}kit/{l}.fix.json'))}
    fx=collections.defaultdict(list)
    for j,h in o.get('fix',{}).items(): fx[kf[j][1]].append((kf[j][2],h))
    for k in [x for x in EN if '2027' not in x]:
      raw=open(f'{B}trl/{l}/{k}.html').read();art=S(raw,'html.parser').article
      if str(art)!=raw.strip(): rep[l,'roundtrip']+=1
      runs=prep.segments(art);ch=False
      for txt,h in fx.get(k,[]):
        hit=[r for r in runs if T(r)==txt]
        assert hit,(l,k,txt[:50])
        r=hit[0]
        for n in list(S(h,'html.parser').contents): r[0].insert_before(n)
        for n in r: n.extract()
        ch=True;rep[l,'fix']+=1
      if l in SUB:
        runs=prep.segments(art);tt=[T(r) for r in runs];pr=pairs(l,k);en={b:a for i,a,b in pr}
        for r,t in zip(runs,tt):
          a=en.get(t)
          if a is None or not TIME.search(a): continue
          nx=bool(re.search(r'next week|week after',a,re.I))
          for n in r:
            for s in ([n] if isinstance(n,NavigableString) else list(n.find_all(string=True))):
              v=str(s)
              for x,y in SUB[l]:
                if not (nx and re.search('pwochèn|mai zuwa|ekoya|আগামী|নো|နောက်|လာမည့်|следующ|susunod|كېلەر|bọ̀',x)): v=v.replace(x,y)
              if v!=str(s): s.replace_with(v);ch=True;rep[l,'label']+=1
      if ch: open(f'{ST}{l}/{k}.html','w').write(str(art))
      if l in WK and (ch or 1):
        for i,a,b in zip(range(999),[],[]): pass
        for r in prep.segments(art):
          t=T(r)
          if re.search(WK[l],t) and TIME.search(en.get(t,'')) : left.append((l,k[8:],en[t][:170],t[:170]))
    if not only_labels:
      for nm,k in(('gen44','lessons~2027-01-10-gen-44'),('gen45','lessons~2027-01-17-gen-45')):
        art=S('<article class="card outline" id="outline">'+open(B+nm+'.html').read()+'</article>','html.parser').article
        for i,r in enumerate(prep.segments(art)):
          h=o[nm][str(i)]
          for x,y in SUB.get(l,[]): h=h.replace(x,y) if i in (2,5,6) else h
          for n in list(S(h,'html.parser').contents): r[0].insert_before(n)
          for n in r: n.extract()
        open(f'{ST}{l}/{k}.html','w').write(str(art));rep[l,'new']+=1
      ix=json.load(open(f'{B}idx-{l}.json'));ix=sorted(set(ix)|{'/lessons/2027-01-10-gen-44/','/lessons/2027-01-17-gen-45/'})
      json.dump(ix,open(f'{ST}{l}/index.json','w'),separators=(',',':'))
  for a,b in sorted(rep.items()): print(a,b)
  print('LEFT',len(left));[print(x) for x in left[:70]]
if __name__=='__main__':
  main(LS)
