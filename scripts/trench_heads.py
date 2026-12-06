"""List candidate section-heading lines in the Trench DLI OCR. Usage: python3 -I trench_heads.py OCR.txt"""
import sys, re
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
G = r'[Ͱ-Ͽἀ-῿]'
RX = re.compile(r'^\s*(?:§|S\$|ᾧ|ἢ|ἃ|ὃ|ὁ|Ὃ|S|8|\$)?\s*([ivxlcuIVXLCΧΙχῖινΥ1\[\]]{1,9})\s*[.,\]l]?\s+(' + G + r'.*)$')
def heads():
    for i, l in enumerate(L):
        if i < 1300 or 'TESTAMENT' in l.upper() or 'NONYM' in l.upper(): continue
        m = RX.match(l)
        if m and len(l) < 100 and len(re.findall(G, m.group(2))) >= 4 and not L[i-1].strip():
            yield i, m.group(1), m.group(2).strip()
if __name__ == '__main__':
    for i, n, g in heads(): print(i + 1, n, '|', g[:70])
