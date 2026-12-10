"""Analysis-by-synthesis pigpen reader.
Render a candidate pigpen word (standard key) into the word's box, blur with a
disk PSF, and score by Pearson correlation against the photo strip."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
from scipy.ndimage import median_filter

GRID = {  # sides present: t r b l
    'A': 'rb', 'B': 'lrb', 'C': 'lb', 'D': 'trb', 'E': 'trbl', 'F': 'tlb',
    'G': 'tr', 'H': 'tlr', 'I': 'tl'}
for i, c in enumerate('JKLMNOPQR'):
    GRID[c] = GRID['ABCDEFGHI'[i]]
XS = {'S': 'v', 'T': '>', 'U': '<', 'V': '^', 'W': 'v', 'X': '>', 'Y': '<', 'Z': '^'}
DOTTED = set('JKLMNOPQRWXYZ')
LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
DASH = True


def disk(r):
    R = int(np.ceil(r))
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    k = (x * x + y * y <= r * r).astype(float)
    return k / k.sum()


def load_strip(path):
    a = np.asarray(Image.open(path).convert('L'), float)
    ink = 255.0 - a
    bg = median_filter(ink, size=(1, 151))
    bg = np.minimum(bg, np.percentile(ink, 60))
    return ink - bg


def render(word, W, H, x0, x1, yt, yb, sw=11, shear=0.0, gaps=None, ss=3):
    """Render letters (std pigpen codes, ' ' not allowed) in equal cells from x0..x1."""
    n = len(word)
    img = Image.new('L', (W * ss, H * ss), 0)
    d = ImageDraw.Draw(img)
    w = (x1 - x0) / n
    yc = (yt + yb) / 2

    def P(x, y):
        return ((x + shear * (yc - y)) * ss, y * ss)
    lw = max(1, int(round(sw * ss)))
    for i, c in enumerate(word):
        a = x0 + i * w
        b = a + w
        if c in GRID:
            s = GRID[c]
            if 't' in s: d.line([P(a, yt), P(b, yt)], fill=255, width=lw)
            if 'b' in s: d.line([P(a, yb), P(b, yb)], fill=255, width=lw)
            if 'l' in s: d.line([P(a, yt), P(a, yb)], fill=255, width=lw)
            if 'r' in s: d.line([P(b, yt), P(b, yb)], fill=255, width=lw)
            dot = ((a + b) / 2, yc)
        else:
            s = XS[c]
            m = (a + b) / 2
            if s == 'v':
                d.line([P(a, yt), P(m, yb), P(b, yt)], fill=255, width=lw, joint='curve'); dot = (m, yt + 0.32 * (yb - yt))
            elif s == '^':
                d.line([P(a, yb), P(m, yt), P(b, yb)], fill=255, width=lw, joint='curve'); dot = (m, yb - 0.32 * (yb - yt))
            elif s == '>':
                d.line([P(a, yt), P(b, yc), P(a, yb)], fill=255, width=lw, joint='curve'); dot = (a + 0.32 * w, yc)
            else:
                d.line([P(b, yt), P(a, yc), P(b, yb)], fill=255, width=lw, joint='curve'); dot = (b - 0.32 * w, yc)
        if c in DOTTED:
            if c in GRID and DASH:
                hw = 0.17 * w
                d.line([P(dot[0] - hw, dot[1]), P(dot[0] + hw, dot[1])], fill=255, width=lw)
            else:
                px, py = P(*dot)
                r = sw * 0.75 * ss
                d.ellipse([px - r, py - r, px + r, py + r], fill=255)
    small = img.resize((W, H), Image.BOX)
    return np.asarray(small, float) / 255.0


def score(obs, word, geo, psf):
    W = obs.shape[1]; H = obs.shape[0]
    r = render(word, W, H, **geo)
    b = fftconvolve(r, psf, mode='same')
    o = obs - obs.mean(); bb = b - b.mean()
    return float((o * bb).sum() / (np.sqrt((o * o).sum() * (bb * bb).sum()) + 1e-9))
