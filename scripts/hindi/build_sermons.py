import re,json,html,glob,os,sys
D='/home/claude/rhw/demo'
i18n=open(D+'/i18n.js').read()
m=re.search(r'\{\s*"Gen":\s*"[^"]*[ऀ-ॿ][^}]*\}',i18n)
HB=json.loads(m.group(0))
EN={"Gen":"Genesis","Exo":"Exodus","Lev":"Leviticus","Num":"Numbers","Deu":"Deuteronomy","Jos":"Joshua","Jdg":"Judges","Rut":"Ruth","1Sa":"1 Samuel","2Sa":"2 Samuel","1Ki":"1 Kings","2Ki":"2 Kings","1Ch":"1 Chronicles","2Ch":"2 Chronicles","Ezr":"Ezra","Neh":"Nehemiah","Est":"Esther","Job":"Job","Psa":"Psalms","Pro":"Proverbs","Ecc":"Ecclesiastes","Sng":"Song of Songs","Isa":"Isaiah","Jer":"Jeremiah","Lam":"Lamentations","Ezk":"Ezekiel","Dan":"Daniel","Hos":"Hosea","Jol":"Joel","Amo":"Amos","Oba":"Obadiah","Jon":"Jonah","Mic":"Micah","Nam":"Nahum","Hab":"Habakkuk","Zep":"Zephaniah","Hag":"Haggai","Zec":"Zechariah","Mal":"Malachi","Mat":"Matthew","Mrk":"Mark","Luk":"Luke","Jhn":"John","Act":"Acts","Rom":"Romans","1Co":"1 Corinthians","2Co":"2 Corinthians","Gal":"Galatians","Eph":"Ephesians","Php":"Philippians","Col":"Colossians","1Th":"1 Thessalonians","2Th":"2 Thessalonians","1Ti":"1 Timothy","2Ti":"2 Timothy","Tit":"Titus","Phm":"Philemon","Heb":"Hebrews","Jas":"James","1Pe":"1 Peter","2Pe":"2 Peter","1Jn":"1 John","2Jn":"2 John","3Jn":"3 John","Jud":"Jude","Rev":"Revelation"}
tpl=open(D+'/commentators/hi/henry.html').read()
HEAD=tpl[:tpl.index('<main')]
FOOT=tpl[tpl.index('</main>'):]
HEAD=re.sub(r'<link rel="alternate"[^\n]*\n','',HEAD)
HEAD=HEAD.replace('<link rel="stylesheet" href="/study/style.css?v=20261206q1">','<link rel="stylesheet" href="/study/style.css?v=20261209e1">\n<link rel="stylesheet" href="/study/sermons/sermons.css?v=20261205h1">\n<style>.sermon-page .sermon-body p{hyphens:manual}.sermon-page .study-links{margin-bottom:1.2em}</style>')
HEAD=HEAD.replace('<a href="/study/" class="active" aria-current="page">अध्ययन साधन</a>','<a href="/study/">अध्ययन साधन</a>').replace('<a href="/hi/sermons/">उपदेश</a>','<a href="/hi/sermons/" class="active" aria-current="page">उपदेश</a>')
META=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'meta.json')))  # id -> {vol,en_url,title_en,series}
e=html.escape
def head(title,desc,canon,alt_en=None):
    h=re.sub(r'<title>.*?</title>',f'<title>{e(title)} — उसका वचन पढ़ना</title>',HEAD)
    h=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{e(desc)}">',h)
    alt=f'\n<link rel="alternate" hreflang="hi" href="{canon}">'+(f'\n<link rel="alternate" hreflang="en" href="{alt_en}">' if alt_en else '')
    h=re.sub(r'<link rel="canonical" href="[^"]*">',f'<link rel="canonical" href="{canon}">'+alt,h)
    return h
def hiref(r):
    b,c,v=r.split('.'); return f'{HB[b]} {c}:{v}', f'{EN[b]} {c}:{v}'
def parse(sid):
    txt='\n'.join(open(f).read() for f in sorted(glob.glob(f'out/{sid}.p*.txt')))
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
    return d
def page(sid,d,prev,nxt):
    M=META[sid]; no=int(sid)
    hr,er=hiref(d['ref'])
    canon=f'https://readinghisword.com/study/sermons/hi/spurgeon-{sid}.html'
    en_url=M['en']
    out=[head(f"{d['title']} (स्पर्जन, उपदेश सं. {no})",f"सी. एच. स्पर्जन का उपदेश सं. {no}, {hr} पर — हिन्दी अनुवाद।",canon,
              'https://readinghisword.com'+en_url if en_url.startswith('/') else None).replace('<main','<main')]
    out.append('<main class="wrap bio-page sermon-page">\n')
    out.append(f'<p class="crumbs"><a href="/study/">बाइबल अध्ययन</a> › <a href="/study/sermons/hi/">स्पर्जन के उपदेश (हिन्दी)</a></p>')
    out.append(f'<h1>{e(d["title"])}</h1>')
    out.append(f'<p class="sermon-meta"><b>उपदेश सं. {no}</b> · {e(M["series_hi"])}, खण्ड {M["vol"]}<br><span class="delivered">{e(d["delivered"])}</span></p>')
    out.append(f'<blockquote class="sermon-text"><p>{e(d["text"])}</p></blockquote>')
    out.append(f'<p class="study-links">पद का अध्ययन करें: <a href="/study/?ref={e(er)}">{e(hr)}</a> · <a href="{e(en_url)}" hreflang="en" lang="en">Read in English</a></p>')
    out.append('<div class="sermon-body">')
    for kind,ls in d['paras']:
        if kind=='verse': out.append('<p class="verse">'+'<br>'.join(e(l) for l in ls)+'</p>')
        elif kind=='note': out.append(f'<p><i>{e(ls[0])}</i></p>')
        else:
            t=e(ls[0]); t=re.sub(r'^(I{1,3}V?|IV|V|VI{0,3})\. ',r'<b>\1.</b> ',t); out.append(f'<p>{t}</p>')
    out.append('</div>')
    src=('अंग्रेज़ी पाठ: <a href="%s" hreflang="en">इस साइट पर मूल छपाई के शब्दों में</a>'%e(en_url)) if en_url.startswith('/') else ('अंग्रेज़ी पाठ: <a href="%s" hreflang="en">Christian Classics Ethereal Library</a> (CCEL), जिसका पाठ 1998 के हल्के आधुनिकीकृत संस्करण से है'%e(en_url))
    out.append(f'<p class="sermon-source">मूल: सी. एच. स्पर्जन, <cite lang="en">{e(M["series_en"])}</cite>, खण्ड {M["vol"]}, लन्दन: Passmore &amp; Alabaster। स्पर्जन की मृत्यु 1892 में हुई; उनके उपदेश सार्वजनिक क्षेत्र (public domain) में हैं। {src}।<br>'
               'यह हिन्दी अनुवाद ReadingHisWord.com के लिये Claude (Anthropic का एक AI) ने दिसम्बर 2026 में किया है, और अभी किसी हिन्दी भाषी पास्टर या विद्वान ने इसकी जाँच नहीं की है; सुधार के सुझावों का स्वागत है। अनुवाद CC0 के अंतर्गत सार्वजनिक क्षेत्र में है।<br>'
               'बाइबल के उद्धरण: <cite>पवित्र बाइबल, इंडियन रिवाइज्ड वर्ज़न (IRV) हिन्दी</cite>, 2019, Bridge Connectivity Solutions, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>। भजनों की पंक्तियाँ इस साइट का अपना अनुवाद हैं।</p>')
    pg=['<nav class="pager" aria-label="उपदेश">']
    pg.append(f'<a href="spurgeon-{prev}.html" rel="prev">← सं. {int(prev)}</a>' if prev else '<span></span>')
    pg.append('<a href="./">सब हिन्दी उपदेश</a>')
    pg.append(f'<a href="spurgeon-{nxt}.html" rel="next">सं. {int(nxt)} →</a>' if nxt else '<span></span>')
    out.append(''.join(pg)+'</nav>\n')
    out.append(FOOT)
    return '\n'.join(out)
def index(items):
    out=[head('स्पर्जन के उपदेश — हिन्दी में','चार्ल्स हैडन स्पर्जन के प्रसिद्ध उपदेशों का हिन्दी अनुवाद, बाइबल के उद्धरण IRV हिन्दी बाइबल से।','https://readinghisword.com/study/sermons/hi/')]
    out.append('<main class="wrap bio-page sermon-index">\n<p class="crumbs"><a href="/study/">बाइबल अध्ययन</a> › <a href="/study/sermons/">Spurgeon’s sermons</a></p>')
    out.append('<h1>स्पर्जन के उपदेश — हिन्दी में</h1>')
    out.append('<p class="lede">“प्रचारकों के राजकुमार” चार्ल्स हैडन स्पर्जन (1834–1892) के सबसे प्रसिद्ध उपदेश, हिन्दी में। बाइबल के उद्धरण इंडियन रिवाइज्ड वर्ज़न (IRV) हिन्दी बाइबल से लिये गए हैं। <a href="/study/preachers/hi/spurgeon.html">स्पर्जन का परिचय →</a> · <a href="/study/glossary/">मसीही शब्दावली (अंग्रेज़ी–हिन्दी) →</a></p>')
    out.append('<p class="r">यह अनुवाद Claude (एक AI) ने किया है और अभी किसी हिन्दी भाषी ने इसकी जाँच नहीं की है। और उपदेश जोड़े जा रहे हैं।</p>')
    out.append('<ul class="sermons">')
    for sid,d in items:
        hr,_=hiref(d['ref'])
        out.append(f'<li><a href="spurgeon-{sid}.html">{e(d["title"])}</a> <span class="r">{e(hr)} · सं. {int(sid)}</span></li>')
    out.append('</ul>\n'); out.append(FOOT)
    return '\n'.join(out)
if __name__=='__main__':
    ids=sorted({os.path.basename(f)[:4] for f in glob.glob('out/*.p1.txt')})
    os.makedirs('site/hi',exist_ok=True)
    ds=[(s,parse(s)) for s in ids]
    for i,(s,d) in enumerate(ds):
        open(f'site/hi/spurgeon-{s}.html','w').write(page(s,d,ids[i-1] if i else None,ids[i+1] if i+1<len(ids) else None))
    open('site/hi/index.html','w').write(index(ds))
    print(ids)
