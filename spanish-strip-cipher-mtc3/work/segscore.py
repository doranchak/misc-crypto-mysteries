"""Word-segmentation score (Viterbi over a log10 unigram dictionary, OOV chunks cost OOV0 + OOV1*len).
Library + CLI: python3.11 -I segscore.py DICT TEXT  -> per-char score and the segmentation."""
import sys
OOV0, OOV1, MAXW = -4.0, -1.5, 20

def load(fn):
    d = {}
    for line in open(fn):
        w, p = line.split(); d[w] = float(p)
    return d

def seg(t, d):
    n = len(t); best = [-1e18] * (n + 1); back = [0] * (n + 1); best[0] = 0
    for i in range(n):
        if best[i] < -1e17: continue
        for k in range(1, min(MAXW, n - i) + 1):
            w = t[i:i + k]
            s = best[i] + d[w] if w in d else best[i] + OOV0 + OOV1 * k
            if s > best[i + k]: best[i + k] = s; back[i + k] = i
    out = []; j = n
    while j > 0: out.append(t[back[j]:j]); j = back[j]
    return best[n] / n, " ".join(reversed(out))

if __name__ == "__main__":
    d = load(sys.argv[1])
    print(seg(sys.argv[2].upper(), d))
