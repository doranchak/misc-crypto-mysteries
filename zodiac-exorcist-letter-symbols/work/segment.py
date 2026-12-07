"""Segment the ink marks at the foot of the Exorcist letter into connected components
and measure each one (area, centroid, principal-axis angle, length, width)."""
import json, sys, numpy as np, cv2
from pathlib import Path
HERE = Path(__file__).resolve().parent
IMG = HERE.parent / 'img' / 'exorcist-letter-zodiackiller-com.jpg'
im = cv2.imread(str(IMG))
b, g, r = [im[:, :, i].astype(int) for i in range(3)]
ink = ((b - r) > 45) & (b > 60)          # blue-violet ink vs cream paper
ink = ink.astype(np.uint8)
X0, Y0, X1, Y1 = 210, 1035, 640, 1300    # symbol zone (below "doing", left of "Me - 37")
zone = np.zeros_like(ink); zone[Y0:Y1, X0:X1] = ink[Y0:Y1, X0:X1]
zone[Y0:1090, X0:300] = 0                # keep out the descender of "doing" above the pin
zone = cv2.morphologyEx(zone, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
n, lab, stats, cent = cv2.connectedComponentsWithStats(zone, 8)
out = []
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if a < 25: continue
    ys, xs = np.nonzero(lab == i)
    pts = np.stack([xs, ys], 1).astype(float)
    mu = pts.mean(0); cov = np.cov((pts - mu).T)
    ev, evec = np.linalg.eigh(cov)
    major = evec[:, 1]
    ang = (np.degrees(np.arctan2(-major[1], major[0])) + 180) % 180  # 0=horizontal, 90=vertical, CCW
    proj = (pts - mu) @ major; projm = (pts - mu) @ evec[:, 0]
    out.append(dict(id=len(out) + 1, x=int(x), y=int(y), w=int(w), h=int(h), area=int(a),
                    cx=round(float(mu[0]), 1), cy=round(float(mu[1]), 1), angle=round(float(ang), 1),
                    length=round(float(proj.max() - proj.min()), 1), width=round(float(projm.max() - projm.min()), 1)))
out.sort(key=lambda d: (d['cx']))
for k, d in enumerate(out): d['id'] = k + 1
json.dump(out, open(HERE / 'components.json', 'w'), indent=1)
for d in out: print(d)
vis = im.copy()
for d in out:
    cv2.rectangle(vis, (d['x'], d['y']), (d['x'] + d['w'], d['y'] + d['h']), (0, 0, 255), 1)
    cv2.putText(vis, str(d['id']), (d['x'] - 12, d['y'] + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else str(HERE / 'segments.png'), vis[Y0 - 30:Y1 + 40, X0 - 40:X1 + 200])
