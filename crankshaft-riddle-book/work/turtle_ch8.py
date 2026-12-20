# Turtle-graphics test: each letter = heading (26 directions), unit step; draw chapter-8 path in segments.
import sys, json
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 158<=s['page']<=186)
L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 26
sign = -1 if (len(sys.argv) > 4 and sys.argv[4] == 'cw') else 1
ang = sign * 2*np.pi*L/n
x = np.concatenate([[0], np.cumsum(np.cos(ang))]); y = np.concatenate([[0], np.cumsum(np.sin(ang))])
fig, axs = plt.subplots(2, 2, figsize=(16, 16))
for ax, (a, b) in zip(axs.flat, [(0, 7300), (7260, 15000), (15000, 23000), (23000, len(L))]):
    ax.plot(x[a:b], y[a:b], lw=0.5); ax.set_aspect('equal'); ax.set_title(f"{a}-{b}")
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=70)
