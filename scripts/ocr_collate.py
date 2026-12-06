"""Context-checked OCR correction: fix Latin-script words in one OCR using a second OCR of the same edition.
A word unknown to the second OCR is replaced by the word that the second OCR has between the same two neighbours,
if that word is within a small edit distance. Greek is untouched."""
import re, collections, difflib
TOK = re.compile(r"[A-Za-z]+")
def _stream(text):
    text = re.sub(r'-\s*\n\s*(?=[a-z])', '', text)
    return [w.lower() for w in TOK.findall(text)]
class Collator:
    def __init__(self, other_text, own_text=''):
        s = _stream(other_text); self.vocab = collections.Counter(s); self.own = collections.Counter(_stream(own_text))
        self.ctx = collections.defaultdict(collections.Counter)
        for a, b, c in zip(s, s[1:], s[2:]): self.ctx[(a, c)][b] += 1
        self.fixed = collections.Counter()
    def fix(self, text):
        ms = list(TOK.finditer(text)); rep = {}
        for k, m in enumerate(ms):
            w = m.group(0); lw = w.lower()
            if self.vocab.get(lw, 0) > 1 or k == 0 or k == len(ms) - 1: continue
            cands = self.ctx.get((ms[k - 1].group(0).lower(), ms[k + 1].group(0).lower()))
            if not cands: continue
            c, _ = cands.most_common(1)[0]
            if self.own.get(lw, 0) >= 2 and self.vocab.get(lw, 0) >= 1: continue
            if self.vocab.get(c, 0) < 2 or self.own.get(lw, 0) >= 3: continue
            if c == lw or abs(len(c) - len(lw)) > 2 or difflib.SequenceMatcher(None, c, lw).ratio() < 0.6: continue
            c2 = c.upper() if w.isupper() and len(w) > 1 else (c.capitalize() if w[0].isupper() else c)
            rep[k] = c2; self.fixed[(w, c2)] += 1
        if not rep: return text
        out, i = [], 0
        for k, m in enumerate(ms):
            if k in rep: out.append(text[i:m.start()]); out.append(rep[k]); i = m.end()
        out.append(text[i:]); return ''.join(out)
