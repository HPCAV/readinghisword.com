"""Export a Bible to KJV-numbered per-book JSON, choosing per book (per chapter in Psalms) whichever of libsword's
versification tables (KJV identity, NRSV, Segond, Synodal, Leningrad) best fits the source's real verses.
Usage: sword_export.py --mod MODULE OUT      (installed in /home/claude/sword; read in its declared versification)
       sword_export.py --json SRCDIR OUT     (per-book JSON in the source's own numbering)
KJV verse 1 of a psalm also gets any title verses the source numbers separately."""
import Sword, sys, json, os
meta = json.load(open('/home/claude/rhw/demo/data/meta.json'))['books']
OSIS = {'Gen':'Gen','Exo':'Exod','Lev':'Lev','Num':'Num','Deu':'Deut','Jos':'Josh','Jdg':'Judg','Rut':'Ruth','1Sa':'1Sam','2Sa':'2Sam','1Ki':'1Kgs','2Ki':'2Kgs','1Ch':'1Chr','2Ch':'2Chr','Ezr':'Ezra','Neh':'Neh','Est':'Esth','Job':'Job','Psa':'Ps','Pro':'Prov','Ecc':'Eccl','Sng':'Song','Isa':'Isa','Jer':'Jer','Lam':'Lam','Ezk':'Ezek','Dan':'Dan','Hos':'Hos','Jol':'Joel','Amo':'Amos','Oba':'Obad','Jon':'Jonah','Mic':'Mic','Nam':'Nah','Hab':'Hab','Zep':'Zeph','Hag':'Hag','Zec':'Zech','Mal':'Mal','Mat':'Matt','Mrk':'Mark','Luk':'Luke','Jhn':'John','Act':'Acts','Rom':'Rom','1Co':'1Cor','2Co':'2Cor','Gal':'Gal','Eph':'Eph','Php':'Phil','Col':'Col','1Th':'1Thess','2Th':'2Thess','1Ti':'1Tim','2Ti':'2Tim','Tit':'Titus','Phm':'Phlm','Heb':'Heb','Jas':'Jas','1Pe':'1Pet','2Pe':'2Pet','1Jn':'1John','2Jn':'2John','3Jn':'3John','Jud':'Jude','Rev':'Rev'}
TABLES = ['KJV', 'NRSV', 'Segond', 'Synodal', 'Leningrad', 'Hebrew']
# Hebrew chapter breaks SWORD's Leningrad table misses (book: list of (kjv chapter, first verse, last verse, src chapter, src first verse))
HEB = {'Jol': [(2, 28, 32, 3, 1), (3, 1, 21, 4, 1)], 'Mal': [(4, 1, 6, 3, 19)]}
kjv = {b['id']: {int(c): len(v) for c, v in json.load(open(f'/home/claude/rhw/demo/sv/{b["id"]}.json')).items()} for b in meta}
mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
PSALMS = sys.argv[4] if len(sys.argv) > 4 else ''   # force one table for Psalms (e.g. Synodal for LXX-numbered Bibles)
import re, html as H
def clean(raw):   # our own markup stripping: libsword's stripText drops text that follows a psalm <title>
    raw = re.sub(r'<note\b.*?</note>', '', raw, flags=re.S)
    # drop editors' section headings, keep psalm titles; a "heading" that starts with a verse number is mis-tagged verse text (Ohienko Ps 116:1)
    raw = re.sub(r'<title\b(?![^>]*(canonical="true"|type="psalm"))[^>]*(?<!/)>([^<]*)</title>',
                 lambda m: ' ' + re.sub(r'^\d+\s+', '', m.group(2).strip()) + ' ' if re.match(r'\s*\d+\s', m.group(2)) else ' ', raw)
    raw = re.sub(r'</?(title|l|lg|p|div)\b[^>]*/?>', ' ', raw)
    t = ' '.join(H.unescape(re.sub(r'<[^>]+>', '', raw)).split())
    # Chinese: no spaces between characters (CrossWire's word tagging adds them), except the customary space before 神
    t = re.sub(r'(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])\s+(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])(?!神)', '', t)
    return t
src_data = {}
if mode == '--mod':
    mgr = Sword.SWMgr('/home/claude/sword'); mod = mgr.getModule(src)
    v11n = mod.getConfigEntry('Versification') or 'KJV'
    for b in meta:
        d = {}; k = Sword.VerseKey(); k.setVersificationSystem(v11n)
        k.setText(f'{OSIS[b["id"]]} 1:1'); cmax = k.getChapterMax()
        for c in range(1, cmax + 1):
            k.setText(f'{OSIS[b["id"]]} {c}:1'); vmax = k.getVerseMax()
            for v in range(1, vmax + 1):
                k.setText(f'{OSIS[b["id"]]} {c}:{v}'); mod.setKey(k)
                t = clean(mod.getRawEntry())
                if t: d.setdefault(c, {})[v] = t
        src_data[b['id']] = d
else:
    for b in meta:
        raw = json.load(open(f'{src}/{b["id"]}.json'))
        src_data[b['id']] = {int(c): {int(v): t for v, t in vs.items()} for c, vs in raw.items()}
def mapped(table, bid, c, v):
    if table == 'KJV': return c, v
    if table == 'Hebrew':
        for kc, a, z, sc, sv in HEB.get(bid, []):
            if c == kc and a <= v <= z: return sc, sv + (v - a)
        return mapped('Segond', bid, c, v)
    k = Sword.VerseKey(); k.setVersificationSystem('KJV'); k.setText(f'{OSIS[bid]} {c}:{v}')
    t = Sword.VerseKey(); t.setVersificationSystem(table); t.positionFrom(k)
    return t.getChapter(), t.getVerse()
def plan(table, bid, chapters):
    """map KJV verses of these chapters; score = verses found - duplicates; also count source verses left unused"""
    m = {}; used = {}; found = 0
    for c in chapters:
        for v in range(1, kjv[bid][c] + 1):
            nc, nv = mapped(table, bid, c, v); m[(c, v)] = (nc, nv)
            if src_data[bid].get(nc, {}).get(nv): found += 1; used[(nc, nv)] = used.get((nc, nv), 0) + 1
    dup = sum(n - 1 for n in used.values())
    touched = {nc for (nc, nv) in used}
    unused = sum(1 for nc in touched for nv in src_data[bid].get(nc, {}) if (nc, nv) not in used)
    return found - 2 * dup - 0.5 * unused, m
os.makedirs(out, exist_ok=True); total = empty = 0; report = []; allused = {}
for b in meta:
    bid = b['id']; groups = [[c] for c in kjv[bid]] if bid == 'Psa' else [list(kjv[bid])]   # per book (per chapter in Psalms)
    res = {}
    for chs in groups:
        tabs = [PSALMS] if (bid == 'Psa' and PSALMS) else [t for t in TABLES if not (b in meta[39:] and t in ('Leningrad', 'Hebrew'))]   # Leningrad has no NT (libsword crashes in Revelation)
        best = max((plan(t, bid, chs) + (t,) for t in tabs), key=lambda x: x[0])
        if best[2] != 'KJV' and bid != 'Psa': report.append(f'{bid}{chs[0]}:{best[2]}')
        for (c, v), nn in best[1].items():
            if src_data[bid].get(nn[0], {}).get(nn[1]): allused[(bid,) + nn] = allused.get((bid,) + nn, 0) + 1
        if bid == 'Psa' and src == 'UkrOgienko' and chs == [116]:   # Ohienko keeps Hebrew verse numbers inside its LXX 114/115
            best = (0, {(116, v): ((114, 2) if v == 1 else (0, 0) if v == 2 else (114, v) if v <= 9 else (115, v)) for v in range(1, 20)}, 'override')
        for (c, v), (nc, nv) in best[1].items():
            t = src_data[bid].get(nc, {}).get(nv, '')
            if bid == 'Psa' and v == 1 and 1 < nv <= 3:   # titles numbered separately in the source
                t = ' '.join(src_data[bid].get(nc, {}).get(x, '') for x in range(1, nv + 1)).strip()
            if bid == 'Psa' and v == 1: t = re.sub(r'^\d+\s*', '', t)
            if t: res.setdefault(str(c), {})[str(v)] = t; total += 1
            else: empty += 1
    json.dump(res, open(f'{out}/{bid}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
srcn = sum(len(vs) for d in src_data.values() for vs in d.values())
print(out.split('/')[-1], total, 'verses,', empty, 'empty;', sum(n - 1 for n in allused.values()), 'source verses used twice;', srcn - len(allused), 'source verses unused;', len(report), 'chapters remapped')
