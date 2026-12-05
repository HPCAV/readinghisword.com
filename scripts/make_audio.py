"""One pronunciation file per lexicon lemma: demo/audio/<Strong's>.mp3 (Dick, Dec 4, 2026).
Both languages use the Thorsten voice (Piper, CC0 data; Dick chose it over a native Israeli voice): Hebrew is fed
academic IPA built from the lexicon transliteration; Greek is fed (Piper, CC0 data) fed eSpeak's Ancient Greek (Erasmian-style) IPA."""
import json, glob, os, re, subprocess, sys, tempfile, warnings
warnings.filterwarnings('ignore')
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
import say
OUT = 'demo/audio'; os.makedirs(OUT, exist_ok=True)
AF = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.12'

def job(chunk):
    done = 0
    for s, kind, text in chunk:
        out = f'{OUT}/{s}.mp3'
        if os.path.exists(out): continue
        with tempfile.NamedTemporaryFile(suffix='.wav') as w:
            try:
                if kind == 'he': say.neural_wav(say.ipa(text, 'he'), w.name)
                else: say.neural_wav(say.ipa(text, 'grc'), w.name)
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', w.name, '-af', AF, '-ar', '22050', '-ac', '1', '-b:a', '32k', out], check=True)
                done += 1
            except Exception as e:
                print('FAIL', s, e, flush=True)
    return done

items = []
for f in sorted(glob.glob('demo/data/words/*.json')):
    x = json.load(open(f))
    for v in (x.values() if isinstance(x, dict) else x):
        if not isinstance(v, dict) or not v.get('s'): continue
        s = v['s']
        if s[0] == 'H':
            tr = (v.get('tr') or '').strip()
            if re.search(r'[a-z]', tr): items.append((s, 'he', '[[' + say.he_phonemes(tr, v.get('lemma', '')) + ']]'))
        else:
            lem = re.sub(r'[^Ͱ-Ͽἀ-῿\s]', ' ', v.get('lemma') or '').strip()
            if lem: items.append((s, 'el', lem))
print(len(items), 'words', flush=True)
n = os.cpu_count() or 2
chunks = [items[i::n] for i in range(n)]
with ProcessPoolExecutor(n) as ex:
    print('made', sum(ex.map(job, chunks)), flush=True)
