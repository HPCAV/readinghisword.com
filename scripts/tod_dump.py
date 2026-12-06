"""Dump SWORD commentary TDavid (Psalms) raw OSIS per verse -> JSON {"ch": {"v": raw}}.
Usage: python3.12 -I tod_dump.py SWORDDIR OUT.json"""
import sys, json, Sword
mgr = Sword.SWMgr(sys.argv[1]); mod = mgr.getModule('TDavid')
out = {}
for c in range(1, 151):
    k = Sword.VerseKey(f'Psalms {c}:1'); nv = k.getVerseMax(); last = None
    for v in range(1, nv + 1):
        mod.setKey(Sword.VerseKey(f'Psalms {c}:{v}'))
        raw = mod.getRawEntry()
        if raw.strip() and raw != last: out.setdefault(str(c), {})[str(v)] = raw
        last = raw
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
print(len(out), sum(len(x) for x in out.values()), sum(len(r) for x in out.values() for r in x.values()))
