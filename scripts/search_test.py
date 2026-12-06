# Headless test of /study/search.html: serves demo/ under /study (and the built lessons under /lessons), runs the
# test queries cold (fresh page each), and reports results, latency and bytes downloaded (raw and gzip).
# Usage: python3 scripts/search_test.py [query ...]
import gzip, json, os, subprocess, sys, time, urllib.parse
from playwright.sync_api import sync_playwright

DEMO = '/home/claude/rhw/demo'
ROOT = '/tmp/srvroot'
PORT = 8765
os.makedirs(ROOT, exist_ok=True)
for name, target in (('study', DEMO), ('lessons', '/home/claude/repochk/_site/lessons')):
    p = f'{ROOT}/{name}'
    if not os.path.islink(p): os.symlink(target, p)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
QUERIES = sys.argv[1:] or ['Melchizedek', 'born again', '"born again"', 'faith hope charity', 'Gethsemane', '神爱世人', 'محبة', 'G26', 'grace', 'redeem*']
def gz(path):
    try: return len(gzip.compress(open(path, 'rb').read(), 6))
    except Exception: return 0
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for q in QUERIES:
            ctx = br.new_context(viewport={'width': 390, 'height': 844})
            page = ctx.new_page()
            files = []
            page.on('response', lambda r: files.append(r.url))
            errs = []
            page.on('pageerror', lambda e: errs.append(str(e)))
            lang = '&lang=ar' if any('؀' <= c <= 'ۿ' for c in q) else ''
            page.goto(f'http://localhost:{PORT}/study/search.html?q={urllib.parse.quote(q)}{lang}')
            page.wait_for_function('window.RHWSearchLast', timeout=60000)
            page.wait_for_timeout(300)
            last = page.evaluate('window.RHWSearchLast')
            secs = page.evaluate('''() => [...document.querySelectorAll('.sr-sec')].filter(s => !s.hidden).map(s => ({
                h: s.querySelector('.sr-h').textContent.trim(), n: s.querySelectorAll('.sr-list > li').length,
                first: (s.querySelector('.sr-list > li') || {innerText: ''}).innerText.replace(/\\s+/g, ' ').slice(0, 150)}))''')
            empty = page.evaluate("(document.querySelector('.sr-empty')||{}).textContent || ''")
            data = [u for u in files if '/study/data/' in u or '/lessons/' in u]
            idx = [u for u in data if '/data/search/' in u]
            raw = sum(os.path.getsize(DEMO + urllib.parse.unquote(urllib.parse.urlparse(u).path)[6:]) for u in idx if os.path.exists(DEMO + urllib.parse.unquote(urllib.parse.urlparse(u).path)[6:]))
            gzs = sum(gz(DEMO + urllib.parse.unquote(urllib.parse.urlparse(u).path)[6:]) for u in idx)
            other = [u for u in data if u not in idx]
            print(f'\n=== {q}  ({last["ms"]} ms, {last["found"]} found, {len(idx)} index files {raw/1024:.0f} KB raw / {gzs/1024:.0f} KB gz; other data files: {len(other)}) {empty}')
            for o in other: print('   +', urllib.parse.unquote(o.split("/study/")[-1] if "/study/" in o else o))
            if os.environ.get('DETAIL'):
                by = {}
                for u in idx:
                    rel = urllib.parse.unquote(urllib.parse.urlparse(u).path)[len('/study/data/search/'):]
                    k = rel.split('/')[0] + ('/manifest' if rel.endswith('manifest.json') else '/docs' if '/docs/' in rel else '/big' if '/big/' in rel else '')
                    f = DEMO + '/data/search/' + rel
                    by[k] = (by.get(k, (0, 0, 0))[0] + 1, by.get(k, (0, 0, 0))[1] + os.path.getsize(f), by.get(k, (0, 0, 0))[2] + gz(f))
                print('   ', ', '.join(f'{k}: {n}f {r/1024:.0f}/{g/1024:.0f}KB' for k, (n, r, g) in sorted(by.items())))
            for s in secs: print(f'  [{s["h"]}] shown {s["n"]}: {s["first"]}')
            if errs: print('  JS ERRORS:', errs)
            ctx.close()
        br.close()
finally:
    srv.terminate()
