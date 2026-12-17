# Look for faint hidden content: histogram, amplified near-white / near-black, per-channel differences, residual vs. ideal QR render.
import cv2, numpy as np, json, sys
img = cv2.imread(sys.argv[1]); out = sys.argv[2]
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
h = np.bincount(g.ravel(), minlength=256)
print("gray hist nonzero:", [(i, int(h[i])) for i in range(256) if h[i] > 0][:12], "...", [(i, int(h[i])) for i in range(256) if h[i] > 0][-12:])
B, Gc, Rc = [img[:, :, i].astype(int) for i in range(3)]
print("max channel diffs", np.abs(Rc-Gc).max(), np.abs(Rc-B).max(), np.abs(Gc-B).max())
print("chroma pixels >8:", int((np.abs(Rc-Gc) > 8).sum() + (np.abs(Rc-B) > 8).sum()))
# ideal render
d = json.load(open(sys.argv[3])); G = np.array(d["grid"]); n = d["n"]
x0, y0, W, H = 33, 32, 1014, 1013
ideal = np.full(g.shape, 255, np.uint8)
for r in range(n):
    for c in range(n):
        if G[r, c]:
            ideal[int(y0 + r*H/n):int(y0 + (r+1)*H/n), int(x0 + c*W/n):int(x0 + (c+1)*W/n)] = 0
res = np.abs(g.astype(int) - ideal.astype(int))
# blur residual to suppress edge noise
er = cv2.erode((ideal == 255).astype(np.uint8), np.ones((5, 5), np.uint8))
white_inner = g.copy().astype(float); white_inner[er == 0] = np.nan
vals = g[er == 1]
print("inner-white pixel stats: min", vals.min(), "mean", vals.mean().round(3), "count<250", int((vals < 250).sum()))
erb = cv2.erode((ideal == 0).astype(np.uint8), np.ones((5, 5), np.uint8))
vb = g[erb == 1]
print("inner-black pixel stats: max", vb.max(), "mean", vb.mean().round(3), "count>5", int((vb > 5).sum()))
amp = np.zeros_like(g)
amp[er == 1] = np.clip((255 - g[er == 1]).astype(int) * 40, 0, 255)
amp[erb == 1] = np.clip(g[erb == 1].astype(int) * 40, 0, 255)
cv2.imwrite(out, amp)
# LSB plane
cv2.imwrite(out.replace(".png", "_lsb.png"), ((g & 1) * 255).astype(np.uint8))
