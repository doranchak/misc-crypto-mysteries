"""Hypothesis screen for the six-glyph Polaroid caption.
Glyph classes (top->bottom, o = circle, | = stick, _ = blank):
  A o_o   B ||o   C |||   D o|o   E |o|   F o||
Usage: python3.11 -I hyp.py <quad_en.npy> <out_dir>
Prints only scores/keys; full candidate lists go to files in out_dir.
"""
import sys, itertools, json
import numpy as np

Q = np.load(sys.argv[1]); OUT = sys.argv[2]
W = ["ABBCDEAEDE", "BCDE", "ACFAADDCBCBDEDDAEDEAC"]
SYMS = "ABCDEF"

def qs(s):
    a = np.array([ord(c) - 65 for c in s if 'A' <= c <= 'Z'])
    if len(a) < 4: return -9.0
    k = ((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:]
    return float(Q[k].mean())

print('calibration: english', round(qs('THEREHEWASSTANDINGINTHESTREET'), 3),
      'random', round(np.mean([qs(''.join(np.random.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 17))) for _ in range(2000)]), 3))

res = {}
# ---------- H1: glyph pairs -> 6x6 Polybius (unkeyed alphanumeric squares) ----------
SQUARES = {'A-Z0-9': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
           '0-9A-Z': '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ',
           'A1B2..': 'A1B2C3D4E5F6G7H8I9J0KLMNOPQRSTUVWXYZ'}
VARIANTS = {'as-is(w3 drop last)': [W[0], W[1], W[2][:-1]],
            'w3 drop first': [W[0], W[1], W[2][1:]],
            'stream drop last': [''.join(W)[:-1]],
            'stream drop first': [''.join(W)[1:]]}
out = []
for sqn, sq in SQUARES.items():
    for vn, words in VARIANTS.items():
        for perm in itertools.permutations(range(6)):
            val = dict(zip(SYMS, perm))
            for swap in (0, 1):
                txt = []
                for w in words:
                    s = ''
                    for i in range(0, len(w) - 1, 2):
                        r, c = val[w[i]], val[w[i + 1]]
                        if swap: r, c = c, r
                        s += sq[r * 6 + c]
                    txt.append(s)
                t = ' '.join(txt)
                nd = sum(ch.isdigit() for ch in t)
                out.append((qs(t) - 0.5 * nd, sqn, vn, ''.join(map(str, perm)), swap, t))
out.sort(reverse=True)
with open(OUT + '/h1_polybius_top200.txt', 'w') as f:
    for o in out[:200]: f.write('%.3f\t%s\t%s\tperm=%s\tswap=%d\t%s\n' % o)
print('H1 polybius: tried', len(out), 'best score', round(out[0][0], 3), out[0][1:5])
res['H1_best'] = out[0][0]

# ---------- H3: each word = base-6 number -> base-26 / base-27 letters ----------
out = []
for perm in itertools.permutations(range(6)):
    val = dict(zip(SYMS, perm))
    for rev in (0, 1):
        for base, off in ((26, 0), (27, 1)):
            for whole in (0, 1):
                ws = [''.join(W)] if whole else W
                txt = []
                ok = True
                for w in ws:
                    w2 = w[::-1] if rev else w
                    n = 0
                    for ch in w2: n = n * 6 + val[ch]
                    s = ''
                    while n:
                        n, d = divmod(n, base)
                        if off and d == 0: s = ' ' + s; continue
                        s = chr(65 + d - off) + s
                    txt.append(s)
                t = ' '.join(txt)
                out.append((qs(t.replace(' ', '')), ''.join(map(str, perm)), rev, base, whole, t))
out.sort(reverse=True)
with open(OUT + '/h3_base6_top200.txt', 'w') as f:
    for o in out[:200]: f.write('%.3f\tperm=%s\trev=%d\tbase=%d\twhole=%d\t%s\n' % o)
print('H3 base-6 -> base-26/27: tried', len(out), 'best', round(out[0][0], 3), out[0][1:5])

# ---------- H7: glyph = Braille column (3 dots), two glyphs = one cell ----------
BR = {1: 'A', 3: 'B', 9: 'C', 25: 'D', 17: 'E', 11: 'F', 27: 'G', 19: 'H', 10: 'I', 26: 'J',
      5: 'K', 7: 'L', 13: 'M', 29: 'N', 21: 'O', 15: 'P', 31: 'Q', 23: 'R', 14: 'S', 30: 'T',
      37: 'U', 39: 'V', 58: 'W', 45: 'X', 61: 'Y', 53: 'Z'}
# dot bits: 1=dot1(top-left) 2=dot2 4=dot3 8=dot4(top-right) 16=dot5 32=dot6
SHAPE = {'A': 'o_o', 'B': '||o', 'C': '|||', 'D': 'o|o', 'E': '|o|', 'F': 'o||'}
for pol in ('circle=dot', 'stick=dot'):
    for amid in (0, 1):
        for vn, words in VARIANTS.items():
            col = {}
            for g, sh in SHAPE.items():
                bits = []
                for k, ch in enumerate(sh):
                    if ch == '_': b = amid
                    else: b = (ch == 'o') if pol == 'circle=dot' else (ch == '|')
                    bits.append(int(b))
                col[g] = bits
            txt = []
            for w in words:
                s = ''
                for i in range(0, len(w) - 1, 2):
                    l, r = col[w[i]], col[w[i + 1]]
                    v = l[0] * 1 + l[1] * 2 + l[2] * 4 + r[0] * 8 + r[1] * 16 + r[2] * 32
                    s += BR.get(v, '?')
                txt.append(s)
            print('H7 braille', pol, 'A-middle=%d' % amid, vn, ' '.join(txt))

# ---------- H6: Morse reading per glyph ----------
MORSE = {'A': 'I', 'B': 'N', 'C': 'T', 'D': 'R', 'E': 'K', 'F': 'A'}
print('H6 morse (circle=dot, top->bottom):', ' '.join(''.join(MORSE[c] for c in w) for w in W))
json.dump(res, open(OUT + '/hyp_summary.json', 'w'))
