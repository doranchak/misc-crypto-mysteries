# Figure for the report: lag-6 coincidence over the whole book + key-removed values around the image start.
# usage: python -I plot_signal.py spans.json out.png
import sys, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
S = json.load(open(sys.argv[1]))
body = [s for s in S if s.get('size') == 11.0 and s.get('font') == 'TimesNewRomanPSMT' and s['page'] >= 3 and s['page'] <= 222]
L, P = [], []
for s in body:
    for c in s['text']:
        if c.isascii() and c.isalpha():
            L.append(ord(c.lower()) - 97); P.append(s['page'])
L = np.array(L); P = np.array(P)
W = 1000
xs, ys = [], []
for a in range(0, len(L) - W, W // 2):
    seg = L[a:a + W]; xs.append(P[a]); ys.append(26 * np.mean(seg[6:] == seg[:-6]))
ch8 = np.where(P >= 158)[0][0]
start = ch8 + 7263
key = np.array([0, 4, 7, 8, 22, 4])
seg = L[start - 400:start + 500]
v = (seg - key[(np.arange(len(seg)) - 400) % 6]) % 26
fig, ax = plt.subplots(2, 1, figsize=(11, 5.6))
ax[0].plot(xs, ys, lw=1, color="#2a6f97")
ax[0].axhline(1, color="#999", lw=.8, ls="--")
ax[0].set_xlabel("PDF page"); ax[0].set_ylabel("lag-6 repeats\n(x random)")
ax[0].set_title("Letters repeating 6 places later, 1000-letter windows over the whole book")
for p, n in [(3, 1), (28, 2), (48, 3), (67, 4), (89, 5), (114, 6), (141, 7), (158, 8), (186, 9)]:
    ax[0].axvline(p, color="#ddd", lw=.7); ax[0].text(p + .5, max(ys) * .92, f"ch{n}", fontsize=8, color="#666")
ax[1].plot(np.arange(-400, 500), v, lw=.8, color="#2f6b55")
ax[1].axvline(0, color="#a16207", lw=1)
ax[1].set_xlabel("letter position relative to the start on PDF p.165 (after the blank line)")
ax[1].set_ylabel("letter - key (mod 26)")
ax[1].set_title("Same letters with the period-6 key removed: noise, then a smooth 'scan line'")
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
print("ch8 start index in book:", ch8, "image start:", start, "max window rate:", round(max(ys), 2))
