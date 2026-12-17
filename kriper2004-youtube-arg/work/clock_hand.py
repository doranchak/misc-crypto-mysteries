"""Read the clock hand (0-11 dial) in every native frame of the clock scene.
Samples a ring of radius 100-150 px around the dial centre and reports the brightest angle as a dial number."""
import sys, glob, os
import numpy as np
from PIL import Image
files = sorted(glob.glob(os.path.join(sys.argv[1], 'c_*.png')))
cx, cy = 640, 360
angs = np.arange(0, 360, 1.0)
seq = []
for f in files:
    a = np.asarray(Image.open(f).convert('L'), dtype=np.float32)
    score = []
    for th in angs:
        r = np.arange(60, 170)
        xs = (cx + r*np.sin(np.radians(th))).astype(int); ys = (cy - r*np.cos(np.radians(th))).astype(int)
        score.append(a[ys, xs].mean())
    score = np.array(score)
    best = angs[np.argmax(score)]
    num = (best / 30.0)
    seq.append((os.path.basename(f), best, round(num, 2), score.max()))
for s in seq: print(*s)
