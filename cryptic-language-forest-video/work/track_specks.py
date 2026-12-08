"""Detect small bright specks (backlit insects) in 1080p frames.
Streaming: white top-hat -> threshold -> small blobs; a speck is 'static'
(a sharpening artefact on a twig) if the camera-motion-compensated top-hat image
of frame i-K or i+K is also bright there.  Ring buffer keeps memory small."""
import sys, subprocess, numpy as np, cv2, json
from collections import deque
V, t0, t1, fps, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
W, H, K, THR = 1920, 1080, 6, 45
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(t0), "-to", str(t1), "-i", V,
       "-vf", f"fps={fps},scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
ring = deque(maxlen=2*K+1)       # (index, small float frame, tophat)
dets = []
def process(c):
    """c = index of centre frame in ring"""
    i, small_i, th = ring[c]
    m = (th > THR).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = []
    shifts = {}
    for cj in (0, len(ring)-1):
        if cj == c: continue
        (dx, dy), _ = cv2.phaseCorrelate(small_i, ring[cj][1])
        shifts[cj] = (dx*4, dy*4)
    for k in range(1, n):
        x0, y0, w, h, area = st[k]
        if not (2 <= area <= 60 and max(w, h) <= 12): continue
        peak = int(th[y0:y0+h, x0:x0+w].max())
        x, y = cen[k]
        static = 0
        for cj, (dx, dy) in shifts.items():
            xs, ys = int(round(x+dx)), int(round(y+dy))
            win = ring[cj][2][max(0, ys-3):ys+4, max(0, xs-3):xs+4]
            if win.size and win.max() > 0.5*peak: static += 1
        keep.append([round(float(x), 1), round(float(y), 1), int(area), peak, static])
    dets.append({"t": round(t0 + i/fps, 4), "specks": keep})
i = 0
while True:
    b = p.stdout.read(W*H)
    if len(b) < W*H: break
    f = np.frombuffer(b, np.uint8).reshape(H, W)
    th = cv2.morphologyEx(f, cv2.MORPH_TOPHAT, ker)
    small = cv2.resize(f, (W//4, H//4), interpolation=cv2.INTER_AREA).astype(np.float32)
    ring.append((i, small, th))
    if len(ring) == 2*K+1: process(K)
    i += 1
json.dump(dets, open(out, "w"))
mv = [len([s for s in d["specks"] if s[4] == 0]) for d in dets]
print(len(dets), "frames; candidates", sum(len(d["specks"]) for d in dets), "; moving", sum(mv))
