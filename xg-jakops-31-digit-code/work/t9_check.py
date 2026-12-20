"""T9 (predictive, one key press per letter) covers of the 2-9 fragments, and how often random fragments of
the same length are coverable (null rate). Writes results/t9_check.txt."""
import sys, os, math, random
R = sys.argv[1]
T9 = {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL", "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ"}
inv = {ch: k for k, v in T9.items() for ch in v}
words = {}
for line in open(os.path.join(R, "work", "data", "count_1w_top50k.txt")):
    w, c = line.split(); w = w.upper()
    if (len(w) > 1 or w in ("A", "I")) and all(ch in inv for ch in w):
        words[w] = int(c)
TOT = sum(words.values())
codes = {}
for w, c in words.items():
    k = "".join(inv[ch] for ch in w)
    if k not in codes or c > words[codes[k]]:
        codes[k] = w


def cover(ch):
    n = len(ch); best = [None] * (n + 1); best[0] = (0.0, [])
    for i in range(n):
        if best[i] is None: continue
        for j in range(i + 1, n + 1):
            w = codes.get(ch[i:j])
            if w:
                c = (best[i][0] + math.log10(words[w] / TOT), best[i][1] + [w])
                if best[j] is None or c[0] > best[j][0]: best[j] = c
    return best[n]


out = open(os.path.join(R, "results", "t9_check.txt"), "w")
for ch in ["2834772929", "82827789"]:
    b = cover(ch)
    rng = random.Random(len(ch)); hits = 0
    for _ in range(5000):
        r = "".join(rng.choice("23478 9".replace(" ", "")) for _ in ch)
        hits += cover(r) is not None
    line = "%s  best cover (log10 p/word %.2f): %s | random same-length fragments over the same keys coverable: %.0f%%" % (
        ch, b[0] / len(b[1]), " ".join(b[1]), 100 * hits / 5000)
    print(line); out.write(line + "\n")
