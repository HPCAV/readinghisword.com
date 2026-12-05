"""Pack files (paths relative to rhw/demo) into zips of at most 3.3 MB for the cPanel upload. Usage: pack_deploy.py prefix list.txt"""
import sys, os, zipfile, zlib
prefix, lst = sys.argv[1], sys.argv[2]
files = [l.strip() for l in open(lst) if l.strip()]
LIMIT = 3_300_000
os.chdir('/home/claude/rhw/demo')
n, cur, size = 0, [], 0
def flush():
    global n, cur, size
    if not cur: return
    n += 1; z = f'/home/claude/deploy2/{prefix}{n:02d}.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for f in cur: zf.write(f)
    print(z, len(cur), os.path.getsize(z)); cur, size = [], 0
for f in files:
    est = len(zlib.compress(open(f, 'rb').read(), 9)) + 120
    if cur and size + est > LIMIT: flush()
    cur.append(f); size += est
flush()
