# Plot raw chapter-8 letter values in a few short windows (markers) to see the waveform.
import sys, json
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 158<=s['page']<=186)
L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
wins = [(7240, 7420), (11380, 11560), (13100, 13280), (19050, 19230), (22500, 22680), (24900, 25080)]
fig, axs = plt.subplots(len(wins), 1, figsize=(22, 3*len(wins)))
for ax, (a, b) in zip(axs, wins):
    ax.plot(np.arange(a, b), L[a:b], '.-', lw=0.6, ms=4); ax.set_ylim(-1, 26); ax.grid(alpha=.3)
    ax.set_yticks(range(0, 26, 2)); ax.set_title(f"{a}-{b}")
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=60)
