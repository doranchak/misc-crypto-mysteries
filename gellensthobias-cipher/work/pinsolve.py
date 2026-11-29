"""lmsolve2 with pinned assignments: pinsolve.py corpus tx 'k=t,X=h,h=e' [R] [I]"""
import sys, math, random
from lmsolve import load_corpus, LM, parse
corpus, tx, pins = sys.argv[1], sys.argv[2], sys.argv[3]
R = int(sys.argv[4]) if len(sys.argv) > 4 else 6
I = int(sys.argv[5]) if len(sys.argv) > 5 else 30000
text, alpha = load_corpus(corpus)
lm = LM(text[:3_000_000], alpha)
words = [[g[0] for g in w] for w in parse(tx)]
pin = dict(p.split('=') for p in pins.split(',')) if pins else {}
classes = sorted({g for w in words for g in w})
free = [c for c in classes if c not in pin]
L = len(alpha)
pinid = {c: alpha.index(v) + 1 for c, v in pin.items()}
avail = [i for i in range(1, L + 1) if i not in pinid.values()]
def score(key):
    ids = []
    for w in words: ids += [key[g] for g in w] + [0]
    return lm.score_ids(ids[:-1])
best_all = []
for r in range(R):
    rnd = random.Random(r)
    perm = avail[:]; rnd.shuffle(perm)
    key = dict(pinid); key.update({c: perm[i] for i, c in enumerate(free)})
    pool = perm[len(free):]
    cur = score(key); best = cur; bk = dict(key)
    for it in range(I):
        T = 2.0 * (0.02 / 2.0) ** (it / I)
        a = rnd.choice(free)
        if pool and rnd.random() < 0.3:
            j = rnd.randrange(len(pool)); old = key[a]; key[a], pool[j] = pool[j], old
            new = score(key)
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: pool[j] = key[a]; key[a] = old
        else:
            b = rnd.choice(free)
            if a == b: continue
            key[a], key[b] = key[b], key[a]
            new = score(key)
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: key[a], key[b] = key[b], key[a]
        if cur > best: best = cur; bk = dict(key)
    pt = ' '.join(''.join(alpha[bk[g] - 1] for g in w) for w in words)
    n = sum(len(w) for w in words)
    print(f'[{r}] {best:.1f} ({best/n:.3f}) {pt}', flush=True)
