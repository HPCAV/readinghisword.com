import json,os,re,subprocess,filecmp,glob,shutil,urllib.request,html
D='/home/claude/rhw/demo/sermons/';ch=[]
for l in 'am bn de fr ha ht it ln nl pl pt es ar ug'.split():
    for no in('whitefield-0002','whitefield-0049'):
        ej=f'{l}/out/{no}.en.json';pt=f'{l}/out/{no}.p1.txt'
        en=json.load(open(ej));ps=re.split(r'\n\s*\n',open(pt).read().strip())
        idx={i for i,x in enumerate(en) if 'replaced with' in x or x.strip().startswith('missing article')}
        if idx:
            json.dump([x for i,x in enumerate(en) if i not in idx],open(ej,'w'),ensure_ascii=False)
            open(pt,'w').write('\n\n'.join(x for i,x in enumerate(ps) if i-1 not in idx)+'\n')
    subprocess.run(['python3','build_lang.py',l],check=True,capture_output=True)
    for f in glob.glob(f'{l}/site/{l}/*.html'):
        t=D+l+'/'+os.path.basename(f)
        if not os.path.exists(t) or not filecmp.cmp(f,t,False): ch.append((l,os.path.basename(f)))
print(len(ch),ch[:40])
json.dump(ch,open('ch14.json','w'))
