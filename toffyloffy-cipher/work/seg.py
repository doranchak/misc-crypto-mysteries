"""Split each line band into its glyphs and write glyphs.json (one entry per token
with its bounding box in the photo).  Alignment by dynamic programming: every inked
position must fall inside a glyph, blank gaps are free, glyph sizes follow a per-shape
prior, and cuts between touching glyphs go where the ink is thinnest.
Manual cut overrides (photo coordinates) can be given in cuts_manual.json."""
import json, os, numpy as np
from PIL import Image
im = np.array(Image.open('../original.jpg').convert('L'))
INK = im < 140
import cv2
_n, _lab, _st, _ = cv2.connectedComponentsWithStats(INK.astype(np.uint8), 8)
for _k in range(1, _n):
    if _st[_k, 4] < 12: INK[_lab == _k] = False

def parse():
    lines = []
    for l in open('transcription.txt'):
        if l.startswith('#') or ':' not in l: continue
        head, toks = l.split(':', 1)
        name, d, band, rng = head.split()
        b0, b1 = map(int, band.split('-')); r0, r1 = map(int, rng.split('-'))
        lines.append(dict(name=name, dir=d, band=(b0, b1), rng=(r0, r1), toks=toks.split()))
    return lines

# size of each glyph along the reading direction (px): rows = width, columns = height
WROW = dict(L=13, E=14, T=17, A=18, S=22, R=17, H=18, I=22, M=26, N=28, O=19, G=19, Y=27, U=15,
            W=22, D=22, F=28, B=14, P=16, C=17, K=15, V=16, T2=20, M0=16, **{'|': 6, '-': 12, '#': 16, '@': 30, 'E*': 10})
WCOL = dict(L=17, E=20, T=16, A=24, S=17, R=20, H=18, I=24, M=22, N=24, O=19, G=19, Y=22, U=20,
            W=24, D=10, F=12, B=22, P=24, C=18, K=17, V=18, T2=20, M0=18, **{'|': 6, '-': 4, '#': 16, '@': 34, 'E*': 10})
MANUAL = json.load(open('cuts_manual.json')) if os.path.exists('cuts_manual.json') else {}

def segment(L):
    b0, b1 = L['band']; r0, r1 = L['rng']
    sub = INK[b0:b1, r0:r1] if L['dir'] == 'r' else INK[r0:r1, b0:b1].T
    prof = sub.sum(axis=0).astype(float)
    T = len(prof); toks = L['toks']; n = len(toks)
    W = WROW if L['dir'] == 'r' else WCOL
    exp = [W.get(t, 18) for t in toks]
    fixed = {}                                   # token index -> forced start position
    for k, v in MANUAL.get(L['name'], {}).items(): fixed[int(k)] = v - r0
    def cutc(s):
        if s <= 0 or s >= T: return 0.0
        return min(prof[s - 1], prof[s])
    cum = np.concatenate([[0.0], np.cumsum(prof)])
    INF = 1e18
    A = np.full((n + 1, T + 1), INF)   # A[i][t]: i glyphs placed, last ends at t
    Bv = np.full((n + 1, T + 1), INF)  # Bv[i][t]: after optional blank gap, at t
    Ab = np.zeros((n + 1, T + 1), int); Bb = np.zeros((n + 1, T + 1), int)
    A[0][0] = 0
    for i in range(n + 1):
        # gap propagation
        for t in range(T + 1):
            v = A[i][t]; Bb[i][t] = t
            if t > 0 and Bv[i][t - 1] + prof[t - 1] * 6 < v:
                v = Bv[i][t - 1] + prof[t - 1] * 6; Bb[i][t] = Bb[i][t - 1]
            Bv[i][t] = v
        if i == n: break
        e = exp[i]; lo = max(2, int(e * 0.45)); hi = int(e * 1.9) + 3
        for s in range(T):
            if Bv[i][s] >= INF: continue
            if i in fixed and abs(s - fixed[i]) > 1: continue
            base = Bv[i][s] + cutc(s) * 1.5
            for w in range(lo, min(hi, T - s) + 1):
                t = s + w
                c = base + ((w - e) / e) ** 2 * 16 + cutc(t) * 1.5 + (60 if cum[t] - cum[s] < 25 else 0)
                if c < A[i + 1][t]: A[i + 1][t] = c; Ab[i + 1][t] = s
    # backtrack from best end (trailing gap allowed)
    t = T; bounds = []
    t = Bb[n][T]
    for i in range(n, 0, -1):
        s = Ab[i][t]; bounds.append((s, t)); t = Bb[i - 1][s]
    bounds = bounds[::-1]
    out = []
    for i, (a, b) in enumerate(bounds):
        blk = sub[:, a:b]; ys, xs = np.nonzero(blk)
        if len(xs) == 0: ys, xs = np.array([0, sub.shape[0] - 1]), np.array([0, b - a - 1])
        if L['dir'] == 'r':
            box = [r0 + a + xs.min(), b0 + ys.min(), r0 + a + xs.max() + 1, b0 + ys.max() + 1]
        else:
            box = [b0 + ys.min(), r0 + a + xs.min(), b0 + ys.max() + 1, r0 + a + xs.max() + 1]
        out.append(dict(line=L['name'], i=i, tok=toks[i], box=[int(v) for v in box], span=[int(a + r0), int(b + r0)]))
    return out

if __name__ == '__main__':
    allg = []
    for L in parse(): allg += segment(L)
    json.dump(allg, open('glyphs.json', 'w'), indent=0)
    print(len(allg), 'glyphs')
