"""Cut the 25x25 grid of the 1133-px cipher image into cells and build a clean
glyph sprite: for each of the 68 symbols, the per-pixel median of all its
instances (red blood pixels masked out), so neighbouring symbols that bleed
into a crop vanish.  Writes images/glyphs.png (17 x 4 tiles of 48 px) and
results/red_marks.json (red-pixel count per cell).
Run with /opt/homebrew/bin/python3.11 (needs numpy + cv2)."""
import json
from pathlib import Path
import numpy as np, cv2
D = Path(__file__).resolve().parent.parent
im = cv2.imread(str(D / 'images/ghostemane-cipher-1133.jpg')).astype(np.float32)
X0, Y0, P = 55.7, 41.4, 41.15          # grid origin and pitch, from blank-gap fit
G = [[int(x) for x in l.split()] for l in (D / 'transcription_numbers.txt').read_text().split('\n') if l.strip()]
N = 25; M = 4; T = 48                    # crop margin, tile size
B, Gc, R = im[..., 0], im[..., 1], im[..., 2]
red = (R > 140) & (R - Gc > 50) & (R - B > 40)
gray = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
crops = {}
redcount = [[0] * N for _ in range(N)]
for r in range(N):
    for c in range(N):
        xa = int(round(X0 + c * P)) - M; ya = int(round(Y0 + r * P)) - M
        g = gray[ya:ya + 41 + 2 * M, xa:xa + 41 + 2 * M].copy()
        m = red[ya:ya + 41 + 2 * M, xa:xa + 41 + 2 * M]
        g[m] = np.nan
        crops.setdefault(G[r][c], []).append(g)
        yb, xb = int(round(Y0 + r * P)), int(round(X0 + c * P))
        redcount[r][c] = int(red[yb:yb + 41, xb:xb + 41].sum())
sheet = np.full((4 * T, 17 * T), 255, np.uint8)
for k in range(68):
    st = np.stack(crops[k])
    med = np.nanmedian(st, axis=0) if len(st) > 2 else np.nanmax(st, axis=0)  # 1-2 copies: lighter pixel wins
    med = np.nan_to_num(med, nan=255.0)
    med = np.clip((med - 40) * 255 / 175, 0, 255)                        # stretch contrast
    tile = cv2.resize(med.astype(np.uint8), (T, T), interpolation=cv2.INTER_AREA)
    sheet[(k // 17) * T:(k // 17 + 1) * T, (k % 17) * T:(k % 17 + 1) * T] = tile
cv2.imwrite(str(D / 'images/glyphs.png'), sheet)
# red blobs: connected components (8-conn, dilated 2 px so a splash counts once), centroid -> cell
n, lab, stats, cent = cv2.connectedComponentsWithStats(cv2.dilate(red.astype(np.uint8), np.ones((5, 5), np.uint8)), 8)
blobs = []
for i in range(1, n):
    area = int((red & (lab == i)).sum())
    if area < 10: continue
    cx, cy = cent[i]
    blobs.append({'row': int((cy - Y0) // P) + 1, 'col': int((cx - X0) // P) + 1, 'area': area,
                  'x': round(float(cx), 1), 'y': round(float(cy), 1)})
blobs.sort(key=lambda b: (b['col'], b['row']))
(D / 'results/red_marks.json').write_text(json.dumps({
    'note': 'red blobs in images/ghostemane-cipher-1133.jpg (detector R>140, R-G>50, R-B>40); row/col = cell holding the blob centroid, 1-based. counts = red pixels per cell (row-major), which includes spill from neighbouring drops.',
    'blobs': blobs, 'counts': redcount}, indent=0))
print('ok')
