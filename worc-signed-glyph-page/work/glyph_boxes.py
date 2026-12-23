"""Find one bounding box per transcribed glyph by dynamic programming over the column ink profile of each line.
Cuts go through low-ink columns; each cell width gets a Gaussian prior from its glyph code (re-estimated over
3 passes). Manual cut overrides (work/cut_overrides.json: {line: {glyph_index: [x0, x1]}}) pin a few cells.
Writes results/glyph_boxes.json and check sheets (two halves per line) into argv[1]."""
import sys, json
sys.path.insert(0, 'work')
from stats import load
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy import ndimage

im = Image.open('src/images/5afxvzbypd0c1.jpg').convert('RGB')
a = np.array(im).astype(int)
gray = a.mean(2); bg = ndimage.uniform_filter(gray, 61)
ink = (gray < bg - 45) & (a[..., 2] - a[..., 0] < 25)
ink[:, :300] = False; ink[:, 3800:] = False
ink = ndimage.binary_opening(ink, iterations=1)
centers = [530, 665, 790, 915, 1040, 1160, 1278, 1395, 1515, 1640, 1772, 1895]
T = load('work/transcription.txt')
try:
    OV = {int(k): {(i if i == 'start' else int(i)): v for i, v in d.items()} for k, d in json.load(open('work/cut_overrides.json')).items()}
except FileNotFoundError:
    OV = {}
X0, X1 = 300, 3800
profiles = []
for c in centers:
    core = ink[c - 55:c + 50, X0:X1]
    profiles.append(core.sum(0).astype(float))

def segment(li, mu, sd):
    col = profiles[li]; codes = T[li]; N = len(codes); W = len(col)
    nz = np.nonzero(col > 2)[0]; start, end = nz[0] - 5, nz[-1] + 5
    if 'start' in OV.get(li + 1, {}): start = OV[li + 1]['start'][0] - X0
    INF = 1e18
    # D[k][x]: best cost with glyph k ending at cut x (exclusive)
    D = np.full((N + 1, W + 1), INF); B = np.zeros((N + 1, W + 1), int)
    D[0, start] = 0
    cutcost = np.concatenate([col, [0]]) * 1.0
    for k in range(1, N + 1):
        m, s = mu.get(codes[k - 1], 110), sd.get(codes[k - 1], 40)
        wmin, wmax = max(15, int(m - 3 * s)), int(m + 3 * s)
        best = np.full(W + 1, INF); arg = np.zeros(W + 1, int)
        for w in range(wmin, wmax + 1):
            prev = np.full(W + 1, INF); prev[w:] = D[k - 1, :W + 1 - w]
            cand = prev + 4.0 * ((w - m) / s) ** 2
            better = cand < best; best[better] = cand[better]; arg[better] = w
        best = best + cutcost
        ov = OV.get(li + 1, {}).get(k - 1)
        if ov:  # pin this cell's end cut
            pin = ov[1] - X0; keep = np.full(W + 1, INF); keep[pin] = best[pin]; best = keep
        D[k] = best; B[k] = arg
    if N - 1 in OV.get(li + 1, {}): x = OV[li + 1][N - 1][1] - X0
    else: x = int(np.argmin(np.where(np.arange(W + 1) >= end - 40, D[N], INF)))
    cuts = [x]
    for k in range(N, 0, -1):
        x = x - B[k, x]; cuts.append(x)
    cuts = cuts[::-1]
    return [(int(cuts[i] + X0), int(cuts[i + 1] + X0)) for i in range(N)]

mu, sd = {}, {}
for it in range(3):
    cells = [segment(li, mu, sd) for li in range(12)]
    widths = {}
    for li in range(12):
        for code, (p, q) in zip(T[li], cells[li]):
            widths.setdefault(code, []).append(q - p)
    mu = {k: float(np.median(v)) for k, v in widths.items()}
    sd = {k: max(18.0, float(np.std(v)) if len(v) > 2 else 35.0) for k, v in widths.items()}
out = []
for li, c in enumerate(centers):
    boxes = []
    for (p, q) in cells[li]:
        sub = ink[c - 80:c + 75, p:q]
        lab, n = ndimage.label(sub)
        keep = np.zeros_like(sub)
        for k in range(1, n + 1):
            ys, xs = np.nonzero(lab == k)
            # keep components that reach into the line core and are not mostly outside it
            if len(ys) < 15: continue
            # keep components that cross the middle of the line (rows c-20..c+20)
            if ((ys >= 60) & (ys <= 100)).any(): keep |= lab == k
        ys, xs = np.nonzero(keep)
        if len(xs) == 0: boxes.append([p, c - 50, q, c + 50]); continue
        # trim rows to the main body: keep rows with ink inside the band core
        boxes.append([int(p + xs.min()), int(c - 80 + ys.min()), int(p + xs.max() + 1), int(c - 80 + ys.max() + 1)])
    out.append({'line': li + 1, 'codes': T[li], 'cells': cells[li], 'boxes': boxes})
json.dump(out, open('results/glyph_boxes.json', 'w'))
print({k: round(v) for k, v in sorted(mu.items())})
if len(sys.argv) > 1:
    font = ImageFont.load_default()
    for L in out:
        c = centers[L['line'] - 1]
        for h, (x0, x1) in enumerate([(290, 2080), (2000, 3800)]):
            y0, y1 = c - 85, c + 105
            cr = im.crop((x0, y0, x1, y1)).copy(); d = ImageDraw.Draw(cr)
            for i, ((p, q), code) in enumerate(zip(L['cells'], L['codes'])):
                if q < x0 or p > x1: continue
                d.line([p - x0, 0, p - x0, 150], fill=(255, 0, 0), width=2)
                d.text((p - x0 + 4, 160), f'{i}', fill=(255, 0, 0), font=font)
                d.text((p - x0 + 4, 172), code, fill=(0, 0, 255), font=font)
            cr.resize((cr.width * 7 // 10, cr.height * 7 // 10)).save(f'{sys.argv[1]}/box{L["line"]:02d}{"ab"[h]}.png')
