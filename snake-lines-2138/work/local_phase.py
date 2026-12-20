# Track the best 24-bit unit alignment (phase) of repeated units along the stream, windowed
import sys, numpy as np
bits = np.load(sys.argv[1]); N = int(sys.argv[2]); win = int(sys.argv[3])
ys = None
out = []
for s in range(0, N - win, win // 2):
    seg = bits[s:s + win]
    best = []
    for ph in range(24):
        a = (s + ph) % 24  # absolute phase
        st = (24 - (s % 24) + ph) % 24
        u = seg[st:st + (len(seg) - st) // 24 * 24].reshape(-1, 24)
        rep = (u[1:] == u[:-1]).all(1).sum()
        best.append((rep, ph))
    best.sort(reverse=True)
    out.append(f'{s}:{best[0][1]}({best[0][0]}/{best[1][0]})')
print(' '.join(out))
