import subprocess,re,hashlib
def g(f): return subprocess.run(['curl','-sf','--compressed','https://readinghisword.com/study/'+f],capture_output=True).stdout.decode()
D='/home/claude/rhw/demo/';a=g('app.js');h=g('index.html')
def r(x,y):
    global a
    assert a.count(x)==1,(x,a.count(x)); a=a.replace(x,y)
r('bn: "বাংলা" };\n  var trSerm','bn: "বাংলা", ru: "Русский", uk: "Українська", zh: "简体中文", "zh-tw": "繁體中文" };\n  var trSerm')
r('(trSet && !x.lang) ? ("sermons/" + rl + "/"','(trSet && !x.lang) ? ("sermons/" + (I18N.lang === "zh-TW" ? "zh-tw" : rl) + "/"')
s=re.search(r'app\.js\?v=(\w+)',h).group(1)
h=h.replace('app.js?v='+s,'app.js?v=20261227sr1')
assert '<link rel="canonical" href="https://readinghisword.com/study/">' in h
open(D+'app.js','w').write(a);open(D+'index.html','w').write(h);print(s,'->sr1')
