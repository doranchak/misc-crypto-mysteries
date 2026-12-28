"""Forward model of the lost 1920x1080 glyph image as seen in Reddit's 140x78 thumbnail.

Coordinates are thumbnail pixels: pixel i covers [i, i+1).  A glyph cell is a square
with top-left lattice point (x, y) and side s; strokes join points of a 3x3 lattice
(0, s/2, s) and dots sit on lattice points.  Rendering is supersampled (SS) and
box-averaged down to thumbnail resolution, then blurred slightly (JPEG/resampler).
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

THUMB = None
def load_thumb(path):
    a = np.array(Image.open(path).convert('L')).astype(float)
    bg = np.median(a)
    return np.clip((bg - a) / bg, 0, 1)   # darkness 0..1

# lattice points (col,row) in units of s/2
SEGS = {
    'T': ((0,0),(2,0)), 'B': ((0,2),(2,2)), 'L': ((0,0),(0,2)), 'R': ((2,0),(2,2)),
    'M': ((0,1),(2,1)), 'C': ((1,0),(1,2)),
    'D': ((0,0),(2,2)),   # backslash
    'U': ((0,2),(2,0)),   # slash
}
DOTS = {f'.{c}{r}': (c, r) for c in range(3) for r in range(3)}
DOTS.update({'.b1': (1, 2.6), '.b0': (0, 2.6), '.b2': (2, 2.6)})   # below-baseline dots (if any)

def render(elems, W, H, ox, oy, geom, SS=8):
    """elems: list of (cellx, celly, name). geom: dict s, w, r. window origin (ox,oy)."""
    s, w, r = geom['s'], geom['w'], geom['r']
    im = Image.new('L', (W*SS, H*SS), 0)
    dr = ImageDraw.Draw(im)
    def P(cx, cy, c, rr):
        return ((cx + c*s/2 - ox)*SS, (cy + rr*s/2 - oy)*SS)
    for (cx, cy, name) in elems:
        if name in SEGS:
            a, b = SEGS[name]
            p0, p1 = P(cx, cy, *a), P(cx, cy, *b)
            dr.line([p0, p1], fill=255, width=max(1, int(round(w*SS))))
            # round caps
            for p in (p0, p1):
                rad = w*SS/2
                dr.ellipse([p[0]-rad, p[1]-rad, p[0]+rad, p[1]+rad], fill=255)
        else:
            c, rr = DOTS[name]
            p = P(cx, cy, c, rr)
            rad = r*SS
            dr.ellipse([p[0]-rad, p[1]-rad, p[0]+rad, p[1]+rad], fill=255)
    a = np.array(im).astype(float)/255.0
    a = a.reshape(H, SS, W, SS).mean(axis=(1, 3))
    if geom.get('blur', 0) > 0:
        a = gaussian_filter(a, geom['blur'])
    return a
