"""H8: each glyph = 3 bits (top, middle, bottom slot; circle vs stick), concatenated and read as
5-bit (Bacon / A=0..Z=25), 6-bit, 7-bit or 8-bit ASCII groups, with every polarity, slot order,
treatment of the blank middle in glyph A, start offset, and bit order.  Prints only the best
scores; the top candidates go to a file.
Usage: python3.11 -I bits.py <quad_en.npy> <out_file>
"""
import sys, itertools
import numpy as np
Q = np.load(sys.argv[1])
W = ["ABBCDEAEDE", "BCDE", "ACFAADDCBCBDEDDAEDEAC"]
SHAPE = {'A': 'o_o', 'B': '||o', 'C': '|||', 'D': 'o|o', 'E': '|o|', 'F': 'o||'}

def qs(s):
    a = np.array([ord(c) - 65 for c in s.upper() if 'A' <= c.upper() <= 'Z'])
    if len(a) < 4: return -9.0
    k = ((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:]
    return float(Q[k].mean())

BAC24 = 'ABCDEFGHIKLMNOPQRSTUWXYZ'
cands = []
for pol in ('circle=1', 'stick=1'):
    for blank in ('0', '1'):
        for order in ('top-down', 'bottom-up'):
            def gbits(g):
                s = SHAPE[g] if order == 'top-down' else SHAPE[g][::-1]
                out = ''
                for ch in s:
                    if ch == '_': out += blank
                    elif ch == 'o': out += '1' if pol == 'circle=1' else '0'
                    else: out += '0' if pol == 'circle=1' else '1'
                return out
            for scope in ('whole', 'per-word', 'w1w2|w3'):
                if scope == 'whole': segs = [''.join(W)]
                elif scope == 'per-word': segs = W
                else: segs = [W[0] + W[1], W[2]]
                streams = [''.join(gbits(g) for g in s) for s in segs]
                for n in (5, 6, 7, 8):
                    for off in range(n):
                        for msb in (1, 0):
                            txt = ''
                            nonprint = 0
                            for st in streams:
                                st = st[off:]
                                for i in range(0, len(st) - n + 1, n):
                                    b = st[i:i + n] if msb else st[i:i + n][::-1]
                                    v = int(b, 2)
                                    if n == 5:
                                        txt += chr(65 + v) if v < 26 else '?'
                                    elif n == 6:
                                        txt += chr(65 + v) if v < 26 else ('?' if v > 26 else ' ')
                                    else:
                                        if 32 <= v < 127: txt += chr(v)
                                        else: txt += '?'; nonprint += 1
                                txt += ' '
                            letters = sum(c.isalpha() for c in txt)
                            sc = qs(txt) - 0.3 * (len(txt.replace(' ', '')) - letters)
                            cands.append((sc, pol, blank, order, scope, n, off, msb, txt.strip()))
                            if n == 5:
                                t24 = ''
                                for st in streams:
                                    st = st[off:]
                                    for i in range(0, len(st) - 4, 5):
                                        v = int(st[i:i + 5] if msb else st[i:i + 5][::-1], 2)
                                        t24 += BAC24[v] if v < 24 else '?'
                                    t24 += ' '
                                cands.append((qs(t24) - 0.3 * t24.count('?'), pol, blank, order, scope, 'bacon24', off, msb, t24.strip()))
cands.sort(key=lambda x: -x[0])
with open(sys.argv[2], 'w') as f:
    for c in cands[:300]: f.write('\t'.join(map(str, c)) + '\n')
print('H8 bit-stream readings tried:', len(cands), ' best score %.3f' % cands[0][0], cands[0][1:8])
# printable-ASCII fraction for 7/8-bit readings (English text would be ~100% printable letters)
best_pr = max((sum(ch.isalpha() or ch == ' ' for ch in c[8]) / max(1, len(c[8])), c[1:8]) for c in cands if c[5] in (7, 8))
print('best letter+space fraction among 7/8-bit readings: %.2f' % best_pr[0], best_pr[1])
