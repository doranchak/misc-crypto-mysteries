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
TR = sys.argv[2]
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
