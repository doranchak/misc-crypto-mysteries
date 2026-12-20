"""vigrail.py: Vigenere-family (given keys, all 26 offsets) combined with per-line rail fence (spaces kept),
both orders, scored per line by language quadgrams.  usage: vigrail.py FILE_WITH_LINES KEY[,KEY..] LANGS"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import rail_decrypt
lines = [l.rstrip('\n') for l in open(sys.argv[1]) if l.strip()]
keys = sys.argv[2].split(','); langs = sys.argv[3].split(',')
Qs = {L: np.fromfile(f'data/quad_{L}.f32', dtype=np.float32).reshape(26, 26, 26, 26) for L in langs}
def score(s, Q):
    a = np.frombuffer(''.join(ch for ch in s.upper() if 'A' <= ch <= 'Z').encode(), dtype=np.uint8).astype(int) - 65
    if len(a) < 4: return -15.0
    return float(Q[a[:-3], a[1:-2], a[2:-1], a[3:]].mean())
def vigline(s, k, start, mode):
    out = []; i = start
    for ch in s:
        u = ch.upper()
        if 'A' <= u <= 'Z':
            c = ord(u) - 65; kk = k[i % len(k)]
            p = (c - kk) % 26 if mode == 0 else (kk - c) % 26 if mode == 1 else (c + kk) % 26
            out.append(chr(65 + p)); i += 1
        else: out.append(ch)
    return ''.join(out)
starts = []; n = 0
for l in lines: starts.append(n); n += sum(ch.isalpha() for ch in l)
res = []
for key in keys:
    base = [ord(c) - 65 for c in key.upper()]
    for off in range(26):
        k = [(b + off) % 26 for b in base]
        for mode in range(3):
            for L, Q in Qs.items():
                for order in ('vig>rail', 'rail>vig'):
                    tot = 0; best_lines = []
                    for l, st in zip(lines, starts):
                        best = (-99, None)
                        for r in range(1, 11):
                            offs = [0] if r == 1 else range(2 * r - 2)
                            for o in offs:
                                if order == 'vig>rail':
                                    d = rail_decrypt(vigline(l, k, st, mode), r, o) if r > 1 else vigline(l, k, st, mode)
                                else:
                                    d = vigline(rail_decrypt(l, r, o) if r > 1 else l, k, st, mode)
                                sc = score(d, Q)
                                if sc > best[0]: best = (sc, (r, o))
                        tot += best[0]; best_lines.append(best[1])
                    res.append((tot / len(lines), key, off, mode, L, order, best_lines))
res.sort(key=lambda x: -x[0])
for r in res[:6]: print('%.3f key=%s off=%d mode=%s lang=%s %s rails=%s' % (r[0], r[1], r[2], 'vig beau var'.split()[r[3]], r[4], r[5], r[6]))
