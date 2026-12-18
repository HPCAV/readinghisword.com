import json,re,html,sys
sys.path.insert(0,'.'); from terms import T; from notes import N
D='/home/claude/rhw/demo'
e=html.escape
tpl=open(D+'/commentators/hi/henry.html').read()
HEAD=tpl[:tpl.index('<main')]; FOOT=tpl[tpl.index('</main>'):]
HEAD=re.sub(r'<link rel="alternate"[^\n]*\n','',HEAD)
HEAD=re.sub(r'<title>.*?</title>','<title>मसीही शब्दावली: अंग्रेज़ी–हिन्दी (English–Hindi Theological Glossary) — उसका वचन पढ़ना</title>',HEAD)
HEAD=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="Key theological terms in English and Hindi, with the IRV Hindi Bible\'s wording and notes on Hindi words with Hindu-philosophical senses. मुख्य मसीही शब्द अंग्रेज़ी और हिन्दी में।">',HEAD)
HEAD=re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="https://readinghisword.com/study/glossary/">',HEAD)
HEAD=re.sub(r'style\.css\?v=\w+','style.css?v=20261218ui1',HEAD)
sys.path.insert(0,'..'); from study_header import header_inner   # the main site's top bar (Dec 18, 2026)
HEAD=re.sub(r'<header class="masthead">.*?</header>',lambda m:'<header class="masthead">\n  '+header_inner('hi','studyTools','अध्ययन')+'\n</header>',HEAD,flags=re.S)
CSS='''<style>
.gl-page{max-width:820px}
.gl-tools{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:14px 0 18px;font:.92rem var(--ui)}
.gl-tools input{flex:1 1 220px;padding:8px 12px;border:1px solid #cfc6b4;border-radius:8px;font:inherit;background:#fffdf8}
.gl-tools label{white-space:nowrap}
.gl-list{list-style:none;padding:0;margin:0}
.gl{border:1px solid #e4dccb;background:#fffdf8;border-radius:10px;padding:12px 16px;margin:0 0 10px;break-inside:avoid}
.gl-h{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline}
.gl-en{font:600 1.02rem var(--ui);color:var(--navy,#1f3a5f)}
.gl-hi{font-size:1.15rem}
.gl-v{margin:6px 0 0;font-size:.95rem;color:#4a4a4a}
.gl-v a{font:600 .82rem var(--ui);white-space:nowrap}
.gl-n{margin:8px 0 0;padding:8px 12px;border-left:3px solid #d4a94e;background:#f6f1e7;font-size:.93rem;line-height:1.55}
.gl-n p{margin:0 0 6px}.gl-n p:last-child{margin:0}
.gl-n b{font:600 .78rem var(--ui);color:#8a6d2c;text-transform:uppercase;letter-spacing:.04em}
.gl-src{font:.82rem/1.5 var(--ui);color:#555;border-top:1px solid #ddd;margin-top:24px;padding-top:12px}
@media print{.gl-tools,.masthead,.site-footer,.crumbs{display:none!important}.gl{border:none;padding:6px 0;border-bottom:1px solid #ddd;border-radius:0}}
</style>'''
HEAD=HEAD.replace('</head>',CSS+'\n</head>')
C={}
def verse(ref):
    b,c,v=ref.split('.')
    if b not in C: C[b]=json.load(open(f'{D}/irv/{b}.json'))
    return re.sub(r'\s*\([^)]*\d+:\d+[^)]*\)','',C[b][c][v]).strip()
I=open(D+'/i18n.js').read()
HB=json.loads(re.search(r'\{\s*"Gen":\s*"[^"]*[ऀ-ॿ][^}]*\}',I).group(0))
sys.path.insert(0,'/home/claude/hisrm'); from build_hi import EN
items=sorted(T,key=lambda t:t[0].lower())
out=[HEAD,'<main class="wrap bio-page gl-page">',
'<p class="crumbs"><a href="/study/">बाइबल अध्ययन</a></p>',
'<h1>मसीही शब्दावली <span lang="en" style="font-size:.6em;display:block;color:#555">English–Hindi Theological Glossary</span></h1>',
'<p class="lede">मुख्य मसीही शब्द अंग्रेज़ी और हिन्दी में, जैसे वे हिन्दी बाइबल (इंडियन रिवाइज्ड वर्ज़न, IRV) में आते हैं, हर एक के साथ एक उदाहरण पद। जिन हिन्दी शब्दों का हिन्दू दर्शन में अलग अर्थ होता है, उनके साथ “ध्यान दें” टिप्पणी दी गई है, ताकि व्याख्या और प्रचार में अनचाहे अर्थ न आ जाएँ।</p>',
'<p class="lede" lang="en">Key theological terms in English and Hindi as the Hindi Bible (Indian Revised Version) uses them, each with an example verse. Where a Hindi word carries a different sense in Hindu philosophy, a note explains the difference, so that unintended meanings do not slip into exegesis and preaching.</p>',
'<div class="gl-tools"><input id="glq" type="search" placeholder="खोजें / Search (English or हिन्दी)" aria-label="Search the glossary"><label><input type="checkbox" id="glc"> केवल “ध्यान दें” वाले शब्द / Notes only</label></div>',
'<ul class="gl-list" id="gll">']
for en,hi,ref,k in items:
    b,c,v=ref.split('.'); hr=f'{HB[b]} {c}:{v}'; er=f'{EN[b]} {c}:{v}'
    li=[f'<li class="gl"{" data-n" if k else ""}><div class="gl-h"><span class="gl-en" lang="en">{e(en)}</span><span class="gl-hi">{e(hi)}</span></div>']
    if not hi.startswith('त्रिएकता'):
        li.append(f'<p class="gl-v">“{e(verse(ref))}” <a href="/study/?ref={e(er)}">{e(hr)}</a></p>')
    else:
        li.append(f'<p class="gl-v">पिता, पुत्र और पवित्र आत्मा का एक नाम: <a href="/study/?ref={e(er)}">{e(hr)}</a></p>')
    if k:
        en_n,hi_n=N[k]
        li.append(f'<div class="gl-n"><p><b>ध्यान दें</b> {e(hi_n)}</p><p lang="en"><b>Note</b> {e(en_n)}</p></div>')
    li.append('</li>'); out.append(''.join(li))
out.append('</ul>')
out.append('<p class="gl-src">बाइबल के उद्धरण: <cite>पवित्र बाइबल, इंडियन रिवाइज्ड वर्ज़न (IRV) हिन्दी</cite>, 2019, Bridge Connectivity Solutions, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>। यह शब्दावली दिसम्बर 2026 में ReadingHisWord.com के लिये Claude (एक AI) ने तैयार की है और अभी किसी हिन्दी भाषी पास्टर या विद्वान ने इसकी जाँच नहीं की है; सुधार के सुझावों का स्वागत है। बाइबल-उद्धरणों को छोड़ यह शब्दावली CC0 के अंतर्गत सार्वजनिक क्षेत्र में है।<br><span lang="en">Bible quotations from the Indian Revised Version (IRV) Hindi, CC BY-SA 4.0. Prepared by Claude (an AI) for ReadingHisWord.com, December 2026; not yet reviewed by a Hindi-speaking pastor or scholar. Everything except the Bible quotations is public domain (CC0).</span></p>')
out.append('''<script>(function(){var q=document.getElementById("glq"),c=document.getElementById("glc"),L=[].slice.call(document.querySelectorAll("#gll .gl"));function f(){var s=q.value.trim().toLowerCase();L.forEach(function(li){var ok=(!s||li.textContent.toLowerCase().indexOf(s)>=0)&&(!c.checked||li.hasAttribute("data-n"));li.hidden=!ok;});}q.addEventListener("input",f);c.addEventListener("change",f);})();</script>''')
out.append(FOOT)
import os; os.makedirs('site',exist_ok=True)
open('site/index.html','w').write('\n'.join(out)); print(len(items))
