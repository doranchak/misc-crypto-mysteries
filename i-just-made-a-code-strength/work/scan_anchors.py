# Scan a line for vertical / diagonal stroke anchors (local maxima of stroke evidence vs x).
import sys, numpy as np
sys.argv = [sys.argv[0]] + sys.argv[1:]
from PIL import Image
from scipy.ndimage import map_coordinates
a = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
bg = np.median(a); D = np.clip((bg - a)/bg, 0, 1)
YS = {1: 5.25, 2: 15.6, 3: 26.0, 4: 36.6, 5: 46.9, 6: 57.25, 7: 67.75}
s = 5.4
def samp(xs, ys): return map_coordinates(D, [np.array(ys)-0.5, np.array(xs)-0.5], order=1)
def ev(p, q, ranges):
    ts = np.concatenate([np.linspace(lo, hi, 9) for lo, hi in ranges])
    return float(samp(p[0]+(q[0]-p[0])*ts, p[1]+(q[1]-p[1])*ts).mean())
for L in [int(v) for v in sys.argv[2].split(',')]:
    Y = YS[L]
    xs = np.arange(2, 136, 0.25)
    V = np.array([ev((x, Y), (x, Y+s), ((0.12, 0.34), (0.66, 0.88))) for x in xs])
    Dd = np.array([ev((x, Y), (x+s, Y+s), ((0.15, 0.38), (0.62, 0.85))) for x in xs])
    U = np.array([ev((x, Y+s), (x+s, Y), ((0.15, 0.38), (0.62, 0.85))) for x in xs])
    out = []
    for name, arr, thr in (('V', V, 0.17), ('D', Dd, 0.2), ('U', U, 0.2)):
        for i in range(1, len(xs)-1):
            if arr[i] >= thr and arr[i] >= arr[i-1] and arr[i] > arr[i+1] and arr[i] == arr[max(0,i-4):i+5].max():
                out.append((xs[i], name, arr[i]))
    out.sort()
    print(f'L{L}: ' + '  '.join(f'{n}{x:.2f}({v:.2f})' for x, n, v in out))
