"""Static figures for the report (the in-page viewer redoes these live)."""
import sys, numpy as np
from PIL import Image, ImageDraw
src, outdir = sys.argv[1], sys.argv[2]
a = np.array(Image.open(src).convert('RGB'))
lsb = ((a & 1) * 255).astype(np.uint8)
# 1) row-0 zoom: rows 0..11, cols 0..1199 in 4 wrapped segments, x3 wide, x8 tall
segs = []
for k in range(4):
    c = lsb[0:12, k*300:(k+1)*300]
    segs.append(np.kron(c, np.ones((8, 3, 1), dtype=np.uint8)))
gap = np.full((10, 900, 3), 40, np.uint8)
out = np.concatenate(sum([[s, gap] for s in segs], [])[:-1], axis=0)
im = Image.fromarray(out); d = ImageDraw.Draw(im)
for k in range(4):
    d.text((4, k*(96+10) + 60), 'x=%d..%d' % (k*300, k*300+299), fill=(255, 200, 0))
im.save(outdir + '/row0_lsb_zoom.png')
# 2) full LSB plane (R channel) downscaled
Image.fromarray(lsb[:, :, 0]).resize((960, 960), Image.NEAREST).save(outdir + '/lsb_plane_R_full.png')
# 3) "non-gray" map: pixels where R,G,B differ, dilated so 1-px row is visible
m = ((a[:, :, 0] != a[:, :, 1]) | (a[:, :, 1] != a[:, :, 2])).astype(np.uint8)
vis = np.zeros((1920, 1920, 3), np.uint8); vis[..., :] = (a // 4)
ys, xs = np.nonzero(m)
for y, x in zip(ys, xs):
    vis[max(0, y-6):y+22, max(0, x-1):x+2] = (255, 40, 60)
Image.fromarray(vis).resize((960, 960), Image.BOX).save(outdir + '/nongray_map.png')
print('figures written; non-gray pixels', int(m.sum()))
