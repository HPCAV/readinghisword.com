# Daily Gemini drafts of Gesenius leaves (free tier). Run by .github/workflows/gesenius-gemini.yml.
# For each leaf not yet done (170-895): download the archive.org scan, cut 6 bands (3 per column),
# ask Gemini for (1) the draft transcription and (2) the position of every Hebrew word (for Claude's proof sheets).
# Writes OUT/NNN.txt, OUT/NNN.boxes.json, OUT/NNN.meta.json. Claude proofreads and builds leaf-NNN.json later.
# Free tier = 20 requests a day per model, so drafts and positions use different models (1 request each per leaf).
# env: GEMINI_API_KEY, OUT (output folder), MAX_LEAVES (default 18), FIRST/LAST leaf, DRY_RUN=1 (crop only)
import os, sys, io, json, time, base64, urllib.request, urllib.error
from PIL import Image, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tx', 'tools'))
from layout import layout

KEY = os.environ.get('GEMINI_API_KEY', '')
OUT = os.environ.get('OUT', os.path.join(HERE, 'out'))
MAXL = int(os.environ.get('MAX_LEAVES', '18'))
FIRST, LAST = int(os.environ.get('FIRST', '170')), int(os.environ.get('LAST', '895'))
DRY = os.environ.get('DRY_RUN') == '1'
# Instructions and a worked example live on the drafts branch, where Claude's daily review revises them.
PROMPT_FILE = os.environ.get('PROMPT_FILE') or os.path.join(HERE, 'prompt.txt')
EXAMPLE = os.environ.get('EXAMPLE', '')      # a proofread draft, NNN.proofed.txt; its scan is sent with it
TXDIR = os.environ.get('TXDIR', '')          # folder of proofread leaf-NNN.json files (to know what is still unproofread)
FORCE = {int(x) for x in os.environ.get('FORCE', '').split(',') if x.strip()}  # draft once even if a leaf file exists (e.g. 169: only its Bet half is done)
REDO_NEXT = int(os.environ.get('REDO_NEXT', '3'))  # redraft this many next-unproofread leaves if their draft used older instructions
DRAFT_MODELS = ['gemini-3.8-flash', 'gemini-flash-latest']   # best first; each has its own daily quota
BOX_MODELS = ['gemini-3.5-flash', 'gemini-3.6-flash', 'gemini-3.7-flash']
BANDS = ['L1', 'L2', 'L3', 'R1', 'R2', 'R3']
import hashlib
PROMPT = open(PROMPT_FILE if os.path.exists(PROMPT_FILE) else os.path.join(HERE, 'prompt.txt'), encoding='utf-8').read()
EX_TEXT = open(EXAMPLE, encoding='utf-8').read() if EXAMPLE and os.path.exists(EXAMPLE) else ''
EX_LEAF = int(os.path.basename(EXAMPLE)[:3]) if EX_TEXT else None
VERSION = hashlib.sha256((PROMPT + EX_TEXT).encode()).hexdigest()[:12]
BOXQ = ('Three images follow, labelled {a}, {b}, {c}: parts of one column of a scanned 19th-century Hebrew lexicon. '
        'For EACH image separately, find every Hebrew word on it (Hebrew script with its vowel points; words joined by maqqef ־ count as one item; '
        'not Arabic, Syriac or Greek). Return one JSON object {{"{a}": [...], "{b}": [...], "{c}": [...]}}; each list is in reading order '
        '(top line first; within a line, in the order the words occur when the line is read as English, left to right). '
        'Each item: {{"t": the Hebrew word as printed, "box_2d": [ymin, xmin, ymax, xmax]}} with coordinates normalized to 0-1000 '
        'relative to THAT image. Include every Hebrew word, even inside English sentences.')

class Quota(Exception): pass

def bands(leaf):
    """Same cuts as tx/tools/crop.py LEAF 3 1.75: 3 overlapping bands per column, autocontrast, sharpen."""
    url = f'https://archive.org/download/hebrewchaldeelex00geseuoft/page/n{leaf}.jpg'
    for i in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=120).read()
            if len(data) > 100000: break
        except Exception as e:
            print('scan', leaf, e)
        time.sleep(20)
    p = f'/tmp/n{leaf}.jpg'; open(p, 'wb').write(data)
    L = layout(p); im = Image.open(p).convert('L')
    gm = (L['g0'] + L['g1']) // 2
    if not 1100 <= gm <= 1350: print(f'warning: leaf {leaf} gutter at {gm}')
    cols = {'L': (max(0, L['x0'] - 12), gm + 6), 'R': (gm - 6, min(L['W'], L['x1'] + 12))}
    y0 = max(0, L['y0'] - 10); y1 = min(L['H'], L['y1'] + 12); ov = 70; nb = 3; sc = 1.75; h = (y1 - y0) / nb
    out = {}
    for c, (a, b) in cols.items():
        for i in range(nb):
            t = int(y0 + i * h - (ov if i else 0)); u = int(y0 + (i + 1) * h + (ov if i < nb - 1 else 0))
            cr = ImageOps.autocontrast(im.crop((a, t, b, u)), cutoff=1)
            cr = cr.resize((int(cr.width * sc), int(cr.height * sc)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
            buf = io.BytesIO(); cr.save(buf, 'JPEG', quality=92); out[f'{c}{i+1}'] = base64.b64encode(buf.getvalue()).decode()
    return out, gm

LASTREPLY = {'finish': None}   # Gemini's finishReason for the last reply, saved with a cut-off draft

def call(model, parts, system=None, json_out=False):
    LASTREPLY['finish'] = None
    body = {'contents': [{'role': 'user', 'parts': parts}],
            'generationConfig': {'temperature': 0, 'maxOutputTokens': 65536, 'mediaResolution': 'MEDIA_RESOLUTION_HIGH'}}
    if system: body['system_instruction'] = {'parts': [{'text': system}]}
    if json_out: body['generationConfig']['responseMimeType'] = 'application/json'
    for attempt in range(4):
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                     data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=900))
            LASTREPLY['finish'] = r.get('candidates', [{}])[0].get('finishReason')
            txt = ''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts'] if not p.get('thought'))
            return txt, r.get('usageMetadata', {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:400]
            if e.code == 429 and 'PerDay' in msg: raise Quota(model)
            print(model, 'HTTP', e.code, msg[:200]); time.sleep(60 * (attempt + 1))
        except Exception as e:
            print(model, 'error', e); time.sleep(30)
    return None, {}

def proofread(leaf):
    return bool(TXDIR) and os.path.exists(os.path.join(TXDIR, f'leaf-{leaf:03d}.json'))

def stale(leaf):
    m = os.path.join(OUT, f'{leaf:03d}.meta.json')
    try: return json.load(open(m)).get('version') != VERSION
    except Exception: return True

def done(leaf):
    t = os.path.join(OUT, f'{leaf:03d}.txt'); b = os.path.join(OUT, f'{leaf:03d}.boxes.json')
    return os.path.exists(t) and os.path.exists(b)

def main():
    os.makedirs(OUT, exist_ok=True)
    dm, bm = list(DRAFT_MODELS), list(BOX_MODELS); n = 0
    # leaves to work on: first redraft the next few unproofread leaves if their draft used older instructions,
    # then draft new leaves
    unproofed = [l for l in range(FIRST, LAST + 1) if l != EX_LEAF and
                 (not proofread(l) or (l in FORCE and not os.path.exists(os.path.join(OUT, f'{l:03d}.txt'))))]
    redo = [l for l in unproofed[:REDO_NEXT] if os.path.exists(os.path.join(OUT, f'{l:03d}.txt')) and stale(l)]
    # the old draft is kept until its re-draft has succeeded; only then is it replaced
    redo = set([] if DRY else redo)
    for l in sorted(redo):
        print(f'leaf {l}: redrafting with instructions {VERSION} (old draft kept until the new one succeeds)')
    ex_imgs = bands(EX_LEAF)[0] if EX_TEXT and not DRY else None
    for leaf in unproofed:
        if n >= MAXL or not dm or not bm: break
        if done(leaf) and leaf not in redo: continue
        imgs, gm = bands(leaf); n += 1
        if DRY: print('dry run', leaf, 'gutter', gm, {k: len(v) for k, v in imgs.items()}, 'version', VERSION, 'example', EX_LEAF); continue
        meta = {'leaf': leaf, 'gutter': gm, 'version': VERSION, 'example': EX_LEAF}
        tp = os.path.join(OUT, f'{leaf:03d}.txt')
        if os.path.exists(tp) and leaf not in redo:   # only the positions are missing: keep the draft's own version
            try: meta.update({k: v for k, v in json.load(open(os.path.join(OUT, f'{leaf:03d}.meta.json'))).items() if k in ('version', 'example', 'draft_model')})
            except Exception: meta['version'] = None
        else:
            parts = []
            if ex_imgs:
                parts.append({'text': f'WORKED EXAMPLE. Leaf {EX_LEAF}, six images in order: {EX_LEAF}-L1, L2, L3, R1, R2, R3.'})
                for b in BANDS:
                    parts += [{'text': f'Image {EX_LEAF}-{b}:'}, {'inline_data': {'mime_type': 'image/jpeg', 'data': ex_imgs[b]}}]
                parts.append({'text': 'The correct, proofread transcription of that leaf, exactly as it should be written. '
                              'Copy its conventions (letter-spacing, italics, pointing, punctuation) when you transcribe the new leaf:\n' + EX_TEXT})
                parts.append({'text': 'END OF EXAMPLE. Now the leaf to transcribe.'})
            parts.append({'text': f'Leaf {leaf}. Six images follow in order: {leaf}-L1, L2, L3, R1, R2, R3.'})
            for b in BANDS:
                parts += [{'text': f'Image {leaf}-{b}:'}, {'inline_data': {'mime_type': 'image/jpeg', 'data': imgs[b]}}]
            parts.append({'text': f'Transcribe leaf {leaf}.'})
            txt = None
            while dm:
                try:
                    txt, use = call(dm[0], parts, system=PROMPT)
                    meta['draft_model'] = dm[0]; meta['draft_usage'] = use
                    break
                except Quota:
                    print('daily quota used up:', dm.pop(0))
            bad = os.path.join(OUT, f'{leaf:03d}.bad.txt')
            if not txt or f'=== END LEAF {leaf} ===' not in txt:
                if txt:   # keep the cut-off reply so it can be diagnosed
                    open(bad, 'w', encoding='utf-8').write(f'finishReason: {LASTREPLY["finish"]}\nmodel: {meta.get("draft_model")}\nversion: {VERSION}\n\n{txt}')
                print(f'leaf {leaf}: draft missing or cut off (finishReason {LASTREPLY["finish"]}); '
                      + ('old draft kept; ' if os.path.exists(tp) else '') + 'will retry another day'); continue
            open(tp, 'w', encoding='utf-8').write(txt)
            if os.path.exists(bad): os.remove(bad)
            if leaf in redo:   # new text is in: drop the old positions and record the new version now,
                ob = os.path.join(OUT, f'{leaf:03d}.boxes.json')   # so a positions failure retries positions only
                if os.path.exists(ob): os.remove(ob)
                json.dump(meta, open(os.path.join(OUT, f'{leaf:03d}.meta.json'), 'w'))
        boxes = {}
        for col in 'LR':
            bs = [f'{col}{i}' for i in (1, 2, 3)]
            parts = []
            for b in bs:
                parts += [{'text': f'Image {b}:'}, {'inline_data': {'mime_type': 'image/jpeg', 'data': imgs[b]}}]
            parts.append({'text': BOXQ.format(a=bs[0], b=bs[1], c=bs[2])})
            got = None
            while bm and got is None:
                try:
                    txt, use = call(bm[0], parts, json_out=True)
                    if not txt: break
                    raw = json.loads(txt)
                    got = {b: [{'t': d['t'], 'box': d['box_2d']} for d in raw.get(b, []) if 't' in d and 'box_2d' in d] for b in bs}
                    meta.setdefault('box_model', []).append(bm[0]); meta.setdefault('box_usage', []).append(use)
                except Quota:
                    print('daily quota used up:', bm.pop(0))
                except (ValueError, KeyError, TypeError, AttributeError) as e:
                    print(f'leaf {leaf}: bad position JSON ({e})'); break
            if got is None: boxes = None; break
            boxes.update(got)
        if boxes is None:
            print(f'leaf {leaf}: positions missing; will retry another day'); continue
        json.dump(boxes, open(os.path.join(OUT, f'{leaf:03d}.boxes.json'), 'w'), ensure_ascii=False)
        json.dump(meta, open(os.path.join(OUT, f'{leaf:03d}.meta.json'), 'w'))
        print(f'leaf {leaf}: ok ({sum(len(v) for v in boxes.values())} Hebrew words located)')
    left = sum(1 for l in range(FIRST, LAST + 1) if not done(l))
    print(f'{left} leaves still to draft')

if __name__ == '__main__':
    main()
