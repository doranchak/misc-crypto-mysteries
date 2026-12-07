"""Split the 8 ink components into 11 pen marks (capsules fitted by hand on the 1000x1342 scan),
cut each mark out as a transparent PNG sprite, and write strokes.json for the report.

Coordinates are in the zodiackiller.com scan (img/exorcist-letter-zodiackiller-com.jpg).
"""
import json, numpy as np, cv2
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
im = cv2.imread(str(ROOT / 'img' / 'exorcist-letter-zodiackiller-com.jpg'))
b, g, r = [im[:, :, i].astype(int) for i in range(3)]
inkf = np.clip(((b - r) - 25) / 60.0, 0, 1)          # soft ink mask (anti-aliased edges)
ink = (b - r) > 45

# id, group, kind, p1, p2, radius (hand-fitted capsules; p1 = upper end)
STROKES = [
 ('pin',   'G1 "!"',        'pin',   (236, 1112), (224, 1144), 8),
 ('dot',   'G1 "!"',        'dot',   (235, 1275), (235, 1275), 7),
 ('oval1', 'G2 big mark',   'oval',  (380, 1087), (404, 1100), 10),
 ('long',  'G2 big mark',   'long',  (402, 1054), (453, 1152), 11),
 ('short1','G2 big mark',   'short', (409, 1113), (405, 1147), 8),
 ('bar1',  'G3 "ı"',        'short', (447, 1167), (433, 1200), 8),
 ('fstem', 'G4 "F"',        'short', (481, 1171), (468, 1207), 7),
 ('oval2', 'G4 "F"',        'oval',  (487, 1166), (519, 1158), 11),
 ('fbar',  'G4 "F"',        'short', (482, 1191), (500, 1197), 7),
 ('lamL',  'G5 "Λ"',        'short', (555, 1166), (541, 1197), 6),
 ('lamR',  'G5 "Λ"',        'short', (566, 1164), (573, 1191), 6),
]


def seg_dist(px, py, a, b_):
    ax, ay = a; bx, by = b_
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    t = np.zeros_like(px, dtype=float) if L2 == 0 else np.clip(((px - ax) * vx + (py - ay) * vy) / L2, 0, 1)
    return np.hypot(px - (ax + t * vx), py - (ay + t * vy))


X0, Y0, X1, Y1 = 190, 1035, 640, 1300
yy, xx = np.mgrid[Y0:Y1, X0:X1]
D = np.stack([seg_dist(xx, yy, s[3], s[4]) - s[5] for s in STROKES])   # signed-ish distance per capsule
owner = D.argmin(0)
near = D.min(0) < 9                       # pixel close enough to some capsule
zone_ink = (b[Y0:Y1, X0:X1] - r[Y0:Y1, X0:X1]) > 20
out = []
(ROOT / 'img' / 'strokes').mkdir(parents=True, exist_ok=True)
for k, (sid, grp, kind, p1, p2, rad) in enumerate(STROKES):
    m = (owner == k) & near & zone_ink
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = max(xs.min() - 2, 0), xs.max() + 3, max(ys.min() - 2, 0), ys.max() + 3
    crop = im[Y0 + y0:Y0 + y1, X0 + x0:X0 + x1]
    alpha = (inkf[Y0 + y0:Y0 + y1, X0 + x0:X0 + x1] * m[y0:y1, x0:x1]).astype(float)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0) * m[y0:y1, x0:x1].astype(float) ** 0.5
    rgba = np.dstack([crop[:, :, 0], crop[:, :, 1], crop[:, :, 2], (alpha * 255).astype(np.uint8)])
    # darken colour toward the ink colour so the sprite does not carry paper tint
    ink_rgb = np.array([120, 20, 30])     # BGR of the blue-violet ink, approx.
    rgba[:, :, :3] = ink_rgb
    cv2.imwrite(str(ROOT / 'img' / 'strokes' / f'{sid}.png'), rgba)
    pts = np.stack([xs + X0, ys + Y0], 1).astype(float)
    mu = pts.mean(0)
    ang = float(np.degrees(np.arctan2(p2[1] - p1[1], p2[0] - p1[0])))   # screen angle of p1->p2
    length = float(np.hypot(p2[0] - p1[0], p2[1] - p1[1]) + 2 * rad)
    out.append(dict(id=sid, group=grp, kind=kind, x=int(X0 + x0), y=int(Y0 + y0), w=int(x1 - x0), h=int(y1 - y0),
                    cx=round(float(mu[0]), 1), cy=round(float(mu[1]), 1), angle=round(ang, 1),
                    length=round(length, 1), width=2 * rad, area=int(m.sum()), p1=p1, p2=p2))
    print(sid, kind, out[-1]['area'], 'px  angle', round(ang, 1), 'len', round(length, 1))
json.dump(out, open(HERE / 'strokes.json', 'w'), indent=1)

# handwriting pen width for comparison: median stroke width of the text lines (distance transform)
txt = ink[180:900, 20:880].astype(np.uint8)
dt = cv2.distanceTransform(txt, cv2.DIST_L2, 3)
sk = cv2.ximgproc.thinning(txt * 255) if hasattr(cv2, 'ximgproc') else None
if sk is not None:
    w_text = np.median(dt[sk > 0]) * 2
else:
    w_text = np.percentile(dt[dt > 0], 90) * 2
marks = np.zeros_like(ink, dtype=np.uint8); marks[1080:1300, 190:640] = ink[1080:1300, 190:640]
dtm = cv2.distanceTransform(marks, cv2.DIST_L2, 3)
print('text pen width ~%.1f px' % w_text)
for s in out:
    sub = dtm[s['y']:s['y'] + s['h'], s['x']:s['x'] + s['w']]
    print('  %-7s max width %.1f px' % (s['id'], sub.max() * 2))
