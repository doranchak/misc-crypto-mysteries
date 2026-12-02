"""Read printed page numbers: footer strip at the outer-right end of each page.
Writes a montage for visual reading plus tesseract digits read."""
import pickle, subprocess, cv2, numpy as np
import seg
from extract import SCRATCH
from wordlists import page_bounds

TESS = '/opt/homebrew/bin/tesseract'
G = pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))
res = {}
tiles = []
for g in G:
    im = cv2.imread(seg.WS + '/' + g['image'])
    H, W = im.shape[:2]
    x0, x1 = page_bounds(G, g)
    gx1 = int(np.nanmax(g['pos'][:, :, 0]))
    # page number sits under the right end of the footer rule, near grid right edge
    cx0, cx1 = max(x0, gx1 - 120), min(x1, gx1 + 140)
    cy0, cy1 = int(0.84 * H), H
    crop = im[cy0:cy1, cx0:cx1]
    norm = seg.normalize(crop)
    # find dark small blobs (digits) below any long line
    g2 = (np.clip(norm, 0, 1) * 255).astype(np.uint8)
    big = cv2.resize(g2, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(SCRATCH + '/_pn.png', big)
    out = subprocess.run([TESS, SCRATCH + '/_pn.png', 'stdout', '--psm', '11', '-c', 'tessedit_char_whitelist=0123456789'],
                         capture_output=True, text=True).stdout.split()
    res[(g['k'], g['puzzle'])] = out
    tiles.append((crop, '%s P%d %s' % (g['image'][4:7], g['puzzle'], ' '.join(out))))
    print(g['image'], g['puzzle'], g['side'], out)
pickle.dump(res, open(SCRATCH + '/pagenums.pkl', 'wb'))
Wt = max(t[0].shape[1] for t in tiles) + 6; Ht = max(t[0].shape[0] for t in tiles) + 20
cols = 7
for part in range(0, len(tiles), 35):
    T = tiles[part:part + 35]
    rows = (len(T) + cols - 1) // cols
    M = np.full((rows * Ht, cols * Wt, 3), 255, np.uint8)
    for i, (t, cap) in enumerate(T):
        y = (i // cols) * Ht; x = (i % cols) * Wt
        M[y:y + t.shape[0], x:x + t.shape[1]] = t
        cv2.putText(M, cap, (x, y + Ht - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1)
    cv2.imwrite(SCRATCH + '/pagenums_%d.png' % (part // 35), M)
