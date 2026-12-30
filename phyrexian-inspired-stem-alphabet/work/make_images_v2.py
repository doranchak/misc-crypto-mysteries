# Class sheets (img/catalog/<safe>.jpg) for every class of trans_v2.txt, each tile labelled page+line.index and
# with the Latin letter, plus a 60x120 sample image (img/glyphs/c_p.jpg) for the new class c' (= p).
# Usage: python make_images_v2.py STRIPDIR
import cv2, numpy as np, sys, os, collections
from report_key import SAFE, LATIN
S = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
inst = collections.defaultdict(list); strips = {}
for ln in open(os.path.join(HERE, 'trans_v2.txt')):
    p = ln.split()
    if len(p) < 3: continue
    tag, l = p[0], int(p[1])
    if (tag, l) not in strips: strips[(tag, l)] = cv2.imread('%s/%s_L%02d.png' % (S, tag, l))
    for i, q in enumerate(p[2:]):
        a, x = q.rsplit('@', 1); inst[a].append((tag, l, int(x), i))
W, Hh = 110, 170
for a, L in inst.items():
    tiles = []
    for tag, l, x, i in L:
        s = strips[(tag, l)]; x0 = max(0, x - W // 2); t = s[25:25 + Hh, x0:x0 + W].copy()
        if t.shape[1] < W: t = np.hstack([t, np.full((t.shape[0], W - t.shape[1], 3), 255, np.uint8)])
        cv2.line(t, (W // 2, 0), (W // 2, 6), (0, 0, 255), 2)
        cv2.putText(t, '%s%d.%d' % (tag[1], l, i), (2, Hh - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 255), 1)
        tiles.append(t)
    rows = []
    for k in range(0, len(tiles), 12):
        r = tiles[k:k + 12]
        while len(r) < 12: r.append(np.full((Hh, W, 3), 255, np.uint8))
        rows.append(np.hstack(r))
    hdr = np.full((34, W * 12, 3), 255, np.uint8)
    cv2.putText(hdr, '%s = %s   (%d)' % (a, LATIN.get(a, a), len(L)), (6, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    cv2.imwrite(os.path.join(ROOT, 'img/catalog/%s.jpg' % SAFE[a]), np.vstack([hdr] + rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
    print(a, len(L))
s = strips[('p2', 8)]
g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY); stem = int((255 - g).mean(axis=1).argmax())
cv2.imwrite(os.path.join(ROOT, 'img/glyphs/c_p.jpg'), s[stem - 60:stem + 60, 94:154], [cv2.IMWRITE_JPEG_QUALITY, 90])
