"""Dump a SWORD lexdict module to JSON [[key, raw markup], ...] in module order (duplicate keys kept as separate rows).
Usage: python3.12 -I sword_dict_dump.py SWORDDIR MODULE OUT.json"""
import sys, json, Sword
mgr = Sword.SWMgr(sys.argv[1]); mod = mgr.getModule(sys.argv[2])
def fix(s):
    b = s.encode('utf-8', 'surrogateescape')
    try: return b.decode('utf-8')
    except UnicodeDecodeError: return b.decode('cp1252', errors='replace')
out = []; mod.setKeyText(' '); mod.decrement(); mod.popError(); last = None
for _ in range(200000):
    k = fix(mod.getKey().getText()); raw = fix(mod.getRawEntry())
    if k.strip() and (k, raw) != last: out.append([k, raw])
    last = (k, raw); mod.increment()
    if mod.popError() != '\x00': break
json.dump(out, open(sys.argv[3], 'w'), ensure_ascii=False)
print(sys.argv[2], len(out), out[0][0], out[-1][0])
