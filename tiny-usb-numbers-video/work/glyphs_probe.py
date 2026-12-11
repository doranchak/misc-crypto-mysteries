import cv2, numpy as np, sys
im = cv2.imread(sys.argv[1])
g = im.max(axis=2)  # brightest channel
bw = (g > 90).astype(np.uint8)
prof = bw.sum(axis=1)
# find line bands
on = prof > 5
bands = []; s = None
for y, v in enumerate(on):
    if v and s is None: s = y
    if not v and s is not None: bands.append((s, y)); s = None
print('bands', bands[:25])
y0, y1 = bands[1]
n, lab, st, cen = cv2.connectedComponentsWithStats(bw[y0:y1], 8)
comps = sorted([tuple(st[k]) for k in range(1, n) if st[k][4] > 15], key=lambda t: t[0])
print('ncomp', len(comps))
print([ (c[0], c[2], c[3]) for c in comps[:40]])
gaps = [comps[k+1][0] - (comps[k][0] + comps[k][2]) for k in range(len(comps)-1)]
print('gaps', sorted(gaps))
