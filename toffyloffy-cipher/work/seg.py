"""Split each line of a page into its glyphs and write pN_glyphs.json (one entry per token with
its bounding box in ../pageN.png).
  usage: python3.11 seg.py N        (N = 1, 2 or 3)
Inputs: pN.txt (lines in reading order, with bands), optional pN_cuts.json (manual glyph starts,
photo coordinates: {"LINE": {"token index": start}}), and for page 1 p1_spans.json (verified spans).
Alignment by dynamic programming: every inked position must fall inside a glyph, blank gaps are
free, glyph sizes follow a per-shape prior (times the page's '# scale'), and cuts between
touching glyphs go where the ink is thinnest."""
import json, os, sys
import numpy as np, cv2
from PIL import Image

PAGE = sys.argv[1]
im = np.array(Image.open(f'../page{PAGE}.png').convert('L'))
INK = im < 140
_n, _lab, _st, _ = cv2.connectedComponentsWithStats(INK.astype(np.uint8), 8)
for _k in range(1, _n):                       # drop specks
    if _st[_k, 4] < 20: INK[_lab == _k] = False

def parse():
    lines, scale = [], 1.0
    for l in open(f'p{PAGE}.txt'):
        if l.startswith('# scale'): scale = float(l.split()[2])
        if l.startswith('#') or ':' not in l: continue
        head, toks = l.split(':', 1)
        name, d, band, rng = head.split()
        b0, b1 = map(int, band.split('-')); r0, r1 = map(int, rng.split('-'))
        lines.append(dict(name=name, dir=d, band=(b0, b1), rng=(r0, r1), toks=toks.split()))
    return lines, scale

# size of each glyph along the reading direction at the Reddit image's scale (rows = width, columns = height)
WROW = dict(L=13, E=14, T=17, A=18, S=22, R=17, H=18, I=22, M=26, N=28, O=19, G=19, Y=27, U=15,
            W=22, D=22, F=28, B=14, P=16, C=17, K=15, V=16, X=18, J=22, Z=18, T2=20, M0=16,
            **{'|': 6, '-': 12, ',': 5, '#': 16, '@': 30, 'E*': 10})
WCOL = dict(L=17, E=20, T=16, A=24, S=17, R=20, H=18, I=24, M=22, N=24, O=19, G=19, Y=22, U=20,
            W=24, D=10, F=12, B=22, P=24, C=18, K=17, V=18, X=18, J=20, Z=18, T2=20, M0=18,
            **{'|': 6, '-': 4, ',': 5, '#': 16, '@': 34, 'E*': 10})
MANUAL = json.load(open(f'p{PAGE}_cuts.json')) if os.path.exists(f'p{PAGE}_cuts.json') else {}
SPANS = json.load(open('p1_spans.json')) if PAGE == '1' else {}

def view(L):
    b0, b1 = L['band']; r0, r1 = L['rng']
    return INK[b0:b1, r0:r1] if L['dir'] == 'r' else INK[r0:r1, b0:b1].T

def dp(L, sub, scale):
    prof = sub.sum(axis=0).astype(float)
    T = len(prof); toks = L['toks']; n = len(toks); r0 = L['rng'][0]
    W = WROW if L['dir'] == 'r' else WCOL
    exp = [W.get(t, 18) * scale for t in toks]
    fixed = {int(k): v - r0 for k, v in MANUAL.get(L['name'], {}).items()}
    cum = np.concatenate([[0.0], np.cumsum(prof)])
    def cutc(s):
        return 0.0 if s <= 0 or s >= T else min(prof[s - 1], prof[s])
    INF = 1e18
    A = np.full((n + 1, T + 1), INF); Bv = np.full((n + 1, T + 1), INF)
    Ab = np.zeros((n + 1, T + 1), int); Bb = np.zeros((n + 1, T + 1), int)
    A[0][0] = 0
    minink = 25 * scale * scale
    for i in range(n + 1):
        for t in range(T + 1):                       # blank gaps
            v = A[i][t]; Bb[i][t] = t
            if t > 0 and Bv[i][t - 1] + prof[t - 1] * 6 < v:
                v = Bv[i][t - 1] + prof[t - 1] * 6; Bb[i][t] = Bb[i][t - 1]
            Bv[i][t] = v
        if i == n: break
        e = exp[i]; lo = max(2, int(e * 0.45)); hi = int(e * 1.9) + 3
        if i + 1 in fixed: lo, hi = 2, int(e * 3) + 6        # a manual cut fixes this glyph's end
        for s in range(T):
            if Bv[i][s] >= INF: continue
            if i in fixed and abs(s - fixed[i]) > 1: continue
            base = Bv[i][s] + cutc(s) * 1.5
            for w in range(lo, min(hi, T - s) + 1):
                t = s + w
                c = base + ((w - e) / e) ** 2 * 16 + cutc(t) * 1.5 + (60 if cum[t] - cum[s] < minink and toks[i] not in ',-|' else 0)
                if c < A[i + 1][t]: A[i + 1][t] = c; Ab[i + 1][t] = s
    t = Bb[n][T]; bounds = []
    for i in range(n, 0, -1):
        s = Ab[i][t]; bounds.append((s, t)); t = Bb[i - 1][s]
    return bounds[::-1]

def segment(L, scale):
    sub = view(L); b0 = L['band'][0]; r0 = L['rng'][0]
    if L['name'] in SPANS:
        bounds = [(a - r0, b - r0) for a, b in SPANS[L['name']]]
        assert len(bounds) == len(L['toks']), L['name']
    else:
        bounds = dp(L, sub, scale)
    out = []
    for i, (a, b) in enumerate(bounds):
        a, b = max(0, a), min(sub.shape[1], b)
        ys, xs = np.nonzero(sub[:, a:b])
        if len(xs) == 0: ys, xs = np.array([0, sub.shape[0] - 1]), np.array([0, max(0, b - a - 1)])
        if L['dir'] == 'r':
            box = [r0 + a + xs.min(), b0 + ys.min(), r0 + a + xs.max() + 1, b0 + ys.max() + 1]
        else:
            box = [b0 + ys.min(), r0 + a + xs.min(), b0 + ys.max() + 1, r0 + a + xs.max() + 1]
        out.append(dict(line=L['name'], i=i, tok=L['toks'][i], box=[int(v) for v in box], span=[int(a + r0), int(b + r0)]))
    return out

if __name__ == '__main__':
    lines, scale = parse()
    allg = []
    for L in lines: allg += segment(L, scale)
    json.dump(allg, open(f'p{PAGE}_glyphs.json', 'w'), indent=0)
    print(f'page {PAGE}: {len(allg)} glyphs in {len(lines)} lines')
