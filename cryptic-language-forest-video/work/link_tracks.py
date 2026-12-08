"""Link moving specks into tracks (nearest neighbour, gap <= 3 frames) and
summarise their motion: speed, vertical share, up/down reversals."""
import json, sys, numpy as np
d = json.load(open(sys.argv[1])); out = sys.argv[2]
SEGS = [(37.0, 46.2), (49.3, 62.9)]          # steady stretches (no fast pans)
MAXD, GAP = 22.0, 3
tracks = []
for a, b in SEGS:
    active = []
    fr = [f for f in d if a <= f["t"] < b]
    for k, f in enumerate(fr):
        pts = [tuple(p[:2]) for p in f["s"]]
        used = set()
        for tr in sorted(active, key=lambda tr: -len(tr)):
            if k - tr[-1][0] > GAP: continue
            lx, ly = tr[-1][2], tr[-1][3]
            if len(tr) >= 2:                       # constant-velocity prediction
                gap = k - tr[-1][0]; vx = (tr[-1][2]-tr[-2][2]) / max(1, tr[-1][0]-tr[-2][0]); vy = (tr[-1][3]-tr[-2][3]) / max(1, tr[-1][0]-tr[-2][0])
                lx, ly = lx + vx*gap, ly + vy*gap
            best, bd = None, MAXD
            for j, (x, y) in enumerate(pts):
                if j in used: continue
                dd = np.hypot(x-lx, y-ly)
                if dd < bd: best, bd = j, dd
            if best is not None:
                used.add(best); tr.append((k, f["t"], pts[best][0], pts[best][1]))
        for j, (x, y) in enumerate(pts):
            if j not in used: active.append([(k, f["t"], x, y)])
        done = [tr for tr in active if k - tr[-1][0] > GAP]
        tracks += [tr for tr in done if len(tr) >= 12]
        active = [tr for tr in active if k - tr[-1][0] <= GAP]
    tracks += [tr for tr in active if len(tr) >= 12]
res = []
for tr in tracks:
    t = np.array([p[1] for p in tr]); x = np.array([p[2] for p in tr]); y = np.array([p[3] for p in tr])
    dur = t[-1]-t[0]
    vy = np.diff(y)/np.diff(t); vx = np.diff(x)/np.diff(t)
    sy = np.sign(np.convolve(vy, np.ones(5)/5, mode="valid")); rev = int(np.sum(np.abs(np.diff(sy[sy != 0])) > 0))
    res.append({"t0": round(float(t[0]), 3), "dur": round(float(dur), 3), "n": len(tr),
                "x_med": round(float(np.median(x)), 1), "dy": round(float(y[-1]-y[0]), 1), "dx": round(float(x[-1]-x[0]), 1),
                "speed": round(float(np.median(np.hypot(vx, vy))), 1),
                "vert_share": round(float(np.sum(np.abs(np.diff(y))) / (np.sum(np.abs(np.diff(x))) + np.sum(np.abs(np.diff(y))) + 1e-9)), 3),
                "reversals": rev,
                "pts": [[round(float(a), 3), round(float(b), 1), round(float(c), 1)] for a, b, c in zip(t, x, y)]})
json.dump(res, open(out, "w"))
R = res
print(len(R), "tracks >= 12 frames (0.2 s)")
print("median duration %.2f s, median speed %.0f px/s (1080p), median vertical share %.2f" %
      (np.median([r["dur"] for r in R]), np.median([r["speed"] for r in R]), np.median([r["vert_share"] for r in R])))
print("tracks with >=1 up/down reversal:", sum(r["reversals"] > 0 for r in R))
print("upward-moving %d, downward-moving %d" % (sum(r["dy"] < 0 for r in R), sum(r["dy"] > 0 for r in R)))
print("longest:", sorted([(r["dur"], r["t0"], r["reversals"]) for r in R])[-5:])
