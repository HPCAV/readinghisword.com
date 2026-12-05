"""Write the language packs (langpacks/<code>.json, plus flags.json) into study/i18n.js between /*PACKS*/ markers."""
import json, re, sys
ORDER = sys.argv[1:] or ['fr']
flags = json.load(open('/home/claude/langpacks/flags.json'))
packs = {}
for c in ORDER:
    p = json.load(open(f'/home/claude/langpacks/{c}.json'))
    packs[c] = {k: p[k] for k in ('name', 'strings', 'books', 'psalm', 'aliases', 'numbered', 'defaultTr') if k in p}
    packs[c]['flag'] = flags[c]
p = '/home/claude/rhw/demo/i18n.js'
s = open(p).read()
s = re.sub(r'/\*PACKS\*/.*?/\*/PACKS\*/', lambda m: '/*PACKS*/' + json.dumps(packs, ensure_ascii=False) + '/*/PACKS*/', s, flags=re.S)
open(p, 'w').write(s)
print('packs:', ', '.join(packs))
