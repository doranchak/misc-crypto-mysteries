"""Periodic block permutation: every block of w letters permuted by the same key
(write rows, swap columns, read rows). Exhaustive w<=9; SA for w=10..14.
Scores + keys only."""
import sys, os, itertools, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
def blk(text, key):
    w = len(key); out = []
    for b in range(0, len(text), w):
        blkt = text[b:b+w]
        if len(blkt) == w: out.append("".join(blkt[k] for k in key))
        else: out.append(blkt)
    return "".join(out)
res = []
for text, tag in ((CT, "70"), (CT[:-2], "68")):
    for lang in ("en", "es"):
        for w in range(2, 10):
            for key in itertools.permutations(range(w)):
                res.append((score(blk(text, key), lang), lang, tag, f"block w={w} key={key}"))
        for w in range(10, 15):
            for rep in range(4):
                key = list(range(w)); random.shuffle(key); cur = score(blk(text, key), lang); best = (cur, key[:])
                for it in range(8000):
                    T = 0.6*(1-it/8000)+0.01; k = key[:]; i, j = random.sample(range(w), 2); k[i], k[j] = k[j], k[i]
                    s = score(blk(text, k), lang)
                    if s > cur or random.random() < math.exp((s-cur)/T):
                        key, cur = k, s
                        if s > best[0]: best = (s, k[:])
                res.append((best[0], lang, tag, f"block-SA w={w} key={best[1]}"))
res.sort(reverse=True)
for x in res[:20]: print(f"{x[0]:.3f} {x[1]} {x[2]} {x[3]}")
