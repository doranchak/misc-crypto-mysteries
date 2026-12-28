"""Fit every transcribed line with the forward model; write observed/model/residual zoom images.

Item positions are refined by coordinate descent (+-0.7 px), the line top Y by grid search,
gains (orthogonal strokes, diagonal strokes, dots, offset) by least squares.  Dot heights:
t=Y-0.3, m=Y+s/2, b=Y+s+dyb (dyb fitted per line).
"""
import sys, re, json, numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.ndimage import gaussian_filter
a = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
bg = np.median(a); DK = np.clip((bg - a)/bg, 0, 1)
TR = sys.argv[2]; OUTD = sys.argv[3]; RES = sys.argv[4]
YS = {1: 5.25, 2: 15.6, 3: 26.0, 4: 36.6, 5: 46.9, 6: 57.25, 7: 67.75}
s, w, r, blur, SS = 5.4, 0.6, 0.7, 0.4, 6
lines = {}
for ln in open(TR):
    m = re.match(r'L(\d):(.*)', ln)
    if m: lines[int(m.group(1))] = [(t.split('@')[0], float(t.split('@')[1])) for t in m.group(2).split() if '@' in t]
W = 140; H = 13
def render(items, xs, Y, dyb, oy):
    layers = []
    for kind in ('o', 'd', 'p'):
        im = Image.new('L', (W*SS, H*SS), 0); dr = ImageDraw.Draw(im)
        P = lambda x, y: (x*SS, (y-oy)*SS)
        def seg(p, q):
            dr.line([p, q], fill=255, width=int(round(w*SS)))
            for c in (p, q): dr.ellipse([c[0]-w*SS/2, c[1]-w*SS/2, c[0]+w*SS/2, c[1]+w*SS/2], fill=255)
        for (name, _), x in zip(items, xs):
            if name.startswith('.'):
                if kind != 'p': continue
                for pos in name[1:]:
                    yy = {'t': Y-0.3, 'm': Y+s/2, 'b': Y+s+dyb}[pos]
                    X, YY = P(x, yy); R = r*SS; dr.ellipse([X-R, YY-R, X+R, YY+R], fill=255)
                continue
            for st in name:
                if kind == 'o':
                    if st == 'T': seg(P(x, Y), P(x+s, Y))
                    elif st == 'M': seg(P(x, Y+s/2), P(x+s, Y+s/2))
                    elif st == 'B': seg(P(x, Y+s), P(x+s, Y+s))
                    elif st == 'L': seg(P(x, Y), P(x, Y+s))
                    elif st == 'C': seg(P(x+s/2, Y), P(x+s/2, Y+s))
                    elif st == 'R': seg(P(x+s, Y), P(x+s, Y+s))
                elif kind == 'd':
                    if st == 'D': seg(P(x, Y), P(x+s, Y+s))
                    elif st == 'U': seg(P(x, Y+s), P(x+s, Y))
        A = np.array(im).astype(float)/255
        layers.append(gaussian_filter(A.reshape(H, SS, W, SS).mean(axis=(1, 3)), blur))
    return layers
def fitgain(layers, obs):
    A = np.c_[[l.ravel() for l in layers]].T; A1 = np.c_[A, np.ones(len(A))]
    c, *_ = np.linalg.lstsq(A1, obs.ravel(), rcond=None)
    pred = (A1@c).reshape(obs.shape)
    return ((pred-obs)**2).sum(), pred, c
report = {}
for L, items in sorted(lines.items()):
    Y0 = YS[L]; oy = int(np.floor(Y0)) - 3; obs = DK[oy:oy+H, :W]
    xs = [x for _, x in items]
    best = None
    for Y in np.arange(Y0-0.5, Y0+0.51, 0.125):
        for dyb in (-0.3, 0.0, 0.3):
            e, *_ = fitgain(render(items, xs, Y, dyb, oy), obs)
            if best is None or e < best[0]: best = (e, Y, dyb)
    _, Y, dyb = best
    for sweep in range(2):
        for i in range(len(items)):
            cand = []
            for d in np.arange(-0.7, 0.71, 0.175):
                xt = list(xs); xt[i] = items[i][1] + d
                e, *_ = fitgain(render(items, xt, Y, dyb, oy), obs)
                cand.append((e, d))
            xs[i] = items[i][1] + min(cand)[1]
    e, pred, c = fitgain(render(items, xs, Y, dyb, oy), obs)
    tot = ((obs-obs.mean())**2).sum()
    print(f'L{L}: Y={Y:.3f} dyb={dyb:+.1f} SSE={e:.3f} ({100*e/tot:.1f}% of variance) gains orth={c[0]:.2f} diag={c[1]:.2f} dot={c[2]:.2f}')
    report[L] = {'Y': Y, 'dyb': dyb, 'sse': e, 'xs': xs, 'gains': [float(v) for v in c]}
    Z = 14
    def zoom(arr, signed=False):
        if signed:
            v = np.clip(arr/0.5, -1, 1)
            rgb = np.stack([np.where(v > 0, 255, 255 + v*255), 255 - np.abs(v)*255, np.where(v < 0, 255, 255 - v*255)], -1)
        else:
            g = 255 - np.clip(arr/0.8, 0, 1)*255; rgb = np.stack([g, g, g], -1)
        return Image.fromarray(rgb.astype(np.uint8)).resize((W*Z, H*Z), Image.NEAREST)
    canvas = Image.new('RGB', (W*Z, H*Z*3+20), (255, 255, 255))
    canvas.paste(zoom(obs), (0, 0)); canvas.paste(zoom(pred), (0, H*Z+10)); canvas.paste(zoom(obs-pred, True), (0, 2*H*Z+20))
    for half, (x0, x1) in enumerate([(0, 72), (68, 140)]):
        canvas.crop((x0*Z, 0, x1*Z, canvas.height)).save(f'{OUTD}/fit_L{L}{"ab"[half]}.png')
json.dump(report, open(RES, 'w'), indent=1)
