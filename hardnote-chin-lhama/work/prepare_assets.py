"""Build the report images from the frame stack.

usage: python3.11 prepare_assets.py <scratch-dir-with-stack_mean.png-and-rect.png> <report-dir>

Inputs (made by stack.py and rect.py):
  stack_mean.png  318 aligned 360p frames averaged at 4x (2560x1408)
  rect.png        the glyph block warped to a rectangle (2560x1060)
Reads work/rowcurves.json and work/transcription.json from the report dir.
"""
import cv2, json, sys, os, numpy as np

S, D = sys.argv[1], sys.argv[2]
W = os.path.join(D, 'work')
I = os.path.join(D, 'img')

def sharpen(im, s=2.5, a=1.9):
    b = cv2.GaussianBlur(im, (0, 0), s)
    return cv2.addWeighted(im, a, b, 1 - a, 0)

stack = sharpen(cv2.imread(os.path.join(S, 'stack_mean.png')))
cv2.imwrite(os.path.join(I, 'frame-stacked.jpg'), cv2.resize(stack, (1600, 880), interpolation=cv2.INTER_AREA),
            [cv2.IMWRITE_JPEG_QUALITY, 88])
# heading and signature lines, cut from the unwarped stack
cv2.imwrite(os.path.join(I, 'title-line.jpg'), stack[110:215, 960:1720], [cv2.IMWRITE_JPEG_QUALITY, 92])
cv2.imwrite(os.path.join(I, 'signature.jpg'), stack[895:1075, 300:1640], [cv2.IMWRITE_JPEG_QUALITY, 92])

rect = cv2.imread(os.path.join(S, 'rect.png'))          # already sharpened by rect.py
cv2.imwrite(os.path.join(I, 'rectified.jpg'), rect, [cv2.IMWRITE_JPEG_QUALITY, 86])

# background-flattened copy: ink dark on white, used for glyph tiles
g = cv2.cvtColor(rect, cv2.COLOR_BGR2GRAY).astype(np.float32)
norm = np.clip(255 - (cv2.GaussianBlur(g, (0, 0), 18) - g) * 3.2, 0, 255).astype(np.uint8)

tr = json.load(open(os.path.join(W, 'transcription.json')))
at = {(o['row'], o['idx']): o for o in tr}

# one representative glyph per sign (row.idx picked by eye for clean, uncrowded copies)
REP = {'a': (13, 1), 'b': (10, 11), 'c': (9, 10), 'd': (7, 11), 'e': (11, 10), 'f': (4, 13), 'g': (4, 1),
       'h': (7, 23), 'i': (7, 2), 'l': (13, 6), 'm': (9, 23), 'n': (11, 13), 'o': (11, 6), 'p': (6, 11),
       'r': (9, 2), 's': (11, 1), 't': (10, 3), 'u': (9, 9), 'v': (4, 22),
       '~': (13, 19), '*': (11, 8), 'U': (4, 6), 'E': (6, 8), 'I': (4, 19), 'Q': (7, 8), 'R': (6, 3), 'A': (2, 19)}
NAME = {'*': 'star', '~': 'lig', 'U': 'box-u', 'E': 'box-e', 'I': 'box-i', 'Q': 'box-q', 'R': 'box-r', 'A': 'box-a'}

def tile(o, hw=50, hh=46):
    x, y = o['x'], o['y']
    c = norm[y - hh:y + hh, x - hw:x + hw].astype(np.float32)
    # fade the outer edge so bits of neighbouring glyphs do not show
    yy, xx = np.mgrid[-hh:hh, -hw:hw]
    m = np.clip(1.6 - np.maximum(np.abs(xx) / hw, np.abs(yy) / hh) * 1.6 + 0.55, 0, 1)
    c = 255 - (255 - c) * m
    return c.astype(np.uint8)

SHIFT = {'c': (20, 0), 'm': (14, 0), 'v': (0, 6), 'g': (0, -4), 'o': (4, 0)}
for t, (k, i) in REP.items():
    o = dict(at[(k, i)]); dx, dy = SHIFT.get(t, (0, 0)); o['x'] += dx; o['y'] += dy
    cv2.imwrite(os.path.join(I, 'glyphs', NAME.get(t, t) + '.png'), tile(o))

# straightened strip for each of the 13 lines, cut to the written width
cur = json.load(open(os.path.join(W, 'rowcurves.json')))
H = 44
for k in range(1, 14):
    xs, ys = cur[str(k)]
    X = np.arange(rect.shape[1], dtype=np.float32)
    cy = np.interp(X, xs, ys).astype(np.float32) + 18
    mapy = cy[None, :] + np.arange(-H, H, dtype=np.float32)[:, None]
    mapx = np.tile(X, (2 * H, 1))
    st = cv2.remap(rect, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    last = max(o['x'] for o in tr if o['row'] == k)
    st = st[:, 40:min(rect.shape[1], last + 70)]
    cv2.imwrite(os.path.join(I, 'rows', f'line{k:02d}.jpg'), st, [cv2.IMWRITE_JPEG_QUALITY, 88])
print('done')
