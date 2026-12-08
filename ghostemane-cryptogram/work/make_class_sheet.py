"""Transcription check: every cell of the 1133-px image, sorted into rows by its
symbol number in transcription_numbers.txt (one row per symbol, 0-67).
A wrong transcription shows up as an odd tile in a row.  Writes images/symbol-classes.jpg."""
from pathlib import Path
import numpy as np, cv2
D = Path(__file__).resolve().parent.parent
im = cv2.imread(str(D / 'images/ghostemane-cipher-1133.jpg'))
X0, Y0, P = 55.7, 41.4, 41.15
G = [[int(x) for x in l.split()] for l in (D / 'transcription_numbers.txt').read_text().split('\n') if l.strip()]
by = {}
for r in range(25):
    for c in range(25): by.setdefault(G[r][c], []).append((r, c))
S = 44; W = 30 + 23 * S
canvas = np.full((68 * S, W, 3), 255, np.uint8)
for k in range(68):
    cv2.putText(canvas, str(k), (2, k * S + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1)
    for j, (r, c) in enumerate(by[k]):
        xa = int(round(X0 + c * P)); ya = int(round(Y0 + r * P))
        t = im[ya:ya + 41, xa:xa + 41]
        canvas[k * S + 1:k * S + 1 + t.shape[0], 30 + j * S:30 + j * S + t.shape[1]] = t
cv2.imwrite(str(D / 'images/symbol-classes.jpg'), canvas, [cv2.IMWRITE_JPEG_QUALITY, 85])
print(canvas.shape)
