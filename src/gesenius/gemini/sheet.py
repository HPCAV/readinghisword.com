# usage: python3 sheet.py LEAF DRAFT.txt  -> /home/claude/w<leaf>/sheet-N.png + words.json
# Each row: number | the word cropped from the scan | Gemini's typed reading. For checking pointing only.
import sys, json, re, difflib, unicodedata as u
from PIL import Image, ImageDraw, ImageFont
leaf = int(sys.argv[1]); draft = open(sys.argv[2], encoding='utf-8').read()
W = f'/home/claude/w{leaf}'; bx = json.load(open(f'{W}/boxes.json'))
HEB = re.compile(r'[֐-׿]+(?:־[֐-׿]+)*')
cons = lambda s: re.sub(r'[^א-ת]', '', u.normalize('NFD', s))
body = '\n'.join(l for l in draft.splitlines() if not l.startswith(('===','@@')))
words = [(m.start(), m.group()) for m in HEB.finditer(u.normalize('NFC', body))]
words = [(p, w) for p, w in words if len(cons(w)) >= 1 and not re.fullmatch(r'[א-ת]׳?', w)]
boxes = [(b, d) for b in ['L1', 'L2', 'L3', 'R1', 'R2', 'R3'] for d in (bx.get(b) or [])]
# align draft words to boxes by consonants, monotonic, skipping overlap duplicates
ptr = 0; rows = []
for i, (pos, w) in enumerate(words):
    best = None
    for j in range(max(0, ptr - 3), min(len(boxes), ptr + 40)):
        r = difflib.SequenceMatcher(None, cons(w), cons(boxes[j][1]['t'])).ratio()
        if r >= 0.75 and (best is None or r > best[0] + 0.05): best = (r, j)
        if r == 1: break
    if best: ptr = best[1] + 1; rows.append((i + 1, w, boxes[best[1]]))
    else: rows.append((i + 1, w, None))
font = ImageFont.truetype('/home/claude/gem/NotoSerifHebrew.ttf', 38, layout_engine=ImageFont.Layout.RAQM)
num = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
imgs = {}
RH, CW, TW = 70, 330, 300
NC = 2; per = 60; PW = 50 + CW + TW
json.dump([{'n': n, 'w': w, 'band': (b[0] if b else None)} for n, w, b in rows], open(f'{W}/words.json', 'w'), ensure_ascii=False)
for s in range(0, len(rows), per):
    chunk = rows[s:s + per]
    nr = (len(chunk) + NC - 1) // NC
    sh = Image.new('RGB', (PW * NC, RH * nr), 'white'); d = ImageDraw.Draw(sh)
    for k, (n, w, b) in enumerate(chunk):
        X = (k // nr) * PW; y = (k % nr) * RH
        d.text((X + 4, y + 22), str(n), fill='black', font=num)
        if b:
            band, bb = b
            im = imgs.setdefault(band, Image.open(f'{W}/{leaf}{band}.png').convert('L'))
            y0, x0, y1, x1 = bb['box']; H, Wd = im.height, im.width
            pad = 10
            cr = im.crop((max(0, x0 * Wd // 1000 - 3 * pad), max(0, y0 * H // 1000 - pad), min(Wd, x1 * Wd // 1000 + 3 * pad), min(H, y1 * H // 1000 + pad)))
            sc = min((RH - 4) / cr.height, CW / cr.width); cr = cr.resize((max(1, int(cr.width * sc)), max(1, int(cr.height * sc))), Image.LANCZOS)
            sh.paste(cr, (X + 50, y + 2))
        else:
            d.text((X + 50, y + 22), '(not located)', fill='red', font=num)
        d.text((X + PW - 14, y + 6), w, fill='black', font=font, direction='rtl', anchor='ra', language='he')
        d.line((X, y + RH - 1, X + PW - 4, y + RH - 1), fill=(200, 200, 200))
    d.line((PW - 2, 0, PW - 2, sh.height), fill=(120, 120, 120), width=3)
    sh.save(f'{W}/sheet-{s // per + 1}.png')
print(len(words), 'words;', sum(1 for r in rows if r[2] is None), 'not located;', (len(rows) + per - 1) // per, 'sheets')
