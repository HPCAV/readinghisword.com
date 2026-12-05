"""Re-number a Bible stored in Hebrew verse numbering (langpacks/bibles/<dir>/<Book>.json) to KJV numbering, using the
STEPBible TAHOT cross-reference (the same heb2eng table build.py uses). Only books whose verse counts differ from the
KJV are touched; verses that land on the same KJV verse are joined (psalm titles join verse 1). Dec 5, 2026."""
import json, glob, re, sys, collections
STEP = '/home/claude/rhw/src/step'
d = sys.argv[1]; only = sys.argv[2:] or None
heb2eng = {}
tahot_ref = re.compile(r'^([1-3]?[A-Z][a-z]{1,2})\.(\d+)\.(\d+)(?:\((\d+)\.(\d+)\))?#')
for fn in sorted(glob.glob(STEP + '/Translators Amalgamated OT+NT/TAHOT*.txt')):
    for line in open(fn, encoding='utf-8-sig'):
        m = tahot_ref.match(line)
        if not m: continue
        book, ch, vs = m.group(1), int(m.group(2)), int(m.group(3))
        hc, hv = (int(m.group(4)), int(m.group(5))) if m.group(4) else (ch, vs)
        heb2eng.setdefault((book, hc, hv), (ch, max(vs, 1)))
for fn in sorted(glob.glob(f'{d}/*.json')):
    bk = fn.split('/')[-1][:-5]
    if only and bk not in only: continue
    if not any(k[0] == bk for k in [(bk, 1, 1)] if k in heb2eng): continue
    kjv = json.load(open(f'/home/claude/rhw/demo/sv/{bk}.json'))
    src = json.load(open(fn))
    if all(len(src.get(c, {})) == len(kjv.get(c, {})) for c in kjv): continue
    out = collections.OrderedDict()
    for c, vv in src.items():
        for v, t in vv.items():
            ec, ev = heb2eng.get((bk, int(c), int(v)), (int(c), int(v)))
            cur = out.setdefault(str(ec), collections.OrderedDict())
            cur[str(ev)] = (cur[str(ev)] + ' ' + t) if str(ev) in cur else t
    out = {c: dict(sorted(vv.items(), key=lambda x: int(x[0]))) for c, vv in sorted(out.items(), key=lambda x: int(x[0]))}
    left = sum(1 for c in kjv if len(out.get(c, {})) != len(kjv[c]))
    json.dump(out, open(fn, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(bk, 'remapped; chapters still differing:', left)
