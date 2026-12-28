"""Null calibration: run the same H1 (unkeyed Polybius pairs) and H3 (base-6 -> base-26/27)
screens on shuffled glyph sequences (same word lengths, same glyph counts) and report the
distribution of the best score, to compare with the real best.
Usage: python3.11 -I null_calib.py <quad_en.npy> <n_shuffles>
"""
import sys, itertools, random
import numpy as np
Q = np.load(sys.argv[1]); N = int(sys.argv[2])
W = ["ABBCDEAEDE", "BCDE", "ACFAADDCBCBDEDDAEDEAC"]
SYMS = "ABCDEF"
PERMS = list(itertools.permutations(range(6)))
SQ = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ',
      'A1B2C3D4E5F6G7H8I9J0KLMNOPQRSTUVWXYZ']

def qs(s):
    a = np.array([ord(c) - 65 for c in s if 'A' <= c <= 'Z'])
    if len(a) < 4: return -9.0
    k = ((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:]
    return float(Q[k].mean())

def h1(words3):
    variants = [[words3[0], words3[1], words3[2][:-1]], [words3[0], words3[1], words3[2][1:]],
                [''.join(words3)[:-1]], [''.join(words3)[1:]]]
    best = -99
    for sq in SQ:
        for words in variants:
            for perm in PERMS:
                val = dict(zip(SYMS, perm))
                for swap in (0, 1):
                    t = []
                    for w in words:
                        s = ''
                        for i in range(0, len(w) - 1, 2):
                            r, c = val[w[i]], val[w[i + 1]]
                            if swap: r, c = c, r
                            s += sq[r * 6 + c]
                        t.append(s)
                    t = ' '.join(t)
                    sc = qs(t) - 0.5 * sum(ch.isdigit() for ch in t)
                    if sc > best: best = sc
    return best

def h3(words3):
    best = -99
    for perm in PERMS:
        val = dict(zip(SYMS, perm))
        for rev in (0, 1):
            for base, off in ((26, 0), (27, 1)):
                for whole in (0, 1):
                    ws = [''.join(words3)] if whole else words3
                    out = ''
                    for w in ws:
                        n = 0
                        for ch in (w[::-1] if rev else w): n = n * 6 + val[ch]
                        s = ''
                        while n:
                            n, d = divmod(n, base)
                            if off and d == 0: continue
                            s = chr(65 + d - off) + s
                        out += s
                    sc = qs(out)
                    if sc > best: best = sc
    return best

random.seed(1)
flat = list(''.join(W))
b1, b3 = [], []
for k in range(N):
    random.shuffle(flat)
    s = ''.join(flat); ws = [s[:10], s[10:14], s[14:]]
    b1.append(h1(ws)); b3.append(h3(ws))
r1, r3 = h1(W), h3(W)
print('H1 real best %.3f ; shuffled best: mean %.3f sd %.3f max %.3f ; real rank %d/%d' % (
    r1, np.mean(b1), np.std(b1), max(b1), sum(x >= r1 for x in b1), N))
print('H3 real best %.3f ; shuffled best: mean %.3f sd %.3f max %.3f ; real rank %d/%d' % (
    r3, np.mean(b3), np.std(b3), max(b3), sum(x >= r3 for x in b3), N))
