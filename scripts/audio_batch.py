"""Zip the next finished audio files (up to ~3.7 MB) that haven't been uploaded yet; record them in sent.txt."""
import os, sys, time, zipfile
os.chdir('/home/claude/rhw/demo')
sent_f = '/home/claude/rhw/audio-sent.txt'
sent = set(open(sent_f).read().split()) if os.path.exists(sent_f) else set()
now = time.time(); size = 0; pick = []
for f in sorted(os.listdir('audio')):
    if f in sent or not f.endswith('.mp3'): continue
    p = 'audio/' + f
    if now - os.path.getmtime(p) < 5: continue
    sz = os.path.getsize(p)
    if size + sz > 3_400_000: break
    pick.append(f); size += sz
if not pick: print('none'); sys.exit()
n = len([x for x in os.listdir('/home/claude/upload') if x.startswith('aud')])
out = f'/home/claude/upload/aud{n:02d}.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_STORED) as z:
    for f in pick: z.write('audio/' + f)
open(sent_f, 'a').write('\n'.join(pick) + '\n')
print(out, len(pick), size, 'sent total', len(sent) + len(pick))
