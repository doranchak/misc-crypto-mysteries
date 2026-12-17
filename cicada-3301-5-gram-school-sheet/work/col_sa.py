"""Quadgram simulated annealing over the column order for a given grid shape/fill.
Usage: col_sa.py R W fill(rows|cols) read(rows|cols)  -> best scores + orders."""
import sys, os, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
R, W, fill, read = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
text = CT
if fill == "cols": cols = [text[c*R:(c+1)*R] for c in range(W)]
else: cols = ["".join(text[r*W+c] for r in range(R)) for c in range(W)]
def dec(order):
    if read == "rows": return "".join(cols[c][r] for r in range(R) for c in order)
    return "".join(cols[c] for c in order)
random.seed(7); results = []
for rep in range(40):
    o = list(range(W)); random.shuffle(o); cur = score(dec(o)); best = (cur, o[:])
    N = 20000
    for it in range(N):
        T = 0.5*(1-it/N)+0.005; k = o[:]; i, j = random.sample(range(W), 2)
        if random.random() < 0.5: k[i], k[j] = k[j], k[i]
        else: x = k.pop(i); k.insert(j, x)
        s = score(dec(k))
        if s > cur or random.random() < math.exp((s-cur)/T):
            o, cur = k, s
            if s > best[0]: best = (s, k[:])
    results.append(best)
results.sort(reverse=True)
for s, o in results[:8]: print(f"{s:.3f} {o}")
print("BEST", dec(results[0][1]))
