import Sword, sys, json
mgr = Sword.SWMgr('/home/claude/sword')
def get(modname, ref):
    mod = mgr.getModule(modname)
    k = Sword.VerseKey(); k.setVersificationSystem('KJV'); k.setText(ref)
    mod.setKey(k)
    return mod.stripText()
for ref in sys.argv[2:]:
    print(ref, '=>', get(sys.argv[1], ref)[:110].replace('\n',' '))
