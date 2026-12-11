"""Segment the puzzle drawing into its polygons (filled black ones and outlined
white ones) and report which crane-CP face each lies in.
usage: shapes.py state.json puzzle.png out.json out_overlay.png"""
import sys, json
import numpy as np, cv2
from matplotlib.path import Path
st = json.load(open(sys.argv[1])); img = cv2.imread(sys.argv[2], 0)
verts = st['verts']; faces = st['faces']
TOP = [10, 13, 14, 23, 25, 26, 33, 39, 45]; BOT = [3, 5, 7, 17, 19, 21, 31, 37, 49]
sq = img[500:2500, 500:2500]
ink = (sq < 128).astype(np.uint8)
# remove the outer frame (paper edge)
frame = np.zeros_like(ink); cv2.rectangle(frame, (0, 0), (1999, 1999), 1, 40)
body = ink * (1 - frame)
# filled shapes: survive a 25px opening
filled = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((25, 25), np.uint8))
# outlined shapes: closed contours of the ink whose interior is white
cnts, hier = cv2.findContours(1 - ink, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
paths = [Path(np.array([verts[v] for v in f]) * 2000) for f in faces]
def face_of(pt):
    for i, p in enumerate(paths):
        if p.contains_point(pt):
            return i
    return None
out = []
n, lab, stats, cent = cv2.connectedComponentsWithStats(filled)
for k in range(1, n):
    if stats[k, 4] < 800:
        continue
    out.append({'kind': 'black', 'area': int(stats[k, 4]), 'centroid': [float(cent[k][0]), float(cent[k][1])],
                'face': face_of(cent[k])})
for c in cnts:
    a = cv2.contourArea(c)
    if 1500 < a < 200000:
        M = cv2.moments(c); cx, cy = M['m10'] / M['m00'], M['m01'] / M['m00']
        # interior white region bounded by ink = outlined polygon (exclude gaps between shapes: require mostly convex-ish & enclosed)
        x, y, w, h = cv2.boundingRect(c)
        if x <= 25 or y <= 25 or x + w >= 1975 or y + h >= 1975:
            continue
        out.append({'kind': 'outlined', 'area': float(a), 'centroid': [cx, cy], 'face': face_of((cx, cy))})
for o in sorted(out, key=lambda o: (o['face'] if o['face'] is not None else -1)):
    f = o['face']; vis = 'TOP' if f in TOP else 'BOTTOM' if f in BOT else 'hidden'
    print(f"{o['kind']:8s} face {f!s:4s} {vis:6s} area {o['area']:8.0f} at ({o['centroid'][0]/2000:.3f},{o['centroid'][1]/2000:.3f})")
json.dump(out, open(sys.argv[3], 'w'), indent=1)
can = cv2.cvtColor(sq, cv2.COLOR_GRAY2BGR); can = (can * 0.5 + 120).astype(np.uint8)
for i, f in enumerate(faces):
    pts = (np.array([verts[v] for v in f]) * 2000).astype(np.int32)
    col = (0, 0, 230) if i in TOP else (230, 80, 0) if i in BOT else (0, 140, 0)
    cv2.polylines(can, [pts], True, col if i in TOP + BOT else (0, 140, 0), 6 if i in TOP + BOT else 2)
cv2.imwrite(sys.argv[4], cv2.resize(can, (1000, 1000)))
