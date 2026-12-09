#!/usr/bin/env python3
"""Find a bounding box for every glyph in the three note photos, matched to
transcription.txt.  Writes work/boxes.json and debug overlays in work/."""
import json, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from analyze import NOTES

# (photo, list of (y_center, x0, x1, half_height)) in photo pixels
S = 2448 / 1200
def scaled(ys, x0a, x1a, x0b, split, hh):
    return [(int(y * S), int((x0a if i < split else x0b) * S), int(x1a * S), int(hh * S)) for i, y in enumerate(ys)]

LAYOUT = {
    'note1': ('source/note1_leaf_pillow.png',
              [(272, 85, 575, 22), (330, 85, 575, 22), (388, 85, 575, 22), (445, 85, 575, 22),
               (503, 85, 575, 22), (560, 85, 575, 22), (607, 85, 575, 22), (663, 315, 575, 22),
               (720, 315, 575, 22), (778, 315, 575, 22), (845, 315, 575, 22)]),
    'note2': ('source/note2_gem_vase.jpg',
              scaled([228, 325, 432, 540, 645, 745, 845, 950, 1045, 1135, 1265], 165, 1065, 500, 6, 40)),
    'note3': ('source/note3_feather_glass.jpg',
              scaled([432, 510, 582, 660, 738, 825, 908, 993, 1080, 1170, 1265], 245, 960, 540, 7, 36)),
}

def ink_mask(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(g, (0, 0), sigmaX=img.shape[1] / 40)
    dark = (bg - g) > 45
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    colour = (hsv[..., 1] > 90) & (hsv[..., 2] > 60)        # green / orange glyphs
    return (dark | colour).astype(np.uint8)

def segments(col, min_gap):
    on = col > 0
    segs, start, gap = [], None, 0
    for x, v in enumerate(on):
        if v:
            if start is None:
                start = x
            gap = 0; end = x
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                segs.append([start, end]); start = None
    if start is not None:
        segs.append([start, end])
    return segs

KEYWH = json.load(open(os.path.join(HERE, 'key_glyph_boxes.json')))

def fit(col, text, step=2, lam=6.0, gap_em=0.32):
    """Cut a line's column-ink profile into len(text) glyphs by dynamic
    programming: cuts should fall on empty columns and each glyph's span
    should match its letter's width in the key (scaled to this line)."""
    xs = np.where(col > 0)[0]
    lo, hi = int(xs[0]), int(xs[-1]) + 1
    prof = col[lo:hi].astype(float)
    prof = np.add.reduceat(prof, np.arange(0, len(prof), step))
    X = len(prof)
    em = 88.0
    w = np.array([KEYWH[c][2] + gap_em * em for c in text])
    pitch = w * (X + gap_em * em * X / w.sum()) / w.sum()
    n = len(text)
    inkcost = prof / (prof.max() + 1e-9) * 8.0 + (prof > 0) * 1.0
    INF = 1e18
    D = np.full((n + 1, X + 1), INF); B = np.zeros((n + 1, X + 1), int)
    D[0][0] = 0
    for i in range(1, n + 1):
        pi = pitch[i - 1]
        for x in range(1, X + 1):
            if i == n and x != X:
                continue
            lo_ = max(0, int(x - 2.2 * pi)); hi_ = max(0, int(x - 0.35 * pi))
            best, arg = INF, 0
            cut = 0.0 if x == X else inkcost[x]
            for xp in range(lo_, hi_ + 1):
                if D[i - 1][xp] >= INF:
                    continue
                c = D[i - 1][xp] + lam * ((x - xp - pi) / pi) ** 2
                if c < best:
                    best, arg = c, xp
            D[i][x] = best + cut; B[i][x] = arg
    cuts = [X]
    for i in range(n, 0, -1):
        cuts.append(B[i][cuts[-1]])
    cuts = cuts[::-1]
    segs = []
    for a, b in zip(cuts, cuts[1:]):
        a0, b0 = lo + a * step, min(hi, lo + b * step)
        seg = np.where(col[a0:b0] > 0)[0]
        segs.append([a0 + int(seg[0]), a0 + int(seg[-1])] if len(seg) else [a0, b0 - 1])
    return segs

def vertical_run(rows, centre, maxgap):
    """Rows of the ink run nearest the line centre, bridging gaps <= maxgap."""
    idx = np.where(rows)[0]
    c = idx[np.argmin(np.abs(idx - centre))]
    top = bot = c
    while True:
        nxt = idx[(idx < top) & (idx >= top - maxgap - 1)]
        if not len(nxt):
            break
        top = nxt.min()
    while True:
        nxt = idx[(idx > bot) & (idx <= bot + maxgap + 1)]
        if not len(nxt):
            break
        bot = nxt.max()
    return int(top), int(bot)

def main():
    out = {}
    for note, (path, lines) in LAYOUT.items():
        img = cv2.imread(os.path.join(ROOT, path))
        H, W = img.shape[:2]
        scale = W / 720
        mask = ink_mask(img)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        dbg = img.copy()
        boxes = []
        for li, ((yc, x0, x1, hh), text) in enumerate(zip(lines, NOTES[note])):
            band = mask[yc - hh:yc + hh, x0:x1]
            col = band.sum(axis=0)
            col[col < max(2, scale)] = 0
            segs = fit(col, text, step=max(1, int(round(scale))))
            if segs is None:
                print(note, li + 1, 'FAILED', len(text)); continue
            for (a, b), ch in zip(segs, text):
                sub = band[:, a:b + 1]
                rows = sub.sum(axis=1) > 0
                ya, yb = vertical_run(rows, hh, int((10 if ch == 'H' else 4) * scale))
                ya, yb = yc - hh + ya, yc - hh + yb
                bx = [int(x0 + a), int(ya), int(b - a + 1), int(yb - ya + 1)]
                boxes.append({'line': li + 1, 'ch': ch, 'box': bx})
                cv2.rectangle(dbg, (bx[0], bx[1]), (bx[0] + bx[2], bx[1] + bx[3]), (0, 0, 255), max(1, int(scale)))
                cv2.putText(dbg, ch, (bx[0], bx[1] - int(4 * scale)), cv2.FONT_HERSHEY_SIMPLEX, 0.5 * scale, (255, 0, 0), max(1, int(scale)))
        out[note] = {'image': path, 'size': [W, H], 'glyphs': boxes}
        cv2.imwrite(os.path.join(HERE, f'debug_{note}.jpg'), cv2.resize(dbg, (W * 1200 // W, H * 1200 // W)))
        print(note, len(boxes), 'glyphs boxed of', sum(len(t) for t in NOTES[note]))
    json.dump(out, open(os.path.join(HERE, 'boxes.json'), 'w'))

if __name__ == '__main__':
    main()
