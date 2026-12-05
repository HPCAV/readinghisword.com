"""Pronunciation audio for the word study, made offline with eSpeak NG (GPL program; the audio is ours, CC0).
Hebrew: built from the lexicon's syllable-divided transliteration (e.g. "be.re.shit"), stressed on the last
syllable unless the lemma carries the penultimate-stress mark (U+05AB), read with the Hebrew voice's phonemes.
Greek: the lemma itself, read by eSpeak's Ancient Greek voice (reconstructed, close to Erasmian) or modern Greek."""
import re, subprocess, sys, os, tempfile

def he_phonemes(tr, lemma=''):
    words_tr = tr.split()
    words_he = (lemma or '').split()
    out = []
    for i, w in enumerate(words_tr):
        syl = [s for s in re.split(r'[.\-]', w.lower()) if s]
        conv = []
        for s in syl:
            s = s.replace('sh', 'S').replace('ch', 'X').replace('kh', 'X').replace('ph', 'f').replace('q', 'k').replace('y', 'j').replace('r', 'Q"')
            conv.append(s)
        pen = i < len(words_he) and '֫' in words_he[i]
        k = len(conv) - (2 if pen and len(conv) > 1 else 1)
        conv[k] = "'" + conv[k]
        out.append(''.join(conv))
    return ' '.join(out)

def wav(text, voice, path, speed=125):
    subprocess.run(['espeak-ng', '-v', voice, '-s', str(speed), '-g', '6', '-w', path, text], check=True)

def mp3(wavs, out, gap=0.8):
    with tempfile.TemporaryDirectory() as d:
        lst = os.path.join(d, 'l.txt'); sil = os.path.join(d, 'sil.wav')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r=22050:cl=mono', '-t', str(gap), sil], check=True)
        with open(lst, 'w') as f:
            for w in wavs: f.write(f"file '{w}'\nfile '{sil}'\n")
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ar', '22050', '-ac', '1', '-b:a', '48k', out], check=True)

# ---- Neural voice (Piper, Thorsten German voice, CC0 data): fed our own IPA, so it reads Hebrew and Greek ----
_voice = None
def ipa(text, voice):
    r = subprocess.run(['espeak-ng', '-v', voice, '-q', '--ipa', text], capture_output=True, text=True, check=True)
    return r.stdout.strip().replace('\n', ' ')

def neural_wav(ipa_text, path, model='/home/claude/voices/de_DE-thorsten-high.onnx', length=1.25):
    global _voice
    import wave, numpy as np
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    if _voice is None: _voice = PiperVoice.load(model)
    ph = ['^'] + [c for c in ipa_text if c in _voice.config.phoneme_id_map] + ['$'] if '^' in _voice.config.phoneme_id_map else [c for c in ipa_text if c in _voice.config.phoneme_id_map]
    ids = _voice.phonemes_to_ids([c for c in ph if c not in '^$'])
    audio = _voice.phoneme_ids_to_audio(ids, SynthesisConfig(length_scale=length, noise_scale=0.5, noise_w_scale=0.6))
    a = (np.clip(audio, -1, 1) * 32767).astype('int16')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(_voice.config.sample_rate); w.writeframes(a.tobytes())

# ---- Native Israeli Hebrew voice "Shaul" (Phonikud VITS; non-commercial license, approved by Dick Dec 4, 2026) ----
_shaul = None
def shaul_wav(ipa_text, path, length=1.15):
    global _shaul
    import json, wave, numpy as np, onnxruntime as ort
    if _shaul is None:
        c = json.load(open('/home/claude/voices/shaul-config.json'))
        _shaul = (ort.InferenceSession('/home/claude/voices/shaul-model.onnx'), c)
    sess, c = _shaul
    m = c['phoneme_id_map']
    t = ipa_text.replace('ɡ', 'g')
    ids = [m['^'][0] if isinstance(m['^'], list) else m['^'], 0]
    for ch in t:
        if ch in m: v = m[ch]; ids += [v[0] if isinstance(v, list) else v, 0]
    ids.append(m['$'][0] if isinstance(m['$'], list) else m['$'])
    inp = {'input': np.array([ids], dtype=np.int64), 'input_lengths': np.array([len(ids)], dtype=np.int64),
           'scales': np.array([0.667, length, 0.8], dtype=np.float32)}
    names = [i.name for i in sess.get_inputs()]
    audio = sess.run(None, {k: v for k, v in inp.items() if k in names})[0].squeeze()
    a = (np.clip(audio, -1, 1) * 32767).astype('int16')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(c['audio']['sample_rate']); w.writeframes(a.tobytes())
