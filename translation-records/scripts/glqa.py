#!/usr/bin/env python3
"""glqa.py <l>: merge check + suspicious rows -> gl-<l>/scratch/qa.txt"""
import json,re,glob,csv,sys
from collections import Counter,defaultdict
l=sys.argv[1]; K=f'/home/claude/agents/gl-{l}'
T=json.load(open('/home/claude/agents/glx/tags.json')); R={}
for f in sorted(glob.glob('/home/claude/gx/bnk/gloss-bn/batches/b0*.tsv')):
    for r in csv.DictReader(open(f),delimiter='\t',quoting=csv.QUOTE_NONE): R[r['i']]=r
S=json.load(open(K+'/same.json')); D={}
for f in sorted(glob.glob(K+'/out/p*.tsv')): D.update(x.rstrip('\n').split('\t',1) for x in open(f) if '\t' in x)
miss=[i for i in R if i not in D and S.get(i) not in D]; print('have',len(D),'missing',len(miss),miss[:5])
PL={'uz':r'(?i)nglar|sizlar|ngiz','kk':r'(?i)ңдар|ңдер|сендер|өздерің|сіз|ыңыз|іңіз|сыңдар|сіңдер','ky':r'ңар|ңер|ңор|ңөр|силер|сыздар|сиздер|сыңар|ңыздар|ңиздер|(?:г|к)(?:ыла|иле|ула|үлө)(?:\b|[^с-яa-zңт]) *|(?:г|к)(?:ыла|иле|ула|үлө)$|ыңыз|көтөргөндө','tg':r'\bшумо|[аеи]тон\b|ед\b|етон|едон','tk':r'ňyz|ňiz|ňuz|ňüz|siz|syňyz|yň\b|iň\b|uň\b|üň\b'}[l]
NEG={'uz':r'ma(?:y|s|d|g|n|ng|sin)|emas|yoʻq|\bhech|siz\b|nahotki','kk':r'(?:ма|ме|ба|бе|па|пе)(?:й|с|д|ғ|г|ң|$|н)|емес|жоқ|ешқ|ешб|сыз\b|сіз\b','ky':r'(?:ба|бе|бо|бө|па|пе|по|пө)(?:й|с|г|д|ң|$|н)|эмес|жок|эч|сыз|сиз','tg':r'\bна|\bно|\bма[бпгкхдрз]|не(?:с|\b)|ҳеҷ|\bбе|\bғайр','tk':r'(?:ma|me)(?:z|d|k|g|ň|ý|\b|n|s)|däl|ýok|hiç|syz\b|siz\b'}[l]
EN=r"\bno\b|\bnot\b|n’t|n't|\bnone|\bnever|\bnothing|\bneither|\bnor\b|\bun[a-z]+|\bin[a-z]+|\bwithout|\bim[a-z]+|less|\bdis|\brefus|\blest|\bcannot|\bunless|\bbarren|\bignor|\black|\bnobody|\bexcept|\bempty|\bmis"
o=[];c=Counter()
for i,g in D.items():
    r=R[i]; e=r['english_gloss']; t=T.get(r['strongs']+'\t'+e,'')
    pl=bool(re.search(PL,g))
    if l=='kk' and re.search(r'\byour',e,re.I) and t=='pl': pass
    elif t in('sg','imv sg') and pl or t in('pl','imv pl') and not pl: c['number']+=1; o.append(('NUMBER {'+t+'}',i,r,g))
    N2={'uz':r'maydi|mayman|maysan|masin|madi|magan|mang|maslik|mas\b|emas|yoʻq\b','kk':r'(?:ма|ме|ба|бе|па|пе)(?:йды|йді|ймын|ймін|йсың|йсің|ды|ді|дым|дім|ған|ген|сын|сін|ңдар|ңдер|с|й|стан|стен|у)\b|емес','ky':r'(?:ба|бе|бо|бө|па|пе|по|пө)(?:йт|йм|йс|ды|ди|ду|дү|ган|ген|гон|гөн|сын|син|сун|сүн|гыла|гиле|й|с|гула|гүлө)\w*|эмес','tg':r'\bна(?:м[её]|[а-яё]+(?:ад|анд|ам|ем|ед|ст|ид)\b)|\bнест|\bна\b','tk':r'(?:ma|me)(?:z|dy|di|n|ň|gyn|gin|jak|jek|zlyk|zlik|sin|syn|k)\b|däl'}[l]
    if re.search(N2,re.sub(r'yoʻq qil\w*|yoʻqot\w*|yoʻqol\w*|nomaʼlum|тоқта\w*|қабылдама\w*|(?:Маған|маған|өзіме|немесе|бес|бас|май|бай|бау|мас|тоба|алапес|белбеу|жамбас|көмей|қарамай|арамей)\b|бас тарт\w*|бас сал\w*|\b(?:падыша|көбөй|көбөү|болбосун|унчукпа|жапа|шыба|ийбес|албас|жобо|дөбө|араба|ойлонбой|төбө|тайманба|жебе|күбө|терилбей|рабба|жалпа|көралбас|алеба|кампа|зеба|чопо|шумпа|неба|мицпе|антипа|кичипе|олимпа|запас|упа|табасың|тебе|томпо|капас|шорпо|өбө|сиппа|үрпө|жубай|байыр|бей|бөй|пайда|пес|обад|ата-ба)\w*|\b(?:ба|бе|бо|бө|па|пе)\w*|\b(?:жаб|таб|Таб|жалма|кеб|себ|шаб|саб|үндеме|қама|жама|көбе|арба|емеді|жанас|асыра|қапа|еңбе)\w*','',g),re.I) and not re.search(EN,e,re.I): c['neg']+=1; o.append(('NEGATIVE?',i,r,g))
    if re.search(r'\b(not|no|never|none)\b',e) and not re.search(NEG,g,re.I): c['noneg']+=1; o.append(('NO NEGATIVE?',i,r,g))
    if ('?' in e)!=('?' in g) and '¿' not in e: c['q']+=1; o.append(('? MARK',i,r,g))
    if len(g.split())>6: c['long']+=1; o.append(('LONG',i,r,g))
    if re.search(r'[A-Za-z]',g.replace('<obj.>','')) and l in('kk','ky','tg'): c['latin']+=1; o.append(('LATIN',i,r,g))
o.sort(key=lambda x:x[0]); open(K+'/scratch/qa.txt','w').write('\n'.join(f"{a} | {i} | {r['strongs']} {r['original']} {r['sample_ref']} | {r['english_gloss']} | {g}" for a,i,r,g in o)+'\n'); print(c,len(o))
# one lemma, many stems for the plain gloss
