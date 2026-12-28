"""Grid-free sparse decomposition of the thumbnail into stroke/dot atoms (matching pursuit).

Atoms: H (horizontal, length s), V (vertical), D ('\\'), U ('/'), P (dot).  Positions on a
0.25 px sub-pixel grid.  Output: atom list (type, x, y, coef) where (x,y) is the top-left of
the atom's lattice box (P: centre), plus a clean high-resolution re-rendering.
"""
import sys, json, numpy as np
sys.path.insert(0, sys.argv[1])
from model import load_thumb
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.signal import correlate2d
D = load_thumb(sys.argv[2]); OUT = sys.argv[3]
s, w, r, blur = 5.4, 0.6, 0.7, 0.35
SS, K, M = 16, 11, 2   # supersample, template size, margin
def atom_img(typ, fx, fy):
    im = Image.new('L', (K*SS, K*SS), 0); dr = ImageDraw.Draw(im)
    x0, y0 = (M+fx)*SS, (M+fy)*SS
    def seg(p, q):
        dr.line([p, q], fill=255, width=int(round(w*SS)))
        for c in (p, q):
            dr.ellipse([c[0]-w*SS/2, c[1]-w*SS/2, c[0]+w*SS/2, c[1]+w*SS/2], fill=255)
    S = s*SS
    if typ == 'H': seg((x0, y0), (x0+S, y0))
    elif typ == 'V': seg((x0, y0), (x0, y0+S))
    elif typ == 'D': seg((x0, y0), (x0+S, y0+S))
    elif typ == 'U': seg((x0, y0+S), (x0+S, y0))
    elif typ == 'h': seg((x0, y0), (x0+S/2, y0))       # half strokes
    elif typ == 'v': seg((x0, y0), (x0, y0+S/2))
    elif typ == 'P':
        rr = r*SS; dr.ellipse([x0-rr, y0-rr, x0+rr, y0+rr], fill=255)
    a = np.array(im).astype(float)/255
    a = a.reshape(K, SS, K, SS).mean(axis=(1, 3))
    return gaussian_filter(a, blur)
TYPES = sys.argv[4].split(',') if len(sys.argv) > 4 else ['H','V','D','U','P']
PH = [0, 0.25, 0.5, 0.75]
TPL = {(t, fx, fy): atom_img(t, fx, fy) for t in TYPES for fx in PH for fy in PH}
R = D.copy()
pad = np.pad(R, K)   # work on padded residual
atoms = []
thr = float(sys.argv[5]) if len(sys.argv) > 5 else 0.6
for it in range(600):
    best = None
    for key, t in TPL.items():
        C = correlate2d(pad, t, mode='valid')
        n2 = (t*t).sum()
        g = np.where(C > 0, C*C/n2, 0)
        idx = np.unravel_index(np.argmax(g), g.shape)
        if best is None or g[idx] > best[0]:
            best = (g[idx], key, idx, C[idx]/n2)
    gain, key, (iy, ix), coef = best
    if gain < thr*(TPL[key]*TPL[key]).sum()*0.0 + 0 or coef < 0.35:
        break
    t = TPL[key]
    pad[iy:iy+K, ix:ix+K] -= coef*t
    typ, fx, fy = key
    X = ix - K + M + fx; Y = iy - K + M + fy     # anchor in thumb coords (pixel-corner convention)
    atoms.append({'t': typ, 'x': round(float(X), 2), 'y': round(float(Y), 2), 'c': round(float(coef), 2), 'gain': round(float(gain), 3)})
print(len(atoms), 'atoms; final residual energy %.3f (start %.3f)' % ((pad[K:-K, K:-K]**2).sum(), (D**2).sum()))
json.dump(atoms, open(OUT, 'w'), indent=0)
