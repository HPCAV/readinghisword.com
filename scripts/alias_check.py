"""Report abbreviations that point at different books across English, Spanish and the language packs."""
import json, re, subprocess, sys
src = open('/home/claude/rhw/demo/ref.js').read()
def fold(s):
    import unicodedata
    s = s.replace('ł','l').replace('Ł','L').replace('đ','d').replace('Đ','D'); s = unicodedata.normalize('NFD', s); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    k = re.sub(r'[\W_]', '', s.lower()); return k or s
owner = {}
def add(a, id, who):
    a = fold(a)
    owner.setdefault(a, set()).add((id, who))
m = re.search(r'var ALIASES = \{(.*?)\n  \};', src, re.S).group(1)
for id, lst in re.findall(r'(\w+): \[([^\]]*)\]', m):
    for a in re.findall(r'"([^"]+)"', lst): add(a, id, 'en')
m = re.search(r'var ALIASES_ES = \{(.*?)\n  \};', src, re.S).group(1)
for id, lst in re.findall(r'(\w+): \[([^\]]*)\]', m):
    for a in re.findall(r'"([^"]+)"', lst): add(a, id, 'es')
for c in sys.argv[1:]:
    p = json.load(open(f'/home/claude/langpacks/{c}.json'))
    for id, lst in p['aliases'].items():
        for a in lst: add(a, id, c)
bad = {a: v for a, v in owner.items() if len({i for i, _ in v}) > 1}
for a, v in sorted(bad.items()): print(a, sorted(v))
print(len(bad), 'clashes')
