"""vigdict.py: dictionary attack - Vigenere / Beaufort / Variant (and autokey) with every key from a word list, plus Caesar/atbash.
usage: vigdict.py "CIPHERTEXT" [extra keys comma-separated]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

def autokey_dec(s, key, mode='vig'):
    k = [ord(c) - 65 for c in letters(key)]
    out = []; i = 0; pl = []
    for c in s:
        up = c.upper()
        if 'A' <= up <= 'Z':
            x = ord(up) - 65
            kk = k[i] if i < len(k) else pl[i - len(k)]
            p = {'vig': x - kk, 'beau': kk - x, 'var': x + kk}[mode] % 26
            pl.append(p); out.append(chr(p + 65)); i += 1
        else: out.append(c)
    return ''.join(out)

def run(ct, extra=(), nwords=50000, top=12):
    keys = [l.split()[0].upper() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'count_1w_top50k.txt'))][:nwords]
    keys = list(dict.fromkeys([k.upper() for k in extra] + keys))
    res = []
    for k in keys:
        if len(k) < 2: continue
        for mode in ('vig', 'beau', 'var'):
            d = vig(ct, k, mode); res.append((qscore(d), mode, k, d))
            d = autokey_dec(ct, k, mode); res.append((qscore(d), 'auto-' + mode, k, d))
    res.sort(reverse=True)
    return res[:top]

if __name__ == '__main__':
    ct = sys.argv[1]
    extra = sys.argv[2].split(',') if len(sys.argv) > 2 else []
    for s, m, k, d in run(ct, extra):
        print('%.2f %s %s' % (s, m, k))
