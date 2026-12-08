"""Stabilised 'long exposure' of the moving specks: undo camera drift
(cumulative phase correlation on 320x180 frames) and draw every detection
on a reference frame, coloured by time. If the dots were drawing letters or
shapes, this is where they would show."""
import json, sys, numpy as np, cv2
g = np.load(sys.argv[1]).astype(np.float32)      # 60 fps 320x180 stack
d = json.load(open(sys.argv[2])); ref_png = sys.argv[3]; out = sys.argv[4]
a, b = float(sys.argv[5]), float(sys.argv[6])
fps, sc = 60.0, 1920/320
i0, i1 = int(a*fps), int(b*fps)
cum = {i0: (0.0, 0.0)}; cx = cy = 0.0
for i in range(i0+1, i1+1):
    (dx, dy), _ = cv2.phaseCorrelate(g[i-1], g[i]); cx += dx*sc; cy += dy*sc; cum[i] = (cx, cy)
ref = cv2.imread(ref_png); ref = cv2.resize(ref, (1920, 1080)); ref = (ref*0.45).astype(np.uint8)
n = 0
for f in d:
    i = int(round(f["t"]*fps))
    if i not in cum: continue
    ox, oy = cum[i]
    col = cv2.applyColorMap(np.array([[int(255*(i-i0)/(i1-i0))]], np.uint8), cv2.COLORMAP_TURBO)[0, 0].tolist()
    for x, y, ar, pk in f["s"]:
        cv2.circle(ref, (int(x-ox), int(y-oy)), 2, col, -1); n += 1
cv2.putText(ref, f"{a:.1f}-{b:.1f} s, {n} detections, colour = time", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
cv2.imwrite(out, ref); print(n, "drift at end", tuple(round(v, 1) for v in cum[i1]))
