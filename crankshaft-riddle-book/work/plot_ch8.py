# Plot chapter-8 raw letter values and the residual after removing W, as line plots in strips.
import sys, json
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 158<=s['page']<=186)
L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
W = np.array([0, 8, 4, 8, 11, 12])
R = (L - W[(np.arange(len(L))+5) % 6]) % 26
strips = 8
n = len(R); per = n//strips + 1
fig, axs = plt.subplots(strips, 1, figsize=(22, 2.2*strips))
for k in range(strips):
    seg = R[k*per:(k+1)*per]
    axs[k].plot(np.arange(k*per, k*per+len(seg)), seg, lw=0.4)
    axs[k].set_ylim(-1, 26); axs[k].set_yticks([0, 5, 10, 15, 20, 25])
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=80)
